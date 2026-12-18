"""Classe GIM2 (2e année, semestre GIM), convertie depuis l'onglet « Tableur » (lignes 233 à 316)."""
from fabrique import Fabrique, langues_ape_2a

CLASSE, NB_ED = "GIM2", 4
F = Fabrique(CLASSE); S, A, chaine = F.S, F.A, F.chaine
SEANCES, ANTERIORITES = F.SEANCES, F.ANTERIORITES
VOLUMES_REF = {}
BLOCAGES = []
MATIN_SAUF_LUNDI = "MAR_M1;MER_M1;JEU_M1;VEN_M1"

def suite(code, ue, module, items, src):
    ids = []
    for it in items:
        suf, lib, t, pub, d, ens, salle = it[:7]
        ids.append(S(f"{code}_{suf}", ue, module, lib, t, pub, d, ens, salle, mode=it[7] if len(it) > 7 else "TOUS", source=src))
    chaine(ids, source=src)
    return ids

# ---------------------------------------------------------------- ORIA
src = "Tableur l.233-239"
suite("ORIAA", "ORIA", "ORIA_A Pilotage système de production", sum([[(f"CM{i}", f"CM{i}", "CM", "PROMO", 80, "JUBERT_P", "AMPHI"),
      (f"ED{i}", f"ED{i}", "ED", "ED", 160, "JUBERT_P", "ED")] for i in (1, 2, 3)], [])
      + [("TEST", "Test", "EXAMEN", "PROMO", 60, "JUBERT_P", "EXAMEN")], src)
src = "Tableur l.240-244"
suite("ORIAB", "ORIA", "ORIA_B Optimisation programme de production", [("CM1", "CM", "CM", "PROMO", 80, "LENENAON_N", "AMPHI"),
      ("ED1", "ED séances 2-3 (solveur Excel)", "ED", "ED", 160, "LENENAON_N", "INFO"), ("CM2", "CM", "CM", "PROMO", 80, "LANTIERI_P", "AMPHI"),
      ("ED2", "ED", "ED", "ED", 80, "LANTIERI_P", "INFO"), ("TEST", "Test final", "EXAMEN", "PROMO", 80, "LENENAON_N", "EXAMEN")], src)

# ---------------------------------------------------------------- REPA
src = "Tableur l.245-249"
cnd = suite("CND", "REPA", "REPA_1 Contrôle non destructif", [(f"CM{i}", f"#CND{i}", "CM", "PROMO", 80, "PIRON_V", "AMPHI") for i in range(1, 5)]
      + [("ED1", "#CND5 ED1", "ED", "ED", 80, "PIRON_V", "ED")], src)
c6 = S("CND_TP1", "REPA", "REPA_1 Contrôle non destructif", "#CND6 TP1 ressuage, RX", "TP", "TP12", 240, "MAHE_F", "TP_CND", renforts="CAILLAUD_A;PIRON_V", source=src)
c7 = S("CND_TP2", "REPA", "REPA_1 Contrôle non destructif", "#CND7 TP2 ultrasons (3h ramené à 2h40)", "TP", "TP12", 160, "PIRON_V", "TP_CND", source=src)
c8 = S("CND_TEST", "REPA", "REPA_1 Contrôle non destructif", "#CND8 test final", "EXAMEN", "PROMO", 60, "PIRON_V", "EXAMEN", source=src)
A(cnd[-1], [c6, c7], source=src); A([c6, c7], c8, source=src)
src = "Tableur l.250-254"
gf = suite("GF", "REPA", "REPA_2 Gammes de fabrication", [(f"CM{i}", f"#GF1 CM partie {i}", "CM", "PROMO", 80, "GERMAIN_G", "AMPHI") for i in (1, 2, 3)], src)
g2 = [S(f"GF_ED1_{i}", "REPA", "REPA_2 Gammes de fabrication", f"#GF2 ED1 partie {i}", "ED", "ED", 80, "GERMAIN_G", "ED", renforts="CAILLAUD_A", source=src) for i in (1, 2)]
g3 = [S(f"GF_ED2_{i}", "REPA", "REPA_2 Gammes de fabrication", f"#GF3 ED2 partie {i}", "ED", "ED", 80, "GERMAIN_G", "ED", renforts="CAILLAUD_A", source=src) for i in (1, 2, 3)]
chaine(g2, source=src); chaine(g3, source=src); A(gf[-1], [g2[0], g3[0]], source=src)
g4 = suite("GF", "REPA", "REPA_2 Gammes de fabrication", [("ED3", "#GF4 ED3 synthèse", "ED", "ED", 80, "GERMAIN_G", "ED"),
      ("TEST", "#GF5 test final", "EXAMEN", "PROMO", 80, "GERMAIN_G", "EXAMEN")], src)
