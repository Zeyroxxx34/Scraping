import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from pipeline.orchestrateur import executer_pipeline


def test_pipeline_smoke_run(tmp_path):
    id_run = "TEST_SMOKE_001"
    resume = executer_pipeline(id_run=id_run, timestamp_run="2026-04-27T10:00:00+00:00", simulation=False)

    assert resume["pages_collectees"] == 2
    assert resume["lignes_analysees"] == 6
    assert resume["lignes_enrichies"] == 6
    assert resume["exports"]["magasins"] == 6
    assert resume["statut_qualite"] in {"REUSSI", "ECHOUE"}
