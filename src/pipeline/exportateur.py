from __future__ import annotations

from collections import Counter, defaultdict

from .configuration import charger_sites
from .utilitaires_io import lire_csv, ecrire_csv
from .chemins import repertoire_final_run, repertoire_brut_run, repertoire_staging_run


def exporter_final(id_run: str, timestamp_run: str, simulation: bool = False) -> dict[str, int]:
    sources_brutes = lire_csv(repertoire_brut_run(id_run) / "sources_pages.csv")
    enrichies = lire_csv(repertoire_staging_run(id_run) / "boutiques_enrichies.csv")
    evenements = lire_csv(repertoire_staging_run(id_run) / "evenements_run_actuel.csv")

    config_centres = charger_sites().get("centres", [])

    totaux_par_centre = Counter(ligne.get("id_centre", "") for ligne in enrichies)
    mode_par_centre = Counter(
        ligne.get("id_centre", "")
        for ligne in enrichies
        if ligne.get("categorie_finale", "") == "mode"
    )

    lignes_centres: list[dict] = []
    for centre in config_centres:
        id_centre = centre.get("id_centre", "")
        total = totaux_par_centre.get(id_centre, 0)
        compte_mode = mode_par_centre.get(id_centre, 0)
        pct_mode = round((compte_mode / total) * 100, 2) if total else 0.0
        lignes_centres.append(
            {
                "id_run": id_run,
                "timestamp_run": timestamp_run,
                "id_centre": id_centre,
                "nom_centre": centre.get("nom_centre", ""),
                "pays": centre.get("pays", ""),
                "nombre_magasins": total,
                "nombre_magasins_mode": compte_mode,
                "pct_mode": pct_mode,
            }
        )

    lignes_magasins = []
    for ligne in enrichies:
        sortie = dict(ligne)
        sortie["timestamp_run"] = timestamp_run
        lignes_magasins.append(sortie)

    lignes_evenements = []
    for ligne in evenements:
        sortie = dict(ligne)
        sortie["timestamp_run"] = timestamp_run
        lignes_evenements.append(sortie)

    lignes_sources = []
    for ligne in sources_brutes:
        sortie = dict(ligne)
        sortie["timestamp_run"] = timestamp_run
        lignes_sources.append(sortie)

    if not simulation:
        dir_final = repertoire_final_run(id_run)

        if lignes_centres:
            ecrire_csv(dir_final / "centres.csv", lignes_centres, noms_champs=list(lignes_centres[0].keys()))
        else:
            ecrire_csv(dir_final / "centres.csv", [], noms_champs=[])

        if lignes_magasins:
            ecrire_csv(dir_final / "magasins.csv", lignes_magasins, noms_champs=list(lignes_magasins[0].keys()))
        else:
            ecrire_csv(dir_final / "magasins.csv", [], noms_champs=[])

        if lignes_evenements:
            ecrire_csv(dir_final / "evenements_ouverture_fermeture.csv", lignes_evenements, noms_champs=list(lignes_evenements[0].keys()))
        else:
            ecrire_csv(dir_final / "evenements_ouverture_fermeture.csv", [], noms_champs=[])

        if lignes_sources:
            ecrire_csv(dir_final / "sources_pages.csv", lignes_sources, noms_champs=list(lignes_sources[0].keys()))
        else:
            ecrire_csv(dir_final / "sources_pages.csv", [], noms_champs=[])

    return {
        "centres": len(lignes_centres),
        "magasins": len(lignes_magasins),
        "evenements": len(lignes_evenements),
        "sources_pages": len(lignes_sources),
    }
