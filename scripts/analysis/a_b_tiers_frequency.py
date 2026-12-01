"""Paper 2 – analyses A (warning tiers) and B (how often each threshold is exceeded).
A: outlet discharge Q* per tier and channel state (stepped HEC-RAS runs, tables/raw/SER-0x_D3_steps.csv) -> rain P*(D, AMC) from the
   HEC-HMS storm sets (central shape). Thresholds already reached at the first inflow step are upper bounds ('<', first-step discharge).
B: mean recurrence interval T of each P*(D) from the national IDF (areal, ARF of duration D); 1/T = exceedances per year;
   'critical duration' = duration whose threshold is exceeded most often. Variant T24arf_*: ARF of 24 h (as the design storms).
Outputs: A_tiers_Pstar.csv, B_return_periods.csv, B_design_depths.csv"""
import numpy as np, p2common as C
A, B = [], []
for c in C.CASES:
    pk = C.peaks(c)
    for ch in ('C0', 'C1', 'Cp'):
        for lab, n, col in C.TIERS:
            q, flag = C.q_threshold(c, ch, n, col)
            for amc in ('AMCII', 'AMCIII'):
                r = dict(case=c, channel=C.CH[ch], tier=lab, Q_star=q, Q_flag=flag, Q_over_QT50=round(q / C.QT[c][0], 3), AMC=amc); rb = dict(r); Ts = {}
                for D in C.DUR:
                    p = C.pstar(pk, D, amc, q)
                    r[f'P_{D}h'] = '' if not np.isfinite(p) else (f'<{p:.0f}' if flag == '<' else (f'>{p:.0f}' if flag == '>' else round(p, 1)))
                    T = C.return_period(c, D, p); Ts[D] = T
                    rb[f'T_{D}h'] = '' if not np.isfinite(T) else (f'<{T:.3g}' if flag == '<' else round(T, 2))
                    T24 = C.return_period(c, D, p, '24'); rb[f'T24arf_{D}h'] = '' if not np.isfinite(T24) else round(T24, 2)
                ok = {D: t for D, t in Ts.items() if np.isfinite(t)}
                if ok:
                    Dc = min(ok, key=ok.get)
                    rb.update(critical_D_h=Dc, T_min_y=round(ok[Dc], 2), exceed_per_yr_max=round(1 / ok[Dc], 3),
                              T_1h_over_T_24h=round(Ts[1] / Ts[24], 1) if np.isfinite(Ts[1]) and np.isfinite(Ts[24]) else '', bound=flag)
                A.append(r); B.append(rb)
C.write_csv('A_tiers_Pstar.csv', A); C.write_csv('B_return_periods.csv', B)
C.write_csv('B_design_depths.csv', [dict(case=c, T=T, **{f'P_{D}h': round(C.idf_depth(c, D, T), 1) for D in C.DUR}) for c in C.CASES for T in (2, 5, 10, 20, 50, 100)])
