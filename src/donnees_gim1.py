"""Classe GIM1 (1re année, semestre GIM), convertie depuis l'onglet « Tableur »
(lignes 81 à 146) et l'onglet « 1er année » du classeur source."""
from fabrique import Fabrique, LV2, hm

CLASSE = "GIM1"
NB_ED = 4  # au semestre 1 (moitié de promo à 4 ED)
F = Fabrique(CLASSE)
S, A, chaine = F.S, F.A, F.chaine
SEANCES, ANTERIORITES = F.SEANCES, F.ANTERIORITES

def cm_ed(code, ue, module, motif, ens, src, mode="TOUS", salle_ed="ED", cm_dur=80, ed_dur=80):
    """motif : suite de 'CM' / 'ED' dans l'ordre pédagogique ; renvoie les id dans l'ordre."""
    ids, nc, ne = [], 0, 0
    for k, t in enumerate(motif, 1):
        if t == "CM":
            nc += 1; ids.append(S(f"{code}_S{k:02d}", ue, module, f"Séance {k} CM{nc}", "CM", "PROMO", cm_dur, ens, "AMPHI", mode=mode, source=src))
        else:
            ne += 1; ids.append(S(f"{code}_S{k:02d}", ue, module, f"Séance {k} ED{ne}", "ED", "ED", ed_dur, ens, salle_ed, mode=mode, source=src))
    return ids

# ---------------------------------------------------------------- OREI
src = "Tableur l.81-86"; M = "OREI_A Pilotage flux et TPM"
oa = [S("OREIA_S1", "OREI", M, "Séance 1 CM (2 x 1h20)", "CM", "PROMO", 160, "JUBERT_P", "AMPHI", source=src),
      S("OREIA_S2", "OREI", M, "Séance 2 ED TPM et TRS", "ED", "ED", 160, "JUBERT_P", "ED", source=src),
      S("OREIA_S3", "OREI", M, "Séance 3 TP chrono-analyse", "TP", "TP12", 80, "JUBERT_P", "ED", source=src,
        remarque="Atelier ou salle TP non précisé : salle ED retenue"),
      S("OREIA_S4", "OREI", M, "Séance 4 CM managers", "CM", "PROMO", 80, "JUBERT_P", "AMPHI", source=src,
        remarque="Durée absente du Tableur : 1h20 supposée"),
      S("OREIA_S5", "OREI", M, "Séance 5 ED jeu SMED", "ED", "ED", 160, "JUBERT_P", "ED", source=src),
      S("OREIA_TEST", "OREI", M, "Test final", "EXAMEN", "PROMO", 60, "JUBERT_P", "EXAMEN", source=src)]
chaine(oa, source=src)

src = "Tableur l.87-91"; M = "OREI_B Concevoir un système de production"
ob = [S("OREIB_S1", "OREI", M, "Séance 1 CM", "CM", "PROMO", 80, "KREMER_A", "AMPHI", source=src),
      S("OREIB_S2", "OREI", M, "Séance 2 ED équilibrage", "ED", "ED", 80, "KREMER_A", "ED", source=src),
      S("OREIB_S3", "OREI", M, "Séance 3 TP simulation de flux", "TP", "TP12", 160, "KREMER_A", "INFO", source=src),
      S("OREIB_S4", "OREI", M, "Séance 4 TP en autonomie", "TP", "TP12", 160, "", "INFO", source=src,
        remarque="Autonomie : aucun enseignant bloqué"),
      S("OREIB_S5", "OREI", M, "Séance 5 TP et test évalué", "EXAMEN", "TP12", 160, "KREMER_A", "INFO", source=src)]
chaine(ob, source=src)

# ---------------------------------------------------------------- COPI
src = "Tableur l.92-94"; M = "COPI_A CAO produits"
ca = [S("COPIA_S1", "COPI", M, "Séance 1 ED intro CAO", "ED", "ED", 80, "ARTOZOUL_J;GARINEAUD_C", "INFO", fenetre="1-3",
        renforts="GERMAIN_G;KREMER_A;HAMDANI_F;BALLESIO_S", source=src, remarque="Début de semestre uniquement")]
