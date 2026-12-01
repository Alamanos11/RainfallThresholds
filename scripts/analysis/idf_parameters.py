"""Paper 2 – catchment IDF parameters for the return periods (analysis B).
National IDF (Koutsoyiannis et al. 2023, NTUA for YPEN): x(k,T) = lam[(T/beta)^0.18 - 1]/(1 + k/0.18)^eta  (mm/h, k in h, T in y).
1) check: the area-weighted 5 km cells reproduce the 24 h design depths of SER-01 and SER-04 (design_storm_summary.json);
2) catchment parameters (lam, beta, eta) for each torrent from its 10-min design hyetographs T50/T100/T1000 (ARF of 24 h removed),
   written to data/idf/idf_effective_params.json (used by p2common.py); 3) return periods from the catchment parameters vs the
   cell-weighted computation (SER-01/04).  Output: tables/analysis/B0_idf_check.csv"""
import os, json, csv, numpy as np, pandas as pd
from scipy.optimize import least_squares, brentq
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DS, ID = os.path.join(ROOT, 'data', 'design_storms'), os.path.join(ROOT, 'data', 'idf')
AREA = {'SER-01': 76.388275, 'SER-02': 32.709, 'SER-03': 8.77, 'SER-04': 270.41865}
def arf(A, D): return 1 - 0.048 * A ** (0.36 - 0.01 * np.log(A)) / D ** 0.35
def storm(c, T):
    f = os.path.join(DS, f'{c}_P_T{T}.csv'); hdr = open(f).readline()
    return np.array([float(l.split(',')[1]) for l in open(f) if l[:2] == '20']), float(hdr.split('ARF=')[1].split(',')[0])
def ddf(v):
    s = np.concatenate([[0], np.cumsum(v)]); return np.array([max(s[k:] - s[:-k]) for k in range(1, len(v) + 1)])
rows, P = [], {}
for c in AREA:
    Ds = np.arange(1, 145) / 6.0; obs = {}
    for T in (50, 100, 1000): v, a24 = storm(c, T); obs[T] = ddf(v)[:144]
    res = lambda p: np.concatenate([(a24 * Ds * p[0] * ((T / np.exp(p[1])) ** 0.18 - 1) / (1 + Ds / 0.18) ** p[2] - obs[T]) / obs[T] for T in obs])
    r = least_squares(res, [30, np.log(0.014), 0.67]); P[c] = dict(lam=r.x[0], beta=float(np.exp(r.x[1])), eta=r.x[2], arf24=a24, maxrelerr=float(np.abs(r.fun).max()))
json.dump(P, open(os.path.join(ID, 'idf_effective_params.json'), 'w'), indent=1)
for c in ('SER-01', 'SER-04'):
    C = pd.read_csv(os.path.join(ID, f'{c}_IDF_cells_weights.csv')); s = json.load(open(os.path.join(ID, f'{c}_design_storm_summary.json')))
    cell = lambda D, T: arf(AREA[c], D) * sum(q.w * D * q.lam * ((T / q.beta) ** 0.18 - 1) / (1 + D / 0.18) ** q.eta for q in C.itertuples()) / C.w.sum()
    eff = lambda D, T: arf(AREA[c], D) * D * P[c]['lam'] * ((T / P[c]['beta']) ** 0.18 - 1) / (1 + D / 0.18) ** P[c]['eta']
    for T in (50, 100, 1000):
        rows.append(dict(case=c, check='24 h design depth (ARF 24 h)', T=T, design_storm=round(s['P24_areal_mm'][str(T)], 2),
                         cells=round(cell(24, T) / arf(AREA[c], 24) * s['ARF_D24'], 2), catchment_params=round(eff(24, T) / arf(AREA[c], 24) * s['ARF_D24'], 2)))
    for D, Pm in ((1, 30), (1, 45), (6, 45), (6, 70), (24, 50), (24, 80)):
        Tc = brentq(lambda T: cell(D, T) - Pm, 0.02, 1e7); Te = brentq(lambda T: eff(D, T) - Pm, 0.02, 1e9)
        rows.append(dict(case=c, check=f'return period of {Pm} mm in {D} h', T='', cells=round(Tc, 3), catchment_params=round(Te, 3), rel_diff=round(Te / Tc - 1, 4)))
os.makedirs(os.path.join(ROOT, 'tables', 'analysis'), exist_ok=True)
pd.DataFrame(rows).to_csv(os.path.join(ROOT, 'tables', 'analysis', 'B0_idf_check.csv'), index=False)
print(json.dumps(P, indent=1)); print(pd.DataFrame(rows).to_string(index=False))
