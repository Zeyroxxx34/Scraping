import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from pipeline.collecteurs import collecter_pages_brutes
from pipeline.contexte_execution import analyser_arguments_communs


if __name__ == "__main__":
    ctx = analyser_arguments_communs("01 - Collecter les sources HTML brutes")
    lignes = collecter_pages_brutes(
        id_run=ctx.id_run,
        timestamp_run=ctx.timestamp_run,
        ids_sites=ctx.ids_sites,
        simulation=ctx.simulation,
    )
    print(f"[01] pages_collectees={len(lignes)} id_run={ctx.id_run}")
