import streamlit as st
import matplotlib.pyplot as plt
from processing import load_vci, classify_vci

st.title("🌍 Carte de sécheresse (VCI)")

# Slider pour choisir le mois
month = st.slider("Choisir le mois", 1, 12, 1)

# Charger VCI
vci = load_vci(month)

# Classification
classified = classify_vci(vci)

# Affichage carte VCI
#st.subheader("Carte VCI")

#fig, ax = plt.subplots()
#cax = ax.imshow(vci, cmap='RdYlGn')
#plt.colorbar(cax)

#st.pyplot(fig)



#************************
st.subheader("Carte VCI")

fig, ax = plt.subplots()
cax = ax.imshow(vci, cmap='RdYlGn', vmin=0, vmax=100)
plt.colorbar(cax)

st.pyplot(fig)

# Affichage classification
#st.subheader("Carte de sécheresse (classes)")

#fig2, ax2 = plt.subplots()
#cax2 = ax2.imshow(classified, cmap='jet')
#plt.colorbar(cax2)

#st.pyplot(fig2)



st.subheader("Carte de sécheresse (classes)")

fig2, ax2 = plt.subplots()
cax2 = ax2.imshow(classified, cmap='jet', vmin=1, vmax=4)
plt.colorbar(cax2)

st.pyplot(fig2)

#////////////////////////////////////

import numpy as np

st.subheader("📊 Évolution mensuelle du VCI")

vci_means = []

for m in range(1, 13):
    v = load_vci(m)
    vci_means.append(np.nanmean(v))

st.line_chart(vci_means)

#////////////////////////////////////

import folium
from streamlit_folium import st_folium

#st.subheader("🗺️ Carte interactive")

#m = folium.Map(location=[34, -5], zoom_start=7)

#st_data = st_folium(m, width=700)

#//////////////////////////////////////

from streamlit_folium import st_folium
import ee
ee.Initialize(project='secheresse1')


# //////////////////////////////////

st.subheader("🗺️ Carte interactive avec zone d'étude")

# Charger la zone depuis GEE
admin = ee.FeatureCollection("FAO/GAUL/2015/level2")

roi = admin.filter(
    ee.Filter.And(
        ee.Filter.eq('ADM0_NAME', 'Morocco'),
        ee.Filter.stringContains('ADM2_NAME', 'Fès')
    )
)

roi_geojson = roi.getInfo()

# Centrer la carte
geom = roi.geometry()
centroid = geom.centroid().getInfo()

coords = centroid['coordinates']  # [lon, lat]

lat = coords[1]
lon = coords[0]

m = folium.Map(location=[lat, lon], zoom_start=8)

# Ajouter la zone
folium.GeoJson(
    roi_geojson,
    name="Zone d'étude",
    style_function=lambda x: {
        "fillColor": "blue",
        "color": "red",
        "weight": 2,
        "fillOpacity": 0.1,
    },
).add_to(m)

st_folium(m, width=700)