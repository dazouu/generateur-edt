"""Classe pilote GIE1 (1re année, semestre GIE), convertie à la main depuis
l'onglet « Tableur » (lignes 3 à 80) et l'onglet « 1er année » du classeur source.

Une séance = un enseignement pédagogique. Sa colonne « public » dit à quel niveau
elle est dupliquée par le logiciel : PROMO (toute la classe), ED, TP12, TP8, ou un
identifiant de groupe précis. Une antériorité entre deux séances s'applique entre
toutes les occurrences qui partagent des élèves."""

CLASSE = "GIE1"
SEMESTRE = "S2"
NB_ED = 3  # au semestre 1 (moitié de promo à 3 ED)

from fabrique import Fabrique, LV2 as _LV2, hm
_F = Fabrique(CLASSE)
SEANCES, ANTERIORITES, S, A = _F.SEANCES, _F.ANTERIORITES, _F.S, _F.A

chaine = _F.chaine

# ---------------------------------------------------------------- COSI
src = "Tableur l.3-6"
a1 = S("COSIA_ED1", "COSI", "COSI_A CAO Systèmes", "ED1", "ED", "ED", 80, "KREMER_A", "INFO", source=src)
a_tp = [S(f"COSIA_TP{i}", "COSI", "COSI_A CAO Systèmes", f"TP{i}", "TP", "ED", 160, "KREMER_A;GARINEAUD_C",
          "INFO", renforts="GERMAIN_G;ARTOZOUL_J;MAHE_F;HAMDANI_F", source=src) for i in (1, 2, 3)]
a2 = S("COSIA_ED2", "COSI", "COSI_A CAO Systèmes", "ED2 test blanc", "ED", "ED", 80, "GARINEAUD_C", "INFO", source=src)
a3 = S("COSIA_ED3", "COSI", "COSI_A CAO Systèmes", "ED3 test évalué", "EXAMEN", "ED", 80, "KREMER_A;GARINEAUD_C", "INFO", source=src)
chaine([a1] + a_tp + [a2, a3], source=src)

src = "Tableur l.7-9"
b_cm = S("COSIB_CM1", "COSI", "COSI_B Analyse fonctionnelle", "CM1", "CM", "PROMO", 80, "HAMDANI_F", "AMPHI",
         fenetre="1-2", source=src, remarque="Avant la 1re séance de PJT1A (PJT1A absent des données : fenêtre semaines 1-2)")
b_ed = [S("COSIB_ED1", "COSI", "COSI_B Analyse fonctionnelle", "ED1", "ED", "ED", 160, "HAMDANI_F", "ED", source=src),
        S("COSIB_ED2", "COSI", "COSI_B Analyse fonctionnelle", "ED2", "ED", "ED", 160, "HAMDANI_F", "ED", source=src),
        S("COSIB_ED3", "COSI", "COSI_B Analyse fonctionnelle", "ED3", "ED", "ED", 80, "HAMDANI_F", "ED", source=src)]
b_t = S("COSIB_TEST", "COSI", "COSI_B Analyse fonctionnelle", "Test", "EXAMEN", "PROMO", 80, "HAMDANI_F", "EXAMEN", source=src)
chaine([b_cm] + b_ed + [b_t], source=src)

src = "Tableur l.10-12"
c_cm = [S(f"COSIC_CM{i}", "COSI", "COSI_C Adaptation de puissance", f"CM{i}", "CM", "PROMO", 80, "PICHEREAU_B",
          "AMPHI", fenetre="1-3", source=src, remarque="Début de semestre") for i in (1, 2)]
c_ed = [S(f"COSIC_ED{i}", "COSI", "COSI_C Adaptation de puissance", f"ED{i}", "ED", "ED", 80, "PICHEREAU_B", "ED", source=src) for i in range(1, 7)]
c_t = S("COSIC_TEST", "COSI", "COSI_C Adaptation de puissance", "Test", "EXAMEN", "PROMO", 80, "PICHEREAU_B", "EXAMEN", source=src)
chaine(c_cm + c_ed + [c_t], source=src)

src = "Tableur l.13-14"
d_cm = S("COSID_CM1", "COSI", "COSI_D Circuits d'énergie", "CM1", "CM", "PROMO", 80, "IBRAHIM_M", "AMPHI", source=src,
         remarque="Salle info demandée pour un CM en demi-promo : amphi retenu")
