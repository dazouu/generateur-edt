"""Interface locale du générateur d'emploi du temps.
Lancement : streamlit run app.py   (puis ouvrir http://localhost:8501)"""
import io, sys, tempfile, contextlib
from datetime import date, datetime
from pathlib import Path
import pandas as pd
import streamlit as st
from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).parent))
import moteur, verifier, mesures

st.set_page_config(page_title="Générateur d'emploi du temps", layout="wide")
st.title("Générateur d'emploi du temps")
st.caption("ENSAM Angers · le calcul tourne sur ce poste, aucune donnée n'est envoyée ailleurs.")

TMP = Path(tempfile.gettempdir()) / "edt_app"; TMP.mkdir(exist_ok=True)
DOSSIER = Path(__file__).parent.parent  # dossier edt/ : classeurs déjà préparés

def feuille(path, nom):
    wb = load_workbook(path, data_only=True)
    if nom not in wb.sheetnames: return pd.DataFrame()
    r = list(wb[nom].iter_rows(values_only=True))
    return pd.DataFrame([x for x in r[1:] if any(v not in (None, "") for v in x)], columns=r[0]) if r else pd.DataFrame()

def ecrire_feuille(path, nom, df):
    wb = load_workbook(path); ws = wb[nom]
    ws.delete_rows(2, ws.max_row)
    for row in df.itertuples(index=False):
        ws.append([None if (isinstance(v, float) and pd.isna(v)) else (v.to_pydatetime() if isinstance(v, pd.Timestamp) else v) for v in row])
    wb.save(path)

# ------------------------------------------------------------------ 1. données
st.header("1. Données")
c1, c2 = st.columns(2)
with c1:
    fichier = st.file_uploader("Classeur de données (format du modèle)", type="xlsx")
with c2:
    prepares = sorted(p.name for p in DOSSIER.glob("donnees_*.xlsx"))
    choix = st.selectbox("…ou un classeur déjà préparé", ["(aucun)"] + prepares)

src = None
if fichier:
    src = TMP / fichier.name; src.write_bytes(fichier.getvalue())
elif choix != "(aucun)":
    src = DOSSIER / choix
if not src:
    st.info("Chargez un classeur pour commencer. Le fichier modele_vide.xlsx explique chaque onglet.")
    st.stop()

travail = TMP / f"travail_{Path(src).name}"
if st.session_state.get("source") != str(src):
    travail.write_bytes(Path(src).read_bytes()); st.session_state["source"] = str(src)
    st.session_state.pop("resultat", None)

seances, groupes = feuille(travail, "Seances"), feuille(travail, "Groupes")
params = feuille(travail, "Parametres")
P = dict(zip(params["parametre"], params["valeur"]))
m1, m2, m3, m4 = st.columns(4)
m1.metric("Semestre", P.get("semestre_calcule", "?"))
m2.metric("Classes", str(P.get("classes_calculees", "?")))
m3.metric("Séances décrites", len(seances))
m4.metric("Groupes ED", int((groupes["type"] == "ED").sum()) if len(groupes) else 0)

