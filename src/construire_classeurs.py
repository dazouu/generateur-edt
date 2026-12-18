"""Construit modele_vide.xlsx et donnees_GIE1.xlsx, puis contrôle les données GIE1.
Usage : python construire_classeurs.py <dossier_sortie>"""
import sys, math
from datetime import date
from collections import defaultdict
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
import referentiel as R


ENTETE = PatternFill("solid", fgColor="1F4E78")
COLONNES = {
    "Parametres": ["parametre", "valeur", "description"],
    "Calendrier": ["date", "jour", "semaine_iso", "semestre", "type_jour", "motif"],
    "Creneaux": ["jour", "creneau", "debut", "fin", "demi_journee", "ordre"],
    "Groupes": ["id", "classe", "type", "parent", "effectif", "elements", "remarque"],
    "Enseignants": ["id", "nom", "statut", "max_creneaux_jour", "remarque"],
    "Disponibilites": ["enseignant", "jour", "creneau", "date_debut", "date_fin", "nature", "motif"],
    "Salles": ["id", "types", "capacite", "commentaire"],
    "Seances": ["id", "classe", "ue", "module", "libelle", "type", "public", "duree_min", "enseignants",
                "mode_enseignants", "renforts", "type_salle", "creneaux_autorises", "fenetre_semaines", "source", "remarque"],
    "Anteriorites": ["seance_avant", "seance_apres", "relation", "ecart_min_jours", "ecart_max_jours", "nature", "source"],
    "Blocages": ["groupe", "jour", "creneau", "date_debut", "date_fin", "motif"],
    "Etudiants_entrants": ["id", "annee", "classe_semestre_1", "statut", "filiere_admission", "lv2", "groupe_ed", "remarque"],
    "Remises_a_niveau": ["filiere_admission", "module", "seances_ajoutees", "duree_totale_min", "periode", "remarque"],
    "Periodes_alternants": ["groupe", "date_debut", "date_fin", "lieu"],
    "Exclusions": ["groupe", "filtre", "motif"],
    "Classes_dediees": ["groupe", "cm_facultatifs", "motif"],
    "Regles_souples": ["regle", "valeur", "poids", "description"],
    "Seances_figees": ["seance", "groupe", "date", "creneau", "salle"],
}
LISTES = {  # (onglet, colonne) -> valeurs autorisées
    ("Seances", "type"): "CM,ED,TP,EXAMEN",
    ("Seances", "mode_enseignants"): "TOUS,UN_PARMI",
    ("Anteriorites", "relation"): "AVANT,NON_CONSECUTIF,PAS_MEME_JOUR,PROCHE",
    ("Anteriorites", "nature"): "DURE,SOUPLE",
    ("Disponibilites", "nature"): "INDISPONIBLE,PREFERE,EVITE",
    ("Calendrier", "type_jour"): "COURS,MATIN_SEUL,FERIE,VACANCES,SKZ,FIN_COURS,WEEKEND",
    ("Groupes", "type"): "PROMO,ED,TP12,TP8,LV,AUTRE",
    ("Periodes_alternants", "lieu"): "ECOLE,ENTREPRISE",
    ("Etudiants_entrants", "statut"): "FI,ALTERNANT,IMI",
}
LISEZMOI = [
    ("Rôle", "Ce classeur est l'unique entrée du générateur d'emploi du temps. Une ligne = un objet, identifié par un id court réutilisé tel quel ailleurs."),
    ("Règle", "Pas de texte libre dans les colonnes lues par le logiciel. Les listes multiples sont séparées par « ; ». Les durées sont en minutes."),
    ("Parametres", "Année, semestre et classes à calculer."),
    ("Calendrier", "Un jour par ligne. type_jour : COURS, MATIN_SEUL (jeudi), FERIE, VACANCES, SKZ, FIN_COURS, WEEKEND."),
    ("Creneaux", "La grille horaire. Une séance de 1h ou 1h20 prend 1 créneau, 2h40 en prend 2 consécutifs, 4h et 4h15 une demi-journée entière (M1-M3 ou A1-A3)."),
    ("Groupes", "PROMO > ED > TP12 / TP8. « elements » liste les sous-groupes élémentaires de 4 élèves (ED1.1 à ED1.6) : deux groupes sont en conflit s'ils partagent un élément. Les groupes LV sont indépendants."),
    ("Enseignants", "statut : PERMANENT, DOCTORANT, LANGUES, EXTERIEUR."),
    ("Disponibilites", "INDISPONIBLE = contrainte dure, PREFERE / EVITE = contrainte souple. Jour seul = tout le jour ; dates vides = toute l'année."),
    ("Salles", "types : étiquettes séparées par « ; » (AMPHI, EXAMEN, ED, INFO, TP_xxx). Une séance demande un type_salle."),
    ("Seances", "Une séance pédagogique. public = PROMO, ED, TP12, TP8 ou un id de groupe : le logiciel la duplique pour chaque groupe de ce niveau. mode_enseignants : TOUS (tous présents) ou UN_PARMI (un seul par occurrence). renforts : présents mais non bloquants. creneaux_autorises : ex. MAR_A1;MAR_A2 (obligatoire) ou PREF:MAR_A2 (préféré). fenetre_semaines : ex. 1-2 = semaines 1 à 2 du semestre."),
    ("Anteriorites", "Une relation entre deux séances, appliquée entre leurs occurrences qui partagent des élèves. AVANT : la 2e commence après la fin de la 1re. NON_CONSECUTIF, PAS_MEME_JOUR, PROCHE (écart max en jours). nature DURE ou SOUPLE."),
    ("Exclusions", "Un groupe qui ne suit pas certains enseignements. filtre = code d'UE (ex. RESA) ou début du nom de module (ex. LV2). Le groupe est retiré de ces séances."),
    ("Classes_dediees", "Un groupe ED qui a ses propres CM et examens (ex. alternants) : chaque séance de promo est dédoublée, une pour ce groupe, une pour le reste. cm_facultatifs = AUCUN : ce groupe ne suit aucun CM ; OUI : le moteur peut retirer certains CM à ce groupe si son temps à l'école ne suffit pas (liste dans l'onglet CM_non_suivis du résultat)."),
    ("Blocages", "Créneaux interdits à un groupe (ex. LV2 du mardi pour la 1A)."),
    ("Periodes_alternants", "Périodes où un groupe est en ENTREPRISE : le moteur n'y place aucun cours qui le concerne. À saisir pour chaque année."),
    ("Onglets suivants", "Etudiants_entrants, Remises_a_niveau : utilisés aux étapes suivantes. Regles_souples : réglages et poids. Seances_figees : séances placées à la main que le calcul ne bouge pas."),
]

