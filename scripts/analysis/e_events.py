"""Paper 2 – analysis E: documented events against the 50-building thresholds (plausibility check, not validation).
Event rainfall: gauge depths in the FRMP EL11 (1st revision, report P23) and Pappas (2011), as catchment averages as in the hydrology
(SER-01: storm cell over subbasins SB1-SB4 only); CERRA daily rain at the catchment point for comparison; antecedent index from CERRA.
Event peaks: HEC-HMS event runs of the hydrological models. Thresholds: A_tiers_Pstar.csv (tier T2).  Output: E_events.csv"""
import os, numpy as np, pandas as pd, p2common as C
A = pd.read_csv(C.out('A_tiers_Pstar.csv')); T2 = A[A.tier.str.startswith('T2')]
cer = pd.read_csv(os.path.join(C.DATA, 'cerra', 'cerra_daily_precip_points.csv'), parse_dates=['date']).set_index('date')
SB = 23.5108 + 20.4056 + 12.2015 + 12.2015          # SER-01 subbasins SB1-SB4 (km2)
EV = [('SER-01', '2004-06-18', 3, 69 * SB / C.AREA['SER-01'], '69 mm in 3.3 h over SB1-SB4 (HNMS daily record; Pappas 2011)', 120.1, 'town overflow (Pappas 2011)'),
      ('SER-01', '2020-06-21', 3, (85 * SB + 13.4 * (C.AREA['SER-01'] - SB)) / C.AREA['SER-01'], '85 mm Orini gauge (SB1-SB4), 13.4 mm city (FRMP EL11 P23)', 191.6, '73 buildings damaged (FRMP EL11 P23)'),
      ('SER-01', '2021-01-04', 24, 34.0, '29.4-34 mm Serres city gauges (meteo.gr, HNMS; FRMP EL11 P23)', None, 'stream named for the 4-11/1/2021 flood; location of impacts not given'),
      ('SER-03', '2021-01-04', 24, 34.0, '29.4-34 mm Serres city gauges (as above)', None, 'stream named for the 4-11/1/2021 flood; location of impacts not given'),
      ('SER-04', '2021-01-04', 24, 89.0, '88.9 mm Sidirokastro gauge (FRMP EL11 P23); CERRA 5-point basin mean 47 mm', 496.5, 'no impact reported in Sintiki on 4/1 (Sintiki listed on 11/1)'),
      ('SER-04', '2021-01-11', 24, 90.0, '89.2 mm (10/1) and 90 mm (11/1) Sidirokastro gauge; AMC III after 4/1', 864.0, 'homes and businesses flooded, Sintiki and Irakleia (FRMP EL11 P23)')]
pv = lambda s: float(str(s).lstrip('<>'))
rows = []
for c, day, D, P, basis, Qev, imp in EV:
    d = pd.Timestamp(day); a = round(cer.loc[d - pd.Timedelta(days=5):d - pd.Timedelta(days=1), c].sum(), 1); dormant = d.month in (10, 11, 12, 1, 2, 3)
    idx = 'III' if a > (28 if dormant else 53) else ('I' if a < (13 if dormant else 36) else 'II')
    if c == 'SER-04' and day == '2021-01-11': idx = 'III (89 mm on 4/1, gauge)'
    r = dict(case=c, date=day, D_h=D, P_event_mm=round(P, 1), rain_basis=basis, P_CERRA_day_mm=float(cer.loc[day, c]), API5_CERRA_mm=a, AMC_index=idx,
             Q_event_HMS=Qev if Qev else '', recorded_impact=imp)
    for ch in ('C0', 'C1', 'C+'):
        for amc in ('AMCII', 'AMCIII'):
            x = T2[(T2.case == c) & (T2.channel == ch) & (T2.AMC == amc)].iloc[0]; r[f'Pstar_{ch}_{amc}'] = x[f'P_{D}h']
        r[f'Qstar_{ch}'] = ('<' if x.Q_flag == '<' else '') + str(x.Q_star)
    use = 'AMCIII' if idx.startswith('III') else 'AMCII'
    r['exceeds_C1_index_AMC'] = 'yes' if P >= pv(r[f'Pstar_C1_{use}']) else 'no'
    r['exceeds_C1_AMCIII'] = 'yes' if P >= pv(r['Pstar_C1_AMCIII']) else 'no'
    r['exceeds_C1_with_CERRA'] = 'yes' if r['P_CERRA_day_mm'] >= pv(r[f'Pstar_C1_{use}']) else 'no'
    rows.append(r)
C.write_csv('E_events.csv', rows)