d_ed = [S(f"COSID_ED{i}", "COSI", "COSI_D Circuits d'énergie", f"ED{i}", "ED", "ED", 80 if i <= 4 else 160,
          "IBRAHIM_M", "INFO", source=src) for i in range(1, 7)]
A(c_t, d_cm, source="Tableur l.13 : après le module COSI_C")
chaine([d_cm] + d_ed, source=src)

src = "Tableur l.16-17"
f_cm = S("COSIF_CM1", "COSI", "COSI_F Innovation et créativité", "CM1", "CM", "PROMO", 80, "HAMDANI_F", "AMPHI",
         fenetre="1-2", source=src, remarque="Avant la 1re séance de PJT1A")
f_ed = [S("COSIF_ED1", "COSI", "COSI_F Innovation et créativité", "ED1", "ED", "ED", 80, "HAMDANI_F", "ED", source=src),
        S("COSIF_ED2", "COSI", "COSI_F Innovation et créativité", "ED2", "ED", "ED", 80, "HAMDANI_F", "ED", source=src),
        S("COSIF_ED3", "COSI", "COSI_F Innovation et créativité", "ED3", "ED", "ED", 160, "HAMDANI_F", "ED", source=src)]
chaine([f_cm] + f_ed, source=src)
chaine([f_cm] + f_ed, relation="PROCHE", nature="SOUPLE", emax=14, source="Tableur l.17 : séances rapprochées")

src = "Tableur l.15"
e_ed = [S(f"COSIE_ED{i}", "COSI", "COSI_E Étude de cas", f"ED{i}", "ED", "ED", 240, "HAMDANI_F", "INFO", source=src) for i in (1, 2, 3)]
A([a3, b_t, c_t, d_ed[-1], f_ed[-1]], e_ed[0], source="Tableur l.15 : après les modules 1, 2, 3, 4 et 6")
chaine(e_ed, source=src)

# ---------------------------------------------------------------- MINI
MI = "ELAREM_S;LANTIERI_P"
src = "Tableur l.18-20"
mna = [S(f"MINA_ED{i}", "MINI", "MINA Analyse numérique Python", f"ED{i}", "ED", "ED", 80, MI, "INFO", mode="UN_PARMI", source=src) for i in range(1, 10)]
mna_tp = S("MINA_TP1", "MINI", "MINA Analyse numérique Python", "TP EDO", "TP", "TP12", 160, MI, "INFO", mode="UN_PARMI", source=src, remarque="3h dans la fiche, ramené à 2h40")
mna_t = S("MINA_TEST", "MINI", "MINA Analyse numérique Python", "Test final", "EXAMEN", "PROMO", 80, MI, "EXAMEN", mode="UN_PARMI", source=src)
chaine(mna + [mna_tp, mna_t], source=src)

src = "Tableur l.21-23"
mnb_cm = S("MINB_CM1", "MINI", "MINB Calcul formel", "CM1 Jupyter", "CM", "PROMO", 80, MI, "AMPHI", mode="UN_PARMI", source=src)
mnb_ed = [S(f"MINB_ED{i}", "MINI", "MINB Calcul formel", f"ED{i} (2 x 1h20 consécutives)", "ED", "ED", 160, MI, "INFO", mode="UN_PARMI", source=src) for i in (1, 2, 3)]
mnb_tp = [S(f"MINB_TP{i}", "MINI", "MINB Calcul formel", f"TP{i}", "TP", "TP12", 160, MI, "INFO", mode="UN_PARMI", source=src, remarque="3h dans la fiche, ramené à 2h40") for i in (1, 2)]
chaine([mnb_cm] + mnb_ed + mnb_tp, source=src)

src = "Tableur l.24-26"
mnc = [S(f"MINC_S{i}", "MINI", "MINC Programmation objet", f"Séance {i} CM/ED", "ED", "ED", 80, MI, "INFO", mode="UN_PARMI", source=src) for i in range(1, 6)]
mnc_tp = S("MINC_TP1", "MINI", "MINC Programmation objet", "TP", "TP", "TP12", 160, MI, "INFO", mode="UN_PARMI", source=src, remarque="3h dans la fiche, ramené à 2h40")
mnc_t = S("MINC_TEST", "MINI", "MINC Programmation objet", "Test final", "EXAMEN", "PROMO", 80, MI, "EXAMEN", mode="UN_PARMI", source=src)
chaine(mnc + [mnc_tp, mnc_t], source=src)

