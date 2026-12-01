"""Paper 2, analysis G: HEC-HMS 4.12 storm-shape and soil-moisture sensitivity of the rainfall thresholds.
Builds one project per torrent in analysis/G_hms_sensitivity/HMS_<name>_P2sens/ (basins copied unchanged from the
D3 rainfall-threshold projects; the D3 runs themselves are not touched):
  shape set : D = 3, 6, 24 h x P = 10-250 mm (14 depths) x shapes U (uniform), F (front-loaded: blocks of the central-D-hour
              window of the T50 alternating-block storm sorted in descending order), R (rear-loaded: ascending order) x AMC II, III
  AMC set   : D = 1, 2, 3, 6, 12, 24 h x 14 depths x shape C (central window, as in D3) x AMC II-III midpoint
              (CN per subbasin = mean of its CN II and CN III)
Writes run_p2sens_hms.py (HEC-HMS -script) which loads the storms, computes all runs and writes
outlet_peaks.csv and outlet_ts.csv (outlet hydrograph of every run, 10 min).
usage: python3 g_hms_build.py <02_CASES dir> <P2 G dir here> <P2 G dir on Windows>"""
import os, sys, glob, shutil, re, datetime as dt
ROOT, GDIR, WGDIR = sys.argv[1], sys.argv[2], sys.argv[3]
ONLY = sys.argv[4] if len(sys.argv) > 4 else ''
CASES = {'SER-01_AgioiAnargyroi': 'AgioiAnargyroi', 'SER-02_AgiaVarvara': 'AgiaVarvara',
         'SER-03_AgiosIoannis': 'AgiosIoannis', 'SER-04_Krousovitis': 'Krousovitis'}
PS = [10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 125, 150, 200, 250]
STAMP = "     Last Modified Date: 24 November 2026\n     Last Modified Time: 17:00:00\n"
def W(p, t):
    with open(p, 'w', encoding='ascii', newline='\r\n') as f: f.write(t)
def shape(win, k):
    n = len(win); s = sum(win)
    if k == 'C': return [x / s for x in win]
    if k == 'U': return [1.0 / n] * n
    if k == 'F': return sorted([x / s for x in win], reverse=True)
    if k == 'R': return sorted([x / s for x in win])