ca += [S(f"COPIA_S{i}", "COPI", M, f"Séance {i} TP CAO", "TP", "ED", 160, "ARTOZOUL_J;GARINEAUD_C", "INFO",
         renforts="GERMAIN_G;KREMER_A;HAMDANI_F;BALLESIO_S", source=src) for i in (2, 3, 4)]
ca += [S("COPIA_TEST", "COPI", M, "Séance 5 test sur logiciel", "EXAMEN", "ED", 80, "ARTOZOUL_J;GARINEAUD_C", "INFO", source=src)]
chaine(ca, source=src)

src = "Tableur l.95-99"
cb = cm_ed("COPIB", "COPI", "COPI_B Liaisons complètes", ["CM"] + ["ED"] * 3 + ["CM"] + ["ED"] * 7, "GARINEAUD_C", src)
cb.append(S("COPIB_TEST", "COPI", "COPI_B Liaisons complètes", "Séance 13 test écrit", "EXAMEN", "PROMO", 80, "GARINEAUD_C", "EXAMEN", source=src))
chaine(cb, source=src)

src = "Tableur l.100-102"; M = "COPI_C Transmission de puissance"
cc = cm_ed("COPIC", "COPI", M, ["CM", "ED"], "IBRAHIM_M", src)
cc += [S(f"COPIC_S{i:02d}", "COPI", M, f"Séance {i} ED CAO", "ED", "ED", 160, "IBRAHIM_M;GARINEAUD_C;BALLESIO_S", "INFO",
         mode="UN_PARMI", source=src) for i in range(3, 7)]
chaine(cc, source=src)

src = "Tableur l.103-105"
cd = cm_ed("COPID", "COPI", "COPI_D Phénomènes de contact", ["CM"] + ["ED"] * 6, "GARINEAUD_C", src)
cd.append(S("COPID_TEST", "COPI", "COPI_D Phénomènes de contact", "Séance 8 test écrit", "EXAMEN", "PROMO", 80, "GARINEAUD_C", "EXAMEN", source=src))
chaine(cd, source=src)

src = "Tableur l.106-108"
ce = cm_ed("COPIE", "COPI", "COPI_E Guidages", ["CM"] + ["ED"] * 9, "BALLESIO_S", src)
ce.append(S("COPIE_TEST", "COPI", "COPI_E Guidages", "Séance 11 test écrit", "EXAMEN", "PROMO", 80, "BALLESIO_S", "EXAMEN", source=src))
chaine(ce, source=src)

src = "Tableur l.109"
cf = cm_ed("COPIF", "COPI", "COPI_F Cotation fonctionnelle", ["CM"] + ["ED"] * 5, "EQUIPE_COPI", src, mode="UN_PARMI")
chaine(cf, source=src)

# ---------------------------------------------------------------- MDSI
MD, src = "MOREL_A;GRAMPEIX_G;MOREL_F;MALDONADO_M", "Tableur l.110-112"
m1 = cm_ed("MDSI1", "MDSI", "MDSI Mod.1 Mécanique des milieux continus",
           ["CM", "CM", "ED", "CM", "ED", "CM", "ED", "CM", "ED", "CM", "ED", "CM", "ED"], MD, src, mode="UN_PARMI")
m1.append(S("MDSI1_S14", "MDSI", "MDSI Mod.1 Mécanique des milieux continus", "Séance 14 ED7 étude de cas", "ED", "ED", 160, MD, "ED", mode="UN_PARMI", source=src))
m1.append(S("MDSI1_TEST", "MDSI", "MDSI Mod.1 Mécanique des milieux continus", "Test 1 écrit", "EXAMEN", "PROMO", 160, MD, "EXAMEN", mode="UN_PARMI", source=src))
chaine(m1, source=src)

src = "Tableur l.113-116"
m2 = cm_ed("MDSI2", "MDSI", "MDSI Mod.2 Mécanique des structures",
           ["CM"] * 4 + ["ED"] * 5 + ["CM", "ED", "ED"] * 3, MD, src, mode="UN_PARMI")
m2.append(S("MDSI2_TEST", "MDSI", "MDSI Mod.2 Mécanique des structures", "Test 2 écrit", "EXAMEN", "PROMO", 160, MD, "EXAMEN", mode="UN_PARMI", source=src))
chaine(m2, source=src)

