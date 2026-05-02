import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from pipeline.evenements import detecter_evenements
from pipeline.contexte_execution import analyser_arguments_communs


if __name__ == "__main__":
    ctx = analyser_arguments_communs("04 - Détecter les ouvertures et fermetures")
    evenements = detecter_evenements(id_run=ctx.id_run, timestamp_run=ctx.timestamp_run, simulation=ctx.simulation)
    print(f"[04] evenements={len(evenements)} id_run={ctx.id_run}")
