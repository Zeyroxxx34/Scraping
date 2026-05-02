import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from pipeline.analyseurs import analyser_pages_brutes
from pipeline.contexte_execution import analyser_arguments_communs


if __name__ == "__main__":
    ctx = analyser_arguments_communs("02 - Analyser le HTML brut en boutiques structurées")
    lignes_analysees, erreurs = analyser_pages_brutes(id_run=ctx.id_run, simulation=ctx.simulation)
    print(f"[02] lignes_analysees={len(lignes_analysees)} erreurs_analyse={len(erreurs)} id_run={ctx.id_run}")
