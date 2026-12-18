"""Classe GIE2 (2e année, semestre GIE), convertie depuis l'onglet « Tableur » (lignes 147 à 231)."""
from fabrique import Fabrique, langues_ape_2a

CLASSE, NB_ED = "GIE2", 4
F = Fabrique(CLASSE); S, A, chaine = F.S, F.A, F.chaine
SEANCES, ANTERIORITES = F.SEANCES, F.ANTERIORITES
VOLUMES_REF = {}
BLOCAGES = []

def suite(code, ue, module, items, src):
    """items : (suffixe, libellé, type, public, durée, ens, salle[, mode]) dans l'ordre ; enchaînés."""
    ids = []
    for it in items:
        suf, lib, t, pub, d, ens, salle = it[:7]
        ids.append(S(f"{code}_{suf}", ue, module, lib, t, pub, d, ens, salle, mode=it[7] if len(it) > 7 else "TOUS", source=src))
    chaine(ids, source=src)
    return ids

# ---------------------------------------------------------------- ENERGA Mécanique des fluides
src, M = "Tableur l.147-166", "ENERGA Mécanique des fluides"
CH, EB, HE = "CHAMPMARTIN_S", "ELBAROUDI_A", "HEYER_M"
p1 = suite("ENERGA", "ENERGA", M, [
    ("CM1", "CM1", "CM", "PROMO", 80, CH, "AMPHI"), ("ED1", "ED1", "ED", "ED", 80, CH, "ED"), ("ED2", "ED2", "ED", "ED", 80, CH, "ED"),
    ("CM2", "CM2", "CM", "PROMO", 80, CH, "AMPHI"), ("ED3", "ED3", "ED", "ED", 80, CH, "ED"),
    ("CM3", "CM3", "CM", "PROMO", 80, CH, "AMPHI"), ("ED4", "ED4", "ED", "ED", 80, CH, "ED"), ("ED5", "ED5", "ED", "ED", 80, CH, "ED"),
    ("CM4", "CM4", "CM", "PROMO", 80, CH, "AMPHI"), ("ED6", "ED6", "ED", "ED", 80, CH, "ED"),
    ("T1", "Test n°1", "EXAMEN", "PROMO", 80, CH, "EXAMEN"),
    ("CM5", "CM5", "CM", "PROMO", 80, EB, "AMPHI"), ("ED7", "ED7", "ED", "ED", 80, EB, "ED"),
    ("CM6", "CM6", "CM", "PROMO", 80, EB, "AMPHI"), ("ED8", "ED8", "ED", "ED", 80, EB, "ED"),
    ("CM7", "CM7", "CM", "PROMO", 80, EB, "AMPHI"), ("ED9", "ED9", "ED", "ED", 80, EB, "ED"),
    ("T2", "Test n°2", "EXAMEN", "PROMO", 80, EB, "EXAMEN")], src)
tp = [S(f"ENERGA_TP{i}", "ENERGA", M, f"TP{i}", "TP", "TP12", 240, f"{CH};{EB};BERINGHIER_M", "TP_MFLU", mode="UN_PARMI", source=src) for i in (1, 2, 3)]
A(p1[-1], tp, source=src)
p3 = suite("ENERGA", "ENERGA", M, [
    ("CM8", "CM8 (distanciel possible)", "CM", "PROMO", 80, HE, "AMPHI"), ("CM9", "CM9", "CM", "PROMO", 80, HE, "AMPHI"),
    ("ED10", "ED10", "ED", "ED", 80, HE, "ED"), ("ED11", "ED11", "ED", "ED", 80, HE, "ED"),
    ("T3", "Test n°3 (clôture ENERGA)", "EXAMEN", "PROMO", 80, HE, "EXAMEN")], src)
A(tp, p3[0], source=src)

# ---------------------------------------------------------------- COSA
src = "Tableur l.167-170"
suite("COSA1", "COSA", "COSA_1 Architecture systèmes", [("CM1", "CM1", "CM", "PROMO", 80, "DUBAND_F", "AMPHI")]
      + [(f"ED{i}", f"ED{i}", "ED", "ED", 160, "DUBAND_F", "ED") for i in (2, 3, 4)]
      + [("ED5", "ED5", "ED", "ED", 80, "DUBAND_F", "ED")]
      + [(f"ED{i}", f"ED{i}", "ED", "ED", 160, "DUBAND_F", "ED") for i in (6, 7)], src)
