"""Moteur de génération d'emploi du temps (OR-Tools CP-SAT).
Lit un classeur au format du modèle (donnees_XXX.xlsx) et écrit edt_XXX.xlsx.
Usage : python moteur.py <donnees.xlsx> <sortie.xlsx> [secondes_max] [--deja donnees_X.xlsx:edt_X.xlsx ...] [--sans-optim-trous]
--deja : emplois du temps déjà calculés (autre année) dont les enseignants et salles sont considérés occupés.

Version 1 : contraintes dures (calendrier, grille, groupes, enseignants en mode TOUS,
nombre de salles par type, antériorités AVANT / PAS_MEME_JOUR / NON_CONSECUTIF,
créneaux autorisés, fenêtres de semaines).

Optimisation en deux phases (poids dans l'onglet Regles_souples) :
1. semaines : charge de chaque sous-groupe d'élèves au plus près de la charge idéale
   (au prorata des créneaux disponibles), poids EQUILIBRE_SEMAINES ;
2. jours : semaines figées, les cours sont rangés pour supprimer les trous (poids TROU_ISOLE)
   et éviter les journées trop chargées (MAX_CRENEAUX_JOUR_GROUPE).
--sans-optim-trous : saute la phase 2 (plus rapide)."""
import sys
from collections import defaultdict
from datetime import datetime, date
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from ortools.sat.python import cp_model

def lire(path):
    wb = load_workbook(path, data_only=True)
    out = {}
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        if not rows: continue
        h = rows[0]
        out[ws.title] = [dict(zip(h, r)) for r in rows[1:] if any(v not in (None, "") for v in r)]
    return out

def liste(v): return [x for x in str(v or "").split(";") if x]

