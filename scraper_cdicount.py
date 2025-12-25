from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import logging
import pandas as pd

# 1. Configuration des logs (identique à ta demande)
logging.basicConfig(level=logging.INFO,
                    filename='cdiscount_scraper.log',
                    filemode='w',
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S')

def change_criterias(page, url):
    logging.info(f"Tentative de connexion à : {url}")
    page.goto(url)
    
    try:
        page.wait_for_selector('#footer_tc_privacy_button_2', timeout=8000)
        page.locator('#footer_tc_privacy_button_2').click()
        logging.info("Bouton cookie cliqué.")
    except Exception as e:
        logging.warning(f"Le bouton cookie n'a pas été trouvé ou cliqué : {e}")

    try:
        page.wait_for_selector('span.sc-eCImPb', timeout=10000)
        nbr_produits = page.locator('span.sc-eCImPb').first.inner_text().strip()
    except Exception:
        logging.error("Le nombre d'annonces n'a pas pu être récupéré.")
        nbr_produits = "Inconnu"

    try:
        name_produits = page.locator('h1.sc-9nant9-0').inner_text().strip()
    except Exception:
        logging.error("Le nom du produit n'a pas pu être récupéré.")
        name_produits = "Inconnu"

    try:
        filter_button = page.locator('span.sc-fKVqWL.bvoVsu').first.inner_text().strip()
    except Exception:
        logging.error("Le nom du filtre n'a pas pu être récupéré.")
        filter_button = "Aucun"

    logging.info(f"RÉSULTAT : Produit={name_produits} | Total={nbr_produits} | Filtre={filter_button}")
    return page 

def loop_items(page):
    items_data = []
    if page is None:
        logging.error("La page est vide, impossible de lister les items.")
        return []

    try:
        # Petit scroll pour charger le milieu de page
        page.evaluate("window.scrollTo(0, 1000)")
        page.wait_for_timeout(1000)

        selector = 'div[class*="sc-1sd81n4-1"]' 
        page.wait_for_selector(selector, timeout=10000)
        items = page.locator(selector).all()
        
        try:
            current_page = page.locator('button[aria-current="page"]').inner_text().strip()
        except:
            current_page = "Inconnue"
            
        logging.info(f"Nombre d'items sur la page: {len(items)} | Page actuelle: {current_page}")
    except Exception as e:
        logging.error(f"Erreur lors du comptage des items : {e}")
        return []

    for item in items:
        try:
            link_locator = item.locator('a.sc-1aa1prr-20.eyiUQR')
            titre_locator = item.locator('h2.sc-1aa1prr-13.fMVALG')
            all_prices = item.locator('span.sc-e4stwg-1.gIpMGn')

            if all_prices.count() >= 2:
                prix = all_prices.nth(1).inner_text().strip()
            elif all_prices.count() == 1:
                prix = all_prices.first.inner_text().strip()
            else:
                prix = "Prix non trouvé"
            
            link = link_locator.get_attribute('href') if link_locator.count() > 0 else "Lien non trouvé"
            if link.startswith('/'): link = "https://www.cdiscount.com" + link
            
            titre = titre_locator.inner_text().strip() if titre_locator.count() > 0 else "Titre non trouvé"
            
            items_data.append({'titre': titre, 'prix': prix, 'link': link})
        except:
            continue
    
    return items_data

def pagination(page):
    try:
        # 1. On descend tout en bas brutalement
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(2000)
        
        # 2. Le sélecteur exact de ton image
        selector_btn = 'button[aria-label="Suivant"]'
        
        # 3. On attend que le bouton existe dans le code (même s'il est caché visuellement)
        page.wait_for_selector(selector_btn, state="attached", timeout=5000)
        
        # 4. FORCE CLICK : On utilise dispatch_event au lieu de click()
        # Cela contourne le problème de "l'élément est recouvert par un autre"
        page.locator(selector_btn).first.dispatch_event("click")
        
        logging.info("Passage à la page suivante effectué.")
        
        # 5. On attend simplement 5 secondes que la page charge (plus fiable que networkidle)
        page.wait_for_timeout(5000)
        return True

    except Exception as e:
        logging.info(f"Pas trouvé le bouton de pagination. Fin des pages. error: {e}")
        return False

def main():
    url = "https://www.cdiscount.com/search/10/pc+portable.html?nav=JTdCJTIybHBsciUyMjolN0IlMjJzZWxlY3RlZEZpbHRlcklkcyUyMjolNUIlMjJjYXRlZ29yeWNvZGVwYXRoLyU1QyUyMjBrLzBrMGMvMGswYzAxJTVDJTIyJTIyLCUyMlRhaWxsZSUyMGQnJUMzJUE5Y3Jhbi8lNUIxNzAwOzEwMDAwJTVEJTIyJTVELCUyMnNlbGVjdGVkU29ydGluZ0lkJTIyOiU1QiUyMnBlcnRpbmVuY2UlMjIlNUQsJTIycGFnaW5nJTIyOiU3QiUyMnBhZ2UlMjI6MSwlMjJwYWdlU2l6ZSUyMjo0NyU3RCwlMjJzZWFyY2hXb3JkJTIyOiUyMnBjJTIwcG9ydGFibGUlMjIsJTIydXJsJTIyOiUyMmh0dHBzOi8vd3d3LmNkaXNjb3VudC5jb20vc2VhcmNoLzEwL3BjK3BvcnRhYmxlLmh0bWwlMjIlN0QsJTIycXVpY2tGYWNldHMlMjI6JTdCJTIyc2VsZWN0ZWRGYWNldElkJTIyOm51bGwlN0QlN0Q%3D"

    all_produits = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36")
        page = context.new_page()
        
        page_travail = change_criterias(page, url)

        # On boucle sur les 4 pages
        for i in range(1, 5): 
            logging.info(f"--- ANALYSE PAGE {i} ---")
            produits = loop_items(page_travail)
            all_produits.extend(produits)
            
            if not pagination(page_travail):
                break
            
            # Pas besoin de timeout ici car il est déjà dans la fonction pagination

        # Export Excel
        df = pd.DataFrame(all_produits)
        df.to_excel('produits_cdiscount.xlsx', index=False)
        logging.info(f"Export terminé : {len(all_produits)} produits sauvegardés.")
        
        logging.info("Fin du script de test.")
        browser.close()

if __name__ == "__main__":
    main()