src = "Tableur l.171-173"
suite("COSA2", "COSA", "COSA_2 Plans d'expériences", [(f"CM{i}", f"CM{i}", "CM", "PROMO", 80, "LANTIERI_P", "AMPHI") for i in (1, 2)]
      + [(f"ED{i}", f"ED{i}", "ED", "ED", 80, "LANTIERI_P", "ED") for i in (3, 4, 5)]
      + [("TEST", "ED6 test final (quiz)", "EXAMEN", "ED", 80, "LANTIERI_P", "ED")], src)
src = "Tableur l.174-177"; GT = "GUILLAUMAT_L;TEREKHINA_S"
suite("COSA3", "COSA", "COSA_3 Conception composites", [(f"ED{i}", f"ED{i}", "ED", "ED", 80, GT, "ED", "UN_PARMI") for i in range(1, 7)]
      + [("TP7", "TP7", "TP", "TP12", 240, GT, "TP_COMPOSITES", "UN_PARMI"), ("ED8", "ED8", "ED", "ED", 240, GT, "INFO", "UN_PARMI"),
         ("TEST", "Test final", "EXAMEN", "PROMO", 80, GT, "EXAMEN", "UN_PARMI")], src)
src = "Tableur l.178-180"; MM = "MARNIER_PY;MERTEN_H"
suite("COSA4", "COSA", "COSA_4 Hydraulique projet", [("CM1", "CM1 lancement", "CM", "PROMO", 80, MM, "AMPHI")]
      + [(f"P{i}", f"Projet {i}", "TP", "PROMO", 240, MM, "INFO") for i in (2, 3, 4)]
      + [("CM5", "CM5 synthèse", "CM", "PROMO", 80, MM, "AMPHI")], src)
src = "Tableur l.181-183"; FA = "MOREL_F;LE_VD;GALLEGOS_L;MELLE_D"
suite("COSA5", "COSA", "COSA_5 Durabilité fatigue", [(f"ED{i}", f"ED{i}", "ED", "ED", 80, FA, "ED", "UN_PARMI") for i in range(1, 12)]
      + [("ED12", "ED12", "ED", "ED", 240, FA, "INFO", "UN_PARMI"), ("TEST", "Test final", "EXAMEN", "PROMO", 80, FA, "EXAMEN", "UN_PARMI")], src)

# ---------------------------------------------------------------- MINA
src = "Tableur l.184-187"; MI = "BERINGHIER_M;GOYER_M;INTERVENANT_MINA"
suite("MINA1", "MINA", "MINA_1 Optimisation", [("CM1", "CM1", "CM", "PROMO", 80, MI, "AMPHI", "UN_PARMI")]
      + [(f"ED{i}", f"ED{i} (2 x 1h20)", "ED", "ED", 160, MI, "INFO", "UN_PARMI") for i in (1, 2, 3)]
      + [(f"TP{i}", f"TP{i}", "TP", "TP12", 160, MI, "INFO", "UN_PARMI") for i in (1, 2)]
      + [("TEST", "Test final", "EXAMEN", "PROMO", 80, MI, "EXAMEN", "UN_PARMI")], src)
src = "Tableur l.188-191"
suite("MINA2", "MINA", "MINA_2 Bases de données et big data", [(f"CM{i}", f"CM{i}", "CM", "PROMO", 80, MI, "AMPHI", "UN_PARMI") for i in (1, 2, 3)]
      + [(f"ED{i}", f"ED{i}", "ED", "ED", 80, MI, "INFO" if i == 2 else "ED", "UN_PARMI") for i in range(1, 6)]
      + [("TEST", "Test final", "EXAMEN", "PROMO", 60, MI, "EXAMEN", "UN_PARMI")]
      + [(f"TP{i}", f"TP{i}", "TP", "TP12", 240, MI, "INFO", "UN_PARMI") for i in (1, 2)], src)

# ---------------------------------------------------------------- OREXA
src = "Tableur l.192-195"
oa = suite("OREXAA", "OREXA", "OREXA_A Amélioration continue", [("CM1", "CM1", "CM", "PROMO", 160, "JUBERT_P", "AMPHI"),
      ("ED2", "ED2", "ED", "ED", 160, "JUBERT_P", "ED"), ("ED3", "ED3", "ED", "ED", 80, "JUBERT_P", "ED"),
      ("TEST", "Test", "EXAMEN", "PROMO", 80, "JUBERT_P", "EXAMEN")], src)