def main(src, dst, tmax=120, deja=(), trous=True):
    D = lire(src)
    P = {p["parametre"]: p["valeur"] for p in D["Parametres"]}
    sem = P["semestre_calcule"]
    # ---------- créneaux du semestre, indexés chronologiquement
    grille = defaultdict(list)
    for c in D["Creneaux"]:
        grille[c["jour"]].append(c)
    jours = [j for j in D["Calendrier"] if j["semestre"] == sem and j["type_jour"] in ("COURS", "MATIN_SEUL")]
    d0 = min(j["date"] for j in jours)
    slots = []  # dict(date, jour, creneau, debut, fin, dj, semaine, jour_idx)
    for k, j in enumerate(sorted(jours, key=lambda j: j["date"])):
        for c in sorted(grille[j["jour"]], key=lambda c: (c["demi_journee"] != "MATIN", c["ordre"])):
            if j["type_jour"] == "MATIN_SEUL" and c["demi_journee"] != "MATIN": continue
            dt = j["date"].date() if isinstance(j["date"], datetime) else j["date"]
            slots.append(dict(date=dt, jour=j["jour"], creneau=c["creneau"], debut=c["debut"], fin=c["fin"],
                              dj=(k, c["demi_journee"]), semaine=(dt - d0.date() if isinstance(d0, datetime) else dt - d0).days // 7 + 1,
                              jour_idx=k))
    N = len(slots)
    nb_cr = lambda d: 1 if d <= 80 else (2 if d <= 160 else 3)
    # ---------- groupes et éléments
    G = {g["id"]: g for g in D["Groupes"]}
    classe = liste(P["classes_calculees"])
    def groupes_niveau(cl, niveau):
        return [g for g in G.values() if g["classe"] == cl and g["type"] == niveau]
    blocage = defaultdict(set)  # classe -> {(jour, creneau)}
    for b in D.get("Blocages", []):
        blocage[b["groupe"]].add((b["jour"], b["creneau"]))
    # ---------- salles
    cap_type = defaultdict(int)
    for s in D["Salles"]:
        for t in liste(s["types"]): cap_type[t] += 1
    # ---------- occurrences
    occ = []  # dict(seance, groupe, elements, n, ens)
    par_seance = defaultdict(list)
    S = {s["id"]: s for s in D["Seances"]}
    # exclusions : un groupe ne suit pas certains enseignements (ex. alternants sans LV2)
    exclusions = [(set(liste(G[x["groupe"]]["elements"])), x["groupe"], str(x["filtre"])) for x in D.get("Exclusions", []) if x["groupe"] in G]
    def exclu(s, el):
        retire = []
        for els, gid, f in exclusions:
            if (s["ue"] == f or str(s["module"]).startswith(f)) and el & els:
                el = el - els; retire.append(gid)
        return el, retire
    dedies = defaultdict(list)  # classe -> groupes qui ont leurs propres CM / examens
    sans_cm = set()    # groupes dédiés qui ne suivent aucun CM (ex. alternants)
    cm_facult = set()  # groupes dédiés pour qui les CM sont facultatifs (ex. alternants)
    for x in D.get("Classes_dediees", []):
        if x["groupe"] in G:
            dedies[G[x["groupe"]]["classe"]].append(G[x["groupe"]])
            v_ = str(x.get("cm_facultatifs") or "").upper()
            if v_ == "OUI": cm_facult.add(x["groupe"])
            if v_ == "AUCUN": sans_cm.add(x["groupe"])
    for s in D["Seances"]:
        if s["classe"] not in classe: continue
        pub = s["public"]
        if pub not in ("PROMO", "ED", "TP12", "TP8") and pub not in G:
            continue  # groupe absent ce semestre (ex. moitié de promo à 3 ED)
        gs = [G[s["classe"]]] if pub == "PROMO" else (groupes_niveau(s["classe"], pub) if pub in ("ED", "TP12", "TP8") else [G[pub]])
        for g in gs:
            el, retire = exclu(s, set(liste(g["elements"])) or {g["id"]})
            if pub == "PROMO":
                for d_ in dedies[s["classe"]]:
                    eld = el & set(liste(d_["elements"]))
                    if eld and s["type"] == "CM" and d_["id"] in sans_cm:
                        el = el - eld; retire.append(d_["id"]); continue
                    if eld:
                        el = el - eld; retire.append(d_["id"])
                        o = dict(seance=s["id"], groupe=d_["id"], elements=eld, n=nb_cr(s["duree_min"]), s=s,
                                 opt=s["type"] == "CM" and d_["id"] in cm_facult)
                        par_seance[s["id"]].append(len(occ)); occ.append(o)
            if not el: continue
            o = dict(seance=s["id"], groupe=g["id"] + "".join(f" sans {r}" for r in retire), elements=el,
                     n=nb_cr(s["duree_min"]), s=s)
            par_seance[s["id"]].append(len(occ)); occ.append(o)
    # périodes en entreprise des alternants : jours interdits pour leurs éléments
    absences = []  # (éléments, date début, date fin)
    for p_ in D.get("Periodes_alternants", []):
        if p_["lieu"] == "ENTREPRISE" and p_["groupe"] in G:
            dd = lambda x: x.date() if isinstance(x, datetime) else x
            absences.append((set(liste(G[p_["groupe"]]["elements"])), dd(p_["date_debut"]), dd(p_["date_fin"])))
    m = cp_model.CpModel()
    # domaine de départ de chaque occurrence
    def departs(o):
        s, n = o["s"], o["n"]
        ca = str(s["creneaux_autorises"] or "")
        autor = set() if ca.startswith("PREF:") else set(liste(ca))
        fen = liste(str(s["fenetre_semaines"] or "").replace("-", ";"))
        bloq = set() if s["public"].startswith(s["classe"] + "_LV") else blocage[s["classe"]]
        abs_ = [(a, b) for el, a, b in absences if el & o["elements"]]
        ok = []
        for i in range(N - n + 1):
            bloc = slots[i:i + n]
            if any(b["dj"] != slots[i]["dj"] for b in bloc): continue
            if n == 3 and slots[i]["creneau"] not in ("M1", "A1"): continue
            if any((b["jour"], b["creneau"]) in bloq for b in bloc): continue
            if any(a <= slots[i]["date"] <= b for a, b in abs_): continue
            if autor and f'{slots[i]["jour"]}_{slots[i]["creneau"]}' not in autor: continue
            if fen and not (int(fen[0]) <= slots[i]["semaine"] <= int(fen[-1])): continue
            ok.append(i)
        return ok
    for o in occ:
        dom = departs(o)
        if not dom: raise SystemExit(f"Aucun créneau possible pour {o['seance']} / {o['groupe']}")
        o["start"] = m.NewIntVarFromDomain(cp_model.Domain.FromValues(dom), "")
        o["end"] = m.NewIntVar(0, N, ""); m.Add(o["end"] == o["start"] + o["n"])
        if o.get("opt"):  # CM facultatif : le solveur peut le retirer, avec une pénalité
            o["p"] = m.NewBoolVar("")
            o["itv"] = m.NewOptionalIntervalVar(o["start"], o["n"], o["end"], o["p"], "")
        else:
            o["p"] = None
            o["itv"] = m.NewIntervalVar(o["start"], o["n"], o["end"], "")
        o["jour"] = m.NewIntVar(0, slots[-1]["jour_idx"], "")
        m.AddElement(o["start"], [sl["jour_idx"] for sl in slots], o["jour"])
    # ---------- ressources disjonctives
    res = defaultdict(list)
    for o in occ:
        for e in o["elements"]: res[("el", e)].append(o["itv"])
        if o["s"]["mode_enseignants"] == "TOUS":
            for t in liste(o["s"]["enseignants"]): res[("ens", t)].append(o["itv"])
    # occupations déjà fixées par d'autres emplois du temps (ex. 1A quand on calcule la 2A)
    idx = {(sl["date"], sl["creneau"]): i for i, sl in enumerate(slots)}
    ordre = ["M1", "M2", "M3", "A1", "A2", "A3", "A4"]
    fixes_type = defaultdict(list); nb_fixes = 0
    for fd, fe in deja:
        modes = {x["id"]: x["mode_enseignants"] for x in lire(fd)["Seances"]}
        for l in lire(fe)["Liste"]:
            d_ = l["date"].date() if isinstance(l["date"], datetime) else l["date"]
            a = l["creneaux"].split("-"); i = idx.get((d_, a[0]))
            if i is None: continue
            n = ordre.index(a[-1]) - ordre.index(a[0]) + 1
            itv = m.NewFixedSizeIntervalVar(i, n, ""); nb_fixes += 1
            if modes.get(l["seance"]) == "TOUS":
                for t in liste(l["enseignants"]): res[("ens", t)].append(itv)
            fixes_type[l["type_salle"]].append(itv)
    if deja: print("Occupations reprises d'autres emplois du temps :", nb_fixes)
    for v in res.values(): m.AddNoOverlap(v)
    # indisponibilités enseignants (dures)
    for d in D.get("Disponibilites", []):
        if d["nature"] != "INDISPONIBLE": continue
        bad = [i for i, sl in enumerate(slots) if (not d["jour"] or sl["jour"] == d["jour"]) and (not d["creneau"] or sl["creneau"] == d["creneau"])]
        for o in occ:
            if d["enseignant"] in liste(o["s"]["enseignants"]):
                for i in bad:
                    for k in range(o["n"]): m.Add(o["start"] != i - k)
    # salles : au plus cap_type salles d'un type en même temps
    par_type = defaultdict(list)
    for o in occ: par_type[o["s"]["type_salle"]].append(o["itv"])
    for t, v in fixes_type.items(): par_type[t] += v
    for t, v in par_type.items(): m.AddCumulative(v, [1] * len(v), cap_type[t])
    # ---------- antériorités
    for a in D["Anteriorites"]:
        if a["nature"] != "DURE": continue
        for i in par_seance.get(a["seance_avant"], []):
            for j in par_seance.get(a["seance_apres"], []):
                oi, oj = occ[i], occ[j]
                if not (oi["elements"] & oj["elements"]): continue
                si = [p_ for p_ in (oi["p"], oj["p"]) if p_ is not None]
                if a["relation"] == "AVANT": m.Add(oj["start"] >= oi["end"]).OnlyEnforceIf(si)
                elif a["relation"] == "PAS_MEME_JOUR": m.Add(oi["jour"] != oj["jour"]).OnlyEnforceIf(si)
                elif a["relation"] == "NON_CONSECUTIF":
                    m.Add(oj["start"] != oi["end"]).OnlyEnforceIf(si); m.Add(oi["start"] != oj["end"]).OnlyEnforceIf(si)
    # symétries : séances interchangeables d'un même module (ex. 15 séances de LV1) placées dans l'ordre de leur numéro
    lies = {(a["seance_avant"]) for a in D["Anteriorites"]} | {(a["seance_apres"]) for a in D["Anteriorites"]}
    par_mod = defaultdict(list)
    for o in occ:
        if o["seance"] not in lies:
            par_mod[(o["s"]["module"], o["groupe"], o["n"])].append(o)
    for v in par_mod.values():
        v.sort(key=lambda o: o["seance"])
        for a, b in zip(v, v[1:]): m.Add(b["start"] >= a["end"]).OnlyEnforceIf([p_ for p_ in (a["p"], b["p"]) if p_ is not None])
    # LV2 : une langue garde le même créneau toute l'année
    lv = defaultdict(list)
    for o in occ:
        if o["s"]["creneaux_autorises"] and o["s"]["public"].startswith(o["s"]["classe"] + "_LV"): lv[o["groupe"]].append(o)
    for g, os_ in lv.items():
        cr = m.NewBoolVar("")
        for o in os_:
            sl = m.NewIntVar(0, 1, ""); m.AddElement(o["start"], [0 if s_["creneau"] == "A1" else 1 for s_ in slots], sl)
            m.Add(sl == cr)
    # ---------- équilibre des semaines
    nb_sem = slots[-1]["semaine"]
    regles = {r["regle"]: r for r in D.get("Regles_souples", [])}
    def regle(nom, defaut, champ="valeur"):
        v = regles.get(nom, {}).get(champ)
        return defaut if v in (None, "") else float(v)
    max_sem = int(regle("MAX_CRENEAUX_SEMAINE_GROUPE", 22))
    p_sem = int(regle("EQUILIBRE_SEMAINES", 2, "poids"))
    pen = []
    sem_de = [sl["semaine"] for sl in slots]
    for o in occ:
        o["sem"] = m.NewIntVar(1, nb_sem, ""); m.AddElement(o["start"], sem_de, o["sem"])
        xs = [m.NewBoolVar("") for _ in range(nb_sem)]
        m.AddMapDomain(o["sem"], xs, 1)
        if o["p"] is not None:  # CM facultatif : ne compte que s'il est suivi
            ys = []
            for x in xs:
                y = m.NewBoolVar(""); m.AddBoolAnd([x, o["p"]]).OnlyEnforceIf(y); m.AddBoolOr([x.Not(), o["p"].Not()]).OnlyEnforceIf(y.Not()); ys.append(y)
            xs = ys
        o["xs"] = xs
    # élèves réels : les sous-groupes des ED (chaque élément = un petit groupe d'élèves au même emploi du temps)
    eleves = sorted({e for g in G.values() if g["type"] == "ED" and g["classe"] in classe for e in liste(g["elements"])})
    par_el = defaultdict(list)
    for o in occ:
        for e in o["elements"]: par_el[e].append(o)
    for e in eleves:
        os_ = par_el[e]
        if not os_: continue
        abs_e = [(a, b) for el, a, b in absences if e in el]
        dispo = defaultdict(int)  # créneaux où l'élève peut avoir cours, par semaine
        for sl in slots:
            if not any(a <= sl["date"] <= b for a, b in abs_e): dispo[sl["semaine"]] += 1
        total = sum(o["n"] for o in os_ if o["p"] is None)
        tot_dispo = sum(dispo.values())
        cap_e = min(max_sem, -(-total // len(dispo)) + 3)
        for w in range(1, nb_sem + 1):
            charge = sum(o["n"] * o["xs"][w - 1] for o in os_)
            if not dispo[w]: continue
            m.Add(charge <= cap_e)  # plafond dur : charge moyenne + 3, sans dépasser MAX_CRENEAUX_SEMAINE_GROUPE
            cible = round(total * dispo[w] / tot_dispo)  # charge idéale, au prorata des créneaux disponibles
            ec = m.NewIntVar(0, 40, ""); m.Add(ec >= charge - cible); m.Add(ec >= cible - charge)
            pen.append(p_sem * ec)
    # créneaux préférés (souples) : « PREF:MAR_A2 » = pénalité si la séance est placée ailleurs
    for o in occ:
        ca = str(o["s"]["creneaux_autorises"] or "")
        if ca.startswith("PREF:"):
            pref = set(liste(ca[5:]))
            hors = m.NewIntVar(0, 1, "")
            m.AddElement(o["start"], [0 if f'{sl["jour"]}_{sl["creneau"]}' in pref else 1 for sl in slots], hors)
            pen.append(50 * hors)
    for o in occ:
        if o["p"] is not None: pen.append(30 * (1 - o["p"]))
    # phase 0 : trouver vite un emploi du temps valable (sans objectif), qui sert de point de départ
    sv0 = cp_model.CpSolver(); sv0.parameters.max_time_in_seconds = tmax; sv0.parameters.num_workers = 4
    st0 = sv0.Solve(m)
    print("Phase 0 (solution valable) :", sv0.StatusName(st0), f"en {sv0.WallTime():.0f} s")
    if st0 not in (cp_model.OPTIMAL, cp_model.FEASIBLE): return 1
    for o in occ:
        m.AddHint(o["start"], sv0.Value(o["start"]))
        if o["p"] is not None: m.AddHint(o["p"], sv0.Value(o["p"]))
    m.Minimize(sum(pen))
    t1 = tmax
    sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = t1; sv.parameters.num_workers = 4; sv.parameters.log_search_progress = bool(__import__('os').environ.get('EDT_LOG'))
    st = sv.Solve(m)
    print("Phase 1 (semaines) :", sv.StatusName(st), "| pénalité :", sv.ObjectiveValue() if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) else "-")
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) and trous:
        # ---------- phase 2 : semaines figées, on range les cours dans les jours pour supprimer les trous
        p_trou = int(regle("TROU_ISOLE", 3, "poids"))
        max_jour = int(regle("MAX_CRENEAUX_JOUR_GROUPE", 5)); p_jour = int(regle("MAX_CRENEAUX_JOUR_GROUPE", 10, "poids"))
        couvre = defaultdict(list)  # (élément, créneau) -> booléens « la séance occupe ce créneau »
        m.ClearHints()
        for o in occ:
            m.AddHint(o["start"], sv.Value(o["start"]))
            if o["p"] is not None: m.AddHint(o["p"], sv.Value(o["p"]))
        for o in occ:
            w = sv.Value(o["sem"]); m.Add(o["sem"] == w)
            dom = [i for i in departs(o) if sem_de[i] == w]
            m.AddLinearExpressionInDomain(o["start"], cp_model.Domain.FromValues(dom))
            bs = [m.NewBoolVar("") for _ in dom]
            m.Add(sum(bs) == (o["p"] if o["p"] is not None else 1))
            for i, b_ in zip(dom, bs):
                m.Add(o["start"] == i).OnlyEnforceIf(b_)
                for k in range(o["n"]):
                    for e in o["elements"]: couvre[(e, i + k)].append(b_)
        par_jour = defaultdict(list)
        for i, sl in enumerate(slots): par_jour[sl["jour_idx"]].append(i)
        for e in eleves:
            cl = e.split(".")[0]
            for k, idxs in par_jour.items():
                seq = [i for i in idxs if (slots[i]["jour"], slots[i]["creneau"]) not in blocage[cl]]  # LV2 bloquée : neutre
                y = [sum(couvre[(e, i)]) if couvre[(e, i)] else 0 for i in seq]
                if not any(couvre[(e, i)] for i in seq): continue
                L, R = [], [None] * len(seq)
                for j, yj in enumerate(y):
                    l_ = m.NewBoolVar(""); m.Add(l_ >= yj)
                    if L: m.Add(l_ >= L[-1])
                    L.append(l_)
                for j in range(len(seq) - 1, -1, -1):
                    r_ = m.NewBoolVar(""); m.Add(r_ >= y[j])
                    if j + 1 < len(seq): m.Add(r_ >= R[j + 1])
                    R[j] = r_
                for j in range(1, len(seq) - 1):
                    t_ = m.NewBoolVar(""); m.Add(t_ >= L[j - 1] + R[j + 1] - 1 - y[j]); pen.append(p_trou * t_)
                if len(seq) > max_jour:
                    tr = m.NewIntVar(0, len(seq), ""); m.Add(tr >= sum(y) - max_jour); pen.append(p_jour * tr)
        m.Minimize(sum(pen))
        sv2 = cp_model.CpSolver(); sv2.parameters.max_time_in_seconds = tmax; sv2.parameters.num_workers = 4
        st2 = sv2.Solve(m)
        print("Phase 2 (trous) :", sv2.StatusName(st2), "| pénalité :", sv2.ObjectiveValue() if st2 in (cp_model.OPTIMAL, cp_model.FEASIBLE) else "-")
        if st2 in (cp_model.OPTIMAL, cp_model.FEASIBLE): sv, st = sv2, st2
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE): return 1
    # ---------- export
    lignes, retires = [], []
    for o in occ:
        if o["p"] is not None and not sv.Value(o["p"]):
            retires.append(dict(groupe=o["groupe"], seance=o["s"]["id"], module=o["s"]["module"], libelle=o["s"]["libelle"])); continue
        i = sv.Value(o["start"]); a, b = slots[i], slots[i + o["n"] - 1]
        s = o["s"]
        lignes.append(dict(date=a["date"], jour=a["jour"], semaine=a["semaine"], debut=a["debut"], fin=b["fin"],
                           creneaux=f'{a["creneau"]}-{b["creneau"]}' if o["n"] > 1 else a["creneau"],
                           groupe=o["groupe"], seance=s["id"], ue=s["ue"], module=s["module"], libelle=s["libelle"],
                           type=s["type"], enseignants=s["enseignants"], type_salle=s["type_salle"], idx=i, n=o["n"],
                           eleves=";".join(sorted(o["elements"]))))
    lignes.sort(key=lambda l: (l["idx"], l["groupe"]))
    ecrire(dst, lignes, slots, G, classe, retires)
    print(len(lignes), "occurrences placées sur", N, "créneaux ;", nb_sem, "semaines")
    if retires: print(len(retires), "CM non suivis par un groupe dédié (onglet CM_non_suivis)")
    return 0

