import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from pipeline.normalisation_classification import normaliser_nom_boutique


def test_normaliser_nom_boutique_supprime_accents_et_ponctuation():
    assert normaliser_nom_boutique("  Café-déjà Vu! ") == "cafe deja vu"
