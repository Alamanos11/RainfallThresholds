"""Paper 2 – analysis G: storm shape and intermediate soil moisture (HEC-HMS runs of scripts/hms/g_hms_build.py).
G1 shape: P*(D, AMC, shape) for D = 3, 6, 24 h, shapes U (uniform), F (front-loaded), R (rear-loaded) vs C (central peak), ratio and
   return period (is the most frequently exceeded duration the same for every shape?).
G2 soil moisture: P*(D) with the CN midpoint of CN II and CN III, position between the AMC II and AMC III thresholds.
G3 rule robustness: thresholds derived with the central storm (rule R2, actual soil state) applied to U/F/R storms.
Outputs: G_shape_Pstar.csv, G_amcmid_Pstar.csv, G_rule_robustness.csv, G_rule_robustness_summary.csv"""
import numpy as np, pandas as pd, p2common as C
S, M, R = [], [], []
for c in C.CASES:
    pk = dict(C.peaks(c)); pk.update(C.peaks(c, 'G')); HG = C.hydrographs(c, 'G')
    for ch in ('C0', 'C1', 'Cp'):
        for lab, n, col in C.TIERS:
            q, flag = C.q_threshold(c, ch, n, col)
            if flag: continue
            for amc in ('AMCII', 'AMCIII'):
                for D in (3, 6, 24):
                    pc = C.pstar(pk, D, amc, q); row = dict(case=c, channel=C.CH[ch], tier=lab, Q_star=q, AMC=amc, D_h=D, P_C=round(pc, 1), T_C=round(C.return_period(c, D, pc), 2))
                    for s in 'UFR':
                        ps = C.pstar(pk, D, amc, q, s); row[f'P_{s}'] = round(ps, 1)
                        row[f'ratio_{s}'] = round(ps / pc, 3) if np.isfinite(ps) else ''; row[f'T_{s}'] = round(C.return_period(c, D, ps), 2) if np.isfinite(ps) else ''
                    S.append(row)
            for D in C.DUR:
                p2, p3, pm = (C.pstar(pk, D, a, q) for a in ('AMCII', 'AMCIII', 'AMCmid'))
                M.append(dict(case=c, channel=C.CH[ch], tier=lab, Q_star=q, D_h=D, P_AMCII=round(p2, 1), P_mid=round(pm, 1), P_AMCIII=round(p3, 1),
                              position_mid=round((p2 - pm) / (p2 - p3), 3) if all(np.isfinite([p2, p3, pm])) else ''))
            for amc in ('AMCII', 'AMCIII'):
                PS = {D: C.pstar(pk, D, amc, q) for D in C.DUR}
                for (d, P, a, s), Qp in pk.items():
                    if a != amc or s not in 'UFR': continue
                    inc = np.concatenate([C.shaped(c, d, s) * P, np.zeros(144)]); tend = np.arange(1, len(inc) + 1) * 10.0
                    t = min([C.first_time(C.running(inc, D * 6), PS[D], tend) for D in C.DUR if np.isfinite(PS[D])] + [np.inf])
                    tf = np.nan
                    if Qp >= q: h = HG[f"D{d:02d}H_P{P:03d}_{s}_{amc}"]; tf = C.t_cross(h[:, 0], h[:, 1], q)
                    R.append(dict(case=c, channel=C.CH[ch], tier=lab, AMC=amc, shape=s, storm_D_h=d, P_storm=P, Qpeak=round(Qp, 2), Q_star=q, floods=int(Qp >= q),
                                  triggers=int(np.isfinite(t)), lead_min=round(tf - t) if np.isfinite(t) and np.isfinite(tf) else ''))
C.write_csv('G_shape_Pstar.csv', S); C.write_csv('G_amcmid_Pstar.csv', M); C.write_csv('G_rule_robustness.csv', R)
d = pd.DataFrame(R); d['lead'] = pd.to_numeric(d.lead_min, errors='coerce'); O = []
for (c, ch, tier, s), g in d.groupby(['case', 'channel', 'tier', 'shape']):
    fl, nf = g[g.floods == 1], g[g.floods == 0]
    O.append(dict(case=c, channel=ch, tier=tier, shape=s, n_flood=len(fl), hit=round(fl.triggers.mean(), 3) if len(fl) else '',
                  on_time=round((fl.lead >= 0).mean(), 3) if len(fl) else '', false_trigger=round(nf.triggers.mean(), 3) if len(nf) else '', lead_median=fl.lead.median()))
C.write_csv('G_rule_robustness_summary.csv', O)