def ecrire(ws, colonnes, lignes):
    ws.append(colonnes)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = ENTETE
    for l in lignes:
        ws.append([l.get(k, "") if isinstance(l, dict) else l[i] for i, k in enumerate(colonnes)])
    ws.freeze_panes = "A2"
    for i, k in enumerate(colonnes, 1):
        larg = max([len(str(k))] + [len(str(c.value or "")) for c in ws[get_column_letter(i)][1:200]])
        ws.column_dimensions[get_column_letter(i)].width = min(max(10, larg + 2), 60)
    ws.auto_filter.ref = ws.dimensions

def valider(ws, nom):
    for (onglet, col), vals in LISTES.items():
        if onglet == nom:
            j = COLONNES[nom].index(col) + 1
            dv = DataValidation(type="list", formula1=f'"{vals}"', allow_blank=True)
            ws.add_data_validation(dv); dv.add(f"{get_column_letter(j)}2:{get_column_letter(j)}2000")

def classeur(contenu, controle=None):
    wb = Workbook(); ws = wb.active; ws.title = "LISEZMOI"
    ws.append(["Onglet", "Explication"])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = ENTETE
    for r in LISEZMOI:
        ws.append(r)
    ws.column_dimensions["A"].width = 20; ws.column_dimensions["B"].width = 140
    for row in ws.iter_rows(min_row=2):
        row[1].alignment = Alignment(wrap_text=True, vertical="top")
    for nom, cols in COLONNES.items():
        w = wb.create_sheet(nom); ecrire(w, cols, contenu.get(nom, [])); valider(w, nom)
    if controle:
        w = wb.create_sheet("Controle", 1); ecrire(w, ["verification", "resultat", "detail"], controle)
        for row in w.iter_rows(min_row=2):
            row[2].alignment = Alignment(wrap_text=True, vertical="top")
        w.column_dimensions["C"].width = 110
    return wb

