"""Données de référence communes à toutes les classes : grille horaire, calendrier,
salles, enseignants connus. Ces tables alimentent le modèle Excel."""
from datetime import date, timedelta

ANNEE = "2027-2028"

# --- Grille horaire -------------------------------------------------------
# (jour, créneau, début, fin, demi-journée, position dans la demi-journée)
_MATIN = [("M1", "07:45", "09:05"), ("M2", "09:10", "10:30"), ("M3", "10:45", "12:05")]
_APREM = [("A1", "13:30", "14:50"), ("A2", "14:55", "16:15"), ("A3", "16:30", "17:50")]
_APREM_MARDI = [("A1", "13:10", "14:30"), ("A2", "14:30", "15:50"),
                ("A3", "15:55", "17:15"), ("A4", "17:30", "18:50")]
JOURS = ["LUN", "MAR", "MER", "JEU", "VEN"]

def creneaux():
    out = []
    for j in JOURS:
        for i, (c, d, f) in enumerate(_MATIN, 1):
            out.append(dict(jour=j, creneau=c, debut=d, fin=f, demi_journee="MATIN", ordre=i))
        if j == "JEU":
            continue  # jeudi après-midi libre
        for i, (c, d, f) in enumerate(_APREM_MARDI if j == "MAR" else _APREM, 1):
            out.append(dict(jour=j, creneau=c, debut=d, fin=f, demi_journee="APREM", ordre=i))
    return out

# --- Calendrier 2027-2028 (onglet « Calendrier » du classeur source) -------
PERIODES_SANS_COURS = [
    (date(2027, 10, 25), date(2027, 10, 29), "VACANCES", "Toussaint"),
    (date(2027, 11, 1), date(2027, 11, 1), "FERIE", "Toussaint"),
    (date(2027, 11, 11), date(2027, 11, 11), "FERIE", "Armistice"),
    (date(2027, 12, 18), date(2028, 1, 3), "VACANCES", "Noël"),
    (date(2028, 1, 17), date(2028, 1, 21), "SKZ", "Semaine SKZ (inter-semestre)"),
    (date(2028, 2, 7), date(2028, 2, 11), "VACANCES", "Hiver"),
    (date(2028, 4, 10), date(2028, 4, 14), "VACANCES", "Printemps"),
    (date(2028, 4, 17), date(2028, 4, 17), "FERIE", "Lundi de Pâques"),
    (date(2028, 5, 1), date(2028, 5, 1), "FERIE", "Fête du travail"),
    (date(2028, 5, 8), date(2028, 5, 8), "FERIE", "Victoire 1945"),
    (date(2028, 5, 25), date(2028, 5, 25), "FERIE", "Ascension"),
    (date(2028, 6, 5), date(2028, 6, 30), "FIN_COURS", "Arrêt des cours"),
]
SEMESTRES = [  # id, libellé, début, fin
    ("S1", "Semestre GIM (septembre - janvier)", date(2027, 9, 1), date(2028, 1, 14)),
    ("S2", "Semestre GIE (janvier - juin)", date(2028, 1, 24), date(2028, 6, 4)),
]

def calendrier():
    out, d = [], date(2027, 9, 1)
    while d <= date(2028, 6, 30):
        sem = next((s for s, _, a, b in SEMESTRES if a <= d <= b), "")
        if d.weekday() >= 5:
            typ, motif = "WEEKEND", ""
        else:
            hit = next(((t, m) for a, b, t, m in PERIODES_SANS_COURS if a <= d <= b), None)
            if hit:
                typ, motif = hit
            elif d.weekday() == 3:
                typ, motif = "MATIN_SEUL", "Jeudi après-midi libre"
            else:
                typ, motif = "COURS", ""
        iso = d.isocalendar()
        out.append(dict(date=d, jour=["LUN", "MAR", "MER", "JEU", "VEN", "SAM", "DIM"][d.weekday()],
                        semaine_iso=iso[1], semestre=sem, type_jour=typ, motif=motif))
        d += timedelta(days=1)
    return out

