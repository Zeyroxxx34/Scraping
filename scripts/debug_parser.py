import sys
import time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.core.os_manager import ChromeType

#Ajoute la racine du projet au chemin pour permettre les imports de modules
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

def debug_selenium_collection(url: str, output_dir: Path):
    """
    Lance une session Selenium pour une URL donnée, prend une capture d'écran
    et sauvegarde le HTML pour le débogage.
    """
    output_dir.mkdir(exist_ok=True)
    screenshot_path = output_dir / "debug_screenshot.png"
    html_path = output_dir / "debug_page.html"

    options = webdriver.ChromeOptions()
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36")
    options.add_argument("--log-level=3")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("window-size=1920,1080")

    driver = None
    try:
        print("Initialisation du driver Selenium...")
        service = ChromeService(ChromeDriverManager(chrome_type=ChromeType.GOOGLE).install())
        driver = webdriver.Chrome(service=service, options=options)
        
        driver.set_page_load_timeout(30)
        print(f"Accès à l'URL: {url}")
        driver.get(url)

        print("Attente de la bannière de cookies...")
        try:
            wait = WebDriverWait(driver, 15)
            bouton_cookies = wait.until(EC.element_to_be_clickable((By.ID, "onetrust-accept-btn-handler")))
            print("Bannière de cookies trouvée, clic sur 'Accepter'.")
            bouton_cookies.click()
            time.sleep(3)
        except Exception as e:
            print(f"Bannière de cookies non trouvée ou erreur: {e}")

        print("Défilement de la page pour charger le contenu (lazy-loading)...")
        derniere_hauteur = driver.execute_script("return document.body.scrollHeight")
        for i in range(5):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            print(f"Défilement {i+1}/5...")
            time.sleep(4)
            nouvelle_hauteur = driver.execute_script("return document.body.scrollHeight")
            if nouvelle_hauteur == derniere_hauteur:
                print("La hauteur de la page ne change plus, fin du défilement.")
                break
            derniere_hauteur = nouvelle_hauteur
        
        print("Attente finale de 5 secondes...")
        time.sleep(5)

        print(f"Sauvegarde de la capture d'écran dans: {screenshot_path}")
        driver.save_screenshot(str(screenshot_path))

        html = driver.page_source
        print(f"Sauvegarde du code HTML dans: {html_path}")
        html_path.write_text(html, encoding="utf-8")
        
        print("\n--- Analyse préliminaire du HTML sauvegardé ---")
        if "PageNotFound" in html:
            print("ERREUR: Le mot 'PageNotFound' a été trouvé dans le HTML. La page collectée est une page d'erreur.")
        elif "StoreCard_container" in html:
             print("SUCCÈS: Le mot 'StoreCard_container' a été trouvé. Le HTML semble contenir des cartes de magasin.")
        else:
            print("AVERTISSEMENT: Ni 'PageNotFound' ni 'StoreCard_container' n'ont été trouvés. Le contenu est incertain.")


    except Exception as e:
        print(f"Une erreur majeure est survenue pendant la collecte Selenium: {e}")
        if driver:
            driver.save_screenshot(str(output_dir / "error_screenshot.png"))
            (output_dir / "error_page.html").write_text(driver.page_source, encoding="utf-8")

    finally:
        if driver:
            driver.quit()
        print("Session de débogage terminée.")


if __name__ == "__main__":
    target_url = "https://www.westfield.com/fr/france/les4temps/stores"
    
    debug_output_directory = project_root / "donnees" / "debug"
    
    debug_selenium_collection(target_url, debug_output_directory)
