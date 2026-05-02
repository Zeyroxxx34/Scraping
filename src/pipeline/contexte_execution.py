from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class ContexteExecution:
    id_run: str
    timestamp_run: str
    ids_sites: list[str] | None
    simulation: bool


def id_run_par_defaut() -> str:
    maintenant = datetime.now(timezone.utc)
    return maintenant.strftime("%Y%m%dT%H%M%SZ")


def analyser_arguments_communs(description: str) -> ContexteExecution:
    analyseur = argparse.ArgumentParser(description=description)
    analyseur.add_argument("--id-run", default=id_run_par_defaut(), help="Identifiant unique de l'exécution")
    analyseur.add_argument(
        "--ids-sites",
        default="",
        help="Identifiants de sites séparés par des virgules à inclure",
    )
    analyseur.add_argument("--simulation", action="store_true", help="Ne pas écrire de fichiers de sortie")
    args = analyseur.parse_args()

    ids_sites = [item.strip() for item in args.ids_sites.split(",") if item.strip()] or None
    return ContexteExecution(
        id_run=args.id_run,
        timestamp_run=datetime.now(timezone.utc).isoformat(),
        ids_sites=ids_sites,
        simulation=bool(args.simulation),
    )