# ------------------------------------------------------------------ contenus
import random
import donnees_gim1, donnees_gie1, donnees_gim2, donnees_gie2
from fabrique import LV2
CLASSES = {"GIM1": donnees_gim1, "GIE1": donnees_gie1}
CLASSES_2A = {"GIM2": donnees_gim2, "GIE2": donnees_gie2}
for _m in CLASSES_2A.values(): R.ENSEIGNANTS.update(_m.ENSEIGNANTS)

PARAMS_COMMUNS = [
    ("annee", R.ANNEE, "Année scolaire calculée"),
    ("duree_creneau_min", 80, "Durée d'un créneau"),
    ("semestre_S1_debut", R.SEMESTRES[0][2], "Semestre 1 (septembre - janvier)"), ("semestre_S1_fin", R.SEMESTRES[0][3], ""),
    ("semestre_S2_debut", R.SEMESTRES[1][2], "Semestre 2 (janvier - juin)"), ("semestre_S2_fin", R.SEMESTRES[1][3], ""),
]
REGLES = [
    ("MAX_CRENEAUX_SEMAINE_GROUPE", 22, "", "Plafond strict de créneaux de 1h20 par semaine pour un élève"),
    ("EQUILIBRE_SEMAINES", "", 2, "Poids : écart entre la charge d'une semaine et la charge idéale (au prorata des créneaux disponibles)"),
    ("TROU_ISOLE", "", 3, "Poids : créneau vide entre deux cours d'une même journée (par sous-groupe d'élèves)"),
    ("MAX_CRENEAUX_JOUR_GROUPE", 5, 10, "Valeur : créneaux par jour souhaités au plus ; poids : pénalité par créneau en trop"),
    ("ETALEMENT_MODULE", "", 5, "Non utilisé pour l'instant"),
    ("EXAMENS_JOURS_CONSECUTIFS", "", 8, "Non utilisé pour l'instant"),
    ("REGROUPER_JOURS_ENSEIGNANT", "", 1, "Non utilisé pour l'instant"),
]
modele = {"Parametres": [dict(parametre=p, valeur=v, description=d) for p, v, d in PARAMS_COMMUNS]
                        + [dict(parametre="semestre_calcule", valeur="", description="S1 ou S2"),
                           dict(parametre="classes_calculees", valeur="", description="ex. GIM1;GIE1")],
          "Creneaux": R.creneaux(),
          "Regles_souples": [dict(zip(COLONNES["Regles_souples"], r)) for r in REGLES]}

# ---------- promo d'entrants fictive (scénario de test, pas de vraies personnes)
MOITIE = {"A": 4, "B": 3}  # nombre d'ED de chaque moitié de promo
def entrants_test(graine=2027):
    """Promo de test 1A : 144 élèves FI + 24 alternants (7 ED de 24). Proportions de l'onglet « Types d'élèves » :
    FI = 24 BUT puis prépas 70 % PT, 20 % PSI, 10 % MP/PC ; alternants = 60 % BUT, 40 % prépa.
    LV2 (FI uniquement) : allemand 25, chinois 20, le reste espagnol. Les alternants n'ont pas de LV2."""
    rnd = random.Random(graine)
    n_prepa = 144 - 24
    filieres = ["BUT"] * 24 + ["PT"] * round(n_prepa * .7) + ["PSI"] * round(n_prepa * .2)
    filieres += ["MP_PC"] * (144 - len(filieres))
    lv2 = ["ALL"] * 25 + ["CHI"] * 20; lv2 += ["ESP"] * (144 - len(lv2)); rnd.shuffle(lv2)
    eleves = [dict(id=f"E{i+1:03d}", annee=R.ANNEE, statut="FI", filiere_admission=f, lv2=l)
              for i, (f, l) in enumerate(zip(filieres, lv2))]
    alt = ["BUT"] * 14 + ["PT"] * 10
    eleves += [dict(id=f"E{145+i:03d}", annee=R.ANNEE, statut="ALTERNANT", filiere_admission=f, lv2="") for i, f in enumerate(alt)]
    return eleves

