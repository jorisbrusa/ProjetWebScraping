import pandas as pd
import matplotlib.pyplot as plt

# Liste des colonnes à extraire
colonnes_utiles = [
    'order date (DateOrders)', 
    'Order Id', 
    'Sales', 
    'Order Item Total', 
    'Order Profit Per Order', 
    'Order Item Discount',
    'Category Name', 
    'Order Item Quantity', 
    'Customer City',
    'Delivery Status',
    'Late_delivery_risk'
]

# Chargement du fichier
df = pd.read_csv('DataCoSupplyChainDataset.csv', usecols=colonnes_utiles, encoding='ISO-8859-1')
# Affichage des premières lignes du DataFrame
# print(df.head())
# Affichage des informations sur le DataFrame
# print(df.info())
# Conversion de la colonne date en format datetime
df['order date (DateOrders)'] = pd.to_datetime(df['order date (DateOrders)'])
# Agrégation des données par mois
grouped_data = df.groupby(df['order date (DateOrders)'].dt.to_period('M')).agg({
    'Sales': 'sum',
    'Order Item Total': 'sum',
    'Order Profit Per Order': 'sum',
    'Order Item Quantity': 'sum'
})

# 1. Préparation des données pour le graphique
# On convertit les périodes (ex: 2018-01) en texte pour l'axe X
mois = grouped_data.index.astype(str)
ventes = grouped_data['Sales']

# 2. Création de la figure
plt.figure(figsize=(12, 6))
plt.plot(mois, ventes, marker='o', color='teal', linestyle='-', linewidth=2)

# 3. Personnalisation (le "maquillage" du graphique)
plt.title('Évolution mensuelle du Chiffre d\'Affaires 📈', fontsize=14)
plt.xlabel('Mois', fontsize=12)
plt.ylabel('Total des Ventes ($)', fontsize=12)
plt.xticks(rotation=45) # On incline les dates pour éviter qu'elles se chevauchent
plt.grid(True, linestyle='--', alpha=0.6)

# 4. Affichage
plt.tight_layout() # Ajuste automatiquement les marges
# plt.show()

# On calcule le CA total par catégorie
top_categories = df.groupby('Category Name')['Sales'].sum().sort_values(ascending=False).head(10)

#print("--- Top 10 des Catégories par Ventes ---")
#print(top_categories)
# Création d'un graphique en barres pour les top catégories
# 1. On prépare les données (Top 10)
categories = top_categories.index
valeurs = top_categories.values

# 2. Création du graphique (barres horizontales pour la lisibilité)
plt.figure(figsize=(12, 8))
plt.barh(categories, valeurs, color='skyblue')

# 3. Personnalisation
plt.xlabel('Chiffre d\'Affaires Total ($)', fontsize=12)
plt.title('Top 10 des Catégories par Chiffre d\'Affaires 🏆', fontsize=14)
plt.gca().invert_yaxis()  # Pour avoir la plus grande barre en haut
plt.grid(axis='x', linestyle='--', alpha=0.7)

# 4. Affichage
plt.tight_layout()
#plt.show()

# On calcule le CA total ET le Profit total par catégorie
comparison_data = df.groupby('Category Name').agg({
    'Sales': 'sum',
    'Order Profit Per Order': 'sum'
}).sort_values(by='Sales', ascending=False).head(10)

#print(comparison_data)

# Création de la colonne Marge en pourcentage
df['Margin_Percentage'] = (df['Order Profit Per Order'] / df['Sales']) * 100

# Analyse de la marge moyenne par catégorie pour le Top 10 des ventes
margin_analysis = df.groupby('Category Name').agg({
    'Sales': 'sum',
    'Margin_Percentage': 'mean'
}).sort_values(by='Sales', ascending=False).head(10)

#print(margin_analysis)

# Analyse par ville
city_analysis = df.groupby('Customer City').agg({
    'Order Profit Per Order': ['sum', 'mean', 'count'],
    'Sales': 'sum'
})

# On renomme les colonnes pour que ce soit plus clair
city_analysis.columns = ['Total_Profit', 'Average_Profit', 'Order_Count', 'Total_Sales']

# On trie par Profit Total pour voir les extrêmes
city_analysis = city_analysis.sort_values(by='Total_Profit', ascending=True)