# ---------------------------------------------------------------- EEAi Électricité
def suite(prefix, motif):
    """motif : liste de 'CM'/'ED' dans l'ordre ; renvoie [(n° séance, type, rang)]"""
    out, ncm, ned = [], 0, 0
    for t in motif:
        if t == "CM":
            ncm += 1; out.append((t, ncm))
        else:
            ned += 1; out.append((t, ned))
    return out

src = "Tableur l.27-32 et « 1er année » l.41"
motif = ["CM", "CM"] + ["ED", "CM"] * 6 + ["T"] + ["ED", "CM"] * 3 + ["TP"] * 4 + ["ED", "CM", "ED", "ED", "T"]
el, ncm, ned, ntp, nt, ordre_hors_tp, tps = [], 0, 0, 0, 0, [], []
for k, t in enumerate(motif, 1):
    if t == "CM":
        ncm += 1; i = S(f"ELEC_EL{k:02d}", "EEAI", "Électricité", f"EL{k} CM{ncm}", "CM", "PROMO", 80, "BELLANGER_F", "AMPHI", source=src)
    elif t == "ED":
        ned += 1; i = S(f"ELEC_EL{k:02d}", "EEAI", "Électricité", f"EL{k} ED{ned}", "ED", "ED", 80, "BELLANGER_F", "ED", source=src)
    elif t == "TP":
        ntp += 1; i = S(f"ELEC_EL{k:02d}", "EEAI", "Électricité", f"EL{k} TP{ntp} tournant", "TP", "TP12", 240,
                        "BELLANGER_F;DUBAND_F", "TP_ELEC", source=src); tps.append(i); continue
    else:
        nt += 1; i = S(f"ELEC_EL{k:02d}", "EEAI", "Électricité", f"EL{k} Test n°{nt}", "EXAMEN", "PROMO", 60, "BELLANGER_F", "EXAMEN", source=src)
    ordre_hors_tp.append(i)
chaine(ordre_hors_tp, source=src)
A(f"{CLASSE}_ELEC_EL21", tps, source="Tableur l.30 : TP à partir de EL21")

# ---------------------------------------------------------------- EEAi SCI
src = "Tableur l.33-37"
sci_cm = [S(f"SCI_CM{i}", "EEAI", "Signal / capteurs / instrumentation", f"SCI{i} CM{i}", "CM", "PROMO", 80, "PIRON_V", "AMPHI", source=src) for i in range(1, 7)]
sci_ed = [S(f"SCI_ED{i}", "EEAI", "Signal / capteurs / instrumentation", f"SCI{6+i} ED{i}", "ED", "ED", 80, "PIRON_V", "ED", source=src) for i in range(1, 6)]
sci_ed6 = S("SCI_ED6", "EEAI", "Signal / capteurs / instrumentation", "SCI12 ED6 synthèse", "ED", "ED", 160, "PIRON_V;MOJALLIZADEH_M", "ED", source=src)
sci_tp = [S(f"SCI_TP{i}", "EEAI", "Signal / capteurs / instrumentation", f"SCI{12+i} TP{i}", "TP", "TP12", 240 if i < 3 else 160,
            "MOJALLIZADEH_M", "TP_INSTRUMENTATION", renforts="PIRON_V", source=src,
            remarque="Salle TP 12 postes : M038_ARDUINO supposée" + (" ; 3h ramené à 2h40" if i == 3 else "")) for i in (1, 2, 3)]
sci_t = S("SCI_TEST", "EEAI", "Signal / capteurs / instrumentation", "SCI16 Test final", "EXAMEN", "PROMO", 60, "PIRON_V;MOJALLIZADEH_M", "EXAMEN", source=src)
chaine(sci_cm, source=src); chaine(sci_ed + [sci_ed6], source=src)
for i, e in enumerate(sci_ed):  # 1er ED après 2 CM, puis alternance
    A(sci_cm[i + 1], e, source="Tableur l.34 : alternance 1-2 CM / 1 ED")
A([sci_cm[-1], sci_ed[2]], sci_tp[0], source="Tableur l.36 : TP après tous les CM et 3 ED")
chaine(sci_tp, source=src); A(sci_ed[4], sci_tp[-1], source="Tableur l.36 : dernier TP après SCI11")
A([sci_ed6, sci_tp[-1]], sci_t, source="Tableur l.37")

