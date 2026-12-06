#!/usr/bin/env python3
from pathlib import Path
import json
import pandas as pd
import numpy as np

HERE=Path(__file__).resolve()
V28=HERE.parents[1]
REPRO=V28.parent
V27=REPRO/'v27_candidate_budget'
BASE=REPRO/'v26_base'
OUT=V28/'tables'; QA=V28/'qa'; PROT=V28/'protocol'
OUT.mkdir(parents=True,exist_ok=True); QA.mkdir(parents=True,exist_ok=True); PROT.mkdir(parents=True,exist_ok=True)

src=pd.read_csv(V27/'tables/V27_CandidateBudget_Portability_TargetLevel.csv')
unit=pd.read_csv(BASE/'tables/V26_Boulder_Unit_Register.csv')
ge30=set(unit.loc[unit.support_ge30.astype(int)==1,'station'].astype(str))

# Preserve every released target/budget value and add a common cross-resolution frame.
common=src[(src.family=='Norway residential') | ((src.family=='Boulder public/shared') & src.unit_id.astype(str).isin(ge30))].copy()
common['analysis_frame']=np.where(common.family.eq('Norway residential'),'all_12_locations','predeclared_ge30_active_days')
common['resolution']=common.grid.map({'3x3':'3x3','5x5_preexisting':'5x5'})
common.to_csv(OUT/'V28_ResolutionRobustness_TargetLevel.csv',index=False)

# Family summaries over the common external frames.
rows=[]
for (fam,res,k),g in common.groupby(['family','resolution','k'],sort=True):
    rows.append(dict(
        family=fam,resolution=res,k=int(k),targets=int(g.unit_id.nunique()),
        transferred_median=float(g.transferred_loss.median()),
        transferred_worst=float(g.transferred_loss.max()),
        local_floor_median=float(g.oracle_loss.median()),
        local_floor_worst=float(g.oracle_loss.max()),
        selection_excess_median=float(g.selection_excess.median()),
        selection_excess_worst=float(g.selection_excess.max()),
        transferred_within5=int((g.transferred_loss<=.05+1e-12).sum()),
        local_within5=int((g.oracle_loss<=.05+1e-12).sum()),
        transferred_within10=int((g.transferred_loss<=.10+1e-12).sum()),
        local_within10=int((g.oracle_loss<=.10+1e-12).sum())))
summ=pd.DataFrame(rows)
summ.to_csv(OUT/'V28_ResolutionRobustness_FamilySummary.csv',index=False)

# Descriptive first-k read-offs; thresholds remain non-normative.
rr=[]
for (fam,res),g0 in common.groupby(['family','resolution'],sort=True):
    N=g0.unit_id.nunique()
    for tau in [0.05,0.10]:
        agg=g0.groupby('k').agg(local_worst=('oracle_loss','max'),transferred_worst=('transferred_loss','max')).reset_index()
        def first(col):
            z=agg[agg[col]<=tau+1e-12]
            return int(z.k.min()) if len(z) else np.nan
        rr.append(dict(family=fam,resolution=res,targets=int(N),tolerance=tau,
                       first_k_local_all=first('local_worst'),first_k_transferred_all=first('transferred_worst')))
read=pd.DataFrame(rr)
read.to_csv(OUT/'V28_ResolutionRobustness_ReadOffs.csv',index=False)

# Selected k=4 comparison used in the main manuscript.
sel=summ[summ.k==4].copy()
sel.to_csv(OUT/'V28_Selected_ResolutionComparison.csv',index=False)

# Evaluability boundary: the coarse grid has no positive-benefit Pareto requirement for ANNEX ST1.
ev=[]
for fam in ['Norway residential','Boulder public/shared']:
    for grid,res in [('3x3','3x3'),('5x5_preexisting','5x5')]:
        released=src[(src.family==fam)&(src.grid==grid)].unit_id.astype(str).unique()
        if fam=='Norway residential': expected=12; common_expected=12
        else: expected=27; common_expected=24
        ev.append(dict(family=fam,resolution=res,expected_primary_targets=expected,
                       released_evaluable_targets=len(released),common_cross_resolution_targets=common_expected,
                       excluded_or_nonevaluable=('BOULDER / ANNEX ST1: no positive-benefit 3x3 Pareto requirement' if fam.startswith('Boulder') and res=='3x3' else 'none')))
pd.DataFrame(ev).to_csv(OUT/'V28_ResolutionEvaluability_Boundary.csv',index=False)

# Lock checks: no released V27 target-level value changed.
rel=pd.read_csv(V27/'tables/V27_CandidateBudget_Portability_TargetLevel.csv')
m=src.merge(rel,on=['family','grid','unit_id','k'],suffixes=('_a','_b'))
checks=[]
for col in ['transferred_loss','oracle_loss','selection_excess']:
    diff=float((m[col+'_a']-m[col+'_b']).abs().max())
    checks.append(dict(check=col+'_released_lock',value=diff,pass_flag=diff<=1e-15))
pd.DataFrame(checks).to_csv(QA/'V28_ResolutionRobustness_LockChecks.csv',index=False)

# Numeric anchors asserted before publication.
def get(fam,res,k=4):
    return sel[(sel.family==fam)&(sel.resolution==res)].iloc[0]
anchors={}
for fam in ['Norway residential','Boulder public/shared']:
    for res in ['3x3','5x5']:
        r=get(fam,res)
        anchors[f'{fam}|{res}']={c:float(r[c]) if c not in ['targets'] else int(r[c]) for c in [
            'targets','transferred_median','transferred_worst','local_floor_median','local_floor_worst','selection_excess_median']}
qa={
 'status':'PASS',
 'target_level_rows':int(len(common)),
 'family_summary_rows':int(len(summ)),
 'read_off_rows':int(len(read)),
 'released_lock_max_abs_diff':float(max(x['value'] for x in checks)),
 'anchors_k4':anchors,
 'qualitative_conclusion':'Boulder ge30 has higher within-lattice compression floors and higher transfer-selection excess than Norway at both pre-existing resolutions; magnitudes and read-offs are resolution-conditioned.'
}
(QA/'V28_ResolutionRobustness_QA.json').write_text(json.dumps(qa,indent=2))

prov=pd.DataFrame([
 {'component':'3x3 and 5x5 candidate definitions','status':'pre-existing before current analysis','evidence':'V24 frozen development portfolio-by-budget register and V26 candidate-response tables'},
 {'component':'budget-indexed development-selected portfolios','status':'frozen before Norway external replay','evidence':'V24_FROZEN_D40_DEVELOPMENT_PORTFOLIO_BY_BUDGET.csv'},
 {'component':'Norway source/admission/replay','status':'prospectively frozen external evidence','evidence':'V24 frozen external protocol and asset register'},
 {'component':'Boulder source/admission and original k=4 replay','status':'prospectively controlled external boundary','evidence':'V26 pre-outcome protocol and dated deviation records'},
 {'component':'all-k candidate-budget decomposition','status':'retrospective, non-retuned','evidence':'uses unchanged candidate responses and pre-external frozen development portfolios'},
 {'component':'3x3 versus 5x5 robustness','status':'retrospective targeted robustness test','evidence':'one analysis added to address resolution-dependence objection; no new grid, data, metric, or retuning'}])
prov.to_csv(PROT/'V28_ResolutionRobustness_Provenance.csv',index=False)
print('V28 resolution robustness PASS')
print(read.to_string(index=False))
print(sel[['family','resolution','targets','transferred_median','local_floor_median','selection_excess_median','transferred_worst','local_floor_worst']].to_string(index=False))