xl = S("OREXAA_EXCEL", "OREXA", "OREXA_A Complément Excel", "Formation Excel", "ED", "ED", 160, "GOYET_B", "INFO", source=src)
src = "Tableur l.196-198"
ob = suite("OREXAB", "OREXA", "OREXA_B Résolution de problèmes", [("CM", "CM (séances 1-3)", "CM", "PROMO", 240, "LANTIERI_P", "AMPHI")]
      + [(f"ED{i}", f"ED{i}", "ED", "ED", 80, "LANTIERI_P", "INFO") for i in range(4, 13)]
      + [("TP13", "TP DMAIC", "TP", "ED", 160, "LANTIERI_P", "ED")], src)
A(xl, ob[2], source="Tableur l.195-197 : formation Excel avant ED5")
src = "Tableur l.199"
suite("OREXAC", "OREXA", "OREXA_C Managérial et RSE", [("ED1", "ED1", "ED", "ED", 240, "NOIRAULT_A;FLEURY_S", "ED", "UN_PARMI")]
      + [(f"ED{i}", f"ED{i}", "ED", "ED", 160, "NOIRAULT_A;FLEURY_S", "ED", "UN_PARMI") for i in (2, 3, 4)], src)

# ---------------------------------------------------------------- RESA
src = "Tableur l.200-204"
se1 = S("RESAF_SE1", "RESA", "RESA_F Systèmes embarqués", "SE1", "ED", "ED", 160, "DUBAND_F", "ED", source=src)
se2 = S("RESAF_SE2", "RESA", "RESA_F Systèmes embarqués", "SE2", "ED", "ED", 160, "ZOPHONIASSON_H;BHAR_A", "ED", mode="UN_PARMI", source=src)
se3 = suite("RESAF", "RESA", "RESA_F Systèmes embarqués", [("SE3", "SE3", "ED", "ED", 160, "ZOPHONIASSON_H", "INFO"),
      ("SE4", "SE4 TP projet", "TP", "TP12", 240, "ZOPHONIASSON_H", "TP_INSTRUMENTATION"),
      ("SE5", "SE5 test final (40 min)", "EXAMEN", "PROMO", 80, "ZOPHONIASSON_H", "EXAMEN")], src)
A([se1, se2], se3[0], source=src)
src = "Tableur l.205-206"
suite("RESAF", "RESA", "RESA_F Systèmes industriels (IUT)", [("SI1", "SI1", "ED", "ED", 160, "IUT_SI", "ED"), ("SI2", "SI2", "ED", "ED", 160, "IUT_SI", "ED"),
      ("SI3", "SI3 TP", "TP", "TP12", 240, "IUT_SI", "EXTERNE"), ("SI4", "SI4 TP", "TP", "TP12", 240, "IUT_SI", "EXTERNE")], src)
src = "Tableur l.207"
suite("RESAC", "RESA", "RESA_C Solaire thermodynamique", [(f"ST{i}", f"ST{i}" + (" QCM" if i == 2 else ""), "CM", "PROMO", 80, "LEONARD_R", "AMPHI") for i in range(1, 8)], src)
src = "Tableur l.208-209"
enr = suite("RESAE", "RESA", "RESA_E Machines ENR", [(f"ENR{i}", f"ENR{i} CM", "CM", "PROMO", 80, "MOUSSALLEM_R", "AMPHI") for i in (1, 2, 3)], src)
A(enr[-1], [S(f"RESAE_ENR{i}", "RESA", "RESA_E Machines ENR", f"ENR{i} TP", "TP", "TP12", 160, "BELLANGER_F;HADDAD_A", "TP_ELEC",
                mode="UN_PARMI", source=src, remarque="3h ramené à 2h40") for i in (4, 5, 6)], source=src)
src = "Tableur l.210-211"
suite("RESAD", "RESA", "RESA_D Électricité", [(f"E{i}", f"E{i}", "ED", "ED", 80, "BELLANGER_F", "ED") for i in range(1, 10)]
      + [("E10", "E10 test final", "EXAMEN", "PROMO", 80, "BELLANGER_F", "EXAMEN")], src)
src = "Tableur l.212-214"
cfd = suite("RESAB", "RESA", "RESA_B Turbulence et CFD", [(f"CFD{i}", f"CFD{i}" + (" QCM" if i == 3 else ""), "CM", "PROMO", 80, CH, "AMPHI") for i in (1, 2, 3)]
      + [(f"CFD{i}", f"CFD{i} TP Star CCM+", "ED", "ED", 80, CH, "INFO") for i in range(4, 12)]
      + [("CFD12", "CFD12 test sur PC", "EXAMEN", "ED", 80, CH, "INFO")], src)
A(p3[-1], cfd[0], source="Tableur l.212 : après la fin complète d'ENERGA")