# ---------------------------------------------------------------- ENGI
def cm_ed_suite(code, module, motif, ens, src):
    ids, ncm, ned = [], 0, 0
    for k, t in enumerate(motif, 1):
        if t == "CM":
            ncm += 1; ids.append(S(f"{code}{k:02d}", "ENGI", module, f"{code}{k} CM{ncm}", "CM", "PROMO", 80, ens, "AMPHI", source=src))
        elif t == "ED":
            ned += 1; ids.append(S(f"{code}{k:02d}", "ENGI", module, f"{code}{k} ED{ned}", "ED", "ED", 80, ens, "ED", source=src))
        else:
            ids.append(S(f"{code}{k:02d}", "ENGI", module, f"{code}{k} Test intermédiaire", "EXAMEN", "PROMO", 80, ens, "EXAMEN", source=src))
    return ids

src = "Tableur l.38-42 et « 1er année » l.39"
mdf = cm_ed_suite("MDF", "Mécanique des fluides", ["CM", "CM"] + ["ED", "CM"] * 6 + ["T"] + ["ED", "CM"] + ["ED"] * 5, "ELBAROUDI_A", src)
mdf_tp = [S(f"MDF{22+i}", "ENGI", "Mécanique des fluides", f"MdF{22+i} TP{i}", "TP", "TP12", 160, "ELBAROUDI_A", "TP_MFLU",
            renforts="CHAMPMARTIN_S;BERINGHIER_M;LEPOMMELLEC_JY", source=src, remarque="3h ramené à 2h40") for i in (1, 2, 3)]
mdf_t = S("MDF26", "ENGI", "Mécanique des fluides", "MdF26 Test final", "EXAMEN", "PROMO", 80, "ELBAROUDI_A", "EXAMEN", source=src)
chaine(mdf + [mdf_t], source=src)
A(f"{CLASSE}_MDF08", mdf_tp, source="Tableur l.41 : TP à partir de MdF8 (CM5)")

src = "Tableur l.43-46 et « 1er année » l.40"
tdc = cm_ed_suite("TDC", "Transferts de chaleur", ["CM", "CM"] + ["ED", "CM"] * 4 + ["ED"] * 4, "PIRON_V", src)
tdc_tp = [S(f"TDC{14+i}", "ENGI", "Transferts de chaleur", f"TdC{14+i} TP{i}", "TP", "TP12", 160, "PIRON_V", "TP_THERMIQUE",
            renforts="MOUSSALLEM_R;HADDAD_A", source=src, remarque="3h ramené à 2h40") for i in (1, 2, 3)]
tdc_t = S("TDC18", "ENGI", "Transferts de chaleur", "TdC18 Test final", "EXAMEN", "PROMO", 80, "PIRON_V", "EXAMEN", source=src)
chaine(tdc + [tdc_t], source=src)
A(f"{CLASSE}_TDC10", tdc_tp[0], source="Tableur l.45 : TP à partir de TdC10 (CM6)")
chaine(tdc_tp, source=src)
A(tdc_tp[0], tdc_t, source="Tableur l.46 : au moins 1 TP avant le test")
A(f"{CLASSE}_TDC10", sci_cm[0], nature="SOUPLE", source="Tableur l.33 : prérequis ENGI_B pour SCI (interprété : après le dernier CM de TdC)")

# ---------------------------------------------------------------- RESI
src = "Tableur l.47"
pre = S("RESI_PRE1", "RESI", "Préambule", "CM1 introduction", "CM", "PROMO", 80, "GERMAIN_G", "AMPHI", fenetre="1-2", source=src,
        remarque="Tout début de semestre, avant les 3 autres modules RESI")
