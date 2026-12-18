"""Vérifie un emploi du temps produit par moteur.py, indépendamment du solveur.
Usage : python verifier.py <donnees.xlsx> <edt.xlsx> [--avec donnees_X.xlsx:edt_X.xlsx]
--avec : autre emploi du temps du même semestre, pour vérifier les enseignants partagés et les salles."""
import sys
from collections import defaultdict, Counter
from openpyxl import load_workbook
O = ["M1", "M2", "M3", "A1", "A2", "A3", "A4"]

def feuille(wb, nom):
    r = list(wb[nom].iter_rows(values_only=True)); return [dict(zip(r[0], x)) for x in r[1:] if any(x)]

def main(fd, fe, avec=()):
    D, E = load_workbook(fd, data_only=True), load_workbook(fe)
    G = {g["id"]: g for g in feuille(D, "Groupes")}
    S = {s["id"]: s for s in feuille(D, "Seances")}
    L = feuille(E, "Liste")
    lab = {l["groupe"]: set(str(l["eleves"]).split(";")) for l in L if l.get("eleves")}
    el = lambda g: lab[g] if g in lab else set(str(G[g]["elements"] or g).split(";"))
    def crs(l):
        a = l["creneaux"].split("-"); return [(l["date"], O[k]) for k in range(O.index(a[0]), O.index(a[-1]) + 1)]
    occ, pe = defaultdict(int), defaultdict(int)
    for l in L:
        for c in crs(l):
            for e in el(l["groupe"]): occ[(e, c)] += 1
            if S[l["seance"]]["mode_enseignants"] == "TOUS":
                for t in str(l["enseignants"] or "").split(";"):
                    if t: pe[(t, c)] += 1
    autres = 0
    for fd2, fe2 in avec:
        S2 = {s["id"]: s for s in feuille(load_workbook(fd2, data_only=True), "Seances")}
        for l in feuille(load_workbook(fe2), "Liste"):
            if S2[l["seance"]]["mode_enseignants"] == "TOUS":
                for c in crs(l):
                    for t in str(l["enseignants"] or "").split(";"):
                        if t: pe[(t, c)] += 1; autres += 1
    salles = defaultdict(int)
    for r in feuille(D, "Salles"):
        for t in str(r["types"]).split(";"): salles[t] += 1
    use = defaultdict(int)
    for f_ in [fe] + [b for _, b in avec]:
        for l in feuille(load_workbook(f_), "Liste"):
            for c in crs(l): use[(l["type_salle"], c)] += 1
    print("Créneaux où il manque des salles d'un type :", sum(1 for (t, c), v in use.items() if v > salles[t]))
    att = 0
    exc = [(set(str(G[x["groupe"]]["elements"]).split(";")), str(x["filtre"])) for x in (feuille(D, "Exclusions") if "Exclusions" in D.sheetnames else []) if x["groupe"] in G]
    sans_cm = {x["groupe"] for x in (feuille(D, "Classes_dediees") if "Classes_dediees" in D.sheetnames else []) if str(x.get("cm_facultatifs") or "").upper() == "AUCUN"}
    ded = [x["groupe"] for x in (feuille(D, "Classes_dediees") if "Classes_dediees" in D.sheetnames else []) if x["groupe"] in G]
    for s in S.values():
        for els, f in exc:
            if (s["ue"] == f or str(s["module"]).startswith(f)) and s["public"] in ("ED", "TP12", "TP8"):
                att -= len([g for g in G.values() if g["classe"] == s["classe"] and g["type"] == s["public"] and set(str(g["elements"]).split(";")) <= els])
        p = s["public"]
        if p == "PROMO":
            att += 1 + sum(1 for x in ded if G[x]["classe"] == s["classe"] and not (s["type"] == "CM" and x in sans_cm)
                           and not any(set(str(G[x]["elements"]).split(";")) <= els and (s["ue"] == f or str(s["module"]).startswith(f)) for els, f in exc))
        elif p in ("ED", "TP12", "TP8"): att += len([g for g in G.values() if g["classe"] == s["classe"] and g["type"] == p])
        elif p in G: att += 1
    nr = len(feuille(E, "CM_non_suivis")) if "CM_non_suivis" in E.sheetnames else 0
    print("Séances placées :", len(L), "/ attendues :", att - nr, f"({nr} CM non suivis par les alternants)" if nr else "")
    print("Conflits élèves :", sum(1 for v in occ.values() if v > 1))
    print("Conflits enseignants (mode TOUS) :", sum(1 for v in pe.values() if v > 1))
    print("Cours le jeudi après-midi :", sum(1 for l in L if l["jour"] == "JEU" and l["creneaux"][0] == "A"))
    cal = {r["date"].date() if hasattr(r["date"], "date") else r["date"]: r["type_jour"] for r in feuille(D, "Calendrier")}
    print("Cours un jour sans cours :", sum(1 for l in L if cal[l["date"].date() if hasattr(l["date"], "date") else l["date"]] not in ("COURS", "MATIN_SEUL")))
    deb = {(l["seance"], l["groupe"]): (l["date"], O.index(l["creneaux"].split("-")[0])) for l in L}
    fin = {(l["seance"], l["groupe"]): (l["date"], O.index(l["creneaux"].split("-")[-1])) for l in L}
    by = defaultdict(list)
    for l in L: by[l["seance"]].append(l["groupe"])
    viol = 0
    for a in feuille(D, "Anteriorites"):
        if a["relation"] != "AVANT" or a["nature"] != "DURE": continue
        for ga in by[a["seance_avant"]]:
            for gb in by[a["seance_apres"]]:
                if el(ga) & el(gb) and deb[(a["seance_apres"], gb)] <= fin[(a["seance_avant"], ga)]: viol += 1
    print("Antériorités violées :", viol)
    for g in sorted(x for x in G if G[x]["type"] == "ED"):
        e0 = sorted(el(g))[0]; w, d = Counter(), Counter()
        for l in L:
            if e0 in el(l["groupe"]):
                w[l["semaine"]] += len(crs(l)); d[l["date"]] += len(crs(l))
        print(f"  {g} : créneaux/semaine {min(w.values())}-{max(w.values())}, max/jour {max(d.values())}")

if __name__ == "__main__":
    a = sys.argv[1:]
    avec = [tuple(a[i + 1].split(":")) for i, x in enumerate(a) if x == "--avec"]
    main(a[0], a[1], avec)