# --- Salles (onglet « Salles disponibles ») ---------------------------------
# types : AMPHI, EXAMEN, ED, INFO, puis types d'atelier ou de labo.
SALLES = [
    ("AM1", "AMPHI;EXAMEN", "Amphi"), ("AM2", "AMPHI;EXAMEN", "Amphi"), ("R242", "AMPHI;EXAMEN", "Amphi"),
    ("R152", "ED", "Salle comodale"), ("R153", "ED", ""), ("S208", "ED", ""), ("S209", "ED", ""),
    ("S304", "ED", ""), ("S309", "ED", ""), ("R046", "ED", ""), ("R058", "ED", ""), ("R060", "ED", ""),
    ("R121", "ED", ""), ("R131", "ED", ""), ("R149", "ED", ""), ("R150", "ED", ""), ("R151", "ED", ""),
    ("R052", "ED;TP_DIVERS", ""),
    ("R203", "INFO", "Salle info"), ("R243", "INFO", "Salle info"), ("R244", "INFO", "Salle info"),
    ("S214", "INFO", "Salle info"), ("S305", "INFO", "Salle info"), ("S306_BYOD", "INFO", "Salle info"),
    ("R125", "INFO", "Salle info (TP)"),
    ("SALLE_LABO_MATERIAUX", "TP_MATERIAUX", ""), ("Salle_Projet", "PROJET", "APE, 1 groupe"),
    ("Atelier_COMPOSITES_1", "TP_COMPOSITES", ""), ("Atelier_DEPL_1", "TP_DEPL", ""),
    ("Atelier_DEPL_2", "TP_DEPL", ""), ("Atelier_Fonderie", "TP_FONDERIE", ""),
    ("Atelier_SOUDAGE", "TP_SOUDAGE", ""), ("Atelier_Usinage_1", "TP_USINAGE", ""),
    ("Atelier_Usinage_2", "TP_USINAGE", ""), ("M030", "TP_USINAGE;TP_METROLOGIE", "Usinage (12)"),
    ("Labo_Courants_Forts_1", "TP_ELEC", ""), ("Labo_DYNA", "TP_DYNA", ""),
    ("LABO_DYNA_SALLEINFO", "TP_DYNA", ""), ("Labo_essai", "TP_ESSAI", ""),
    ("Labo_Genie_Civil", "TP_GC", ""), ("Labo_Matériaux_HALLE_TECHNOLOGIQUE", "TP_MATERIAUX", ""),
    ("Labo_MECA", "TP_MECA", ""), ("Labo_MFLU", "TP_MFLU", ""), ("Labo_MFLU_SOUFFLERIE", "TP_MFLU", ""),
    ("Labo_transferts_thermiques", "TP_THERMIQUE", ""), ("M024_Méca_Fl", "TP_MFLU", "Signalée « inondée »"),
    ("M026_Métrologie", "TP_METROLOGIE", ""), ("M038_ARDUINO", "TP_INSTRUMENTATION", "Arduino"),
    ("M050_CND", "TP_CND", ""), ("M052", "TP_USINAGE", ""), ("M064_FONDERIE", "TP_FONDERIE", ""),
    ("M104_Fonderie_12", "TP_FONDERIE", ""), ("R050_FABRICATION_ADDITIVE", "TP_FAB_ADD", ""),
    ("IUT_GEII", "EXTERNE", "Salle IUT, non utilisée par défaut"),
]
SALLES_EXCLUES = {"M040_AIP_PRIMECA_INFO_NE_PAS_UTILISER", "M041_AIP_PRIMECA_INFO_NE_PAS_UTILISER"}

