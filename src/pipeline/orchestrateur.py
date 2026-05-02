from __future__ import annotations

from .collecteurs import collecter_pages_brutes
from .evenements import detecter_evenements
from .exportateur import exporter_final
from .normalisation_classification import enrichir_boutiques
from .analyseurs import analyser_pages_brutes
from .qualite import executer_controles_qualite


def executer_pipeline(id_run: str, timestamp_run: str, ids_sites: list[str] | None = None, simulation: bool = False) -> dict:
    lignes_collectees = collecter_pages_brutes(id_run=id_run, timestamp_run=timestamp_run, ids_sites=ids_sites, simulation=simulation)
    lignes_analysees, erreurs_analyse = analyser_pages_brutes(id_run=id_run, simulation=simulation)
    lignes_enrichies, ambiguites = enrichir_boutiques(id_run=id_run, simulation=simulation)
    evenements = detecter_evenements(id_run=id_run, timestamp_run=timestamp_run, simulation=simulation)
    comptes_export = exporter_final(id_run=id_run, timestamp_run=timestamp_run, simulation=simulation)
    controles, resume = executer_controles_qualite(id_run=id_run, timestamp_run=timestamp_run, simulation=simulation)

    return {
        "pages_collectees": len(lignes_collectees),
        "lignes_analysees": len(lignes_analysees),
        "erreurs_analyse": len(erreurs_analyse),
        "lignes_enrichies": len(lignes_enrichies),
        "ambiguites_normalisation": len(ambiguites),
        "evenements": len(evenements),
        "exports": comptes_export,
        "statut_qualite": resume["statut_global"],
        "controles_qualite_echoues": len(resume["controles_echoues"]),
        "controles_qualite": len(controles),
    }
