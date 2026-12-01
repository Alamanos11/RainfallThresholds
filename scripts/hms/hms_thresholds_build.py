"""Builds one HEC-HMS 4.12 project per case for rainfall thresholds (paper 1, D3):
catchment-average rainfall depth P (10-250 mm) falling in D = 1, 2, 3, 6, 12, 24 h, AMC II and III -> outlet peak.
Basins are copied unchanged from the case's design project (SER-0x/02_hydrology/HMS_<name>).
Storm shape = the central D hours of the case's T50 24 h alternating-block design storm (YPEN IDF), rescaled to P.
Writes SER-0x/02_hydrology/HMS_<name>_RainThresholds/ (+ run_thresholds_hms.py for HEC-HMS -script).
usage: python3 hms_thresholds_build.py <02_CASES dir as seen here> <02_CASES dir on Windows>"""
import os, sys, glob, shutil, re, datetime as dt
ROOT, WROOT = sys.argv[1], sys.argv[2]
CASES = {'SER-01_AgioiAnargyroi': 'AgioiAnargyroi', 'SER-02_AgiaVarvara': 'AgiaVarvara',
         'SER-03_AgiosIoannis': 'AgiosIoannis', 'SER-04_Krousovitis': 'Krousovitis'}
if len(sys.argv) > 3: CASES = {k: v for k, v in CASES.items() if k.startswith(sys.argv[3])}
DUR = [1, 2, 3, 6, 12, 24]
PS = [10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 125, 150, 200, 250]
STAMP = "     Last Modified Date: 22 November 2026\n     Last Modified Time: 12:00:00\n"
def W(p, t):
    with open(p, 'w', encoding='ascii', newline='\r\n') as f: f.write(t)