src = "Tableur l.48-55"
PC = "Polymères et composites"
pc1 = S("POLC1", "RESI", PC, "#PolComp1 ED1 intro", "ED", "ED", 80, "GUILLAUMAT_L;TEREKHINA_S;CAILLAULT_T", "ED", source=src)
pc2 = S("POLC2", "RESI", PC, "#PolComp2 TP démos infusion", "TP", "TP12", 80, "GUILLAUMAT_L;TEREKHINA_S;MAHE_F", "TP_COMPOSITES", source=src)
pc3 = S("POLC3", "RESI", PC, "#PolComp3 ED2-3 polymères", "ED", "ED", 160, "TEREKHINA_S", "ED", renforts="GUILLAUMAT_L", source=src)
pc4 = S("POLC4", "RESI", PC, "#PolComp4 ED4-5 infusion", "ED", "ED", 160, "MAHE_F", "INFO", renforts="TEREKHINA_S", source=src)
pc5 = S("POLC5", "RESI", PC, "#PolComp5 TP1 injection", "TP", "TP8", 240, "TEREKHINA_S;CAILLAULT_T;MAHE_F", "TP_COMPOSITES", source=src)
pc6 = S("POLC6", "RESI", PC, "#PolComp6 TP2 thermocompression", "TP", "TP8", 240, "GUILLAUMAT_L;TEREKHINA_S;LARGENTON_F", "TP_COMPOSITES", source=src)
pc7 = S("POLC7", "RESI", PC, "#PolComp7 ED6 synthèse", "ED", "ED", 80, "GUILLAUMAT_L;TEREKHINA_S", "ED", source=src)
pc8 = S("POLC8", "RESI", PC, "#PolComp8 Test final", "EXAMEN", "PROMO", 80, "GUILLAUMAT_L;TEREKHINA_S;MAHE_F", "EXAMEN", source=src)
A(pre, pc1, source=src); A(pc1, [pc2, pc3, pc4], source=src)
A(pc3, pc4, relation="NON_CONSECUTIF", source="Tableur l.50-51")
A(pc3, pc5, source=src); A(pc4, pc6, source=src); A([pc5, pc6], pc7, source=src); A(pc7, pc8, source=src)

src = "Tableur l.56-63"
U, UE3 = "Usinage", "AYED_Y;GERMAIN_G;LAVISSE_B"
u1 = S("USI1", "RESI", U, "#Usinage1 TP démo", "TP", "TP12", 80, UE3, "TP_USINAGE", mode="UN_PARMI", source=src)
u2 = S("USI2", "RESI", U, "#Usinage2 ED1 découverte", "ED", "ED", 80, UE3, "ED", mode="UN_PARMI", source=src)
u3 = S("USI3", "RESI", U, "#Usinage3 ED2 cours partie 1", "ED", "ED", 160, UE3, "ED", mode="UN_PARMI", source=src)
u4 = S("USI4", "RESI", U, "#Usinage4 ED3 cours partie 2", "ED", "ED", 160, UE3, "ED", mode="UN_PARMI", source=src)
u5 = S("USI5", "RESI", U, "#Usinage5 TP1 programmation CN", "TP", "TP8", 240, "BATY_JM;DOCTORANT_USINAGE", "TP_USINAGE", renforts="GERMAIN_G;LAVISSE_B", source=src)
u6 = S("USI6", "RESI", U, "#Usinage6 TP2 couple outil-matière", "TP", "TP8", 240, "BATY_JM;DOCTORANT_USINAGE", "TP_USINAGE", renforts="GERMAIN_G;LAVISSE_B", source=src)
u7 = S("USI7", "RESI", U, "#Usinage7 ED synthèse", "ED", "ED", 80, UE3, "ED", mode="UN_PARMI", source=src)
u8 = S("USI8", "RESI", U, "#Usinage8 Test final", "EXAMEN", "PROMO", 80, UE3, "EXAMEN", mode="UN_PARMI", source=src)
A(pre, u1, source=src); A(u1, u2, source=src); A(u2, [u3, u4], source=src)
A(u3, u4, relation="PAS_MEME_JOUR", source="Tableur l.58-59")
A(u3, u5, source=src); A(u4, u6, source=src); A([u5, u6], u7, source=src); A(u7, u8, source=src)

src = "Tableur l.64-68"
M = "Métrologie"
m_cm = [S(f"METRO{i}", "RESI", M, f"#Metro{i} CM{i}", "CM", "PROMO", 80, "KREMER_A", "AMPHI", source=src) for i in (1, 2)]
m_ed = [S(f"METRO{i}", "RESI", M, f"#Metro{i} ED{i-2}", "ED", "ED", 80, "KREMER_A", "ED", source=src) for i in (3, 4)]
m5 = S("METRO5", "RESI", M, "#Metro5 TP1 contrôle CLIC", "TP", "TP12", 240, "KREMER_A;GERMAIN_G;BENSAADA_M", "TP_METROLOGIE", source=src)
m6 = S("METRO6", "RESI", M, "#Metro6 TP2 marbre et MMT", "TP", "TP12", 240, "KREMER_A;GERMAIN_G", "TP_METROLOGIE", source=src)
m8 = S("METRO8", "RESI", M, "#Metro8 Test final", "EXAMEN", "PROMO", 60, "KREMER_A", "EXAMEN", source=src)
A(pre, m_cm[0], source=src); chaine(m_cm + m_ed + [m5, m6, m8], source=src)

