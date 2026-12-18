"""Indicateurs de qualité d'un emploi du temps calculé.

Usage : python mesures.py donnees.xlsx edt.xlsx

Pour chaque sous-groupe d'élèves (élément), compte :
- les trous : créneaux vides entre le premier et le dernier cours d'une journée
  (les créneaux bloqués pour la classe, ex. LV2 du mardi en 1A, ne comptent pas) ;
- la charge des semaines : créneaux de cours par semaine passée à l'école.
Les résultats sont donnés par ED (moyenne de ses sous-groupes).
"""
import sys
from collections import defaultdict
from datetime import datetime

from moteur import lire, liste

ORDRE = ["M1", "M2", "M3", "A1", "A2", "A3", "A4"]


def d_(x):
    return x.date() if isinstance(x, datetime) else x


def mesurer(fd, fe):
    D, E = lire(fd), lire(fe)
    G = {g["id"]: g for g in D["Groupes"]}
    P = {p["parametre"]: p["valeur"] for p in D["Parametres"]}
    sem = P["semestre_calcule"]
    classes = liste(P["classes_calculees"])
    bloq = defaultdict(set)
    for b in D.get("Blocages", []):
        bloq[b["groupe"]].add((b["jour"], b["creneau"]))
    grille = defaultdict(list)
    for c in D["Creneaux"]:
        grille[c["jour"]].append(c["creneau"])
    jours = sorted((j for j in D["Calendrier"] if j["semestre"] == sem and j["type_jour"] in ("COURS", "MATIN_SEUL")),
                   key=lambda j: j["date"])
    d0 = d_(jours[0]["date"])
    absences = []
    for p_ in D.get("Periodes_alternants", []):
        if p_["lieu"] == "ENTREPRISE" and p_["groupe"] in G:
            absences.append((set(liste(G[p_["groupe"]]["elements"])), d_(p_["date_debut"]), d_(p_["date_fin"])))
    # occupation : élément -> date -> créneaux occupés
    occ = defaultdict(lambda: defaultdict(set))
    for l in E["Liste"]:
        a = l["creneaux"].split("-")
        crs = ORDRE[ORDRE.index(a[0]):ORDRE.index(a[-1]) + 1]
        for e in liste(l["eleves"]):
            occ[e][d_(l["date"])].update(crs)
    res = {}
    for g in G.values():
        if g["type"] != "ED" or g["classe"] not in classes or not g["elements"]:
            continue
        trous_el, ecarts, mini, maxi, jour_max = [], [], [], [], 0
        for e in liste(g["elements"]):
            abs_e = [(a, b) for el, a, b in absences if e in el]
            trous, charge, dispo = 0, defaultdict(int), defaultdict(int)
            for j in jours:
                dt = d_(j["date"])
                if any(a <= dt <= b for a, b in abs_e):
                    continue
                w = (dt - d0).days // 7 + 1
                crs = [c for c in ORDRE if c in grille[j["jour"]] and (j["type_jour"] == "COURS" or c.startswith("M"))]
                crs = [c for c in crs if (j["jour"], c) not in bloq[g["classe"]]]
                dispo[w] += len(crs)
                pris = [k for k, c in enumerate(crs) if c in occ[e][dt]]
                if pris:
                    trous += (pris[-1] - pris[0] + 1) - len(pris)
                    jour_max = max(jour_max, len(occ[e][dt]))
                charge[w] += len(occ[e][dt])
            sems = [w for w in dispo if dispo[w] >= 20]  # semaines complètes (au moins ~4 jours de cours)
            v = [charge[w] for w in sems]
            trous_el.append(trous)
            if v:
                ecarts.append(max(v) - min(v)); mini.append(min(v)); maxi.append(max(v))
        n = len(trous_el)
        res[g["id"]] = dict(trous=sum(trous_el) / n, ecart=sum(ecarts) / max(1, len(ecarts)),
                            min=min(mini) if mini else 0, max=max(maxi) if maxi else 0, jour_max=jour_max)
    return res


def afficher(res):
    print(f'{"ED":12} {"trous/élève":>11} {"écart sem.":>10} {"min-max sem.":>13} {"max/jour":>8}')
    for k, r in sorted(res.items()):
        print(f'{k:12} {r["trous"]:11.1f} {r["ecart"]:10.1f} {r["min"]:>6}-{r["max"]:<6} {r["jour_max"]:8}')
    t = sum(r["trous"] for r in res.values()) / len(res)
    ec = sum(r["ecart"] for r in res.values()) / len(res)
    print(f'{"MOYENNE":12} {t:11.1f} {ec:10.1f}')
    return t, ec


if __name__ == "__main__":
    afficher(mesurer(sys.argv[1], sys.argv[2]))
