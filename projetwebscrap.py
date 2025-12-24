import requests
from bs4 import BeautifulSoup
import pandas as pd

# 1. Définir l'URL
URL = "https://jorisbrusa.alwaysdata.net"

# 2. Récupérer le contenu de la page
try:
    response = requests.get(URL)
    response.raise_for_status() # Lève une exception si la requête échoue (code 4xx ou 5xx)
    html_content = response.text
except requests.exceptions.RequestException as e:
    print(f"Erreur lors de la récupération de la page : {e}")
    html_content = None

# 3. Parser le contenu HTML avec BeautifulSoup
if html_content:
    soup = BeautifulSoup(html_content, 'html.parser')
    print("Contenu HTML récupéré et prêt à être analysé.")
else:
    # Si la récupération a échoué, nous arrêtons ici
    soup = None

# 4. Extraire des données spécifiques (exemple : tous les titres h2)
if soup:
    projets = soup.find_all('div', class_='group')

data_projets = []

for projet in projets:
    
    # 1. Extraire le Titre (dans un <h3> avec la classe 'portfolio-item-title')
    titre_element = projet.find('h3', class_='portfolio-item-title')
    titre = titre_element.text.strip() if titre_element else "N/A"
    
    # 2. Extraire la Catégorie (dans un <span> avec la classe 'item-category')
    categorie_element = projet.find('span', class_='item-category')
    categorie = categorie_element.text.strip() if categorie_element else "N/A"
    
    # 3. Extraire le Lien (dans un <a> avec la classe 'portfolio-item-link')
    lien_element = projet.find('a', class_='portfolio-item-link')
    # Les liens sont stockés dans l'attribut 'href'
    lien = lien_element['href'] if lien_element and 'href' in lien_element.attrs else "N/A"
    
    # Stocker les données
    data_projets.append({
        'Titre': titre,
        'Catégorie': categorie,
        'Lien': lien
    })

# Créer un DataFrame pour la visualisation
df_portfolio = pd.DataFrame(data_projets)
print(df_portfolio.head())

df_portfolio['Catégorie'] = df_portfolio['Catégorie'].str.strip()
df_portfolio['Catégorie'] = df_portfolio['Catégorie'].str.lower()
# 1. Définir la condition : les liens qui NE commencent PAS par 'http'
condition = ~df_portfolio['Lien'].str.startswith('http')

# 2. Utiliser .loc pour appliquer la modification SEULEMENT aux lignes qui remplissent la condition
df_portfolio.loc[condition, 'Lien'] = 'https://jorisbrusa.alwaysdata.net' + \   
df_portfolio.loc[condition, 'Lien'].str.lstrip('/')