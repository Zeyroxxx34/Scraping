from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from bs4 import BeautifulSoup

from .configuration import racine_projet
from .utilitaires_io import lire_csv, ecrire_csv
from .utilitaires_log import construire_logger
from .chemins import repertoire_brut_run, repertoire_staging_run

VERSION_ANALYSEUR = "1.0.0"


@dataclass
class BoutiqueAnalysee:
    id_run: str
    id_source: str
    id_centre: str
    nom_centre: str
    pays: str
    nom_boutique_original: str
    categorie_source: str
    statut_source: str
    url_boutique: str
    adresse_boutique: str
    fichier_source: str
    cle_analyseur: str
    version_analyseur: str


def _analyser_cartes_westfield(html: str) -> list[dict[str, str]]:
    soupe = BeautifulSoup(html, "html.parser")
    resultat = []

    # Chaque boutique est un lien <a> pointant vers /boutiques/
    cartes = soupe.select('a[href*="/boutiques/"]')

    for carte in cartes:
        # Le nom est dans un <p> ou directement dans le texte
        els_p = carte.find_all('p')
        nom = ""
        statut = ""
        adresse = ""

        textes = [p.get_text(strip=True) for p in els_p if p.get_text(strip=True)]
        
        if textes:
            nom = textes[0]
        if len(textes) > 1:
            statut = textes[1]  # "Ouvert" ou "Fermé"
        if len(textes) > 2:
            adresse = textes[2]  # niveau et zone

        url_boutique = carte.get("href", "")
        if url_boutique and not url_boutique.startswith("http"):
            url_boutique = f"https://www.westfield.com{url_boutique}"

        if not nom:
            continue

        resultat.append({
            "nom_boutique_original": nom,
            "categorie_source": "",
            "statut_source": statut,
            "url_boutique": url_boutique,
            "adresse_boutique": adresse,
        })

    return resultat
       

def _analyser_cartes_generiques(html: str) -> list[dict[str, str]]:
    soupe = BeautifulSoup(html, "html.parser")
    cartes = soupe.select(".shop-card")
    resultat = []
    for carte in cartes:
        nom = (carte.select_one(".shop-name") or carte.select_one("h3") or carte).get_text(strip=True)
        categorie = ""
        el_categorie = carte.select_one(".shop-category")
        if el_categorie:
            categorie = el_categorie.get_text(strip=True)
        statut = ""
        el_statut = carte.select_one(".shop-status")
        if el_statut:
            statut = el_statut.get_text(strip=True)
        el_lien = carte.select_one("a")
        resultat.append(
            {
                "nom_boutique_original": nom,
                "categorie_source": categorie,
                "statut_source": statut,
                "url_boutique": el_lien.get("href", "") if el_lien else "",
                "adresse_boutique": (carte.select_one(".shop-address").get_text(strip=True) if carte.select_one(".shop-address") else ""),
            }
        )
    return resultat


def _analyser_elements_liste(html: str) -> list[dict[str, str]]:
    soupe = BeautifulSoup(html, "html.parser")
    resultat = []
    for item in soupe.select("li.store-item"):
        el_nom = item.select_one(".name")
        if not el_nom:
            continue
        resultat.append(
            {
                "nom_boutique_original": el_nom.get_text(strip=True),
                "categorie_source": item.get("data-category", ""),
                "statut_source": item.get("data-status", ""),
                "url_boutique": item.select_one("a").get("href", "") if item.select_one("a") else "",
                "adresse_boutique": "",
            }
        )
    return resultat


def _analyser_html(cle_analyseur: str, html: str) -> list[dict[str, str]]:
    if cle_analyseur == "cartes_generiques":
        return _analyser_cartes_generiques(html)
    if cle_analyseur == "elements_liste":
        return _analyser_elements_liste(html)
    if cle_analyseur == "cartes_westfield":
        return _analyser_cartes_westfield(html)
    return _analyser_cartes_generiques(html)


def analyser_pages_brutes(id_run: str, simulation: bool = False) -> tuple[list[dict], list[dict]]:
    logger = construire_logger("analyser_pages_brutes", f"{id_run}_parse.log")
    sources = lire_csv(repertoire_brut_run(id_run) / "sources_pages.csv")

    lignes_analysees: list[dict] = []
    erreurs: list[dict] = []

    for source in sources:
        if source.get("succes") != "True":
            erreurs.append(
                {
                    "id_run": id_run,
                    "id_source": source.get("id_source", ""),
                    "type_erreur": "ECHEC_COLLECTE",
                    "message_erreur": source.get("message_erreur", "la collecte a échoué"),
                }
            )
            continue

        html_rel = source.get("chemin_html", "")
        if not html_rel:
            erreurs.append(
                {
                    "id_run": id_run,
                    "id_source": source.get("id_source", ""),
                    "type_erreur": "CHEMIN_HTML_MANQUANT",
                    "message_erreur": "le chemin_html est vide",
                }
            )
            continue

        chemin_html = racine_projet() / html_rel
        if not chemin_html.exists():
            erreurs.append(
                {
                    "id_run": id_run,
                    "id_source": source.get("id_source", ""),
                    "type_erreur": "FICHIER_HTML_MANQUANT",
                    "message_erreur": f"Fichier non trouvé: {chemin_html}",
                }
            )
            continue

        try:
            html = chemin_html.read_text(encoding="utf-8")
            boutiques = _analyser_html(source.get("cle_analyseur", "cartes_generiques"), html)
            for boutique in boutiques:
                lignes_analysees.append(
                    BoutiqueAnalysee(
                        id_run=id_run,
                        id_source=source["id_source"],
                        id_centre=source["id_centre"],
                        nom_centre=source["nom_centre"],
                        pays=source["pays"],
                        nom_boutique_original=boutique["nom_boutique_original"],
                        categorie_source=boutique["categorie_source"],
                        statut_source=boutique["statut_source"],
                        url_boutique=boutique["url_boutique"],
                        adresse_boutique=boutique["adresse_boutique"],
                        fichier_source=source["chemin_html"],
                        cle_analyseur=source.get("cle_analyseur", "cartes_generiques"),
                        version_analyseur=VERSION_ANALYSEUR,
                    ).__dict__
                )
        except Exception as erreur:
            logger.exception("ECHEC_ANALYSE id_source=%s", source.get("id_source", ""))
            erreurs.append(
                {
                    "id_run": id_run,
                    "id_source": source.get("id_source", ""),
                    "type_erreur": "EXCEPTION_ANALYSE",
                    "message_erreur": str(erreur),
                }
            )

    if not simulation:
        staging = repertoire_staging_run(id_run)
        ecrire_csv(staging / "boutiques_analysees.csv", lignes_analysees, list(BoutiqueAnalysee.__dataclass_fields__.keys()))
        ecrire_csv(
            staging / "erreurs_analyse.csv",
            erreurs,
            noms_champs=["id_run", "id_source", "type_erreur", "message_erreur"],
        )

    return lignes_analysees, erreurs
