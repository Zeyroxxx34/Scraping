from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable


def lire_csv(chemin: Path) -> list[dict[str, str]]:
    if not chemin.exists():
        return []
    with chemin.open("r", encoding="utf-8", newline="") as fichier:
        lecteur = csv.DictReader(fichier)
        return list(lecteur)


def ecrire_csv(chemin: Path, lignes: Iterable[dict], noms_champs: list[str]) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", encoding="utf-8", newline="") as fichier:
        redacteur = csv.DictWriter(fichier, fieldnames=noms_champs)
        redacteur.writeheader()
        for ligne in lignes:
            redacteur.writerow(ligne)
