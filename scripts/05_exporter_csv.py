import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from pipeline.exportateur import exporter_final
from pipeline.contexte_execution import analyser_arguments_communs


if __name__ == "__main__":
    ctx = analyser_arguments_communs("05 - Exporter les jeux de données CSV finaux")
    comptes = exporter_final(id_run=ctx.id_run, timestamp_run=ctx.timestamp_run, simulation=ctx.simulation)
    print(f"[05] comptes_export={comptes} id_run={ctx.id_run}")
