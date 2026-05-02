from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from rapidfuzz import fuzz

from .configuration import charger_regles_categories, racine_projet
from .utilitaires_io import lire_csv, ecrire_csv
from .chemins import repertoire_staging_run


def _retirer_accents(valeur: str) -> str:
    normalise = unicodedata.normalize("NFKD", valeur)
    return "".join(ch for ch in normalise if not unicodedata.combining(ch))


def normaliser_nom_boutique(nom: str) -> str:
    valeur = _retirer_accents(nom or "")
    valeur = valeur.lower().strip()
    valeur = re.sub(r"[^a-z0-9\s]", " ", valeur)
    valeur = re.sub(r"\s+", " ", valeur).strip()
    return valeur


def _charger_mappage_alias() -> dict[str, str]:
    lignes = lire_csv(racine_projet() / "configuration" / "alias_noms.csv")
    mappage = {}
    for ligne in lignes:
        alias = normaliser_nom_boutique(ligne.get("alias", ""))
        canonique = ligne.get("canonique", "").strip()
        if alias and canonique:
            mappage[alias] = canonique
    return mappage


def _charger_surcharges_manuelles() -> dict[str, str]:
    lignes = lire_csv(racine_projet() / "configuration" / "surcharges_manuelles_categories.csv")
    surcharges = {}
    for ligne in lignes:
        cle = normaliser_nom_boutique(ligne.get("nom_boutique", ""))
        if cle:
            surcharges[cle] = ligne.get("categorie", "autres").strip().lower()
    return surcharges


def _classifier(categorie_source: str, nom_canonique: str, regles: dict, surcharges: dict[str, str]) -> tuple[str, str]:
    cle_canonique = normaliser_nom_boutique(nom_canonique)
    if cle_canonique in surcharges:
        return surcharges[cle_canonique], "surcharge_manuelle"

    cle_categorie = normaliser_nom_boutique(categorie_source)
    mappage_source = regles.get("mappage_categorie_source", {})
    if cle_categorie in mappage_source:
        return mappage_source[cle_categorie], "mappage_categorie_source"

    regles_mots_cles = regles.get("mots_cles_nom", {})
    for categorie_finale, mots_cles in regles_mots_cles.items():
        for mot_cle in mots_cles:
            if mot_cle.lower() in cle_canonique:
                return categorie_finale, "regle_mot_cle"

    return "autres", "defaut"


def enrichir_boutiques(id_run: str, simulation: bool = False) -> tuple[list[dict], list[dict]]:
    staging = repertoire_staging_run(id_run)
    analysees = lire_csv(staging / "boutiques_analysees.csv")
    alias = _charger_mappage_alias()
    surcharges = _charger_surcharges_manuelles()
    regles = charger_regles_categories()

    cles_alias = list(alias.keys())
    lignes_enrichies: list[dict] = []
    ambiguites: list[dict] = []

    for ligne in analysees:
        original = ligne.get("nom_boutique_original", "")
        normalise = normaliser_nom_boutique(original)

        canonique = alias.get(normalise, original.strip())
        confiance = 1.0 if normalise in alias else 0.8

        if normalise not in alias and cles_alias:
            meilleure_cle = ""
            meilleur_score = 0.0
            for a in cles_alias:
                score = fuzz.ratio(normalise, a)
                if score > meilleur_score:
                    meilleur_score = score
                    meilleure_cle = a
            seuil = float(regles.get("normalisation", {}).get("seuil_flou", 90))
            if meilleur_score >= seuil:
                canonique = alias[meilleure_cle]
                confiance = round(meilleur_score / 100.0, 2)
                ambiguites.append(
                    {
                        "id_run": id_run,
                        "nom_boutique_original": original,
                        "nom_boutique_normalise": normalise,
                        "canonique_suggere": canonique,
                        "score_flou": meilleur_score,
                    }
                )

        categorie_finale, methode_classification = _classifier(ligne.get("categorie_source", ""), canonique, regles, surcharges)

        sortie = dict(ligne)
        sortie["nom_boutique_normalise"] = normalise
        sortie["nom_boutique_canonique"] = canonique
        sortie["confiance_normalisation"] = confiance
        sortie["categorie_finale"] = categorie_finale
        sortie["methode_classification"] = methode_classification
        lignes_enrichies.append(sortie)

    if not simulation:
        if lignes_enrichies:
            ecrire_csv(staging / "boutiques_enrichies.csv", lignes_enrichies, noms_champs=list(lignes_enrichies[0].keys()))
        else:
            ecrire_csv(staging / "boutiques_enrichies.csv", [], noms_champs=[])
        ecrire_csv(
            staging / "ambiguites_normalisation.csv",
            ambiguites,
            noms_champs=[
                "id_run",
                "nom_boutique_original",
                "nom_boutique_normalise",
                "canonique_suggere",
                "score_flou",
            ],
        )

    return lignes_enrichies, ambiguites
