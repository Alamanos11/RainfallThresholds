"""P*(D, AMC): rainfall depth in D hours that gives the D3 threshold discharges at the outlet (HEC-HMS threshold projects)."""
import csv, re, glob, numpy as np, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import os; U=os.environ.get("P1_ROOT", "02_CASES")   # set P1_ROOT to the project folder 02_CASES
CASES={'SER-01':('SER-01_AgioiAnargyroi','AgioiAnargyroi'),'SER-02':('SER-02_AgiaVarvara','AgiaVarvara'),'SER-03':('SER-03_AgiosIoannis','AgiosIoannis'),'SER-04':('SER-04_Krousovitis','Krousovitis')}
DUR=[1,2,3,6,12,24]
TH=list(csv.DictReader(open(f"{U}/SER-P1_paper_decisions/D3_thresholds/D3_thresholds_summary.csv")))
def dd(src,D):   # max D-hour depth of a design hyetograph (catchment average, ARF included)
    v=[float(l.split(',')[1]) for l in open(src) if l[:2]=='20']; n=D*6; return max(sum(v[i:i+n]) for i in range(len(v)-n+1))
rows=[]; curves={}
for c,(d,nm) in CASES.items():
    fn=f"{U}/{d}/02_hydrology/HMS_{nm}_RainThresholds/results_peaks.csv"
    try: R=[r for r in csv.DictReader(open(fn)) if r['element'].upper()=='OUTLET']
    except FileNotFoundError: print('no results for',c); continue
    pk={}
    for r in R:
        m=re.match(r'D(\d+)h_P(\d+)_(AMCIII|AMCII)$',r['run'],re.I)
        if m: pk[(int(m.group(1)),int(m.group(2)),m.group(3).upper())]=float(r['Qpeak_m3s'])
    curves[c]=pk
    def pick(T):
        fs=[f for f in glob.glob(f"{U}/{d}/02_hydrology/HMS_{nm}/data/P_{T}*.csv") if re.search(rf"P_{T}(_A8p77|_Catchment)?\.csv$",f)]
        return fs[0]
    des={T:{D:dd(pick(T),D) for D in DUR} for T in ('T50','T100','T1000')}
    th=[r for r in TH if r['case']==c]
    targets=[('T50 peak',float(th[0]['Q_T50']),'-'),('T100 peak',float(th[0]['Q_T100']),'-')]
    for r in th:
        for k,lab in (('Q_10bld','10 buildings'),('Q_50bld','50 buildings'),('Q_100bld','100 buildings')):
            v=r[k]; 
            if v[0] in '<>': targets.append((lab,v,r['channel'])); continue
            targets.append((lab,float(v),r['channel']))
    for lab,q,ch in targets:
        for amc in ('AMCII','AMCIII'):
            row=dict(case=c,threshold=lab,channel={'Cp':'C+'}.get(ch,ch),Q_outlet=q if isinstance(q,str) else round(q,1),AMC=amc)
            for D in DUR:
                P=np.array(sorted({p for (dd_,p,a) in pk if dd_==D and a==amc})); Q=np.array([pk[(D,p,amc)] for p in P])
                if isinstance(q,str): row[f'P_{D}h']=''; continue
                if q<Q.min(): row[f'P_{D}h']=f'<{P.min()}'
                elif q>Q.max(): row[f'P_{D}h']=f'>{P.max()}'
                else: row[f'P_{D}h']=round(float(np.exp(np.interp(np.log(q),np.log(Q),np.log(P)))),0)
            rows.append(row)
    for T in ('T50','T100','T1000'):
        rows.append(dict(case=c,threshold=f'design storm {T} (max D-hour depth, catchment average)',channel='',Q_outlet='',AMC='',**{f'P_{D}h':round(des[T][D],0) for D in DUR}))
with open(f"D3_rain_thresholds.csv",'w',newline='') as fo:
    w=csv.DictWriter(fo,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for r in rows: print(r)

# figure: P* vs duration for the 50-building threshold (C1, C+; AMC II solid, III dashed) + design depth-duration curves
cs=[c for c in CASES if c in curves]
fig,ax=plt.subplots(1,len(cs),figsize=(4.2*len(cs),4.0),squeeze=False); ax=ax[0]
col={'C0':'#e76f51','C1':'#264653','C+':'#2a9d8f'}
for a,c in zip(ax,cs):
    for r in rows:
        if r['case']!=c: continue
        y=[r[f'P_{D}h'] for D in DUR]
        if r['threshold'].startswith('design storm'):
            a.plot(DUR,y,color='0.55',lw=1,ls=':'); a.text(24,y[-1],' '+r['threshold'].split()[2],fontsize=7,color='0.4',va='center')
        elif r['threshold']=='50 buildings' and all(isinstance(v,float) for v in y):
            a.plot(DUR,y,'-o' if r['AMC']=='AMCII' else '--s',ms=3,color=col[r['channel']],label=f"{r['channel']} {r['AMC'].replace('AMC','AMC ')} (Q*={r['Q_outlet']})")
    a.set_xscale('log'); a.set_xticks(DUR); a.set_xticklabels(DUR); a.set_xlabel('storm duration D (h)'); a.grid(alpha=0.3)
    a.set_title(f'{c}: rain giving 50 buildings ≥0.1 m',fontsize=9); a.legend(fontsize=6.5,loc='upper left')
ax[0].set_ylabel('catchment-average rainfall depth P* (mm)')
plt.tight_layout(); plt.savefig('fig_D3_rain_thresholds.png',dpi=120)