COUL = {"CM": "DDEBF7", "ED": "E2EFDA", "TP": "FCE4D6", "EXAMEN": "F8CBAD"}
def ecrire(dst, lignes, slots, G, classes, retires=()):
    wb = Workbook(); ws = wb.active; ws.title = "Liste"
    cols = ["date", "jour", "semaine", "debut", "fin", "creneaux", "groupe", "seance", "ue", "module", "libelle", "type", "enseignants", "type_salle", "eleves"]
    ws.append(cols)
    for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E78")
    for l in lignes: ws.append([l[k] for k in cols])
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
    for col, w in zip("ABCDEFGHIJKLMN", (11, 5, 8, 7, 7, 8, 16, 24, 9, 32, 28, 8, 28, 10)): ws.column_dimensions[col].width = w
    # une grille par groupe ED : lignes = créneaux, colonnes = jours, par semaine
    fin = Side(style="thin", color="BBBBBB")
    for cl in classes:
        for g in sorted(x["id"] for x in G.values() if x["classe"] == cl and x["type"] == "ED"):
            el = set(str(G[g]["elements"]).split(";"))
            mes = [l for l in lignes if el & set(l["eleves"].split(";"))]
            ws = wb.create_sheet(g.replace(cl + "_", cl + " "))
            ordre = ["M1", "M2", "M3", "A1", "A2", "A3", "A4"]
            r = 1
            semaines = sorted({sl["semaine"] for sl in slots})
            for w in semaines:
                js = []
                for sl in slots:
                    if sl["semaine"] == w and sl["date"] not in js: js.append(sl["date"])
                ws.cell(r, 1, f"Semaine {w}").font = Font(bold=True)
                for k, d in enumerate(js):
                    c = ws.cell(r, 2 + k, d.strftime("%a %d/%m")); c.font = Font(bold=True)
                for q, cr in enumerate(ordre):
                    ws.cell(r + 1 + q, 1, cr)
                for l in mes:
                    if l["semaine"] != w: continue
                    k = js.index(l["date"]); q = ordre.index(l["creneaux"].split("-")[0])
                    c = ws.cell(r + 1 + q, 2 + k)
                    txt = f'{l["module"]} · {l["libelle"]}' + ("" if l["groupe"] in (g, cl) else f' ({l["groupe"].split("_")[-1]})')
                    c.value = (c.value + "\n" if c.value else "") + txt
                    remp = PatternFill("solid", fgColor=COUL.get(l["type"], "FFFFFF")); c.fill = remp
                    c.alignment = Alignment(wrap_text=True, vertical="top"); c.border = Border(fin, fin, fin, fin)
                    for z in range(1, l["n"]):
                        cc = ws.cell(r + 1 + q + z, 2 + k); cc.value = "↑"; cc.fill = remp
                r += len(ordre) + 2
            ws.column_dimensions["A"].width = 11
            for k in range(2, 8): ws.column_dimensions[chr(64 + k)].width = 30
    if retires:
        ws = wb.create_sheet("CM_non_suivis", 1); ws.append(["groupe", "seance", "module", "libelle"])
        for c in ws[1]: c.font = Font(bold=True)
        for r in retires: ws.append([r["groupe"], r["seance"], r["module"], r["libelle"]])
        ws.column_dimensions["B"].width = 26; ws.column_dimensions["C"].width = 40
    wb.save(dst)

if __name__ == "__main__":
    a = sys.argv[1:]
    deja = [tuple(a[i + 1].split(":")) for i, x in enumerate(a) if x == "--deja"]
    trous = "--sans-optim-trous" not in a
    a = [x for x in a if x != "--sans-optim-trous"]
    pos = [x for i, x in enumerate(a) if x != "--deja" and (i == 0 or a[i - 1] != "--deja")]
    sys.exit(main(pos[0], pos[1], float(pos[2]) if len(pos) > 2 else 120, deja, trous))