ED_ALTERNANTS_1A = ("A", 4)  # moitié A (GIM1 au S1), ED4

def former_classes(eleves, graine=2027):
    """Règles données par l'école : les alternants forment une classe dédiée (moitié A : GIM1 au S1),
    les BUT FI sont tous dans la même classe (moitié A, ED1), le reste est réparti au hasard."""
    rnd = random.Random(graine)
    places = [(m, k) for m, n in MOITIE.items() for k in range(1, n + 1)]
    alt = [e for e in eleves if e["statut"] == "ALTERNANT"]
    but = [e for e in eleves if e["statut"] == "FI" and e["filiere_admission"] == "BUT"]
    autres = [e for e in eleves if e["statut"] == "FI" and e["filiere_admission"] != "BUT"]; rnd.shuffle(autres)
    for e in alt:
        e["moitie"], e["ed"] = ED_ALTERNANTS_1A
    for e in but:
        e["moitie"], e["ed"] = "A", 1
    restantes = [p for p in places if p not in (("A", 1), ED_ALTERNANTS_1A)]
    for i, e in enumerate(autres):
        e["moitie"], e["ed"] = restantes[i % len(restantes)]
    for e in eleves:
        e["classe_semestre_1"] = "GIM1" if e["moitie"] == "A" else "GIE1"
        e["groupe_ed"] = f'ED{e["ed"]}'
        e["remarque"] = "Élève fictif (scénario de test)" + (" ; remise à niveau BUT à prévoir" if e["filiere_admission"] == "BUT" and e["statut"] == "FI" else "")
    return eleves

def classe_de(moitie, sem):
    """Moitié A : GIM au S1 puis GIE au S2 ; moitié B : l'inverse."""
    return ("GIM1" if moitie == "A" else "GIE1") if sem == "S1" else ("GIE1" if moitie == "A" else "GIM1")

