from __future__ import annotations

from pathlib import Path

from .configuration import racine_projet


def assurer_repertoire(chemin: Path) -> Path:
    chemin.mkdir(parents=True, exist_ok=True)
    return chemin


def repertoire_brut_run(id_run: str) -> Path:
    return assurer_repertoire(racine_projet() / "donnees" / "brutes" / id_run)


def repertoire_staging_run(id_run: str) -> Path:
    return assurer_repertoire(racine_projet() / "donnees" / "staging" / id_run)


def repertoire_final_run(id_run: str) -> Path:
    return assurer_repertoire(racine_projet() / "donnees" / "finales" / id_run)


def repertoire_historique() -> Path:
    return assurer_repertoire(racine_projet() / "donnees" / "historique")


def repertoire_logs() -> Path:
    return assurer_repertoire(racine_projet() / "logs")


def repertoire_pages_run(id_run: str) -> Path:
    return assurer_repertoire(repertoire_brut_run(id_run) / "pages")