# --- Enseignants -------------------------------------------------------------
ENSEIGNANTS = {
    "KREMER_A": ("Arnaud Kremer", "PERMANENT"), "GERMAIN_G": ("Guénaël Germain", "PERMANENT"),
    "ARTOZOUL_J": ("J. Artozoul", "PERMANENT"), "GARINEAUD_C": ("Christophe Garineaud", "PERMANENT"),
    "MAHE_F": ("François Mahé", "PERMANENT"), "HAMDANI_F": ("Fatima Hamdani", "PERMANENT"),
    "PICHEREAU_B": ("Benoît Pichereau", "PERMANENT"), "IBRAHIM_M": ("Mohamed Ibrahim", "PERMANENT"),
    "BALLESIO_S": ("Sébastien Ballésio", "PERMANENT"),
    "ELAREM_S": ("Saber El Arem", "PERMANENT"), "LANTIERI_P": ("Pascal Lantieri", "PERMANENT"),
    "BELLANGER_F": ("Fabien Bellanger", "PERMANENT"), "DUBAND_F": ("Frédéric Duband", "PERMANENT"),
    "PIRON_V": ("Vianney Piron", "PERMANENT"), "MOJALLIZADEH_M": ("Mohammad-Rasool Mojallizadeh", "PERMANENT"),
    "ELBAROUDI_A": ("Adil El Baroudi", "PERMANENT"), "CHAMPMARTIN_S": ("S. Champmartin", "PERMANENT"),
    "BERINGHIER_M": ("M. Beringhier", "PERMANENT"), "LEPOMMELLEC_JY": ("J-Y. Le Pommellec", "PERMANENT"),
    "MOUSSALLEM_R": ("Rita Moussallem", "PERMANENT"), "HADDAD_A": ("Adel Haddad", "PERMANENT"),
    "GUILLAUMAT_L": ("Laurent Guillaumat", "PERMANENT"), "TEREKHINA_S": ("Svetlana Terekhina", "PERMANENT"),
    "CAILLAULT_T": ("Thomas Caillault", "DOCTORANT"), "LARGENTON_F": ("Flavie Largenton", "DOCTORANT"),
    "AYED_Y": ("Y. Ayed", "PERMANENT"), "LAVISSE_B": ("B. Lavisse", "PERMANENT"),
    "BATY_JM": ("Jean-Marc Baty", "PERMANENT"), "DOCTORANT_USINAGE": ("Doctorant usinage (à nommer)", "DOCTORANT"),
    "BENSAADA_M": ("Mariem Ben Saada", "PERMANENT"), "JUBERT_P": ("Pascal Jubert", "PERMANENT"),
    "LENENAON_N": ("Nadine Le Nénaon", "PERMANENT"),
    "BAXTER": ("M. Baxter", "LANGUES"), "PERKINS": ("Mme Perkins", "LANGUES"), "LEITCH": ("M. Leitch", "LANGUES"),
    "ASTAGNEAU": ("M. Astagneau", "LANGUES"), "MORALES": ("M. Morales", "LANGUES"),
    "SIMON": ("M. Simon", "LANGUES"), "DUGATS": ("M. Dugats", "EXTERIEUR"), "GARANGER": ("M. Garanger", "EXTERIEUR"),
    "EQUIPE_APE": ("Équipe APE (7 intervenants, à nommer)", "EXTERIEUR"),
    "MAREAU_C": ("Charles Mareau", "PERMANENT"), "CAILLAUD_A": ("Aude Caillaud", "PERMANENT"),
    "TIBA_I": ("Idriss Tiba", "PERMANENT"), "VANHULLE_J": ("Juliette Vanhulle", "PERMANENT"),
    "DUFRESNE_D": ("Daniel Dufresne", "PERMANENT"), "CARSAT": ("Intervenant CARSAT", "EXTERIEUR"),
    "MOREL_A": ("Anne Morel", "PERMANENT"), "GRAMPEIX_G": ("Guillaume Grampeix", "PERMANENT"),
    "MOREL_F": ("Franck Morel", "PERMANENT"), "MALDONADO_M": ("Marc Maldonado", "PERMANENT"),
    "EQUIPE_COPI": ("Équipe COPI (COPI_F, à nommer)", "PERMANENT"),
}