# ---------------------------------------------------------------- EEAA
src = "Tableur l.215-220"; EL = "EEAA_ENS1;EEAA_ENS2"
b1 = suite("EEAA1", "EEAA", "EEAA_1 Traitement de l'énergie électrique", [("CM1", "CM1", "CM", "PROMO", 80, EL, "AMPHI", "UN_PARMI"),
      ("ED1", "ED1", "ED", "ED", 80, EL, "ED", "UN_PARMI"), ("ED2", "ED2", "ED", "ED", 160, EL, "ED", "UN_PARMI"), ("ED3", "ED3", "ED", "ED", 80, EL, "ED", "UN_PARMI"),
      ("CM2", "CM2", "CM", "PROMO", 80, EL, "AMPHI", "UN_PARMI"), ("ED4", "ED4", "ED", "ED", 80, EL, "ED", "UN_PARMI"), ("ED5", "ED5", "ED", "ED", 160, EL, "ED", "UN_PARMI")], src)
t1 = S("EEAA1_TP1", "EEAA", "EEAA_1 Traitement de l'énergie électrique", "TP1 brushless", "TP", "TP12", 240, EL, "TP_ELEC", mode="UN_PARMI", source=src)
t2 = S("EEAA1_TP2", "EEAA", "EEAA_1 Traitement de l'énergie électrique", "TP2 asynchrone", "TP", "TP12", 240, EL, "TP_ELEC", mode="UN_PARMI", source=src)
te = S("EEAA1_TEST", "EEAA", "EEAA_1 Traitement de l'énergie électrique", "Test final", "EXAMEN", "PROMO", 60, EL, "EXAMEN", mode="UN_PARMI", source=src)
A(b1[3], t1, source=src); A(b1[-1], t2, source=src); A([t1, t2], te, source=src)
src = "Tableur l.221-226"; RA = "MOJALLIZADEH_M"
suite("EEAA2", "EEAA", "EEAA_2 Automatique", [("CM1", "CM1", "CM", "PROMO", 80, RA, "AMPHI"), ("ED1", "ED1", "ED", "ED", 160, RA, "ED"),
      ("ED2", "ED2", "ED", "ED", 160, RA, "INFO"), ("CM2", "CM2", "CM", "PROMO", 80, RA, "AMPHI"), ("ED3", "ED3", "ED", "ED", 160, RA, "ED"),
      ("TP1", "TP1 (3h ramené à 2h40)", "TP", "TP12", 160, RA, "TP_ELEC"), ("CM3", "CM3", "CM", "PROMO", 80, RA, "AMPHI"),
      ("ED4", "ED4", "ED", "ED", 160, RA, "ED"), ("TP2", "TP2 (3h ramené à 2h40)", "TP", "TP12", 160, RA, "TP_ELEC"),
      ("CM4", "CM4", "CM", "PROMO", 80, "BHAR_A", "AMPHI"), ("ED5", "ED5", "ED", "ED", 160, "BHAR_A", "ED"),
      ("TEST", "Test final", "EXAMEN", "PROMO", 60, "BHAR_A", "EXAMEN")], src)

langues_ape_2a(F, ("Tableur l.227", "Tableur l.228-230", "Tableur l.231"))

ENSEIGNANTS = {
    "HEYER_M": ("M. Heyer", "PERMANENT"), "MARNIER_PY": ("Pierre-Yves Marnier", "PERMANENT"),
    "MERTEN_H": ("Hervé Merten", "PERMANENT"), "LE_VD": ("Viet-duc Le", "PERMANENT"),
    "GALLEGOS_L": ("Linamaria Gallegos", "PERMANENT"), "MELLE_D": ("David Mellé", "PERMANENT"),
    "GOYER_M": ("M. Goyer", "PERMANENT"), "INTERVENANT_MINA": ("Intervenant MINA (à nommer)", "EXTERIEUR"),
    "GOYET_B": ("Bruno Goyet", "PERMANENT"), "NOIRAULT_A": ("Aline Noirault", "PERMANENT"),
    "FLEURY_S": ("Sylvain Fleury", "PERMANENT"), "ZOPHONIASSON_H": ("Harald Zophoniasson", "PERMANENT"),
    "BHAR_A": ("Ali Bhar", "PERMANENT"), "IUT_SI": ("Enseignant IUT (à nommer)", "EXTERIEUR"),
    "LEONARD_R": ("Ronan Leonard", "PERMANENT"), "GILLES": ("M. Gilles", "LANGUES"),
    "EEAA_ENS1": ("Enseignant EEAA électricité n°1 (à nommer)", "PERMANENT"),
    "EEAA_ENS2": ("Enseignant EEAA électricité n°2 (à nommer)", "PERMANENT"),
}