# ------------------------------------------------------------------ 2. paramètres
st.header("2. Paramètres du calcul")
with st.form("parametres"):
    a, b = st.columns(2)
    with a:
        sem = st.selectbox("Semestre calculé", ["S1", "S2"], index=0 if P.get("semestre_calcule") == "S1" else 1)
        regles = feuille(travail, "Regles_souples")
        cap_def = int(regles.set_index("regle").get("valeur", pd.Series()).get("MAX_CRENEAUX_SEMAINE_GROUPE", 22) or 22) if len(regles) else 22
        cap = st.slider("Plafond de créneaux de 1h20 par semaine pour un élève", 12, 28, cap_def)
        duree = st.slider("Temps d'optimisation par étape (minutes)", 1, 15, 5,
                          help="Le calcul se fait en 3 étapes : trouver un emploi du temps valable, équilibrer les semaines, supprimer les trous. Ce temps s'applique aux deux dernières.")
        optim_trous = st.checkbox("Supprimer les trous dans les journées (étape 3)", value=True)
        rg = regles.set_index("regle") if len(regles) else pd.DataFrame(columns=["valeur", "poids"])
        def poids(nom, d):
            try: return int(float(rg.loc[nom, "poids"]))
            except Exception: return d
        c1, c2, c3 = st.columns(3)
        p_sem = c1.number_input("Poids équilibre des semaines", 0, 50, poids("EQUILIBRE_SEMAINES", 2))
        p_trou = c2.number_input("Poids d'un trou", 0, 50, poids("TROU_ISOLE", 3))
        p_jour = c3.number_input("Poids d'un créneau au-delà de 5 par jour", 0, 50, poids("MAX_CRENEAUX_JOUR_GROUPE", 10))
    with b:
        st.markdown("**Périodes en entreprise des alternants**")
        per = feuille(travail, "Periodes_alternants")
        if per.empty: per = pd.DataFrame(columns=["groupe", "date_debut", "date_fin", "lieu"])
        for c in ("date_debut", "date_fin"): per[c] = pd.to_datetime(per[c]).dt.date
        per = st.data_editor(per, num_rows="dynamic", width="stretch",
                             column_config={"lieu": st.column_config.SelectboxColumn(options=["ENTREPRISE", "ECOLE"]),
                                            "date_debut": st.column_config.DateColumn(), "date_fin": st.column_config.DateColumn()})
    st.markdown("**Indisponibilités et préférences des enseignants** (INDISPONIBLE = jamais, PREFERE / EVITE = souhait)")
    dispo = feuille(travail, "Disponibilites")
    if dispo.empty: dispo = pd.DataFrame(columns=["enseignant", "jour", "creneau", "date_debut", "date_fin", "nature", "motif"])
    ens = feuille(travail, "Enseignants")
    dispo = st.data_editor(dispo, num_rows="dynamic", width="stretch", column_config={
        "enseignant": st.column_config.SelectboxColumn(options=sorted(ens["id"]) if len(ens) else []),
        "jour": st.column_config.SelectboxColumn(options=["", "LUN", "MAR", "MER", "JEU", "VEN"]),
        "creneau": st.column_config.SelectboxColumn(options=["", "M1", "M2", "M3", "A1", "A2", "A3", "A4"]),
        "nature": st.column_config.SelectboxColumn(options=["INDISPONIBLE", "PREFERE", "EVITE"])})
    st.markdown("**Emplois du temps déjà calculés à respecter** (ex. la 1A quand on calcule la 2A : leurs profs et salles sont considérés occupés)")
    d1, d2 = st.columns(2)
    deja_d = d1.file_uploader("Classeur de données correspondant", type="xlsx", key="dd")
    deja_e = d2.file_uploader("Emploi du temps correspondant", type="xlsx", key="de")
    lancer = st.form_submit_button("Générer l'emploi du temps", type="primary")

if lancer:
    params.loc[params["parametre"] == "semestre_calcule", "valeur"] = sem
    ecrire_feuille(travail, "Parametres", params)
    if len(regles):
        if "MAX_CRENEAUX_SEMAINE_GROUPE" in set(regles["regle"]):
            regles.loc[regles["regle"] == "MAX_CRENEAUX_SEMAINE_GROUPE", "valeur"] = cap
        else:
            regles.loc[len(regles)] = ["MAX_CRENEAUX_SEMAINE_GROUPE", cap, "", "Plafond strict par semaine"]
        for nom, v in (("EQUILIBRE_SEMAINES", p_sem), ("TROU_ISOLE", p_trou), ("MAX_CRENEAUX_JOUR_GROUPE", p_jour)):
            if nom in set(regles["regle"]): regles.loc[regles["regle"] == nom, "poids"] = v
            else: regles.loc[len(regles)] = [nom, 5 if nom == "MAX_CRENEAUX_JOUR_GROUPE" else "", v, ""]
        ecrire_feuille(travail, "Regles_souples", regles)
    ecrire_feuille(travail, "Periodes_alternants", per.dropna(how="all"))
    ecrire_feuille(travail, "Disponibilites", dispo.dropna(how="all"))
    deja = []
    if deja_d and deja_e:
        pd_, pe_ = TMP / f"deja_d_{deja_d.name}", TMP / f"deja_e_{deja_e.name}"
        pd_.write_bytes(deja_d.getvalue()); pe_.write_bytes(deja_e.getvalue()); deja = [(str(pd_), str(pe_))]
    sortie = TMP / f"edt_{Path(src).stem.replace('donnees_', '')}.xlsx"
    journal = io.StringIO()
    with st.spinner(f"Calcul en cours (jusqu'à environ {2 * duree + 3} min)…"), contextlib.redirect_stdout(journal):
        try:
            code = moteur.main(str(travail), str(sortie), duree * 60, deja, optim_trous)
        except SystemExit as e:
            code = str(e)
    if code == 0:
        verif = io.StringIO()
        with contextlib.redirect_stdout(verif):
            verifier.main(str(travail), str(sortie), deja)
            print("\nQualité (moyenne par ED) :")
            mesures.afficher(mesures.mesurer(str(travail), str(sortie)))
        st.session_state["resultat"] = dict(fichier=str(sortie), journal=journal.getvalue(), verif=verif.getvalue())
    else:
        st.session_state.pop("resultat", None)
        st.error("Aucun emploi du temps trouvé.\n\n" + journal.getvalue() + (f"\n{code}" if isinstance(code, str) else "")
                 + "\n\nPistes : allonger le temps de calcul, relever le plafond hebdomadaire, ou assouplir une contrainte (antériorité, créneau imposé, indisponibilité).")