def groupes(sem, eleves):
    out = []
    for moitie, nb_ed in MOITIE.items():
        c = classe_de(moitie, sem)
        mes = [e for e in eleves if e["moitie"] == moitie]
        out.append(dict(id=c, classe=c, type="PROMO", parent="", effectif=len(mes),
                        elements=";".join(f"{c}.ED{i}.{k}" for i in range(1, nb_ed + 1) for k in range(1, 7)),
                        remarque=f"Moitié de promo {moitie}"))
        for i in range(1, nb_ed + 1):
            e_id, el = f"{c}_ED{i}", [f"{c}.ED{i}.{k}" for k in range(1, 7)]
            n = sum(1 for e in mes if e["ed"] == i)
            fil = sorted({e["filiere_admission"] for e in mes if e["ed"] == i})
            out.append(dict(id=e_id, classe=c, type="ED", parent=c, effectif=n, elements=";".join(el), remarque="Filières : " + ", ".join(fil)))
            for s_, sub in (("A", el[:3]), ("B", el[3:])):
                out.append(dict(id=f"{e_id}_TP12{s_}", classe=c, type="TP12", parent=e_id, effectif=n // 2, elements=";".join(sub)))
            for s_, sub in (("A", el[:2]), ("B", el[2:4]), ("C", el[4:])):
                out.append(dict(id=f"{e_id}_TP8{s_}", classe=c, type="TP8", parent=e_id, effectif=n // 3, elements=";".join(sub)))
        for code, nom in LV2:
            out.append(dict(id=f"{c}_LV2_{code}", classe=c, type="LV", parent=c, effectif=sum(1 for e in mes if e["lv2"] == code),
                            elements="", remarque=f"LV2 {nom}"))
    return out

def regle_evaluations(seances, ants):
    """Une évaluation finale de module a lieu après TOUS les enseignements de ce module
    (sauf ceux qui, d'après les données, doivent venir après elle). Les relations ajoutées sont marquées."""
    succ = defaultdict(set)
    for a in ants:
        if a["relation"] == "AVANT": succ[a["seance_avant"]].add(a["seance_apres"])
    def descendants(x):
        vu, pile = set(), [x]
        while pile:
            for y in succ[pile.pop()]:
                if y not in vu: vu.add(y); pile.append(y)
        return vu
    par_mod = defaultdict(list)
    for s_ in seances: par_mod[(s_["classe"], s_["module"])].append(s_)
    ajout = []
    for (cl, mod), ss in par_mod.items():
        exams = [x for x in ss if x["type"] == "EXAMEN"]
        ids_mod = {x["id"] for x in ss}
        # l'évaluation finale = celle qui a le plus de séances du module avant elle
        anc = lambda e: sum(1 for x in ids_mod if e["id"] in descendants(x))
        finals = [max(exams, key=anc)] if exams else []
        for e in finals:
            apres = descendants(e["id"])
            deja = {x for x in ids_mod if e["id"] in descendants(x)}
            for x in ss:
                if x["id"] != e["id"] and x["type"] != "EXAMEN" and x["id"] not in apres and x["id"] not in deja:
                    ajout.append(dict(seance_avant=x["id"], seance_apres=e["id"], relation="AVANT", ecart_min_jours="",
                                      ecart_max_jours="", nature="DURE", source="Règle : évaluation après tous les enseignements du module"))
    return ajout

def classeur_semestre(sem, eleves):
    mods = list(CLASSES.values())
    seances = [s for m in mods for s in m.SEANCES]
    ens = sorted({e for s in seances for e in (s["enseignants"] + ";" + s["renforts"]).split(";") if e})
    nb = {classe_de(m, sem): n for m, n in MOITIE.items()}
    return {
        "Parametres": [dict(parametre=p, valeur=v, description=d) for p, v, d in PARAMS_COMMUNS]
                      + [dict(parametre="semestre_calcule", valeur=sem, description="Les deux moitiés de promo en parallèle"),
                         dict(parametre="classes_calculees", valeur="GIM1;GIE1", description=f"GIM1 {nb['GIM1']} ED, GIE1 {nb['GIE1']} ED")],
        "Calendrier": R.calendrier(), "Creneaux": R.creneaux(), "Groupes": groupes(sem, eleves),
        "Enseignants": [dict(id=e, nom=R.ENSEIGNANTS[e][0], statut=R.ENSEIGNANTS[e][1]) for e in ens],
        "Salles": [dict(id=i, types=t, capacite="", commentaire=c) for i, t, c in R.SALLES],
        "Seances": seances, "Anteriorites": (lambda A_: A_ + regle_evaluations(seances, A_))([a for m in mods for a in m.ANTERIORITES]),
        "Blocages": [b for m in mods for b in m.BLOCAGES],
        "Etudiants_entrants": eleves,
        "Periodes_alternants": periodes(f"{classe_de(ED_ALTERNANTS_1A[0], sem)}_ED{ED_ALTERNANTS_1A[1]}", sem),
        "Classes_dediees": [dict(groupe=f"{classe_de(ED_ALTERNANTS_1A[0], sem)}_ED{ED_ALTERNANTS_1A[1]}", cm_facultatifs="AUCUN", motif="Alternants : examens à part, aucun CM")],
        "Regles_souples": modele["Regles_souples"],
    }, nb

# ------------------------------------------------------------------ contrôles
def controles(sem, nb, classes=None):
    CL = classes or CLASSES
    res = []
    ok = lambda b: "OK" if b else "A CORRIGER"
    seances = [s for m in CL.values() for s in m.SEANCES]
    ants = [a for m in CL.values() for a in m.ANTERIORITES]
    ids = {s["id"] for s in seances}
    inconnus = [a for r in ants for a in (r["seance_avant"], r["seance_apres"]) if a not in ids]
    res.append(("Identifiants de séances uniques", ok(len(ids) == len(seances)), f"{len(seances)} séances ({' + '.join(CL)})"))
    res.append(("Antériorités vers des séances existantes", ok(not inconnus), f"{len(ants)} relations ; inconnues : {sorted(set(inconnus)) or 'aucune'}"))
    manq = sorted({e for s in seances for e in (s["enseignants"] + ";" + s["renforts"]).split(";") if e and e not in R.ENSEIGNANTS})
    res.append(("Enseignants référencés", ok(not manq), f"inconnus : {manq or 'aucun'}"))
    types_salles = {t for _, ts, _ in R.SALLES for t in ts.split(";")}
    manq = sorted({s["type_salle"] for s in seances if s["type_salle"] not in types_salles})
    res.append(("Types de salle disponibles", ok(not manq), f"inconnus : {manq or 'aucun'}"))
    succ = defaultdict(set)
    for r in ants:
        if r["relation"] == "AVANT": succ[r["seance_avant"]].add(r["seance_apres"])
    etat, cycle = {}, []
    def dfs(u):
        etat[u] = 1
        for v in succ[u]:
            if etat.get(v) == 1: cycle.append((u, v))
            elif v not in etat: dfs(v)
        etat[u] = 2
    for u in list(succ):
        if u not in etat: dfs(u)
    res.append(("Pas de cycle dans les antériorités", ok(not cycle), str(cycle[:3]) if cycle else "aucun cycle"))
    for cl, mod in CL.items():
        if not mod.VOLUMES_REF: continue
        par_mod = defaultdict(int)
        for s in mod.SEANCES:
            if s["public"] in ("PROMO", "ED", "TP12", "TP8"): par_mod[s["module"]] += s["duree_min"]
        par_mod["LV2 (une langue)"] = sum(s["duree_min"] for s in mod.SEANCES if s["public"] == f"{cl}_LV2_ESP")
        ecarts = [f"{m} : {par_mod[m]//60}h{par_mod[m]%60:02d} converties contre {r//60}h{r%60:02d}"
                  for m, r in mod.VOLUMES_REF.items() if par_mod[m] != r]
        res.append((f"{cl} : volumes par élève vs « 1er année »", "A VERIFIER" if ecarts else "OK", "\n".join(ecarts) or "identiques"))
    return res

# ------------------------------------------------------------------ 2e année
IGDC = "IGDC"
def groupes_2a(sem):
    """Moitié A : GIM2 au S1 puis GIE2 au S2, 3 ED de tronc commun (l'ED IGDC suit sa propre spécialité).
    Moitié B : GIE2 au S1 puis GIM2 au S2, 4 ED dont l'ED4 = classe des alternants."""
    out = [dict(id=IGDC, classe=IGDC, type="AUTRE", parent="", effectif=24, elements="",
                remarque="Spécialité IGDC (élèves IMI inclus) : programme propre, non fourni, non planifié")]
    for moitie, nb_ed in (("A", 3), ("B", 4)):
        c = ("GIM2" if moitie == "A" else "GIE2") if sem == "S1" else ("GIE2" if moitie == "A" else "GIM2")
        out.append(dict(id=c, classe=c, type="PROMO", parent="", effectif=24 * nb_ed,
                        elements=";".join(f"{c}.ED{i}.{k}" for i in range(1, nb_ed + 1) for k in range(1, 7)), remarque=f"Moitié de promo 2A {moitie}"))
        for i in range(1, nb_ed + 1):
            e_id, el = f"{c}_ED{i}", [f"{c}.ED{i}.{k}" for k in range(1, 7)]
            rq = "Classe des alternants" if moitie == "B" and i == 4 else ""
            out.append(dict(id=e_id, classe=c, type="ED", parent=c, effectif=24, elements=";".join(el), remarque=rq))
            for s_, sub in (("A", el[:3]), ("B", el[3:])):
                out.append(dict(id=f"{e_id}_TP12{s_}", classe=c, type="TP12", parent=e_id, effectif=12, elements=";".join(sub)))
            for s_, sub in (("A", el[:2]), ("B", el[2:4]), ("C", el[4:])):
                out.append(dict(id=f"{e_id}_TP8{s_}", classe=c, type="TP8", parent=e_id, effectif=8, elements=";".join(sub)))
    return out

# Périodes en entreprise des alternants : paramètre à saisir chaque année.
# S1 : dates 2026-2027 données par l'école (12/10-01/11 et 07/12-04/01), décalées au même lundi en 2027-2028.
from datetime import timedelta
def rythme(debut, fin, ecole=3, entreprise=3):
    """Périodes ENTREPRISE d'un rythme N semaines école / M semaines entreprise, en commençant à l'école."""
    out, d = [], debut + timedelta(weeks=ecole)
    while d <= fin:
        f = min(d + timedelta(weeks=entreprise) - timedelta(days=1), fin)
        out.append((d, f)); d += timedelta(weeks=ecole + entreprise)
    return out
S1_ENTREPRISE = [(date(2027, 10, 11), date(2027, 10, 31)), (date(2027, 12, 6), date(2028, 1, 3))]  # dates de l'école décalées en 2027-2028
S2_ENTREPRISE = rythme(date(2028, 1, 24), date(2028, 6, 4), ecole=4, entreprise=2)  # rythme proposé par l'utilisateur : 4 semaines école / 2 semaines entreprise
# Au S2, le rythme 3/3 laisse 9 semaines d'école : le programme complet n'y tient pas (≈ 26-29 créneaux/semaine).
# En attendant de savoir quels cours les alternants ne suivent pas au S2, les périodes S2 ne sont pas appliquées.
APPLIQUER_S2 = True
def periodes(groupe, sem):
    p = S1_ENTREPRISE if sem == "S1" else (S2_ENTREPRISE if APPLIQUER_S2 else [])
    return [dict(groupe=groupe, date_debut=a, date_fin=b, lieu="ENTREPRISE") for a, b in p]
PERIODES_ALTERNANTS = {"S1": periodes("GIE2_ED4", "S1"), "S2": periodes("GIM2_ED4", "S2")}

# Les alternants n'ont pas de LV2 et suivent les cours de « Réaliser » (RESA) en 3e année.
ALTERNANTS = {"S1": "GIE2_ED4", "S2": "GIM2_ED4"}
def exclusions_2a(sem):
    g = ALTERNANTS[sem]
    return [dict(groupe=g, filtre="LV2", motif="Alternants : pas de LV2"),
            dict(groupe=g, filtre="RESA", motif="Alternants : cours de Réaliser suivis en 3e année")]

def classeur_2a(sem):
    mods = list(CLASSES_2A.values())
    seances = [s for m in mods for s in m.SEANCES]
    ens = sorted({e for s in seances for e in (s["enseignants"] + ";" + s["renforts"]).split(";") if e})
    return {
        "Parametres": [dict(parametre=p, valeur=v, description=d) for p, v, d in PARAMS_COMMUNS]
                      + [dict(parametre="semestre_calcule", valeur=sem, description="Les deux moitiés de promo 2A en parallèle"),
                         dict(parametre="classes_calculees", valeur="GIM2;GIE2", description="IGDC à part, non planifiée")],
        "Calendrier": R.calendrier(), "Creneaux": R.creneaux(), "Groupes": groupes_2a(sem),
        "Enseignants": [dict(id=e, nom=R.ENSEIGNANTS[e][0], statut=R.ENSEIGNANTS[e][1]) for e in ens],
        "Salles": [dict(id=i, types=t, capacite="", commentaire=c) for i, t, c in R.SALLES],
        "Seances": seances, "Anteriorites": (lambda A_: A_ + regle_evaluations(seances, A_))([a for m in mods for a in m.ANTERIORITES]),
        "Periodes_alternants": PERIODES_ALTERNANTS[sem], "Exclusions": exclusions_2a(sem),
        "Classes_dediees": [dict(groupe=ALTERNANTS[sem], cm_facultatifs="AUCUN", motif="Alternants : examens à part, aucun CM")],
        "Regles_souples": modele["Regles_souples"],
    }

if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    classeur(modele).save(out / "modele_vide.xlsx")
    eleves = former_classes(entrants_test())
    for sem in ("S1", "S2"):
        contenu, nb = classeur_semestre(sem, eleves)
        ctrl = controles(sem, nb)
        classeur(contenu, ctrl).save(out / f"donnees_1A_{sem}.xlsx")
        print(sem, nb); [print("  ", " | ".join(map(str, r))) for r in ctrl]
        ctrl2 = controles(sem, None, CLASSES_2A)
        classeur(classeur_2a(sem), ctrl2).save(out / f"donnees_2A_{sem}.xlsx")
        print("2A", sem); [print("  ", " | ".join(map(str, r))) for r in ctrl2]
