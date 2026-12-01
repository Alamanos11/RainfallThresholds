"""Paper 2 – shared inputs and functions for all analysis scripts (package-relative paths).
Thresholds (stepped HEC-RAS runs), HEC-HMS outlet peak curves, rain-threshold inversion and the national IDF.
Run every analysis script from any folder: paths are resolved from this file's location (<package>/scripts/analysis/)."""
import csv, re, json, os, numpy as np
from scipy.optimize import brentq
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DATA, RAW, OUT = os.path.join(ROOT, 'data'), os.path.join(ROOT, 'tables', 'raw'), os.path.join(ROOT, 'tables', 'analysis')
os.makedirs(OUT, exist_ok=True)
CASES = ['SER-01', 'SER-02', 'SER-03', 'SER-04']
NAMES = {'SER-01': 'Agioi Anargyroi', 'SER-02': 'Agia Varvara', 'SER-03': 'Agios Ioannis', 'SER-04': 'Krousovitis'}
AREA = {'SER-01': 76.388275, 'SER-02': 32.709, 'SER-03': 8.77, 'SER-04': 270.41865}   # km2 (HEC-HMS basins)
QT = {'SER-01': (149.16, 204.13, 470.79), 'SER-02': (67.0, 90.99, 207.81), 'SER-03': (19.96, 26.26, 55.95), 'SER-04': (428.99, 579.24, 1306.45)}
FRAC = np.array([0.05, 0.075, 0.10, 0.125, 0.15, 0.175, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60, 0.75, 1.00])   # inflow steps (x Q1000)
DUR = [1, 2, 3, 6, 12, 24]
CH = {'C0': 'C0', 'C1': 'C1', 'Cp': 'C+'}
TIERS = [('T1: 10 bld >=0.1 m', 10, 'bld010'), ('T2: 50 bld >=0.1 m', 50, 'bld010'),
         ('T3a: 100 bld >=0.1 m', 100, 'bld010'), ('T3b: 10 bld >=0.5 m', 10, 'bld050')]

def out(name): return os.path.join(OUT, name)
def design_storm(case, T, variant=''):
    """10-min design hyetograph (catchment average, mm), alternating blocks; variant '_A13p18' = SER-03 13.18 km2 storm."""
    return os.path.join(DATA, 'design_storms', f'{case}_P_T{T}{variant}.csv')
SHAPE_SRC = {'SER-01': ('50', ''), 'SER-02': ('50', ''), 'SER-03': ('50', '_A13p18'), 'SER-04': ('50', '')}   # storm-set shape (as built)

def window(case, D):
    """normalised central D hours of the T50 alternating-block storm: the temporal pattern of every storm-set storm."""
    T, v_ = SHAPE_SRC[case]
    v = [float(l.split(',')[1]) for l in open(design_storm(case, T, v_)) if l[:2] == '20']; n = D * 6
    i = max(range(len(v) - n + 1), key=lambda i: sum(v[i:i + n])); w = np.array(v[i:i + n]); return w / w.sum()
def shaped(case, D, s):
    w = window(case, D)
    return {'C': w, 'U': np.full(D * 6, 1.0 / (D * 6)), 'F': np.sort(w)[::-1], 'R': np.sort(w)}[s]

def steps(case):
    return list(csv.DictReader(open(os.path.join(RAW, f'{case}_D3_steps.csv'))))

def q_threshold(case, ch, n, col):
    """outlet discharge at which n buildings are reached (linear between steps, rounded to 1 m3/s as the D3 summary).
    returns (Q, flag): flag '' exact, '<' reached already at the first step (Q = first-step discharge, an upper bound), '>' not reached."""
    R = sorted([r for r in steps(case) if r['channel'] == ch], key=lambda r: int(r['step']))
    q = np.array([float(r['Q_outlet']) for r in R]); b = np.array([float(r[col]) for r in R])
    if b[0] >= n: return q[0], '<'
    if b.max() < n: return q[-1], '>'
    i = int(np.argmax(b >= n)); return float(round(np.interp(n, [b[i - 1], b[i]], [q[i - 1], q[i]]))), ''