src = "Tableur l.117-118"
m3 = cm_ed("MDSI3", "MDSI", "MDSI Mod.3 Méthode des éléments finis", ["CM", "ED", "ED"] * 3, MD, src, mode="UN_PARMI")
m3.append(S("MDSI3_TEST", "MDSI", "MDSI Mod.3 Méthode des éléments finis", "Test final écrit", "EXAMEN", "PROMO", 160, MD, "EXAMEN", mode="UN_PARMI", source=src))
chaine(m3, source=src)

src = "Tableur l.119-120"; M = "MDSI Mod.4 Travaux pratiques"
m4 = [S("MDSI4_S1", "MDSI", M, "Séance 1 ED prise en main", "ED", "ED", 160, MD, "INFO", mode="UN_PARMI", source=src)]
m4 += [S(f"MDSI4_S{i}", "MDSI", M, f"Séance {i} TP", "TP", "TP12", 240, MD, "TP_MECA", mode="UN_PARMI", source=src) for i in (2, 3, 4)]
A([m1[-1], m2[-1], m3[-2]], m4[0], source="Tableur l.119 : bases des modules 1, 2 et 3")
chaine(m4, source=src)

# ---------------------------------------------------------------- MATI
src = "Tableur l.121-128"; M = "MATI Science des matériaux"
b1 = []
for i in range(1, 5):
    ens = "MAREAU_C" if i <= 3 else "CAILLAUD_A"
    b1.append(S(f"MATI_S{2*i-1:02d}", "MATI", M, f"Séance {2*i-1} CM{i}", "CM", "PROMO", 80, ens, "AMPHI", source=src))
    b1.append(S(f"MATI_S{2*i:02d}", "MATI", M, f"Séance {2*i} ED{i}", "ED", "ED", 80, ens, "ED", source=src))
t1 = S("MATI_S09", "MATI", M, "Séance 9 test n°1", "EXAMEN", "PROMO", 60, "MAREAU_C", "EXAMEN", renforts="TIBA_I;TEREKHINA_S;CAILLAUD_A", source=src)
s10 = S("MATI_S10", "MATI", M, "Séance 10 CM essais mécaniques", "CM", "PROMO", 80, "TIBA_I", "AMPHI", source=src)
s11 = S("MATI_S11", "MATI", M, "Séance 11 TP essais mécaniques", "TP", "TP12", 240, "MAREAU_C", "TP_MATERIAUX", source=src)
s12 = S("MATI_S12", "MATI", M, "Séance 12 ED", "ED", "ED", 80, "TIBA_I", "ED", source=src)
s13 = S("MATI_S13", "MATI", M, "Séance 13 CM microscopie et diffraction", "CM", "PROMO", 80, "TIBA_I", "AMPHI", source=src)
s14 = S("MATI_S14", "MATI", M, "Séance 14 ED", "ED", "ED", 80, "TIBA_I", "ED", source=src)
s15 = S("MATI_S15", "MATI", M, "Séance 15 TP caractérisation microstructurale", "TP", "TP12", 240, "TIBA_I", "TP_MATERIAUX", source=src)
t2 = S("MATI_S16", "MATI", M, "Séance 16 test n°2", "EXAMEN", "PROMO", 60, "MAREAU_C", "EXAMEN", renforts="TIBA_I;GUILLAUMAT_L;TEREKHINA_S", source=src)
chaine(b1 + [t1, s10, s11], source=src); chaine([t1, s12, s13, s14, s15, t2], source=src); A(s11, t2, source=src)
b3, ens3 = [], {17: "MAREAU_C", 21: "TEREKHINA_S", 25: "GUILLAUMAT_L", 27: "MAREAU_C"}
e = "MAREAU_C"
for k in range(17, 28):
    e = ens3.get(k, e); t = "CM" if k % 2 == 1 else "ED"
    b3.append(S(f"MATI_S{k}", "MATI", M, f"Séance {k} {t}", t, "PROMO" if t == "CM" else "ED", 80, e,
                "AMPHI" if t == "CM" else "ED", renforts="MAHE_F" if k in (25, 26) else "", source=src))
