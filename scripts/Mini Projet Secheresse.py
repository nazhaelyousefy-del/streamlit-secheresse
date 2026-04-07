# =====================================
# Mini projet : Téléchargement NDVI + calcul VCI
# Auteur : ton nom
# =====================================

import os
import numpy as np
import rasterio
import matplotlib.pyplot as plt
import ee
import geemap

print("Bibliothèques OK !")

# ===========================
# 1️⃣ Initialisation Earth Engine
# ===========================
ee.Initialize(project='secheresse1')  # 🔹 Met ton Project ID ici

# ===========================
# 2️⃣ Définir la zone d'étude et l'année
# ===========================
roi = ee.Geometry.Rectangle([-10, 28, -1, 36])  # Modifier selon ton étude
year = 2023

# ===========================
# 3️⃣ Collection NDVI MODIS
# ===========================
collection = ee.ImageCollection("MODIS/061/MOD13Q1") \
    .filterBounds(roi) \
    .filterDate(f"{year}-01-01", f"{year}-12-31") \
    .select("NDVI")

# ===========================
# 4️⃣ Créer dossier de sortie
# ===========================
output_dir = "NDVI_outputs"
os.makedirs(output_dir, exist_ok=True)

vci_dir = "VCI_outputs"
os.makedirs(vci_dir, exist_ok=True)

# ===========================
# 5️⃣ Fonction pour NDVI mensuel
# ===========================
def get_monthly_ndvi(month):
    start = ee.Date.fromYMD(year, month, 1)
    end = start.advance(1, 'month')
    return collection.filterDate(start, end).mean()

# ===========================
# 6️⃣ Télécharger NDVI et calculer VCI
# ===========================
ndvi_arrays = []

for month in range(1, 13):
    # 🌱 NDVI mensuel
    image = get_monthly_ndvi(month)
    
    ndvi_file = os.path.join(output_dir, f"NDVI_{year}_{month}.tif")
    
    geemap.ee_export_image(
        image,
        filename=ndvi_file,
        scale=250,
        region=roi,
        file_per_band=False
    )
    
    print(f"✅ NDVI mois {month} téléchargé : {ndvi_file}")
    
    # 🌱 Charger NDVI pour calcul VCI
    with rasterio.open(ndvi_file) as src:
        ndvi_data = src.read(1).astype(float)
        ndvi_data[ndvi_data == src.nodata] = np.nan
        ndvi_arrays.append(ndvi_data)

# ===========================
# 7️⃣ Calcul du VCI pour chaque mois
# ===========================
ndvi_stack = np.stack(ndvi_arrays, axis=0)  # shape = (12, lignes, colonnes)
ndvi_min = np.nanmin(ndvi_stack, axis=0)
ndvi_max = np.nanmax(ndvi_stack, axis=0)

for month in range(12):
    vci = (ndvi_stack[month] - ndvi_min) / (ndvi_max - ndvi_min) * 100
    
    # Sauvegarder VCI en TIFF
    vci_file = os.path.join(vci_dir, f"VCI_{year}_{month+1}.tif")
    
    with rasterio.open(
        ndvi_file
    ) as src:  # On copie les métadonnées du NDVI
        meta = src.meta.copy()
        meta.update(dtype=rasterio.float32, nodata=np.nan)
        
        with rasterio.open(vci_file, 'w', **meta) as dst:
            dst.write(vci.astype(np.float32), 1)
    
    print(f"🌟 VCI mois {month+1} calculé : {vci_file}")

print("✅ Tout le téléchargement NDVI et calcul VCI est terminé !")