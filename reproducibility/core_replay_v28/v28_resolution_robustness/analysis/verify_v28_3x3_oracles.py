#!/usr/bin/env python3
from pathlib import Path
import itertools,json
import pandas as pd
import numpy as np

HERE=Path(__file__).resolve(); V28=HERE.parents[1]; REPRO=V28.parent
BASE=REPRO/'v26_base'; V27=REPRO/'v27_candidate_budget'; QA=V28/'qa'
released=pd.read_csv(V27/'tables/V27_CandidateBudget_Portability_TargetLevel.csv')
D40=pd.read_csv(V27/'protocol/V24_FROZEN_D40_DEVELOPMENT_PORTFOLIO_BY_BUDGET.csv')
port={int(r.screening_budget_k):str(r.selected_portfolio).split(';') for _,r in D40[D40.grid=='3x3'].iterrows()}
NORC=pd.read_csv(BASE/'dependencies/Data_Table_D48_External_Norway_Candidate_Responses.csv')
NORP=pd.read_csv(BASE/'dependencies/Data_Table_D51_External_Norway_Target_Local_Pareto_Sets.csv')
BOUC=pd.read_csv(BASE/'tables/V26_Boulder_CandidateResponses.csv')
BOUP=pd.read_csv(BASE/'tables/V26_Boulder_ParetoSets.csv')

def dev(req,cand):
    gq=req.incremental_bess_gain_pp.to_numpy(float)[:,None]; Eq=req.energy_kwh.to_numpy(float)[:,None]; Pq=req.power_kw.to_numpy(float)[:,None]
    gy=cand.incremental_bess_gain_pp.to_numpy(float)[None,:]; Ey=cand.energy_kwh.to_numpy(float)[None,:]; Py=cand.power_kw.to_numpy(float)[None,:]
    return np.maximum.reduce([np.maximum(1-gy/gq,0),np.maximum(Ey/Eq-1,0),np.maximum(Py/Pq-1,0)])
def score(D,inds): return float(D[:,inds].min(axis=1).max())
def exact_curve(D):
    return [min(score(D,c) for c in itertools.combinations(range(D.shape[1]),k)) for k in range(1,D.shape[1]+1)]

rows=[]
def process(fam,C,R,unitcol,gridval):
    for unit,c0 in C[C.grid==gridval].groupby(unitcol,sort=True):
        r=R[(R.grid==gridval)&(R[unitcol]==unit)].copy()
        if fam.startswith('Boulder'):
            c0=c0[c0.support=='primary_ge10']; r=r[r.support=='primary_ge10']
        if r.empty or c0.empty: continue
        c=c0.sort_values('candidate').reset_index(drop=True); r=r.sort_values('candidate').reset_index(drop=True)
        labels=c.candidate.tolist(); idx={x:i for i,x in enumerate(labels)}; D=dev(r,c); oracle=exact_curve(D)
        for k in range(1,10):
            tr=score(D,[idx[x] for x in port[k]])
            rr=released[(released.family==fam)&(released.grid=='3x3')&(released.unit_id.astype(str)==str(unit))&(released.k==k)]
            if len(rr)!=1: raise RuntimeError((fam,unit,k,len(rr)))
            ro=rr.iloc[0]
            dt=abs(tr-float(ro.transferred_loss)); do=abs(oracle[k-1]-float(ro.oracle_loss)); de=abs((tr-oracle[k-1])-float(ro.selection_excess))
            rows.append(dict(family=fam,unit_id=str(unit),k=k,transferred_abs_diff=dt,oracle_abs_diff=do,selection_excess_abs_diff=de,pass_flag=max(dt,do,de)<=1e-12))
process('Norway residential',NORC,NORP,'unit_id','3x3')
process('Boulder public/shared',BOUC,BOUP,'station','3x3')
out=pd.DataFrame(rows); out.to_csv(QA/'V28_Independent_3x3_OracleVerification.csv',index=False)
maxdiff=float(out[['transferred_abs_diff','oracle_abs_diff','selection_excess_abs_diff']].to_numpy().max())
result={'status':'PASS' if out.pass_flag.all() else 'FAIL','checks':int(len(out)),'max_abs_discrepancy':maxdiff,'Norway_checks':int((out.family=='Norway residential').sum()),'Boulder_checks':int((out.family=='Boulder public/shared').sum())}
(QA/'V28_Independent_3x3_OracleVerification.json').write_text(json.dumps(result,indent=2))
if not out.pass_flag.all(): raise SystemExit(result)
print(f"Independent 3x3 exact-enumeration verification PASS checks={len(out)} max_abs_discrepancy={maxdiff:.3e}")