A([g2[-1], g3[-1]], g4[0], source=src)

# ---------------------------------------------------------------- SGSA
src = "Tableur l.257-259"
suite("MGT", "SGSA", "SGSA_1 Management", [(f"ED{i}", f"Séance {i}" + (" (livrable)" if i == 5 else ""), "ED", "ED", 80, "BERTRAND_M", "ED") for i in range(1, 12)]
      + [("TEST", "Test final", "EXAMEN", "PROMO", 60, "BERTRAND_M", "EXAMEN")], src)
src = "Tableur l.260-264"
suite("GEST2", "SGSA", "SGSA_2 Gestion", [("CM", "CM", "CM", "PROMO", 80, "LENENAON_N", "AMPHI")]
      + [(f"ED{i}", f"ED{i}", "ED", "ED", 80, "LENENAON_N", "ED") for i in range(1, 6)]
      + [("CAS", "Étude de cas", "ED", "ED", 80, "LENENAON_N", "ED")]
      + [(f"ED{i}", f"ED{i}", "ED", "ED", 80, "LENENAON_N", "INFO" if i == 7 else "ED") for i in range(6, 11)]
      + [("TEST", "Test final", "EXAMEN", "PROMO", 60, "LENENAON_N", "EXAMEN")], src)

# ---------------------------------------------------------------- MATA
src, M = "Tableur l.265-272", "MATA Matériaux avancés"
def bloc(debut, ens_cm, ens_ed):
    ids = []
    for k, i in enumerate(range(debut, debut + 4)):
        ids.append(S(f"MATA_CM{i}", "MATA", M, f"CM{i}", "CM", "PROMO", 80, ens_cm[k], "AMPHI", source=src))
        ids.append(S(f"MATA_ED{i}", "MATA", M, f"ED{i}", "ED", "ED", 80, ens_ed[k], "ED", source=src))
    return ids
b1 = bloc(1, ["MAREAU_C"] * 4, ["MAREAU_C"] * 4)
tp1 = S("MATA_TP1", "MATA", M, "TP1 contraintes résiduelles", "TP", "TP12", 240, "MAREAU_C;TIBA_I", "TP_MATERIAUX", mode="UN_PARMI",
        creneaux=MATIN_SAUF_LUNDI, source=src, remarque="Uniquement le matin, sauf le lundi")
t1 = S("MATA_T1", "MATA", M, "Test #1", "EXAMEN", "PROMO", 60, "MAREAU_C;TIBA_I", "AMPHI", mode="UN_PARMI", source=src)
b2 = bloc(5, ["MAREAU_C"] + ["TIBA_I"] * 3, ["MAREAU_C"] + ["TIBA_I"] * 3)
tp2 = S("MATA_TP2", "MATA", M, "TP2 traitements thermiques", "TP", "TP12", 240, "TIBA_I;MAREAU_C", "TP_MATERIAUX", mode="UN_PARMI",
        creneaux=MATIN_SAUF_LUNDI, source=src, remarque="Uniquement le matin, sauf le lundi")
t2 = S("MATA_T2", "MATA", M, "Test #2", "EXAMEN", "PROMO", 60, "TIBA_I;MAREAU_C", "AMPHI", mode="UN_PARMI", source=src)
b3 = bloc(9, ["TIBA_I"] + ["TEREKHINA_S"] * 3, ["TIBA_I"] + ["TEREKHINA_S"] * 3)
t3 = S("MATA_T3", "MATA", M, "Test #3", "EXAMEN", "PROMO", 60, "TIBA_I;TEREKHINA_S;GUILLAUMAT_L", "AMPHI", mode="UN_PARMI", source=src)
chaine(b1 + [tp1, t1] + b2 + [tp2, t2] + b3 + [t3], source=src)

# ---------------------------------------------------------------- COPA
src, M = "Tableur l.273-277", "COPA_1 Génération de surfaces"
surf = suite("SURF", "COPA", M, [(f"{i}", f"SURF_{i}", "ED", "ED", 240, "KREMER_A", "INFO") for i in (1, 2, 3)], src)
fao = suite("FAO", "COPA", M, [("1", "FAO_1", "ED", "ED", 240, "KREMER_A", "INFO"), ("2", "FAO_2", "ED", "ED", 80, "AYED_Y", "ED"),
      ("3", "FAO_3", "TP", "TP12", 240, "KREMER_A;GERMAIN_G;AYED_Y", "INFO", "UN_PARMI"),
      ("4", "FAO_4", "TP", "TP8", 240, "KREMER_A", "TP_USINAGE")], src)
