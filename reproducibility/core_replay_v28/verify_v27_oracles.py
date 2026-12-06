from pathlib import Path
import pandas as pd, numpy as np, time
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix
ROOT=Path(__file__).resolve().parent; BASE=ROOT/'v26_base'; V27=ROOT/'v27_candidate_budget'
DDET=pd.read_csv(V27/'tables/V27_CandidateBudget_Portability_TargetLevel.csv')
NORC=pd.read_csv(BASE/'dependencies/Data_Table_D48_External_Norway_Candidate_Responses.csv'); NORP=pd.read_csv(BASE/'dependencies/Data_Table_D51_External_Norway_Target_Local_Pareto_Sets.csv')
BOUC=pd.read_csv(BASE/'tables/V26_Boulder_CandidateResponses.csv'); BOUP=pd.read_csv(BASE/'tables/V26_Boulder_ParetoSets.csv')
def dev(req,cand):
 gq=req.incremental_bess_gain_pp.to_numpy(float)[:,None]; Eq=req.energy_kwh.to_numpy(float)[:,None]; Pq=req.power_kw.to_numpy(float)[:,None]; gy=cand.incremental_bess_gain_pp.to_numpy(float)[None,:]; Ey=cand.energy_kwh.to_numpy(float)[None,:]; Py=cand.power_kw.to_numpy(float)[None,:]
 return np.maximum.reduce([np.maximum(1-gy/gq,0),np.maximum(Ey/Eq-1,0),np.maximum(Py/Pq-1,0)])
def min_cover(D,t):
 C=(D<=t+1e-12).astype(float); res=milp(np.ones(D.shape[1]),integrality=np.ones(D.shape[1],int),bounds=Bounds(np.zeros(D.shape[1]),np.ones(D.shape[1])),constraints=LinearConstraint(csr_matrix(C),np.ones(D.shape[0]),np.full(D.shape[0],np.inf)),options={'time_limit':2.0,'mip_rel_gap':0.0})
 if not res.success: return 10**9
 return int(round(res.fun))
ks=[1,2,3,4,5,6,7,8,10,12,15,20,23]; checks=0; t0=time.time()
for fam in ['Norway residential','Boulder public/shared']:
 for unit,g0 in DDET[(DDET.family==fam)&(DDET.grid=='5x5_preexisting')].groupby('unit_id'):
  if fam.startswith('Norway'):
   c=NORC[(NORC.grid=='5x5_preexisting')&(NORC.unit_id==unit)].sort_values('candidate'); r=NORP[(NORP.grid=='5x5_preexisting')&(NORP.unit_id==unit)].sort_values('candidate')
  else:
   c=BOUC[(BOUC.grid=='5x5')&(BOUC.station==unit)&(BOUC.support=='primary_ge10')].sort_values('candidate'); r=BOUP[(BOUP.grid=='5x5')&(BOUP.station==unit)&(BOUP.support=='primary_ge10')].sort_values('candidate')
  D=dev(r,c); vals=np.unique(D.ravel()); vals.sort()
  for k in ks:
   v=float(g0[g0.k==k].iloc[0].oracle_loss); idx=int(np.argmin(abs(vals-v))); m=min_cover(D,v); prev=True if idx==0 else min_cover(D,float(vals[idx-1]))>k
   if m>k or not prev: raise SystemExit(f'FAIL {fam} {unit} k={k}')
   checks+=1
print(f'Independent MILP oracle verification PASS checks={checks} elapsed={time.time()-t0:.2f}s')
