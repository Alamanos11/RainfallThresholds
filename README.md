# From region-wide alerts to stream-specific warning: rainfall thresholds for ungauged torrents

Supporting material (data, code, figures, tables).

**What it does.** For four ungauged torrents in the regional unit of Serres (northern Greece), stepped-inflow HEC-RAS 2D runs give the
number of buildings reached as a function of the outlet discharge for three plausible channel states (C0 terrain only, C1 assumed channel,
C+ larger channel), and HEC-HMS storm sets give the outlet peak as a function of catchment rain (durations 1–24 h, 14 depths of
10–250 mm, normal and wet antecedent soil, four storm shapes). Combined, they give the rain that floods 10, 50 or 100 buildings, or
10 buildings to 0.5 m, and that rain is then tested for warning use: how often it is exceeded (national IDF curves), how much lead
time a rain-based warning leaves (four warning rules), where buildings flood first (per building), how robust it is to the storm shape and
the soil state, and how it compares with documented floods.

The HEC-RAS and HEC-HMS projects are not included (size), nor is the elevation model (licensed, not redistributable); everything
needed to recompute the analyses and to redraw the figures from the model outputs is. Without the elevation model, Fig. 1 is drawn
without its shaded relief.

## Analyses (`scripts/analysis/`, run in this order from any folder; outputs go to `tables/analysis/`)
| Script | Analysis | Outputs |
|---|---|---|
| `idf_parameters.py` | catchment parameters of the national IDF curves (Koutsoyiannis et al. 2023) and their check against the design storms | `data/idf/idf_effective_params.json`, `B0_idf_check.csv` |
| `a_b_tiers_frequency.py` | warning tiers (discharge and rain thresholds) and how often each rain threshold is exceeded | `A_tiers_Pstar.csv`, `B_return_periods.csv`, `B_design_depths.csv` |
| `c_leadtime.py` | lead time and performance of four rain-based warning rules | `C_leadtime_rules.csv`, `C_leadtime_rules_summary.csv` |
| `d_building_thresholds.py` | rain at which each building is first reached; where the first 50 buildings are | `data/buildings/D_buildings_Pstar.gpkg`, `D_class_counts.csv`, `D_check_counts.csv`, `D_first_buildings.csv` |
| `e_events.py` | documented floods against the thresholds | `E_events.csv` |
| `f_soil_moisture.py` | how often heavy rain falls on wet soil, by month | `F_amc_monthly.csv`, `F_amc_summary.csv` |
| `g_shape_soil.py` | sensitivity to storm shape and to intermediate soil moisture; robustness of the warning rule | `G_shape_Pstar.csv`, `G_amcmid_Pstar.csv`, `G_rule_robustness*.csv` |

Shared definitions (tiers, inversion, IDF, paths) are in `p2common.py`.

## Reproducing
- Python 3.10+ with numpy, scipy, pandas, matplotlib, rasterio, geopandas, shapely, pyproj.
- `python scripts/analysis/<script>.py` (order above), then `python tables/make_tables.py` and `python figures/figNN_*.py`.
- The HEC-HMS storm sets: `scripts/hms/hms_thresholds_build.py` (central-peak storms, AMC II/III) and `scripts/hms/g_hms_build.py`
  (uniform / front / rear storms and the curve number midway between AMC II and III) write HEC-HMS 4.12 projects from the torrents'
  hydrological models (not included); the `.bat` files run them headless and the Jython scripts export the outlet peaks and hydrographs
  that are in `data/hms/`.

## Software and data
HEC-HMS 4.12 and HEC-RAS 7.0 (US Army Corps of Engineers, Hydrologic Engineering Center). National IDF parameters: Koutsoyiannis et al.
(2023), NTUA for the Hellenic Ministry of Environment and Energy. Buildings: © OpenStreetMap contributors (ODbL) and Microsoft Global ML
Building Footprints (ODbL). Daily rain: Copernicus Regional Reanalysis for Europe (CERRA), Copernicus Climate Change Service, accessed
through the Open-Meteo historical weather API (CC BY 4.0). Country outlines: Natural Earth (public domain). Terrain: 5 m DEM of the
study area (licensed; not included in this repository). Flood records and event rainfall: Flood Risk Management Plan of River Basin District EL11,
first revision (2025), and Pappas (2011).
