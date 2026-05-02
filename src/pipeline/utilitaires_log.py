from __future__ import annotations

import logging
from pathlib import Path

from .chemins import repertoire_logs


def construire_logger(nom: str, nom_fichier: str) -> logging.Logger:
    logger = logging.getLogger(nom)
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formateur = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    gestionnaire_console = logging.StreamHandler()
    gestionnaire_console.setFormatter(formateur)
    logger.addHandler(gestionnaire_console)

    fichier_log = repertoire_logs() / nom_fichier
    gestionnaire_fichier = logging.FileHandler(Path(fichier_log), encoding="utf-8")
    gestionnaire_fichier.setFormatter(formateur)
    logger.addHandler(gestionnaire_fichier)

    return logger
