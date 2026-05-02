# Atelier Collecte de Données - Pipeline de Scraping

Ce projet fournit une implémentation complète d'un pipeline Python pour collecter des pages de centres commerciaux, extraire les informations sur les magasins, normaliser et classifier les enseignes, détecter les ouvertures et fermetures, puis exporter les résultats dans des fichiers CSV.

## Objectifs

-   Créer une base de données exploitable des centres commerciaux et de leurs magasins.
-   Classifier les magasins par secteur d'activité (mode, restauration, services, etc.).
-   Historiser les ouvertures et fermetures de magasins.
-   Conserver les pages sources pour l'auditabilité.
-   Mettre en place un pipeline modulaire avec des scripts séparés et des données intermédiaires persistantes.
-   Intégrer des contrôles de qualité automatiques avec des rapports de succès/échec.

## Structure du Projet

-   `configuration/`: Fichiers de configuration centraux (sites, règles, mappages).
-   `donnees/brutes/`: Données brutes collectées (HTML et métadonnées).
-   `donnees/staging/`: Données intermédiaires, parsées et enrichies.
-   `donnees/finales/`: Fichiers CSV finaux générés pour chaque exécution.
-   `donnees/historique/`: Snapshots, état historique et événements cumulés.
-   `scripts/`: Scripts pour chaque étape du pipeline (01 à 06) et un orchestrateur global.
-   `src/pipeline/`: Logique métier et technique du pipeline.
-   `tests/`: Tests fonctionnels sur des échantillons de données.

## Installation

1.  **Créez un environnement virtuel** :
    ```bash
    python -m venv .venv
    ```
2.  **Activez l'environnement** :
    -   Windows :
        ```bash
        .venv\Scripts\activate
        ```
    -   macOS/Linux :
        ```bash
        source .venv/bin/activate
        ```
3.  **Installez les dépendances** :
    ```bash
    pip install -r requirements.txt
    ```

## Exécution

### Exécution Complète

Pour lancer le pipeline complet en une seule commande :
```bash
python scripts/07_lancer_pipeline.py --id-run <ID_RUN>
```
Si vous ne fournissez pas d'identifiant de run, un identifiant basé sur la date et l'heure actuelles sera généré.

### Exécution par Étape

Vous pouvez également exécuter chaque étape du pipeline individuellement :
```bash
python scripts/01_collecter_brut.py --id-run <ID_RUN>
python scripts/02_analyser.py --id-run <ID_RUN>
python scripts/03_normaliser_classifier.py --id-run <ID_RUN>
python scripts/04_detecter_evenements.py --id-run <ID_RUN>
python scripts/05_exporter_csv.py --id-run <ID_RUN>
python scripts/06_rapport_qualite.py --id-run <ID_RUN>
```

## Paramètres de Ligne de Commande

-   `--id-run`: Un identifiant unique pour l'exécution. Obligatoire si vous exécutez les étapes séparément.
-   `--ids-sites`: Un filtre optionnel pour ne traiter que certains centres commerciaux (identifiants séparés par des virgules).
-   `--simulation`: Si ce drapeau est présent, le pipeline s'exécutera sans écrire de fichiers de sortie.

## Données de Sortie

Les fichiers de sortie sont générés dans le répertoire `donnees/finales/<id_run>/` :

-   `centres.csv`: Informations sur les centres commerciaux.
-   `magasins.csv`: Données sur les magasins.
-   `evenements_ouverture_fermeture.csv`: Journal des ouvertures et fermetures.
-   `sources_pages.csv`: Métadonnées sur les pages collectées.
-   `rapport_qualite.csv`: Rapport détaillé des contrôles de qualité.
-   `resume_qualite.json`: Résumé du rapport de qualité.

## Tests

Pour lancer les tests fonctionnels :
```bash
pytest -q
```
