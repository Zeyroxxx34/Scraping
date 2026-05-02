import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from pipeline.qualite import executer_controles_qualite
from pipeline.contexte_execution import analyser_arguments_communs


if __name__ == "__main__":
    ctx = analyser_arguments_communs("06 - Exécuter les contrôles de qualité des données")
    controles, resume = executer_controles_qualite(id_run=ctx.id_run, timestamp_run=ctx.timestamp_run, simulation=ctx.simulation)
    print(
        f"[06] statut_qualite={resume['statut_global']} controles={len(controles)} echoues={len(resume['controles_echoues'])} id_run={ctx.id_run}"
    )