#print(city_analysis.head(10)) # Affiche les 10 villes les MOINS rentables

city_perf = df.groupby('Customer City').agg({
    'Order Profit Per Order': ['sum', 'mean'],
    'Sales': ['sum', 'mean'],
    'Order Item Quantity': 'sum'
})

# Nettoyage des noms de colonnes pour faciliter la lecture
city_perf.columns = ['Total_Profit', 'Avg_Profit_Order', 'Total_Sales', 'Avg_Sales_Order', 'Total_Items']

# On trie pour voir les villes avec les plus gros profits négatifs
villes_perte = city_perf.sort_values(by='Total_Profit').head(10)

#print("--- Top 10 des Villes générant le plus de pertes ---")
#print(villes_perte)

# Calcul de l'écart (Remise)
df['Discount_Amount'] = df['Sales'] - df['Order Item Total']

# On regarde la remise moyenne pour les villes identifiées précédemment
villes_perte_noms = villes_perte.index
discount_check = df[df['Customer City'].isin(villes_perte_noms)].groupby('Customer City')['Discount_Amount'].mean()

#print("\n--- Remise moyenne dans les villes en perte ---")
#print(discount_check)

# 1. Calcul des nouveaux indicateurs
df['Profit_Per_Item'] = df['Order Profit Per Order'] / df['Order Item Quantity']
df['Discount_Amount'] = df['Sales'] - df['Order Item Total']

# 2. On regarde la moyenne de ces indicateurs pour Frankfort
frankfort_analysis = df[df['Customer City'] == 'Frankfort'].agg({
    'Profit_Per_Item': 'mean',
    'Discount_Amount': 'mean',
    'Order Item Quantity': 'mean'
})

print("--- Focus sur Frankfort ---")
print(frankfort_analysis)

# Analyse du statut de livraison
delivery_stats = df.groupby('Delivery Status').agg({
    'Order Profit Per Order': 'mean',
    'Sales': 'count'
}).rename(columns={'Sales': 'Nombre_Commandes', 'Order Profit Per Order': 'Profit_Moyen'})

print("--- Analyse de la Logistique ---")
print(delivery_stats)

# Analyse du risque de retard par catégorie
cat_logistique = df.groupby('Category Name').agg({
    'Late_delivery_risk': 'mean', # % de commandes avec risque de retard
    'Order Profit Per Order': 'mean'
}).sort_values(by='Late_delivery_risk', ascending=False)

print("\n--- Top catégories avec le plus haut risque de retard ---")
print(cat_logistique.head(10))

# --- ÉTAPE FINALE : EXPORTATION DU DASHBOARD ---

with pd.ExcelWriter('Dashboard_SupplyChain_Complet.xlsx', engine='openpyxl') as writer:
    # 1. Résumé mensuel (ce que tu avais déjà)

    comparison_data.to_excel(writer, sheet_name='Evolution_Mensuelle')
    
    # 2. Performance des catégories et marges
    margin_analysis.to_excel(writer, sheet_name='Performance_Categories')
    
    # 3. Analyse des pertes par ville
    villes_perte.to_excel(writer, sheet_name='Pertes_Geographiques')
    
    # 4. Analyse Logistique et Retards
    cat_logistique.to_excel(writer, sheet_name='Risques_Logistiques')
    
    # 5. La "Source" pour tes TCD (données brutes nettoyées)
    # On exporte les colonnes clés pour que tu puisses faire tes propres TCD dans Excel
    colonnes_tcd = ['order date (DateOrders)', 'Category Name', 'Customer City', 
                    'Sales', 'Order Profit Per Order', 'Delivery Status', 'Late_delivery_risk']
    df[colonnes_tcd].to_excel(writer, sheet_name='Donnees_Source', index=False)

    # --- Ajustement automatique des colonnes (ton code optimisé) ---
    for sheet_name in writer.sheets:
        worksheet = writer.sheets[sheet_name]
        for col in worksheet.columns:
            max_length = 0
            column_letter = col[0].column_letter
            for cell in col:
                try:
                    if cell.value:
                        length = len(str(cell.value))
                        if length > max_length: max_length = length
                except: pass
            worksheet.column_dimensions[column_letter].width = max_length + 4

print("Félicitations ! Ton Dashboard 'Dashboard_SupplyChain_Complet.xlsx' est généré.")