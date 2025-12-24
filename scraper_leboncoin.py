import asyncio
from playwright.async_api import async_playwright
import pandas as pd

# Fonction principale pour scraper les annonces sur Leboncoin
async def scrape_leboncoin():
    # Initialisation de Playwright
    async with async_playwright() as p:
        # Lancer le navigateur Chromium (headless=False pour voir le navigateur en action)
        browser = await p.chromium.launch(headless=False)
        # Ouvrir une nouvelle page dans le navigateur
        page = await browser.new_page()

        # URL de la recherche filtrée sur Leboncoin (à personnaliser selon vos besoins)
        url = "https://www.leboncoin.fr/recherche?category=2&locations=d_75&real_estate_type=1"
        
        print("Navigation vers la page...")
        # Naviguer vers l'URL spécifiée
        await page.goto(url)

        # Attendre que les annonces soient chargées en surveillant un sélecteur spécifique
        await page.wait_for_selector('article')

        # Liste pour stocker les données des annonces
        houses = []
        # Récupérer tous les éléments correspondant aux annonces
        listings = await page.query_selector_all('article')

        # Parcourir chaque annonce pour extraire les informations
        for listing in listings:
            try:
                # Récupérer le titre de l'annonce
                title = await listing.query_selector('p[data-qa-id="aditem_title"]')
                # Récupérer le prix de l'annonce
                price = await listing.query_selector('p[data-qa-id="aditem_price"]')
                
                # Ajouter les informations extraites à la liste
                houses.append({
                    "Titre": await title.inner_text() if title else "N/A",  # Si le titre est absent, mettre "N/A"
                    "Prix": await price.inner_text() if price else "N/A",  # Si le prix est absent, mettre "N/A"
                })
            except Exception as e:
                # En cas d'erreur sur une annonce, afficher un message d'erreur
                print(f"Erreur sur une annonce : {e}")

        # Sauvegarder les données extraites dans un fichier Excel avec Pandas
        df = pd.DataFrame(houses)
        df.to_excel("maisons_leboncoin.xlsx", index=False)
        print("Fichier Excel généré avec succès !")

        # Fermer le navigateur
        await browser.close()

# Lancer la fonction principale avec asyncio
asyncio.run(scrape_leboncoin())