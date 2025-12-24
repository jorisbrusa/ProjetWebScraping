import pandas as pd
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

# 1. Lecture des données
df_ventes = pd.read_excel('ventes_brutes.xlsx')

# 2. Agrégation des données (Rapport par Région)
# Utiliser reset_index() pour que 'Région' redevienne une colonne normale et non l'index
df_rapport = df_ventes.groupby('Région')['Montant'].sum().reset_index()

# 3. Calcul du Total Global
total_global = df_ventes['Montant'].sum()

# 4. Écriture du rapport avec formatage (openpyxl)
with pd.ExcelWriter('rapport_ventes_final.xlsx', engine='openpyxl') as writer:
    # Écriture du tableau agrégé
    # index=False pour ne pas ajouter la colonne d'index Pandas
    df_rapport.to_excel(writer, sheet_name='Synthèse', index=False) 

    # Accès à la feuille de calcul
    feuille_synthese = writer.book['Synthèse']
    
    # --- Formatage des en-têtes (Ligne 1) ---
    # Application du gras sur l'en-tête "Région" (A1) et "Montant" (B1)
    feuille_synthese.cell(row=1, column=1).font = Font(bold=True)
    feuille_synthese.cell(row=1, column=2).font = Font(bold=True)

    # --- Formatage monétaire du tableau agrégé ---
    # Boucle sur les montants de la colonne B (colonne 2) à partir de la ligne 2
    for ligne in range(2, len(df_rapport) + 2):
        cellule_montant = feuille_synthese.cell(row=ligne, column=2)
        cellule_montant.number_format = '#,##0.00 €'
        
    # --- Ajout du Total Global (Ligne 7) ---
    # Étiquette en A7, en gras
    feuille_synthese.cell(row=7, column=1, value="TOTAL GLOBAL :").font = Font(bold=True) 
    # Montant en B7
    cellule_total = feuille_synthese.cell(row=7, column=2, value=total_global)
    # Formatage du Total Global en B7
    cellule_total.number_format = '#,##0.00 €'
    cellule_total.font = Font(bold=True)
    
    # --- Ajustement de la largeur des colonnes ---
    feuille_synthese.column_dimensions['A'].width = 15
    feuille_synthese.column_dimensions['B'].width = 20
print(df_rapport)