# ---------------------------------------------------------------- ORHI
src = "Tableur l.69-72"
oa_cm = [S(f"ORHIA_CM{i}", "ORHI", "ORHI_A Planification des ressources", f"CM{i}", "CM", "PROMO", 80, "JUBERT_P", "AMPHI", source=src,
           remarque="Séance 4 : échanges managers, livrable en S6 (à préciser)" if i == 4 else "") for i in range(1, 5)]
oa_ed = [S("ORHIA_ED1", "ORHI", "ORHI_A Planification des ressources", "ED1", "ED", "ED", 160, "JUBERT_P", "INFO", source=src),
         S("ORHIA_ED2", "ORHI", "ORHI_A Planification des ressources", "ED2", "ED", "ED", 160, "JUBERT_P", "INFO", source=src),
         S("ORHIA_ED3", "ORHI", "ORHI_A Planification des ressources", "ED3", "ED", "ED", 80, "JUBERT_P", "INFO", source=src)]
oa_cm5 = S("ORHIA_CM5", "ORHI", "ORHI_A Planification des ressources", "CM5 synthèse", "CM", "PROMO", 80, "JUBERT_P", "AMPHI", source=src)
oa_t = S("ORHIA_TEST", "ORHI", "ORHI_A Planification des ressources", "Test final", "EXAMEN", "PROMO", 60, "JUBERT_P", "EXAMEN", source=src)
chaine(oa_cm, source=src); A(oa_cm[2], oa_ed[0], source=src); chaine(oa_ed + [oa_cm5, oa_t], source=src); A(oa_cm[3], oa_cm5, source=src)

src = "Tableur l.73-75"
ob = [S("ORHIB_CM1", "ORHI", "ORHI_B Pilotage des flux par les stocks", "CM", "CM", "PROMO", 80, "LENENAON_N", "AMPHI", source=src),
      S("ORHIB_ED1", "ORHI", "ORHI_B Pilotage des flux par les stocks", "ED1", "ED", "ED", 80, "LENENAON_N", "ED", source=src),
      S("ORHIB_ED2", "ORHI", "ORHI_B Pilotage des flux par les stocks", "ED2", "ED", "ED", 80, "LENENAON_N", "ED", source=src),
      S("ORHIB_TEST", "ORHI", "ORHI_B Pilotage des flux par les stocks", "Test", "EXAMEN", "PROMO", 60, "LENENAON_N", "EXAMEN", source=src)]
chaine(ob, source=src)

# ---------------------------------------------------------------- Langues et APE
_F.langues_ape(("Tableur l.76", "Tableur l.77", "Tableur l.78", "Tableur l.79", "Tableur l.80"))
LV2 = _LV2

BLOCAGES = [dict(groupe=CLASSE, jour="MAR", creneau=c, date_debut="", date_fin="", motif="Créneau LV2 1A (élèves libres hors de leur langue)")
            for c in ("A1", "A2")]

# Volumes de référence par élève (onglet « 1er année », colonne Volume horaire), en minutes.
VOLUMES_REF = {
    "COSI_A CAO Systèmes": hm("10h40"), "COSI_B Analyse fonctionnelle": hm("8h"),
    "COSI_C Adaptation de puissance": hm("10h40"), "COSI_D Circuits d'énergie": hm("12h"),
    "COSI_E Étude de cas": hm("12h"), "COSI_F Innovation et créativité": hm("6h40"),
    "MINA Analyse numérique Python": hm("16h20"), "MINB Calcul formel": hm("15h20"),
    "MINC Programmation objet": hm("11h00"), "Préambule": hm("1h20"),
    "Polymères et composites": hm("18h40"), "Usinage": hm("18h40"), "Métrologie": hm("14h20"),
    "ORHI_A Planification des ressources": hm("14h20"), "ORHI_B Pilotage des flux par les stocks": hm("5h00"),
    "Mécanique des fluides": hm("39h40"), "Transferts de chaleur": hm("29h00"),
    "Électricité": hm("50h00"), "Signal / capteurs / instrumentation": hm("26h20"),
    "LV1 Anglais": hm("20h"), "LV2 (une langue)": hm("20h"), "APE": hm("9h"),
}