src, M = "Tableur l.278-283", "COPA_2 Analyse du cycle de vie"
acv = suite("ACV", "COPA", M, [(f"{i}", f"ACV {i}", "ED", "ED", 80, "LAVISSE_B", "INFO") for i in range(1, 5)], src)
r1 = S("ACV_RECT1", "COPA", M, "ACV_Rectif 1", "ED", "ED", 80, "LAVISSE_B", "ED", source=src)
r2 = S("ACV_RECT2", "COPA", M, "ACV_Rectif 2", "TP", "TP8", 240, "LAVISSE_B", "TP_USINAGE", source=src)
ia = S("ACV_IPM", "COPA", M, "IPM_ACV", "ED", "ED", 80, "ARTOZOUL_J", "ED", source=src)
src3, M3 = "Tableur l.284-290", "COPA_3 Impact procédés matériau"
d1 = S("IPM_DEPL1", "COPA", M3, "IPM_DEPL1", "ED", "ED", 160, "PESSARD_E", "ED", renforts="ARTOZOUL_J", source=src3)
dacv1 = S("ACV_DEPL1", "COPA", M, "IPM_DEPL-ACV 1", "TP", "TP8", 240, "AYED_Y;ARTOZOUL_J;PESSARD_E", "TP_DEPL", mode="UN_PARMI", source=src)
acvt = S("ACV_TEST", "COPA", M, "ACV test", "EXAMEN", "PROMO", 80, "LAVISSE_B", "EXAMEN", source=src)
A([acv[2], r1], r2, source=src); A([acv[2], ia, d1], dacv1, source=src); A([acv[-1], r2, dacv1], acvt, source=src)
f1 = suite("IPMF", "COPA", M3, [("1", "IPM_Fond 1", "ED", "ED", 80, "TIBA_I", "ED"), ("2", "IPM_Fond 2", "TP", "TP8", 240, "TIBA_I", "TP_FONDERIE"),
      ("3", "IPM_Fond 3 (3a + 3b consécutifs)", "ED", "ED", 160, "CAILLAUD_A", "INFO"),
      ("4", "IPM_Fond 4", "TP", "TP8", 240, "CAILLAUD_A", "TP_FONDERIE")], src3)
dacv2 = S("IPM_DEPLACV2", "COPA", M3, "IPM_DEPL-ACV 2", "TP", "TP8", 240, "AYED_Y;ARTOZOUL_J;PESSARD_E", "TP_DEPL", mode="UN_PARMI", source=src3)
ipmt = S("IPM_TEST", "COPA", M3, "IPM test", "EXAMEN", "PROMO", 80, "TIBA_I;CAILLAUD_A", "EXAMEN", mode="UN_PARMI", source=src3)
A([acv[2], ia, d1], dacv2, source=src3); A([f1[-1], dacv2], ipmt, source=src3)
src, M = "Tableur l.291-294", "COPA_4 Simulation"
s1 = S("SIMU1", "COPA", M, "Simu 1 tronc commun", "ED", "ED", 80, "AYED_Y", "ED", source=src)
fin_branches = []
for i in range(1, NB_ED + 1):  # un ED absent du semestre (moitié à 3 ED) est ignoré par le moteur
    br, ens = ("DEPL", "PESSARD_E;ARTOZOUL_J;AYED_Y") if i % 2 == 1 else ("FOND", "CAILLAUD_A")
    ed = f"{CLASSE}_ED{i}"
    s2 = S(f"SIMU2_{br}_ED{i}", "COPA", M, f"Simu 2 {br}", "ED", ed, 160, ens, "INFO", mode="UN_PARMI", source=src,
           remarque="Choix arbitraire : ED impairs en DEPL, ED pairs en FOND")
    prev = [s2]
    for k in (3, 4, 5):
        cur = [S(f"SIMU{k}_{br}_ED{i}{t}", "COPA", M, f"Simu {k} {br}", "TP", f"{ed}_TP12{t}", 240, ens, "INFO", mode="UN_PARMI", source=src) for t in "AB"]
        A(prev, cur, source=src) if k == 3 else [A(p, c, source=src) for p, c in zip(prev, cur)]
        prev = cur
    A(s1, s2, source=src); fin_branches += prev
s6 = S("SIMU6", "COPA", M, "Simu 6 préparation du rapport (autonomie)", "ED", "ED", 80, "", "INFO", source=src)
A(fin_branches, s6, source=src)