t3 = S("MATI_S28", "MATI", M, "Séance 28 test n°3", "EXAMEN", "PROMO", 60, "MAREAU_C", "EXAMEN", renforts="TIBA_I;GUILLAUMAT_L;TEREKHINA_S", source=src)
chaine([t2] + b3 + [t3], source=src)

# ---------------------------------------------------------------- SGEI
src = "Tableur l.129-130"; M = "SGEI SHS"
shs = [S(f"SHS_ED{i}", "SGEI", M, f"ED{i}", "ED", "ED", 160 if i <= 5 else 80, "VANHULLE_J", "ED", source=src) for i in range(1, 7)]
shs.append(S("SHS_TEST", "SGEI", M, "Test écrit", "EXAMEN", "PROMO", 60, "VANHULLE_J", "EXAMEN", source=src))
chaine(shs, source=src)

src = "Tableur l.131-135"; M = "SGEI Droit social et SST"
dr = cm_ed("DROIT", "SGEI", M, ["CM"] * 3 + ["ED"] * 3, "DUFRESNE_D", src)
dr.append(S("DROIT_S07", "SGEI", M, "Séance 7 ED4 SST", "ED", "ED", 80, "DUFRESNE_D", "ED", renforts="CARSAT", source=src))
dr += [S(f"DROIT_AUTO{i}", "SGEI", M, f"Autoformation INRS {i}/2", "ED", "ED", 160, "", "ED", source=src,
         remarque="Autoformation : aucun enseignant") for i in (1, 2)]
dr.append(S("DROIT_TEST", "SGEI", M, "Test final droit et SST", "EXAMEN", "PROMO", 60, "DUFRESNE_D", "EXAMEN", source=src))
chaine(dr, source=src)

src = "Tableur l.136-138"
eco = cm_ed("ECO", "SGEI", "SGEI Économie", ["CM"] + ["ED"] * 4 + ["CM"] + ["ED"] * 4, "LENENAON_N", src)
eco.append(S("ECO_TEST", "SGEI", "SGEI Économie", "Test final", "EXAMEN", "PROMO", 60, "LENENAON_N", "EXAMEN", source=src))
chaine(eco, source=src)

src = "Tableur l.139-141"
ges = cm_ed("GEST", "SGEI", "SGEI Gestion", ["CM"] + ["ED"] * 9, "LENENAON_N", src)
ges.append(S("GEST_TEST", "SGEI", "SGEI Gestion", "Test final", "EXAMEN", "PROMO", 60, "LENENAON_N", "EXAMEN", source=src))
chaine(ges, source=src)

# ---------------------------------------------------------------- Langues et APE
F.langues_ape(("Tableur l.142", "Tableur l.143", "Tableur l.144", "Tableur l.145", "Tableur l.146"))

BLOCAGES = [dict(groupe=CLASSE, jour="MAR", creneau=c, date_debut="", date_fin="", motif="Créneau LV2 1A (élèves libres hors de leur langue)")
            for c in ("A1", "A2")]

VOLUMES_REF = {  # onglet « 1er année », lignes 2 à 21
    "MATI Science des matériaux": hm("40h40"), "OREI_A Pilotage flux et TPM": hm("10h20"),
    "OREI_B Concevoir un système de production": hm("10h40"), "COPI_A CAO produits": hm("10h40"),
    "COPI_B Liaisons complètes": hm("17h20"), "COPI_C Transmission de puissance": hm("13h20"),
    "COPI_D Phénomènes de contact": hm("10h40"), "COPI_E Guidages": hm("14h40"),
    "COPI_F Cotation fonctionnelle": hm("8h"), "SGEI SHS": hm("15h40"),
    "SGEI Droit social et SST": hm("15h40"), "SGEI Économie": hm("14h20"), "SGEI Gestion": hm("14h20"),
    "MDSI Mod.1 Mécanique des milieux continus": hm("22h40"), "MDSI Mod.2 Mécanique des structures": hm("26h40"),
    "MDSI Mod.3 Méthode des éléments finis": hm("14h40"), "MDSI Mod.4 Travaux pratiques": hm("14h40"),
    "LV1 Anglais": hm("20h"), "LV2 (une langue)": hm("20h"), "APE": hm("9h"),
}
