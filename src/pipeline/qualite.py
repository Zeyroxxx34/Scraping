from __future__ import annotations

import json
from datetime import datetime

from .configuration import charger_regles_categories
from .utilitaires_io import lire_csv, ecrire_csv
from .chemins import repertoire_final_run


def _est_datetime_iso(valeur: str) -> bool:
    try:
        datetime.fromisoformat(valeur.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def executer_controles_qualite(id_run: str, timestamp_run: str, simulation: bool = False) -> tuple[list[dict], dict]:
    dir_final = repertoire_final_run(id_run)
    centres = lire_csv(dir_final / "centres.csv")
    magasins = lire_csv(dir_final / "magasins.csv")
    evenements = lire_csv(dir_final / "evenements_ouverture_fermeture.csv")
    sources = lire_csv(dir_final / "sources_pages.csv")

    regles = charger_regles_categories()
    categories_autorisees = set(regles.get("categories_finales_autorisees", []))

    controles: list[dict] = []

    cles_magasins_uniques = {
        f"{ligne.get('id_centre', '')}|{ligne.get('nom_boutique_canonique', '').strip().lower()}"
        for ligne in magasins
        if ligne.get("id_centre") and ligne.get("nom_boutique_canonique")
    }
    controles.append(
        {
            "id_run": id_run,
            "nom_controle": "unicite_cle_magasin",
            "statut": "REUSSI" if len(cles_magasins_uniques) == len(magasins) else "ECHOUE",
            "details": f"uniques={len(cles_magasins_uniques)} total={len(magasins)}",
        }
    )

    nuls_critiques = 0
    for ligne in magasins:
        if not ligne.get("id_centre") or not ligne.get("nom_boutique_canonique"):
            nuls_critiques += 1
    controles.append(
        {
            "id_run": id_run,
            "nom_controle": "nuls_critiques_magasins",
            "statut": "REUSSI" if nuls_critiques == 0 else "ECHOUE",
            "details": f"lignes_nuls_critiques={nuls_critiques}",
        }
    )

    categories_invalides = 0
    for ligne in magasins:
        if ligne.get("categorie_finale", "") not in categories_autorisees:
            categories_invalides += 1
    controles.append(
        {
            "id_run": id_run,
            "nom_controle": "categories_autorisees",
            "statut": "REUSSI" if categories_invalides == 0 else "ECHOUE",
            "details": f"lignes_categories_invalides={categories_invalides}",
        }
    )

    timestamps_evenements_invalides = 0
    for ligne in evenements:
        if not _est_datetime_iso(ligne.get("timestamp_evenement", "")):
            timestamps_evenements_invalides += 1
    controles.append(
        {
            "id_run": id_run,
            "nom_controle": "format_timestamp_evenement",
            "statut": "REUSSI" if timestamps_evenements_invalides == 0 else "ECHOUE",
            "details": f"lignes_timestamp_evenement_invalides={timestamps_evenements_invalides}",
        }
    )

    ratio_succes_source = 0.0
    if sources:
        compte_succes = sum(1 for ligne in sources if ligne.get("succes") == "True")
        ratio_succes_source = round(compte_succes / len(sources), 4)
    controles.append(
        {
            "id_run": id_run,
            "nom_controle": "ratio_succes_collecte_source",
            "statut": "REUSSI" if ratio_succes_source >= 0.8 else "ECHOUE",
            "details": f"ratio_succes={ratio_succes_source}",
        }
    )

    statut_global = "REUSSI" if all(controle["statut"] == "REUSSI" for controle in controles) else "ECHOUE"
    resume = {
        "id_run": id_run,
        "timestamp_run": timestamp_run,
        "statut_global": statut_global,
        "nombre_controles": len(controles),
        "controles_echoues": [c["nom_controle"] for c in controles if c["statut"] == "ECHOUE"],
        "comptes_lignes": {
            "centres": len(centres),
            "magasins": len(magasins),
            "evenements": len(evenements),
            "sources_pages": len(sources),
        },
    }

    if not simulation:
        ecrire_csv(dir_final / "rapport_qualite.csv", controles, noms_champs=["id_run", "nom_controle", "statut", "details"])
        (dir_final / "resume_qualite.json").write_text(
            json.dumps(resume, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    return controles, resume