# ---------------------------------------------------------------- REPA projet maîtrise
src, M = "Tableur l.255-256", "REPA_3 Projet maîtrise"
pm = []
for k in range(1, 10):
    pm.append(S(f"PM4_{k}", "REPA", M, f"#PM4 séance projet {k}", "TP", "ED", 240, "EQUIPE_REPA", "INFO", mode="UN_PARMI", source=src,
                remarque="3 enseignants par groupe parmi 11 : équipe non bloquée" if k == 1 else ""))
    if k in (2, 4, 6):
        pm.append(S(f"PM{k//2}", "REPA", M, f"#PM{k//2} soutenance", "ED", "ED", 160, "EQUIPE_REPA", "ED", mode="UN_PARMI", source=src))
chaine(pm, source=src)
A([fao[1], s1], pm[0], source="Tableur l.255 : après COPA Mod.1 (FAO) et Mod.4 (simulation) ; interprété : après FAO_2 et Simu 1")

# ---------------------------------------------------------------- MDSA
src, M = "Tableur l.295-301", "MDSA_1 Plasticité"
suite("MDSA", "MDSA", M, [("CM1", "#MDSA 1", "CM", "PROMO", 80, "MOREL_F", "AMPHI"), ("CM2", "#MDSA 2", "CM", "PROMO", 80, "MOREL_F", "AMPHI"),
      ("ED3", "#MDSA 3", "ED", "ED", 80, "MOREL_F", "ED"), ("CM4", "#MDSA 4", "CM", "PROMO", 80, "MOREL_F", "AMPHI"),
      ("ED5", "#MDSA 5", "ED", "ED", 80, "MOREL_F", "ED"), ("ED6", "#MDSA 6", "ED", "ED", 80, "MOREL_F", "ED"),
      ("CM7", "#MDSA 7", "CM", "PROMO", 80, "MOREL_F", "AMPHI")]
      + [(f"ED{i}", f"#MDSA {i}", "ED", "ED", 80, "MOREL_F", "ED") for i in range(8, 12)]
      + [("TEST", "Test final", "EXAMEN", "PROMO", 80, "MOREL_F", "EXAMEN")], src)
src, M, PB = "Tableur l.302-311", "MDSB Mécanique vibratoire", "PICHEREAU_B"
e14 = suite("MDSB", "MDSA", M, [(f"ED{i}", f"#MDSB {i}", "ED", "ED", 80, PB, "ED") for i in range(1, 5)], src)
tpa = S("MDSB_TP1", "MDSA", M, "TP1 expérimental", "TP", "TP12", 240, PB, "TP_DYNA", source=src)
e57 = suite("MDSB", "MDSA", M, [(f"ED{i}", f"#MDSB {i}", "ED", "ED", 80, PB, "ED") for i in range(5, 8)], src)
ta = S("MDSB_T1", "MDSA", M, "Test 1 (1 ddl)", "EXAMEN", "PROMO", 80, PB, "AMPHI", source=src)
tpn = S("MDSB_TPNUM", "MDSA", M, "TP numérique ABAQUS", "TP", "ED", 240, PB, "INFO", source=src)
tp2 = S("MDSB_TP2", "MDSA", M, "TP2 numérique manip", "TP", "TP12", 240, PB, "TP_DYNA", source=src)
e89 = suite("MDSB", "MDSA", M, [(f"ED{i}", f"#MDSB {i}", "ED", "ED", 80, PB, "ED") for i in (8, 9)], src)
tp3 = S("MDSB_TP3", "MDSA", M, "TP3 numérique et expérimental", "TP", "TP12", 240, PB, "TP_DYNA", source=src)
e1013 = suite("MDSB", "MDSA", M, [(f"ED{i}", f"#MDSB {i}", "ED", "ED", 80, PB, "ED") for i in range(10, 14)], src)
tb = S("MDSB_T2", "MDSA", M, "Test 2 (N ddl)", "EXAMEN", "PROMO", 80, PB, "AMPHI", source=src)
A(e14[-1], [tpa, e57[0]], source=src); A(e57[-1], [ta, e89[0]], source=src); chaine([tpa, tpn, tp2], source=src)
A([e89[-1], tp2], tp3, source=src); A(e89[-1], e1013[0], source=src); A(e1013[-1], tb, source=src)

langues_ape_2a(F, ("Tableur l.312", "Tableur l.313-315", "Tableur l.316"))

ENSEIGNANTS = {
    "BERTRAND_M": ("M. Bertrand", "PERMANENT"), "PESSARD_E": ("E. Pessard", "PERMANENT"),
    "EQUIPE_REPA": ("Équipe REPA (11 enseignants, à nommer)", "PERMANENT"),
}
