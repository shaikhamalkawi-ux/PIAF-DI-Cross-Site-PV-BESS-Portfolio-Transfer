from pathlib import Path
import pandas as pd, numpy as np, itertools, json, functools, sys
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix

ROOT=Path(__file__).resolve().parent
BASE=ROOT/'v26_base'
V27=ROOT/'v27_candidate_budget'
OUT=V27/'reproduced'; OUT.mkdir(exist_ok=True)
D40=V27/'protocol/V24_FROZEN_D40_DEVELOPMENT_PORTFOLIO_BY_BUDGET.csv'
NORC=BASE/'dependencies/Data_Table_D48_External_Norway_Candidate_Responses.csv'
NORP=BASE/'dependencies/Data_Table_D51_External_Norway_Target_Local_Pareto_Sets.csv'
BOUC=BASE/'tables/V26_Boulder_CandidateResponses.csv'
BOUP=BASE/'tables/V26_Boulder_ParetoSets.csv'
UNIT=BASE/'tables/V26_Boulder_Unit_Register.csv'

def dev_matrix(req,cand):
    gq=req['incremental_bess_gain_pp'].to_numpy(float)[:,None]; Eq=req['energy_kwh'].to_numpy(float)[:,None]; Pq=req['power_kw'].to_numpy(float)[:,None]
    gy=cand['incremental_bess_gain_pp'].to_numpy(float)[None,:]; Ey=cand['energy_kwh'].to_numpy(float)[None,:]; Py=cand['power_kw'].to_numpy(float)[None,:]
    return np.maximum.reduce([np.maximum(1-gy/gq,0),np.maximum(Ey/Eq-1,0),np.maximum(Py/Pq-1,0)])

def score(D,inds): return float(D[:,inds].min(axis=1).max())

def exact_enum_oracles(D):
    n=D.shape[1]; out=[]
    for k in range(1,n+1):
        best=min(score(D,c) for c in itertools.combinations(range(n),k)); out.append(best)
    return out

def coverage_masks(D,t,tol=1e-12):
    r,n=D.shape; masks=[]
    for j in range(n):
        m=0
        for q in range(r):
            if D[q,j] <= t+tol: m |= 1<<q
        if m: masks.append(m)
    masks=list(set(masks)); keep=[]
    for m in masks:
        if any(m!=mm and (m|mm)==mm for mm in masks): continue
        keep.append(m)
    return keep

def can_cover(D,t,k):
    r=D.shape[0]; full=(1<<r)-1; masks=coverage_masks(D,t)
    if not masks: return False
    union=0
    for m in masks: union |= m
    if union!=full: return False
    byq=[[] for _ in range(r)]
    for m in masks:
        for q in range(r):
            if (m>>q)&1: byq[q].append(m)
    @functools.lru_cache(None)
    def dfs(covered,rem):
        if covered==full: return True
        if rem==0: return False
        unc=full ^ (covered & full); uc=unc.bit_count(); mg=max((m&unc).bit_count() for m in masks)
        if mg==0 or (uc+mg-1)//mg>rem: return False
        opts=None; bits=unc
        while bits:
            b=bits & -bits; q=b.bit_length()-1; bits-=b
            o=[m for m in byq[q] if (m&unc)]
            if not o: return False
            if opts is None or len(o)<len(opts): opts=o
        for m in sorted(set(opts),key=lambda z:(z&unc).bit_count(),reverse=True):
            if dfs(covered|m,rem-1): return True
        return False
    return dfs(0,k)

def fast_oracles(D):
    vals=np.unique(D.flatten()); vals.sort(); out=[]; hi_prev=len(vals)-1
    for k in range(1,D.shape[1]+1):
        lo=0; hi=hi_prev
        while lo<hi:
            mid=(lo+hi)//2
            if can_cover(D,float(vals[mid]),k): hi=mid
            else: lo=mid+1
        if not can_cover(D,float(vals[lo]),k): raise RuntimeError('no cover')
        out.append(float(vals[lo])); hi_prev=lo
    return out

