# calculate_ndvi_vci.py
# Script complet pour télécharger NDVI MODIS et calculer VCI mensuel pour 2023


#    la commande de relance de l'application streamlit :: streamlit run app.py



import ee
import geemap
import os
import rasterio
import numpy as np

# =========================
# 1️⃣ Initialiser Google Earth Engine
# =========================
ee.Initialize(project='secheresse1')  # Remplace 'secheresse1' par ton project ID GEE
print(" Earth Engine prêt !")
# =========================
# 2️⃣ Définir dossiers locaux pour stocker les images
# =========================
NDVI_FOLDER = "NDVI_inputs"
VCI_FOLDER = "VCI_outputs"

os.makedirs(NDVI_FOLDER, exist_ok=True)
os.makedirs(VCI_FOLDER, exist_ok=True)

# =========================
# 3️⃣ Définir la zone d'étude et l'année
# =========================
# roi = ee.Geometry.Rectangle([-10, 28, -1, 36])  # Exemple : rectangle couvrant une région
#************************************
#roi = ee.Geometry.Rectangle([-5.5, 33.5, -4.5, 34.5])
#year = 2023
#************************************
#ee.Initialize(project='secheresse1')

#  METTRE ICI
year = 2023
print("TEST OK")
admin = ee.FeatureCollection("FAO/GAUL/2015/level2")

roi = admin.filter(
    ee.Filter.And(
        ee.Filter.eq('ADM0_NAME', 'Morocco'),
        ee.Filter.stringContains('ADM2_NAME', 'Fes')
    )
).geometry()

# =========================
# 4️⃣ Charger la collection MODIS NDVI
# =========================
collection = ee.ImageCollection("MODIS/061/MOD13Q1") \
    .filterBounds(roi) \
    .filterDate(f"{year}-01-01", f"{year}-12-31") \
    .select("NDVI")

# =========================
# 5️⃣ Fonction pour calculer le NDVI moyen d'un mois
# =========================
def get_monthly_ndvi(month):
    start = ee.Date.fromYMD(year, month, 1)
    end = start.advance(1, 'month')
    monthly_image = collection.filterDate(start, end).mean()
    return monthly_image

# =========================
# 6️⃣ Télécharger les NDVI mensuels depuis GEE
# =========================
print(" Téléchargement des NDVI mensuels depuis GEE...")

ndvi_files = []

for month in range(1, 13):
    image = get_monthly_ndvi(month)
    filename = f"{NDVI_FOLDER}/NDVI_{year}_{month}.tif"
    ndvi_files.append(filename)
    
    geemap.ee_export_image(
        image,
        filename=filename,
        scale=250,   # résolution MODIS
        region=roi,
        file_per_band=False
    )
    
    print(f" NDVI mois {month} téléchargé")

# =========================
# 7️⃣ Calculer NDVI_min et NDVI_max sur toute l'année
# =========================
print(" Calcul des NDVI min et max pour l'année...")
ndvi_stack = []

for f in ndvi_files:
    with rasterio.open(f) as src:
        ndvi_stack.append(src.read(1).astype(float))

ndvi_stack = np.array(ndvi_stack)
ndvi_min = np.min(ndvi_stack)
ndvi_max = np.max(ndvi_stack)

print(f"NDVI_min = {ndvi_min}, NDVI_max = {ndvi_max}")

# =========================
# 8️⃣ Calculer le VCI pour chaque mois et sauvegarder
# =========================
print(" Calcul du VCI mensuel et sauvegarde...")

for i, f in enumerate(ndvi_files):
    with rasterio.open(f) as src:
        ndvi = src.read(1).astype(float)
        profile = src.profile
    
    # Calcul VCI
    vci = ((ndvi - ndvi_min) / (ndvi_max - ndvi_min)) * 100
    
    # Sauvegarder le VCI
    vci_filename = f"{VCI_FOLDER}/VCI_{year}_{i+1}.tif"
    with rasterio.open(vci_filename, "w", **profile) as dst:
        dst.write(vci, 1)
    
    print(f" VCI mois {i+1} créé : {vci_filename}")

print(" Tous les NDVI et VCI mensuels sont prêts !")