def peaks(case, src='D3'):
    """HEC-HMS outlet peaks: dict[(D, P, AMC, shape)] = Q.  src 'D3' (central shape, AMC II/III) or 'G' (shape / CN-midpoint runs)."""
    f = os.path.join(DATA, 'hms', case, f'{src}_outlet_peaks.csv'); o = {}
    for r in csv.DictReader(open(f)):
        m = re.match(r'D(\d+)H_P(\d+)(?:_([CUFR]))?_(AMCIII|AMCII|AMCMID)$', r['run'].upper())
        if m: o[(int(m.group(1)), int(m.group(2)), m.group(4).replace('AMCMID', 'AMCmid'), m.group(3) or 'C')] = float(r['Qpeak_m3s'])
    return o

def hydrographs(case, src='D3'):
    import collections
    ts = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(DATA, 'hms', case, f'{src}_outlet_ts.csv'))):
        ts[r['run'].upper()].append((float(r['t_min']), float(r['Q_m3s'])))
    return {k: np.array(sorted(v)) for k, v in ts.items()}

def pstar(pk, D, amc, Q, shape='C'):
    """rain depth (mm) in D hours whose outlet peak equals Q: log-log interpolation in the HEC-HMS peak-depth curve."""
    P = np.array(sorted({p for (d, p, a, s) in pk if d == D and a == amc and s == shape}))
    if len(P) == 0: return np.nan
    Qs = np.array([pk[(D, p, amc, shape)] for p in P]); ok = Qs > 0; P, Qs = P[ok], Qs[ok]
    if Q < Qs.min() or Q > Qs.max(): return np.nan
    return float(np.exp(np.interp(np.log(Q), np.log(Qs), np.log(P))))

def t_cross(t, y, thr):
    k = np.argmax(y >= thr)
    if y[k] < thr: return np.nan
    if k == 0: return t[0]
    return t[k - 1] + (thr - y[k - 1]) / (y[k] - y[k - 1]) * (t[k] - t[k - 1])
def running(inc, k):
    c = np.concatenate([[0], np.cumsum(inc)]); idx = np.arange(1, len(inc) + 1); return c[idx] - c[np.maximum(idx - k, 0)]
def first_time(series, thr, tend):
    k = np.argmax(series >= thr)
    if series[k] < thr: return np.inf
    prev = series[k - 1] if k else 0.0
    return tend[k] - 10 + (thr - prev) / max(series[k] - prev, 1e-9) * 10

# ---- national IDF (Koutsoyiannis et al. 2023): x(k,T) = lam[(T/beta)^0.18 - 1]/(1 + k/0.18)^eta (mm/h); areal = ARF(k) x point depth
IDF = json.load(open(os.path.join(DATA, 'idf', 'idf_effective_params.json')))
def arf(A, D): return 1 - 0.048 * A ** (0.36 - 0.01 * np.log(A)) / D ** 0.35       # Koutsoyiannis & Xanthopoulos (1999)
def idf_depth(case, D, T, arf_mode='D'):
    p = IDF[case]; a = arf(AREA[case], D if arf_mode == 'D' else 24.0)
    return a * D * p['lam'] * ((T / p['beta']) ** 0.18 - 1) / (1 + D / 0.18) ** p['eta']
def return_period(case, D, P, arf_mode='D'):
    """mean recurrence interval (years) of an areal D-hour depth P (full-series form: 1/T exceedances per year)."""
    if not np.isfinite(P): return np.nan
    f = lambda T: idf_depth(case, D, T, arf_mode) - P
    lo = IDF[case]['beta'] * 1.0001
    if f(lo) > 0: return lo
    return brentq(f, lo, 1e9)

def write_csv(name, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with open(out(name), 'w', newline='', encoding='utf-8') as fo:
        w = csv.DictWriter(fo, fieldnames=keys); w.writeheader(); w.writerows(rows)
    print('written', out(name), len(rows))
