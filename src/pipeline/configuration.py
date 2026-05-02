from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def racine_projet() -> Path:
    return Path(__file__).resolve().parents[2]


def charger_yaml(chemin: Path) -> dict[str, Any]:
    with chemin.open("r", encoding="utf-8") as fichier:
        return yaml.safe_load(fichier) or {}


def charger_parametres() -> dict[str, Any]:
    return charger_yaml(racine_projet() / "configuration" / "parametres.yaml")


def charger_sites() -> dict[str, Any]:
    return charger_yaml(racine_projet() / "configuration" / "sites.yaml")


def charger_regles_categories() -> dict[str, Any]:
    return charger_yaml(racine_projet() / "configuration" / "regles_categories.yaml")
