"""Paper 2 – analysis F: how often the soil is wet when heavy rain arrives (seasonal default between the AMC II and III thresholds).
Daily CERRA precipitation (Open-Meteo historical archive, 5.5 km, 2/1/1985-30/6/2021) at one grid point per torrent catchment
(data/cerra/cerra_daily_precip_points.csv). Antecedent moisture class from the 5-day antecedent rain (days -5..-1), SCS/NEH-4 limits:
dormant season (Oct-Mar) AMC I < 13 mm, AMC III > 28 mm; growing season (Apr-Sep) AMC I < 36 mm, AMC III > 53 mm.
CERRA underestimates gauge depths in these catchments (Jan 2021: 47 vs 89 mm), so the AMC III shares are lower bounds.
Outputs: F_amc_monthly.csv, F_amc_summary.csv"""
import os, numpy as np, pandas as pd, p2common as C
x = pd.read_csv(os.path.join(C.DATA, 'cerra', 'cerra_daily_precip_points.csv'), parse_dates=['date']).set_index('date').loc['1985-01-07':'2021-06-30']
M, S = [], []
for c in C.CASES:
    p = x[c].astype(float); api5 = p.shift(1).rolling(5).sum(); dormant = p.index.month.isin([10, 11, 12, 1, 2, 3])
    amc = np.where(api5 > np.where(dormant, 28.0, 53.0), 'III', np.where(api5 < np.where(dormant, 13.0, 36.0), 'I', 'II'))
    df = pd.DataFrame({'p': p, 'api5': api5, 'amc': amc, 'm': p.index.month}).dropna()
    for m in range(1, 13):
        d = df[df.m == m]; h20, h40 = d[d.p >= 20], d[d.p >= 40]
        M.append(dict(case=c, month=m, share_days_AMCIII=round((d.amc == 'III').mean(), 3), share_days_AMCI=round((d.amc == 'I').mean(), 3),
                      n_days_ge20=len(h20), share_ge20_on_AMCIII=round((h20.amc == 'III').mean(), 3) if len(h20) else '',
                      n_days_ge40=len(h40), share_ge40_on_AMCIII=round((h40.amc == 'III').mean(), 3) if len(h40) else ''))
    for lab, ms in (('Oct-Mar', [10, 11, 12, 1, 2, 3]), ('Apr-Sep', [4, 5, 6, 7, 8, 9]), ('year', list(range(1, 13)))):
        d = df[df.m.isin(ms)]; h, h4 = d[d.p >= 20], d[d.p >= 40]
        S.append(dict(case=c, season=lab, share_days_AMCIII=round((d.amc == 'III').mean(), 3), n_ge20=len(h), share_ge20_on_AMCIII=round((h.amc == 'III').mean(), 3),
                      share_ge20_on_AMCI=round((h.amc == 'I').mean(), 3), n_ge40=len(h4), share_ge40_on_AMCIII=round((h4.amc == 'III').mean(), 3) if len(h4) else '',
                      ge20_per_year=round(len(h) / 36.5, 2)))
C.write_csv('F_amc_monthly.csv', M); C.write_csv('F_amc_summary.csv', S)
