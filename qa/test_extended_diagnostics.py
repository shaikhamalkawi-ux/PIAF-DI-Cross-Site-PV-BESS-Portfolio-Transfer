"""Independent checks for the browser's additional retrospective diagnostics.
Requires Node, numpy, scipy. Does not reproduce third-party data or change the scientific baseline.
"""
import itertools, json, re, subprocess, tempfile, csv, io
from pathlib import Path
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csr_matrix
root=Path(__file__).resolve().parents[1]
h=(root/'docs/index.html').read_text()
core=re.search(r'<script>\s*(/\* PIAF-DI .*?)</script>',h,re.S).group(1)
extra=re.search(r'<script>\s*(/\* PIAF-DI additional .*?)</script>',h,re.S).group(1)
checks=[];rng=np.random.default_rng(20261206)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'core.js').write_text(core);(p/'extra.js').write_text(extra)
 def js(s):return json.loads(subprocess.check_output(['node','-e',s],cwd=p,text=True))
 def oracle(D,t):
  a=(D<=t).astype(float);n=a.shape[1];res=milp(np.ones(n),integrality=np.ones(n),bounds=Bounds(np.zeros(n),np.ones(n)),constraints=LinearConstraint(csr_matrix(a),np.ones(a.shape[0]),np.full(a.shape[0],np.inf)),options={'mip_rel_gap':0.0});assert res.success;return round(res.fun)
 for m in (1,15,30,60):
  for grid in ('3x3','5x5'):
   r=js(f"const c=require('./core'),e=require('./extra'),s=c.example({m}),r=c.evaluate(s,{m},'{grid}',.05); console.log(JSON.stringify({{...r,additional:e.analyze(c,r,s)}}))")
   a=r['additional'];rows=r['rows'];q=[x for x in rows if x['label'] in r['pareto']];g=np.array([x['g_pp'] for x in rows]);E=np.array([x['E_kWh'] for x in rows]);P=np.array([x['P_kW'] for x in rows]);D=np.array([np.maximum.reduce([np.zeros(len(rows)),1-g/x['g_pp'],E/x['E_kWh']-1,P/x['P_kW']-1]) for x in q]);B=a['budget']
   assert B['minimum_labels']==oracle(D,.05)
   for c in B['curves']:
    v=min(np.max(np.min(D[:,idx],axis=1)) for idx in itertools.combinations(range(len(rows)),c['k']));assert abs(100*v-c['loss_pct'])<1e-9
   assert abs(max(x['frozen_loss_pct'] for x in a['requirements'])-r['transferred_loss_pct'])<1e-9
   assert abs(max(x['local_loss_pct'] for x in a['requirements'])-r['local_floor_pct'])<1e-9
   e=a['energy'];assert abs(sum(x['ev_kw'] for x in e['profile'])*m/60*r['test_days']-e['ev_kwh'])<1e-8;assert abs(sum(x['pv_kw'] for x in e['profile'])*m/60*r['test_days']-e['pv_kwh'])<1e-8
   for v in (e['highest_gain_frozen'],e['highest_gain_all']):assert abs(v['grid_kwh']+v['battery_delivered_kwh']+v['pv_direct_kwh']-e['ev_kwh'])<1e-8
   checks.append({'minutes':m,'grid':grid,'minimum_labels':B['minimum_labels'],'status':'PASS'})
 # independently check random abstract coverage graphs, including 25 labels.
 ds=[]
 for i in range(120):
  n=9 if i<60 else 25;r=int(rng.integers(1,n+1));D=rng.integers(0,2,(r,n));D[np.arange(r),rng.integers(0,n,r)]=0;ds.append(D.tolist())
 (p/'graphs.json').write_text(json.dumps(ds));found=js("const e=require('./extra'),a=require('./graphs.json');console.log(JSON.stringify(a.map(D=>e.minCover(D,0).length)))")
 assert found==[oracle(np.array(D),0) for D in ds]
print(json.dumps({'status':'PASS','fixture_checks':checks,'random_milp_minimum_cardinality_checks':len(ds)},indent=2))
