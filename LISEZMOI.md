# Générateur d'emploi du temps : installation et utilisation

Tout tourne sur votre ordinateur. Aucune donnée n'est envoyée sur Internet.

## Installation (une seule fois)

1. Installer Python 3.11 ou plus récent depuis python.org. Sous Windows, cocher « Add Python to PATH ».
2. Ouvrir un terminal dans le dossier `edt`, puis taper :

```
pip install -r requirements.txt
```

## Lancer l'application

- Windows : double-cliquer sur `src/lancer_app.bat`.
- Mac ou Linux : `sh src/lancer_app.sh`.

Le navigateur s'ouvre sur http://localhost:8501. Sinon, ouvrir cette adresse à la main.

## Utilisation

1. **Données :** choisir un classeur déjà préparé (`donnees_1A_S1.xlsx`…) ou en charger un rempli à partir de `modele_vide.xlsx`.
2. **Paramètres :**
   - semestre ;
   - plafond de créneaux par semaine ;
   - temps d'optimisation et poids des objectifs (équilibre des semaines, trous, journées trop chargées) ;
   - périodes en entreprise des alternants ;
   - indisponibilités et préférences des enseignants ;
   - pour la 2A, emploi du temps de la 1A déjà calculé, pour que les profs et les salles partagés ne soient jamais pris deux fois.
3. **Générer :** le calcul se fait en trois étapes :
   1. trouver un emploi du temps valable (1 à 2 minutes) ;
   2. équilibrer la charge des semaines, au prorata des créneaux disponibles (vacances, fériés, périodes en entreprise) ;
   3. semaines figées, ranger les cours dans les journées pour supprimer les trous.

   Comptez de 10 à 15 minutes avec les réglages par défaut. Une vérification indépendante s'affiche ensuite (conflits, antériorités, calendrier), avec les indicateurs de qualité : trous par élève, écart entre semaines. En ligne de commande, `python src/mesures.py donnees.xlsx edt.xlsx` donne ces indicateurs.
4. **Résultat :** grilles par semaine et par groupe ED ou par enseignant, liste complète, et téléchargement Excel.

## Ordre conseillé pour une année complète

1. 1A, semestre S1, puis 1A, semestre S2.
2. 2A, semestre S1, en ajoutant le classeur et l'emploi du temps de la 1A S1 comme « déjà calculés ». Puis la même chose pour le S2.

## Régénérer les classeurs de données à partir des scripts

```
cd src
python construire_classeurs.py ..
```

Les séances de chaque classe sont décrites dans `donnees_gim1.py`, `donnees_gie1.py`, `donnees_gim2.py` et `donnees_gie2.py`. Le calendrier, la grille horaire, les salles et les enseignants sont dans `referentiel.py`.

## Contenu du dossier `src`

| Fichier | Rôle |
| --- | --- |
| app.py | Interface |
| moteur.py | Calcul (solveur OR-Tools CP-SAT) |
| verifier.py | Contrôle indépendant d'un résultat |
| construire_classeurs.py | Fabrique les classeurs de données et le modèle vide |

## Limites connues

- Les salles sont comptées par type, pas attribuées une à une.
- Les séances assurées par « un enseignant parmi plusieurs » ne bloquent pas l'agenda de ces enseignants.
- La 3A, l'IGDC et les remises à niveau ne sont pas encore décrites.
- La promo d'entrants de 1A est fictive.
