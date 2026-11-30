# Al Mirqab | المرقاب

GeoAI mapping of wadis and flood paths in the UAE, built for the UN Water Conference 2026 (Abu Dhabi).

- Terrain layer: Copernicus DEM GLO-30/90 + WhiteboxTools (flow, Strahler order).
- AI layer: RF-DETR-Seg Small trained on Sentinel-2 (SWIR/NIR/Red) with weak labels from terrain.
- Test: wadis drawn by hand on 5 Fujairah tiles (early results).

Team: Shaimaa and Sarah, National Space Academy (Courses 2 and 3).

## Data credits
- Contains modified Copernicus Sentinel data and Copernicus DEM (ESA).
- UAE boundaries: geoBoundaries (CC BY 4.0).
- Basemap: (c) CARTO, (c) OpenStreetMap contributors.

## Run locally
pip install -r requirements.txt
streamlit run app.py
