import json
import sys
from pathlib import Path
import argparse
from datetime import datetime, timezone

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from pipeline.orchestrateur import executer_pipeline
from pipeline.contexte_execution import analyser_arguments_communs


def main():
    print(f"Python executable: {sys.executable}")
    ctx = analyser_arguments_communs("07 - Exécuter le pipeline complet")
    resume = executer_pipeline(
        id_run=ctx.id_run,
        timestamp_run=ctx.timestamp_run,
        ids_sites=ctx.ids_sites,
        simulation=ctx.simulation,
    )
    print(json.dumps(resume, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
