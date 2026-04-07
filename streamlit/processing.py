import rasterio
import numpy as np

#def load_vci(month):
 #   file = f"../VCI_outputs/VCI_2023_{month}.tif"  
  #  
   # with rasterio.open(file) as src:
    #    data = src.read(1)
    
    #return data



    #********************  pour cliper par la zone de fes 
import rasterio
import numpy as np
import ee
from rasterio.mask import mask
import json

# Initialiser GEE
ee.Initialize(project='secheresse1')

def load_vci(month):
    file = f"../VCI_outputs/VCI_2023_{month}.tif"
    
    # Charger raster
    with rasterio.open(file) as src:
        vci = src.read(1).astype(float)
        profile = src.profile
        
        # =========================
        # 1️⃣ Charger la zone Fès depuis GEE
        # =========================
        admin = ee.FeatureCollection("FAO/GAUL/2015/level2")

        roi = admin.filter(
            ee.Filter.And(
                ee.Filter.eq('ADM0_NAME', 'Morocco'),
                ee.Filter.stringContains('ADM2_NAME', 'Fès')
            )
        )

        # Convertir en GeoJSON
        roi_geojson = roi.getInfo()

        # =========================
        # 2️⃣ Extraire la géométrie
        # =========================
        shapes = [feature['geometry'] for feature in roi_geojson['features']]

        # =========================
        # 3️⃣ CLIP raster
        # =========================
        clipped, transform = mask(src, shapes, crop=True)

        clipped = clipped[0]  # première bande

        # Remplacer valeurs invalides
        clipped = np.where(clipped <= 0, np.nan, clipped)

    return clipped


    #-------------------------------------


def classify_vci(vci):
    classification = np.zeros_like(vci)

    classification[(vci >= 0) & (vci < 20)] = 1
    classification[(vci >= 20) & (vci < 40)] = 2
    classification[(vci >= 40) & (vci < 60)] = 3
    classification[(vci >= 60)] = 4

    return classification