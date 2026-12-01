# HEC-HMS storm sets (HEC-HMS 4.12, headless)
- `hms_thresholds_build.py` → one project per torrent with 84 central-peak storms (D = 1, 2, 3, 6, 12, 24 h × 14 depths of 10–250 mm,
  shape = central D hours of the T50 alternating-block design storm) × AMC II / III; `hms_thresholds_run.jy` + `run_HMS_rain_thresholds.bat`
  compute them (`HEC-HMS.cmd -script`).
- `g_hms_build.py` → one project per torrent with uniform / front-loaded / rear-loaded storms (D = 3, 6, 24 h × 14 depths × AMC II / III)
  and the central-peak storms with the curve number midway between AMC II and III (D = 1–24 h): 336 runs; `g_hms_run.jy` (written into
  each project as `run_p2sens_hms.py`) loads the storms, computes the runs and writes `outlet_peaks.csv` and `outlet_ts.csv`.
  With `COMPUTE = False` the same Jython script only exports the outlet peaks and hydrographs of an existing results DSS (used for the
  first storm set). `run_P2_HMS.bat` runs the exports and the four projects (paths of the authors' computer; edit before use).
- The basin models are those of the torrents' hydrological models (SCS curve number, SCS unit hydrograph, Muskingum), not included here.
