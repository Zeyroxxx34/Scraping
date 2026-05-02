from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone

from .configuration import charger_parametres
from .utilitaires_io import lire_csv, ecrire_csv
from .chemins import repertoire_historique, repertoire_staging_run


def _cle_boutique(ligne: dict[str, str]) -> str:
    return f"{ligne.get('id_centre', '')}|{ligne.get('nom_boutique_canonique', '').strip().lower()}"


def detecter_evenements(id_run: str, timestamp_run: str, simulation: bool = False) -> list[dict]:
    parametres = charger_parametres()
    seuil_fermeture = int(parametres.get("evenements", {}).get("seuil_fermeture_runs_manquants", 2))

    staging = repertoire_staging_run(id_run)
    historique = repertoire_historique()

    lignes_actuelles = lire_csv(staging / "boutiques_enrichies.csv")
    lignes_etat = lire_csv(historique / "etat_boutiques.csv")
    evenements_existants = lire_csv(historique / "historique_evenements.csv")

    cles_actuelles = {_cle_boutique(ligne): ligne for ligne in lignes_actuelles}
    etat = {ligne["cle_boutique"]: ligne for ligne in lignes_etat if ligne.get("cle_boutique")}
    evenements: list[dict] = []

    for cle, ligne in cles_actuelles.items():
        if cle not in etat:
            evenements.append(
                {
                    "id_evenement": f"ev_ouverture_{id_run}_{len(evenements) + 1}",
                    "id_run": id_run,
                    "timestamp_evenement": timestamp_run,
                    "type_evenement": "ouverture_probable",
                    "confiance": "moyenne",
                    "id_centre": ligne.get("id_centre", ""),
                    "nom_centre": ligne.get("nom_centre", ""),
                    "nom_boutique_canonique": ligne.get("nom_boutique_canonique", ""),
                    "id_source_preuve": ligne.get("id_source", ""),
                    "regle_appliquee": "nouveau_dans_snapshot",
                }
            )
            etat[cle] = {
                "cle_boutique": cle,
                "id_centre": ligne.get("id_centre", ""),
                "nom_centre": ligne.get("nom_centre", ""),
                "nom_boutique_canonique": ligne.get("nom_boutique_canonique", ""),
                "premier_run_vu": id_run,
                "dernier_run_vu": id_run,
                "compteur_manquant": "0",
                "dernier_id_source": ligne.get("id_source", ""),
            }
        else:
            etat[cle]["dernier_run_vu"] = id_run
            etat[cle]["compteur_manquant"] = "0"
            etat[cle]["dernier_id_source"] = ligne.get("id_source", "")

    for cle, ligne in etat.items():
        if cle in cles_actuelles:
            continue
        compteur_manquant = int(ligne.get("compteur_manquant", "0")) + 1
        ligne["compteur_manquant"] = str(compteur_manquant)
        if compteur_manquant >= seuil_fermeture:
            evenements.append(
                {
                    "id_evenement": f"ev_fermeture_{id_run}_{len(evenements) + 1}",
                    "id_run": id_run,
                    "timestamp_evenement": timestamp_run,
                    "type_evenement": "fermeture_probable",
                    "confiance": "moyenne",
                    "id_centre": ligne.get("id_centre", ""),
                    "nom_centre": ligne.get("nom_centre", ""),
                    "nom_boutique_canonique": ligne.get("nom_boutique_canonique", ""),
                    "id_source_preuve": ligne.get("dernier_id_source", ""),
                    "regle_appliquee": f"manquant_{compteur_manquant}_runs",
                }
            )
            ligne["compteur_manquant"] = "0"

    lignes_snapshot = []
    for ligne in lignes_actuelles:
        lignes_snapshot.append(
            {
                "id_run": id_run,
                "snapshot_a": datetime.now(timezone.utc).isoformat(),
                "id_centre": ligne.get("id_centre", ""),
                "nom_centre": ligne.get("nom_centre", ""),
                "nom_boutique_canonique": ligne.get("nom_boutique_canonique", ""),
                "categorie_finale": ligne.get("categorie_finale", ""),
                "id_source": ligne.get("id_source", ""),
            }
        )

    if not simulation:
        ecrire_csv(
            staging / "evenements_run_actuel.csv",
            evenements,
            noms_champs=[
                "id_evenement",
                "id_run",
                "timestamp_evenement",
                "type_evenement",
                "confiance",
                "id_centre",
                "nom_centre",
                "nom_boutique_canonique",
                "id_source_preuve",
                "regle_appliquee",
            ],
        )
        ecrire_csv(
            historique / "etat_boutiques.csv",
            list(etat.values()),
            noms_champs=[
                "cle_boutique",
                "id_centre",
                "nom_centre",
                "nom_boutique_canonique",
                "premier_run_vu",
                "dernier_run_vu",
                "compteur_manquant",
                "dernier_id_source",
            ],
        )
        evenements_fusionnes = evenements_existants + evenements
        ecrire_csv(
            historique / "historique_evenements.csv",
            evenements_fusionnes,
            noms_champs=[
                "id_evenement",
                "id_run",
                "timestamp_evenement",
                "type_evenement",
                "confiance",
                "id_centre",
                "nom_centre",
                "nom_boutique_canonique",
                "id_source_preuve",
                "regle_appliquee",
            ],
        )
        ecrire_csv(
            historique / f"snapshot_{id_run}.csv",
            lignes_snapshot,
            noms_champs=[
                "id_run",
                "snapshot_a",
                "id_centre",
                "nom_centre",
                "nom_boutique_canonique",
                "categorie_finale",
                "id_source",
            ],
        )

    return evenements
