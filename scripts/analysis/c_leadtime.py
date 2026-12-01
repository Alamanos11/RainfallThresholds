"""Paper 2 – analysis C: warning lead time and rule performance.
Every HEC-HMS storm of the storm sets (central shape, D = 1-24 h, 14 depths, AMC II/III; outlet hydrographs 10 min) is tested against
four warning rules for each tier and channel state:
 R1 fixed duration : the storm's own D-hour total reaches P*(D, AMC of the storm)
 R2 multi-duration : any running 1/2/3/6/12/24 h total reaches its P*(D, AMC of the storm)
 R3 wet default    : as R2 but always with the AMC III (wet-soil) thresholds
 R4 event total    : rain since the start of the event reaches P*(elapsed time), log-interpolated in duration (>= 1 h)
lead = time the outlet discharge reaches Q* - time the rule triggers (travel from the outlet to the buildings not counted).
False trigger = storm whose peak stays below Q* but the rule triggers.
Outputs: C_leadtime_rules.csv (every storm x rule), C_leadtime_rules_summary.csv"""
import numpy as np, pandas as pd, p2common as C
rows = []
for c in C.CASES:
    pk = C.peaks(c); H = C.hydrographs(c)
    for ch in ('C0', 'C1', 'Cp'):
        for lab, n, col in C.TIERS:
            q, flag = C.q_threshold(c, ch, n, col)
            if flag: continue
            PS = {a: {D: C.pstar(pk, D, a, q) for D in C.DUR} for a in ('AMCII', 'AMCIII')}
            for amc in ('AMCII', 'AMCIII'):
                Dv = np.array([D for D in C.DUR if np.isfinite(PS[amc][D])]); Pv = np.array([PS[amc][D] for D in Dv])
                for Ds in C.DUR:
                    w = C.window(c, Ds)
                    for P in sorted({p for (d, p, a, s) in pk if d == Ds and a == amc and s == 'C'}):
                        Qp = pk[(Ds, P, amc, 'C')]; inc = np.concatenate([w * P, np.zeros(144)]); tend = np.arange(1, len(inc) + 1) * 10.0
                        h = H[f"D{Ds:02d}H_P{P:03d}_{amc}"]; tf = C.t_cross(h[:, 0], h[:, 1], q) if Qp >= q else np.nan
                        trig = {'R1': C.first_time(np.cumsum(inc), PS[amc][Ds], tend) if np.isfinite(PS[amc][Ds]) else np.inf}
                        for R, a in (('R2', amc), ('R3', 'AMCIII')):
                            trig[R] = min([C.first_time(C.running(inc, D * 6), PS[a][D], tend) for D in C.DUR if np.isfinite(PS[a][D])] + [np.inf])
                        if len(Dv) >= 2:
                            el = np.maximum(tend / 60.0, 1.0); thr = np.exp(np.interp(np.log(np.minimum(el, 24)), np.log(Dv), np.log(Pv)))
                            cum = np.cumsum(inc); k = np.argmax(cum >= thr); trig['R4'] = tend[k] if cum[k] >= thr[k] else np.inf
                        else: trig['R4'] = np.inf
                        for R, t in trig.items():
                            rows.append(dict(case=c, channel=C.CH[ch], tier=lab, Q_star=q, AMC=amc, storm_D_h=Ds, P_storm=P, Qpeak=round(Qp, 2), floods=int(Qp >= q),
                                             rule=R, triggers=int(np.isfinite(t)), t_trigger_min='' if not np.isfinite(t) else round(t),
                                             t_flood_min='' if not np.isfinite(tf) else round(tf), lead_min=round(tf - t) if np.isfinite(t) and np.isfinite(tf) else ''))
C.write_csv('C_leadtime_rules.csv', rows)
d = pd.DataFrame(rows); d['lead'] = pd.to_numeric(d.lead_min, errors='coerce'); S = []
for (c, ch, tier, rule), g in d.groupby(['case', 'channel', 'tier', 'rule']):
    fl, nf = g[g.floods == 1], g[g.floods == 0]; near = fl[fl.Qpeak <= 1.5 * fl.Q_star]
    S.append(dict(case=c, channel=ch, tier=tier, rule=rule, n_flood=len(fl), n_no_flood=len(nf),
                  hit_rate=round(fl.triggers.mean(), 3) if len(fl) else '', on_time_rate=round((fl.lead >= 0).mean(), 3) if len(fl) else '',
                  false_trigger_rate=round(nf.triggers.mean(), 3) if len(nf) else '',
                  lead_median_min=fl.lead.median(), lead_median_short_1_3h=fl[fl.storm_D_h <= 3].lead.median(), lead_median_long_12_24h=fl[fl.storm_D_h >= 12].lead.median(),
                  near_threshold_short_lead_median=near[near.storm_D_h <= 3].lead.median(),
                  near_threshold_long_on_time=round((near[near.storm_D_h >= 12].lead >= 0).mean(), 3) if len(near[near.storm_D_h >= 12]) else ''))
C.write_csv('C_leadtime_rules_summary.csv', S)
