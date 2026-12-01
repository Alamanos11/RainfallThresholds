# From region-wide alerts to stream-specific warning: rainfall thresholds for ungauged torrents

Supporting material (data, code, figures, tables) for the paper *"From region-wide alerts to stream-specific warning: rainfall thresholds
for ungauged torrents under channel and soil-moisture uncertainty"* (submitted to *Natural Hazards*). Authors, citation and licence:
to be added.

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

## Contents
| Folder | What |
|---|---|
| `figures/` | Figures 1–9 and Online Resource figures S1–S2, sized for Natural Hazards (174 mm wide): PNG, 300 dpi, and in `figures/submission/` TIFF, 600 dpi (Fig1.tif … Fig9.tif, ESM_Fig_S1.tif, ESM_Fig_S2.tif), with the script that draws each (`figNN_*.py`; style `p2_style.py`) |
| `tables/` | Tables 1–5 (CSV; `make_tables.py`); `raw/` results of the stepped HEC-RAS runs and of the first storm set; `analysis/` results of `scripts/analysis` (Online Resource tables) |
| `data/` | inputs of the analyses: HEC-HMS outlet peaks and hydrographs of all storms (`hms/`), first-wet-step rasters of the stepped runs (`d3_rasters/`), building footprints in the model domains and the per-building thresholds (`buildings/`), design hyetographs and IDF parameters (`design_storms/`, `idf/`), CERRA daily rain (`cerra/`), catchments, model domains, channels and reaches (`gis/`; the elevation model is not included, see below) |
| `scripts/analysis/` | the analyses of the paper (below) |
| `scripts/hms/` | building and running the HEC-HMS storm sets headless (HEC-HMS 4.12, Jython) |
| `scripts/d3/` | post-processing of the stepped HEC-RAS runs and the first storm set (needs the full project data) |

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

## Figures and tables
| | Content |
|---|---|
| Fig. 1 | study area: catchments, 2D model domains, channels, towns, reanalysis points |
| Fig. 2 | method |
| Fig. 3 | buildings reached vs outlet discharge, per torrent and channel state |
| Fig. 4 | first out-of-bank discharge per reach |
| Fig. 5 | rain that floods 50 buildings, by duration, soil moisture and channel state |
| Fig. 6 | how often that rain is exceeded (mean recurrence interval) |
| Fig. 7 | lead time and performance of the warning rules |
| Fig. 8 | rain at which each building is first reached |
| Fig. 9 | robustness: storm shape, intermediate soil moisture, wet soil by month |
| Fig. S1, S2 | outlet peak vs rain (how thresholds are read); variance shares of ln P* |
| Table 1 | torrents and design values |
| Table 2 | discharge thresholds and first overflow per reach |
| Table 3 | warning ladder: rain for 10/50/100 buildings ≥ 0.10 m and 10 buildings ≥ 0.50 m |
| Table 4 | warning-rule performance |
| Table 5 | documented events against the thresholds |

## Reproducing
- Python 3.10+ with numpy, scipy, pandas, matplotlib, rasterio, geopandas, shapely, pyproj.
- `python scripts/analysis/<script>.py` (order above), then `python tables/make_tables.py` and `python figures/figNN_*.py`.
- The HEC-HMS storm sets: `scripts/hms/hms_thresholds_build.py` (central-peak storms, AMC II/III) and `scripts/hms/g_hms_build.py`
  (uniform / front / rear storms and the curve number midway between AMC II and III) write HEC-HMS 4.12 projects from the torrents'
  hydrological models (not included); the `.bat` files run them headless and the Jython scripts export the outlet peaks and hydrographs
  that are in `data/hms/`.

## Software and data
HEC-HMS 4.12 and HEC-RAS 6.7 (US Army Corps of Engineers, Hydrologic Engineering Center). National IDF parameters: Koutsoyiannis et al.
(2023), NTUA for the Hellenic Ministry of Environment and Energy. Buildings: © OpenStreetMap contributors (ODbL) and Microsoft Global ML
Building Footprints (ODbL). Daily rain: Copernicus Regional Reanalysis for Europe (CERRA), Copernicus Climate Change Service, accessed
through the Open-Meteo historical weather API (CC BY 4.0). Country outlines: Natural Earth (public domain). Terrain: 5 m DEM of the
study area (licensed; not included in this repository). Flood records and event rainfall: Flood Risk Management Plan of River Basin District EL11,
first revision (2025), and Pappas (2011).
