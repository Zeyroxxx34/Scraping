import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from pipeline.normalisation_classification import enrichir_boutiques
from pipeline.contexte_execution import analyser_arguments_communs


if __name__ == "__main__":
    ctx = analyser_arguments_communs("03 - Normaliser les noms et classifier les boutiques")
    lignes_enrichies, ambiguites = enrichir_boutiques(id_run=ctx.id_run, simulation=ctx.simulation)
    print(
        f"[03] lignes_enrichies={len(lignes_enrichies)} ambiguites={len(ambiguites)} id_run={ctx.id_run}"
    )