for case, nm in CASES.items():
    src = f"{ROOT}/{case}/02_hydrology/HMS_{nm}"; proj = f"{nm}_RainThresholds"; dst = f"{ROOT}/{case}/02_hydrology/HMS_{proj}"
    wdst = f"{WROOT}\\{case}\\02_hydrology\\HMS_{proj}"
    if os.path.exists(dst): shutil.rmtree(dst)
    os.makedirs(dst + '/data')
    basins = sorted(b for b in glob.glob(src + '/*.basin') if 'A13p18' not in b)   # SER-03: 8.77 km2 basins only
    bnames = []
    for b in basins:
        bn = os.path.basename(b)[:-6]; bnames.append(bn)
        shutil.copy(b, dst); sq = b[:-6] + '.sqlite'
        if os.path.exists(sq): shutil.copy(sq, dst)
    if os.path.exists(src + '/maps'): shutil.copytree(src + '/maps', dst + '/maps')
    txt = open(basins[0], encoding='ascii', errors='replace').read().replace('\r\n', '\n')
    sbs = [l.split(':', 1)[1].strip() for l in txt.split('\n') if l.startswith('Subbasin:')]
    # outlet = element with no Downstream
    blocks = re.findall(r'^(Subbasin|Reach|Junction|Sink|Source|Reservoir|Diversion): (.+?)\n(.*?)^End:', txt, re.M | re.S)
    outlet = [n.strip() for k, n, body in blocks if 'Downstream:' not in body][0]
    # storm shape
    f50 = sorted(glob.glob(src + '/data/P_T50*.csv'))[0]
    v = [float(l.split(',')[1]) for l in open(f50) if l[:2] == '20']
    gages, mets, runs = [], [], []
    for D in DUR:
        n = D * 6; best = max(range(len(v) - n + 1), key=lambda i: sum(v[i:i + n])); win = v[best:best + n]; s = sum(win)
        for P in PS:
            tag = f"D{D:02d}h_P{P:03d}"; vals = [x / s * P for x in win] + [0.0] * (288 - n)
            path = f"/{nm.upper()}/{tag.upper()}/PRECIP-INC//10Minute/THRESH/"
            with open(f"{dst}/data/P_{tag}.csv", 'w') as fo:
                fo.write(f"# Threshold storm D={D} h, P={P} mm (catchment average), shape = central {D} h of {os.path.basename(f50)}\n# dss_path={path}\n# start=01Jan2000 00:00\n# dt_min=10\ntime_end,P_mm\n")
                t0 = dt.datetime(2000, 1, 1)
                for i, x in enumerate(vals): fo.write(f"{(t0 + dt.timedelta(minutes=10 * (i + 1))):%Y-%m-%d %H:%M},{x:.4f}\n")
            gages.append((f"P_{tag}", f"Threshold storm D={D} h, P={P} mm", path))
            met = (f"Meteorology: {tag}\n     Description: D={D} h, P={P} mm uniform over the catchment\n{STAMP}     Version: 4.12\n     Unit System: Metric\n"
                   "     Set Missing Data to Default: Yes\n     Precipitation Method: Specified Average\n     Air Temperature Method: None\n"
                   "     Atmospheric Pressure Method: None\n     Dew Point Method: None\n     Wind Speed Method: None\n"
                   "     Shortwave Radiation Method: None\n     Longwave Radiation Method: None\n     Snowmelt Method: None\n"
                   "     Evapotranspiration Method: No Evapotranspiration\n" + ''.join(f"     Use Basin Model: {b}\n" for b in bnames) + "End:\n\n"
                   f"Precip Method Parameters: Specified Average\n{STAMP}End:\n\n" + ''.join(f"Subbasin: {sb}\n{STAMP}     Gage: P_{tag}\nEnd:\n\n" for sb in sbs))
            W(f"{dst}/{tag}.met", met); mets.append(tag)
            for b in bnames:
                amc = 'AMCIII' if b.endswith('AMCIII') else 'AMCII'
                runs.append((f"{tag}_{amc}", b, tag))
    hms = (f"Project: {proj}\n     Description: Rainfall thresholds for paper 1 (D3): catchment-average depth P in D hours -> outlet peak. Basins = HMS_{nm} (design project, unchanged). Built 22/11/2026.\n"
           f"     Version: 4.12\n     Filepath Separator: \\\n     DSS File Name: {proj}.dss\n     Time Zone ID: Europe/Athens\nEnd:\n\n")
    for m in mets: hms += f"Precipitation: {m}\n     Filename: {m}.met\n     Description: threshold storm {m}\n{STAMP}End:\n\n"
    for b in bnames: hms += f"Basin: {b}\n     Filename: {b}.basin\n     Description: copy of HMS_{nm}\\{b}\n{STAMP}End:\n\n"
    hms += "Control: Thr_48h\n     FileName: Thr_48h.control\n     Description: 48 h, 10 min\nEnd:\n\n"
    W(f"{dst}/{proj}.hms", hms)
    W(f"{dst}/Thr_48h.control", f"Control: Thr_48h\n     Description: 48 h, 10 min\n{STAMP}     Version: 4.12\n     Start Date: 1 January 2000\n     Start Time: 00:00\n     End Date: 3 January 2000\n     End Time: 00:00\n     Time Interval: 10\nEnd:\n")
    g = f"Gage Manager: {proj}\n     Version: 4.12\n     Filepath Separator: \\\nEnd:\n\n"
    for gn, gd, gp in gages:
        g += (f"Gage: {gn}\n     Description: {gd}\n{STAMP}     Reference Height Units: Meters\n     Reference Height: 10.0\n     Gage Type: Precipitation\n"
              "     Precipitation Type: Incremental\n     Units: MM\n     Data Type: PER-CUM\n     Data Source Type: External DSS\n     Variant: Variant-1\n"
              "       Last Variant Modified Date: 22 November 2026\n       Last Variant Modified Time: 12:00:00\n       Default Variant: Yes\n"
              f"       DSS File Name: rainfall.dss\n       DSS Pathname: {gp}\n       Start Time: 1 January 2000, 00:10\n       End Time: 3 January 2000, 00:00\n     End Variant: Variant-1\nEnd:\n\n")
    W(f"{dst}/{proj}.gage", g)
    W(f"{dst}/{proj}.pdata", f"Paired Data Manager: {proj}\n     Version: 4.12\n     Filepath Separator: \\\nEnd:\n\n")
    r = ''
    for rn, b, m in runs:
        r += (f"Run: {rn}\n     Description: {m}, basin {b}\n     Log File: {rn}.log\n     DSS File: results_{proj}.dss\n     Is Save Spatial Results: No\n{STAMP}"
              f"     Basin: {b}\n     Precip: {m}\n     Control: Thr_48h\n     Save State Type: None\n     Time-Series Output: Save All\n     Time Series Results Manager Start:\n     Time Series Results Manager End:\nEnd:\n\n")
    W(f"{dst}/{proj}.run", r)
    jy = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hms_thresholds_run.jy')).read()
    jy = jy.replace('@PDIR@', wdst).replace('@PROJ@', proj).replace('@RUNS@', repr([x[0] for x in runs])).replace('@OUTLET@', outlet)
    W(f"{dst}/run_thresholds_hms.py", jy)
    print(case, 'basins', bnames, 'subbasins', len(sbs), 'outlet', outlet, 'runs', len(runs), 'storm shape from', os.path.basename(f50))