# ------------------------------------------------------------------ 3. résultat
R = st.session_state.get("resultat")
if R:
    st.header("3. Résultat")
    st.success(R["journal"].strip().replace("\n", "  \n"))
    with st.expander("Vérification indépendante", expanded=True):
        st.code(R["verif"])
    st.download_button("Télécharger l'emploi du temps (Excel)", Path(R["fichier"]).read_bytes(),
                       file_name=Path(R["fichier"]).name,
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    L = feuille(R["fichier"], "Liste")
    L["date"] = pd.to_datetime(L["date"]).dt.date
    els = groupes.set_index("id")["elements"].fillna("").to_dict()
    eds = sorted(groupes.loc[groupes["type"] == "ED", "id"])
    vue = st.radio("Vue", ["Semaine par groupe", "Enseignant", "Liste complète"], horizontal=True)
    ORDRE = ["M1", "M2", "M3", "A1", "A2", "A3", "A4"]
    COUL = {"CM": "#DDEBF7", "ED": "#E2EFDA", "TP": "#FCE4D6", "EXAMEN": "#F8CBAD"}
    def grille(df, titre_case):
        sems = sorted(L["semaine"].unique())
        w = st.select_slider("Semaine", options=sems, value=sems[0])
        jours = sorted(L.loc[L["semaine"] == w, "date"].unique())
        h = ["<table style='border-collapse:collapse;width:100%;font-size:13px'><tr><th></th>"]
        h += [f"<th style='border:1px solid #ccc;padding:4px'>{d.strftime('%a %d/%m')}</th>" for d in jours] + ["</tr>"]
        sel = df[df["semaine"] == w]
        for cr in ORDRE:
            h.append(f"<tr><td style='border:1px solid #ccc;padding:4px'><b>{cr}</b></td>")
            for d in jours:
                garde = [r_d == d and ORDRE.index(c.split('-')[0]) <= ORDRE.index(cr) <= ORDRE.index(c.split('-')[-1])
                         for r_d, c in zip(sel["date"], sel["creneaux"])]
                cases = sel[garde] if garde else sel
                txt = "<br>".join(titre_case(r) for _, r in cases.iterrows())
                coul = COUL.get(cases.iloc[0]["type"], "#fff") if len(cases) else "#fff"
                h.append(f"<td style='border:1px solid #ccc;padding:4px;vertical-align:top;background:{coul}'>{txt}</td>")
            h.append("</tr>")
        st.markdown("".join(h) + "</table>", unsafe_allow_html=True)
        st.caption("Bleu : CM · vert : ED · orange : TP · rouge : examen")
    if vue == "Semaine par groupe":
        g = st.selectbox("Groupe ED", eds)
        e0 = set(str(els[g]).split(";"))
        df = L[L["eleves"].fillna("").map(lambda x: bool(e0 & set(x.split(";"))))] if "eleves" in L else \
             L[L["groupe"].map(lambda x: bool(e0 & set(str(els.get(x, "")).split(";"))))]
        grille(df, lambda r: f"<b>{r['module']}</b><br>{r['libelle']} · {r['debut']}-{r['fin']}"
                             + ("" if r["groupe"] in (g, g.split('_')[0]) else f" ({r['groupe'].split('_')[-1]})"))
    elif vue == "Enseignant":
        tous = sorted({t for x in L["enseignants"].fillna("") for t in x.split(";") if t})
        t = st.selectbox("Enseignant", tous)
        df = L[L["enseignants"].fillna("").str.split(";").apply(lambda x: t in x)]
        st.caption(f"{len(df)} séances, dont celles où {t} fait partie d'une équipe (« un parmi plusieurs »).")
        grille(df, lambda r: f"<b>{r['groupe']}</b><br>{r['module']} · {r['libelle']}")
    else:
        st.dataframe(L, width="stretch", hide_index=True)