port=pd.read_csv(D40); portfolio_by_grid={}
for grid,g in port.groupby('grid'):
    portfolio_by_grid[grid]={int(r.screening_budget_k):tuple(str(r.selected_portfolio).split(';')) for _,r in g.iterrows()}
rows=[]
def process(name,cand_path,req_path,unit_col,loc_col,grid_map=None):
    C=pd.read_csv(cand_path); R=pd.read_csv(req_path)
    if grid_map:
        C['grid_key']=C.grid.map(grid_map); R['grid_key']=R.grid.map(grid_map)
    else:
        C['grid_key']=C.grid; R['grid_key']=R.grid
    if name.startswith('Boulder'):
        C=C[C.support=='primary_ge10']; R=R[R.support=='primary_ge10']
    for (grid,unit),cand0 in C.groupby(['grid_key',unit_col],sort=True):
        req=R[(R.grid_key==grid)&(R[unit_col]==unit)].copy()
        if req.empty: continue
        cand=cand0.sort_values('candidate').reset_index(drop=True); req=req.sort_values('candidate').reset_index(drop=True)
        labels=cand.candidate.tolist(); idx={x:i for i,x in enumerate(labels)}; D=dev_matrix(req,cand)
        oracle=exact_enum_oracles(D) if len(labels)==9 else fast_oracles(D)
        loc=str(cand0[loc_col].iloc[0])
        for k in range(1,len(labels)+1):
            labs=portfolio_by_grid[grid][k]; tr=score(D,[idx[x] for x in labs]); ov=oracle[k-1]
            rows.append(dict(family=name,grid=grid,unit_id=unit,location=loc,k=k,n_candidates=len(labels),n_requirements=len(req),development_selected_count=len(labs),development_portfolio=';'.join(labs),transferred_loss=tr,oracle_loss=ov,selection_excess=max(tr-ov,0.0),oracle_method=('exact_enumeration' if len(labels)==9 else 'exact_threshold_setcover_branchbound')))
process('Norway residential',NORC,NORP,'unit_id','location')
process('Boulder public/shared',BOUC,BOUP,'station','station',{'3x3':'3x3','5x5':'5x5_preexisting'})
det=pd.DataFrame(rows); det.to_csv(OUT/'V27_CandidateBudget_Portability_TargetLevel.csv',index=False)
# family summary
sr=[]
for (fam,grid,k),g in det.groupby(['family','grid','k'],sort=True):
    sr.append(dict(family=fam,grid=grid,k=int(k),targets=len(g),transferred_median=float(g.transferred_loss.median()),transferred_worst=float(g.transferred_loss.max()),oracle_median=float(g.oracle_loss.median()),oracle_worst=float(g.oracle_loss.max()),selection_excess_median=float(g.selection_excess.median()),selection_excess_worst=float(g.selection_excess.max()),transferred_within5=int((g.transferred_loss<=.05+1e-12).sum()),oracle_within5=int((g.oracle_loss<=.05+1e-12).sum()),transferred_within10=int((g.transferred_loss<=.10+1e-12).sum()),oracle_within10=int((g.oracle_loss<=.10+1e-12).sum())))
pd.DataFrame(sr).to_csv(OUT/'V27_CandidateBudget_Portability_FamilySummary.csv',index=False)
# validate against released target table numerically
rel=pd.read_csv(V27/'tables/V27_CandidateBudget_Portability_TargetLevel.csv')
keys=['family','grid','unit_id','k']; m=det.merge(rel,on=keys,suffixes=('_new','_rel'))
maxdiff=max(float((m[a+'_new']-m[a+'_rel']).abs().max()) for a in ['transferred_loss','oracle_loss','selection_excess'])
if maxdiff>1e-12 or len(m)!=len(rel): raise SystemExit(f'FAIL released comparison maxdiff={maxdiff} rows={len(m)}/{len(rel)}')
print(f'V27 candidate-budget reproduction PASS rows={len(det)} max_abs_diff={maxdiff:.3e}')