for case, nm in CASES.items():
    if not case.startswith(ONLY): continue
    d3 = f"{ROOT}/{case}/02_hydrology/HMS_{nm}_RainThresholds"; des = f"{ROOT}/{case}/02_hydrology/HMS_{nm}"
    proj = f"{nm}_P2sens"; dst = f"{GDIR}/HMS_{proj}"; wdst = f"{WGDIR}\\HMS_{proj}"
    os.makedirs(dst + '/data', exist_ok=True)   # files are overwritten
    b2 = [b for b in glob.glob(d3 + '/*_AMCII.basin')][0]; b3 = b2.replace('_AMCII.basin', '_AMCIII.basin')
    pre = os.path.basename(b2)[:-len('_AMCII.basin')]
    for b in (b2, b3):
        shutil.copy(b, dst); sq = b[:-6] + '.sqlite'
        if os.path.exists(sq): shutil.copy(sq, dst)
    # midpoint basin
    t2 = open(b2, encoding='ascii', errors='replace').read().replace('\r\n', '\n')
    t3 = open(b3, encoding='ascii', errors='replace').read().replace('\r\n', '\n')
    cn2 = re.findall(r'Curve Number: ([\d.]+)', t2); cn3 = re.findall(r'Curve Number: ([\d.]+)', t3)
    assert len(cn2) == len(cn3) > 0
    it = iter([(float(a) + float(b)) / 2 for a, b in zip(cn2, cn3)])
    tm = re.sub(r'Curve Number: [\d.]+', lambda m: 'Curve Number: %.2f' % next(it), t2)
    tm = tm.replace(f'{pre}_AMCII', f'{pre}_AMCmid').replace('CN(II) - base case', 'CN midpoint of CN(II) and CN(III)')
    W(f"{dst}/{pre}_AMCmid.basin", tm)
    sq = b2[:-6] + '.sqlite'
    if os.path.exists(sq): shutil.copy(sq, f"{dst}/{pre}_AMCmid.sqlite")
    bn = {'AMCII': f'{pre}_AMCII', 'AMCIII': f'{pre}_AMCIII', 'AMCmid': f'{pre}_AMCmid'}
    t = open(b2, encoding='ascii', errors='replace').read().replace('\r\n', '\n')
    sbs = [l.split(':', 1)[1].strip() for l in t.split('\n') if l.startswith('Subbasin:')]
    f50 = sorted(glob.glob(des + '/data/P_T50*.csv'))[0]          # same file as the D3 projects
    v = [float(l.split(',')[1]) for l in open(f50) if l[:2] == '20']
    storms = []   # (tag, D, P, shape, [amcs])
    for D in (3, 6, 24):
        for k in 'UFR':
            for P in PS: storms.append((f"D{D:02d}h_P{P:03d}_{k}", D, P, k, ['AMCII', 'AMCIII']))
    for D in (1, 2, 3, 6, 12, 24):
        for P in PS: storms.append((f"D{D:02d}h_P{P:03d}_C", D, P, 'C', ['AMCmid']))
    gages, mets, runs = [], [], []
    for tag, D, P, k, amcs in storms:
        n = D * 6; best = max(range(len(v) - n + 1), key=lambda i: sum(v[i:i + n])); win = v[best:best + n]
        vals = [x * P for x in shape(win, k)] + [0.0] * (288 - n)
        path = f"/{nm.upper()}/{tag.upper()}/PRECIP-INC//10Minute/P2SENS/"
        with open(f"{dst}/data/P_{tag}.csv", 'w') as fo:
            fo.write(f"# P2 sensitivity storm D={D} h, P={P} mm (catchment average), shape {k} from central {D} h of {os.path.basename(f50)}\n# dss_path={path}\n# start=01Jan2000 00:00\n# dt_min=10\ntime_end,P_mm\n")
            t0 = dt.datetime(2000, 1, 1)
            for i, x in enumerate(vals): fo.write(f"{(t0 + dt.timedelta(minutes=10 * (i + 1))):%Y-%m-%d %H:%M},{x:.4f}\n")
        gages.append((f"P_{tag}", f"D={D} h, P={P} mm, shape {k}", path))
        met = (f"Meteorology: {tag}\n     Description: D={D} h, P={P} mm, shape {k}, uniform over the catchment\n{STAMP}     Version: 4.12\n     Unit System: Metric\n"
               "     Set Missing Data to Default: Yes\n     Precipitation Method: Specified Average\n     Air Temperature Method: None\n"
               "     Atmospheric Pressure Method: None\n     Dew Point Method: None\n     Wind Speed Method: None\n"
               "     Shortwave Radiation Method: None\n     Longwave Radiation Method: None\n     Snowmelt Method: None\n"
               "     Evapotranspiration Method: No Evapotranspiration\n" + ''.join(f"     Use Basin Model: {b}\n" for b in bn.values()) + "End:\n\n"
               f"Precip Method Parameters: Specified Average\n{STAMP}End:\n\n" + ''.join(f"Subbasin: {sb}\n{STAMP}     Gage: P_{tag}\nEnd:\n\n" for sb in sbs))
        W(f"{dst}/{tag}.met", met); mets.append(tag)
        for a in amcs: runs.append((f"{tag}_{a}", bn[a], tag))
    hms = (f"Project: {proj}\n     Description: Paper 2 sensitivity of rainfall thresholds to storm shape and soil moisture. Basins = HMS_{nm}_RainThresholds (unchanged) + CN midpoint basin. Built 24/11/2026.\n"
           f"     Version: 4.12\n     Filepath Separator: \\\n     DSS File Name: {proj}.dss\n     Time Zone ID: Europe/Athens\nEnd:\n\n")
    for m in mets: hms += f"Precipitation: {m}\n     Filename: {m}.met\n     Description: storm {m}\n{STAMP}End:\n\n"
    for b in bn.values(): hms += f"Basin: {b}\n     Filename: {b}.basin\n     Description: {b}\n{STAMP}End:\n\n"
    hms += "Control: Thr_48h\n     FileName: Thr_48h.control\n     Description: 48 h, 10 min\nEnd:\n\n"
    W(f"{dst}/{proj}.hms", hms)
    W(f"{dst}/Thr_48h.control", f"Control: Thr_48h\n     Description: 48 h, 10 min\n{STAMP}     Version: 4.12\n     Start Date: 1 January 2000\n     Start Time: 00:00\n     End Date: 3 January 2000\n     End Time: 00:00\n     Time Interval: 10\nEnd:\n")
    g = f"Gage Manager: {proj}\n     Version: 4.12\n     Filepath Separator: \\\nEnd:\n\n"
    for gn, gd, gp in gages:
        g += (f"Gage: {gn}\n     Description: {gd}\n{STAMP}     Reference Height Units: Meters\n     Reference Height: 10.0\n     Gage Type: Precipitation\n"
              "     Precipitation Type: Incremental\n     Units: MM\n     Data Type: PER-CUM\n     Data Source Type: External DSS\n     Variant: Variant-1\n"
              "       Last Variant Modified Date: 24 November 2026\n       Last Variant Modified Time: 17:00:00\n       Default Variant: Yes\n"
              f"       DSS File Name: rainfall.dss\n       DSS Pathname: {gp}\n       Start Time: 1 January 2000, 00:10\n       End Time: 3 January 2000, 00:00\n     End Variant: Variant-1\nEnd:\n\n")
    W(f"{dst}/{proj}.gage", g)
    W(f"{dst}/{proj}.pdata", f"Paired Data Manager: {proj}\n     Version: 4.12\n     Filepath Separator: \\\nEnd:\n\n")
    r = ''
    for rn, b, m in runs:
        r += (f"Run: {rn}\n     Description: {m}, basin {b}\n     Log File: {rn}.log\n     DSS File: results_{proj}.dss\n     Is Save Spatial Results: No\n{STAMP}"
              f"     Basin: {b}\n     Precip: {m}\n     Control: Thr_48h\n     Save State Type: None\n     Time-Series Output: Save All\n     Time Series Results Manager Start:\n     Time Series Results Manager End:\nEnd:\n\n")
    W(f"{dst}/{proj}.run", r)
    jy = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'g_hms_run.jy')).read()
    jy = jy.replace('@PDIR@', wdst).replace('@PROJ@', proj).replace('@RUNS@', repr([x[0] for x in runs])).replace('@OUTLET@', 'OUTLET').replace('@LOAD@', 'True').replace('@OUTDIR@', wdst)
    W(f"{dst}/run_p2sens_hms.py", jy)
    print(case, 'basins', list(bn.values()), 'CN mid', [round((float(a)+float(b))/2,2) for a,b in zip(cn2,cn3)], 'runs', len(runs), 'shape from', os.path.basename(f50))
