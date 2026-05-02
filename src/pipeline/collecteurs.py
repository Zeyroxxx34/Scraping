from __future__ import annotations

import hashlib
import html
import random
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests
import undetected_chromedriver as uc
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.core.os_manager import ChromeType

from .configuration import charger_parametres, charger_sites, racine_projet
from .utilitaires_io import ecrire_csv
from .utilitaires_log import construire_logger
from .chemins import repertoire_pages_run, repertoire_brut_run


@dataclass
class PageCollectee:
    id_source: str
    id_run: str
    timestamp_run: str
    collectee_a: str
    id_centre: str
    nom_centre: str
    pays: str
    url_page: str
    cle_analyseur: str
    methode_declaree: str
    methode_effective: str
    statut_http: int
    succes: bool
    message_erreur: str
    chemin_html: str


AGENTS_UTILISATEUR = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
]


def _generer_id_source(url: str, id_run: str) -> str:
    digest = hashlib.sha1(f"{id_run}|{url}".encode("utf-8")).hexdigest()[:12]
    return f"src_{digest}"


def _collecter_http(url: str, timeout: int, tentatives: int, delai_secondes: float) -> tuple[int, str, str]:
    message_erreur = ""
    for tentative in range(1, tentatives + 1):
        try:
            headers = {"User-Agent": random.choice(AGENTS_UTILISATEUR)}
            reponse = requests.get(url, headers=headers, timeout=timeout)
            return reponse.status_code, reponse.text, ""
        except Exception as erreur:
            message_erreur = f"tentative={tentative} erreur={erreur}"
            if tentative < tentatives:
                time.sleep(delai_secondes)
    return 0, "", message_erreur


def _collecter_selenium(url: str, timeout: int) -> tuple[int, str, str]:
    """Collecte une page en utilisant undetected_chromedriver pour éviter la détection."""
    options = uc.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument(f"--user-agent={random.choice(AGENTS_UTILISATEUR)}")
    options.add_argument("--log-level=3")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("window-size=1920,1080")

    driver = None
    try:
        driver = uc.Chrome(options=options, use_subprocess=True, version_main=147)
        
        driver.set_page_load_timeout(timeout)
        driver.get(url)

        #Attendre et accepter la bannière de cookies
        try:
            wait = WebDriverWait(driver, 10)
            bouton_cookies = wait.until(EC.element_to_be_clickable((By.ID, "onetrust-accept-btn-handler")))
            bouton_cookies.click()
            time.sleep(2) #Attendre que la bannière disparaisse
        except Exception:
            print("Bannière de cookies non trouvée ou déjà acceptée.")

        #Faire défiler la page pour charger tous les magasins (lazy-loading)
        derniere_hauteur = driver.execute_script("return document.body.scrollHeight")
        while True:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)  #Attendre le chargement des nouveaux éléments
            nouvelle_hauteur = driver.execute_script("return document.body.scrollHeight")
            if nouvelle_hauteur == derniere_hauteur:
                break
            derniere_hauteur = nouvelle_hauteur
        
        #Attendre que les magasins soient chargés
        from selenium.common.exceptions import TimeoutException
        try:
            wait = WebDriverWait(driver, 20)
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "ul[class*='DirectoryList']")))
        except TimeoutException:
            print("Timeout: liste magasins non trouvée, on prend quand même le HTML")

        time.sleep(3)
        html = driver.page_source

        print("=== TAILLE HTML ===", len(html))
        print("=== CONTIENT ZARA ===", "Zara" in html)
        print("=== CONTIENT BOUTIQUES ===", "/boutiques/" in html)

        return 200, html, ""
    except Exception as erreur:
        return 0, "", f"Erreur Selenium: {erreur}"
    finally:
        if driver:
            try:
                driver.quit()
            except Exception:
                pass


def _collecter_fichier(url: str) -> tuple[int, str, str]:
    analyse = urlparse(url)
    if analyse.scheme != "file":
        return 0, "", f"URL de fichier non supportée: {url}"
    chemin = Path(analyse.path)
    if not chemin.is_absolute():
        chemin = racine_projet() / chemin
    if not chemin.exists():
        return 404, "", f"Fichier non trouvé: {chemin}"
    return 200, chemin.read_text(encoding="utf-8"), ""


def collecter_pages_brutes(id_run: str, timestamp_run: str, ids_sites: list[str] | None = None, simulation: bool = False) -> list[dict]:
    parametres = charger_parametres()
    config_sites = charger_sites()
    logger = construire_logger("collecter_pages_brutes", f"{id_run}_collect.log")

    timeout = int(parametres.get("http", {}).get("timeout_secondes", 15))
    tentatives = int(parametres.get("http", {}).get("tentatives", 2))
    delai_secondes = float(parametres.get("http", {}).get("delai_secondes", 1.0))

    dir_pages = repertoire_pages_run(id_run)
    lignes: list[dict] = []

    for centre in config_sites.get("centres", []):
        id_centre = centre["id_centre"]
        if ids_sites and id_centre not in ids_sites:
            continue
        for page in centre.get("pages", []):
            url = page["url"]
            id_source = _generer_id_source(url, id_run)
            analyse = urlparse(url)
            methode = page.get("methode", "http")

            if analyse.scheme == "file":
                statut, html, message_erreur = _collecter_fichier(url)
                methode_effective = "file"
            elif methode == "selenium":
                statut, html, message_erreur = _collecter_selenium(url, timeout)
                methode_effective = "selenium"
            else:
                statut, html, message_erreur = _collecter_http(url, timeout, tentatives, delai_secondes)
                methode_effective = "http"

            succes = statut == 200 and bool(html)
            chemin_rel_html = ""
            if succes:
                chemin_html = dir_pages / f"{id_source}.html"
                if not simulation:
                    chemin_html.write_text(html, encoding="utf-8")
                chemin_rel_html = str(chemin_html.relative_to(racine_projet())).replace("\\", "/")

            ligne = PageCollectee(
                id_source=id_source,
                id_run=id_run,
                timestamp_run=timestamp_run,
                collectee_a=datetime.now(timezone.utc).isoformat(),
                id_centre=id_centre,
                nom_centre=centre["nom_centre"],
                pays=centre["pays"],
                url_page=url,
                cle_analyseur=page.get("cle_analyseur", "generic_cards"),
                methode_declaree=methode,
                methode_effective=methode_effective,
                statut_http=statut,
                succes=succes,
                message_erreur=message_erreur,
                chemin_html=chemin_rel_html,
            ).__dict__

            lignes.append(ligne)
            if succes:
                logger.info("COLLECTE_OK %s %s", id_centre, url)
            else:
                logger.warning("COLLECTE_ECHEC %s %s %s", id_centre, url, message_erreur)

            time.sleep(delai_secondes)

    if not simulation:
        ecrire_csv(
            repertoire_brut_run(id_run) / "sources_pages.csv",
            lignes,
            noms_champs=list(PageCollectee.__dataclass_fields__.keys()),
        )

    return lignes
