# Générateur d'emploi du temps

Logiciel local qui calcule l'emploi du temps de la 1A et de la 2A (GIM, GIE, alternants, LV2…) à partir d'un classeur Excel de données, avec le solveur OR-Tools CP-SAT et une interface Streamlit.

## Démarrage rapide

1. Télécharger le dépôt : bouton vert **Code** puis **Download ZIP** (ou `git clone https://github.com/dazouu/generateur-edt`).
2. Installer Python 3.11 ou plus récent, puis dans le dossier du dépôt : `pip install -r requirements.txt`.
3. Lancer `src/lancer_app.bat` (Windows) ou `sh src/lancer_app.sh` (Mac, Linux). L'application s'ouvre sur http://localhost:8501.

Le mode d'emploi complet est dans [LISEZMOI.md](LISEZMOI.md).

## Contenu

| Élément | Rôle |
| --- | --- |
| `src/` | Code : interface (`app.py`), calcul (`moteur.py`), vérification (`verifier.py`), données des classes et référentiel |
| `donnees_*.xlsx` | Classeurs de données prêts à l'emploi (1A et 2A, S1 et S2) |
| `modele_vide.xlsx` | Modèle à remplir pour une nouvelle année |
| `exemples/` | Emplois du temps déjà générés avec ces données |

## Versions

Chaque nouvelle version du logiciel est enregistrée ici. Chaque commit « Version x.y » correspond à une version ; la liste des changements est dans l'historique des commits.
