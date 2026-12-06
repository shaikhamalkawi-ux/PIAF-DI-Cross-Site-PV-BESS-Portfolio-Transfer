"""Run offline JavaScript/Python parity checks with Node and archived R6R8 code."""
import json,subprocess,tempfile,sys,re,random,csv,io
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'reproducibility'))
from browser_replay import evaluate
html=(root/'docs/index.html').read_text();engine=re.search(r'<script>\s*(/\* PIAF-DI .*?)</script>',html,re.S).group(1)
checks=[];mx=0
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'engine.js').write_text(engine)
 def js(code,args=[]):return subprocess.check_output(['node','-e',"const p=require(process.argv[1]);"+code,str(p/'engine.js'),*map(str,args)],text=True)
 def compare(text,minutes,grid,case):
  global mx
  f=p/'input.csv';f.write_text(text);a=json.loads(js("const fs=require('fs');console.log(JSON.stringify(p.evaluate(fs.readFileSync(process.argv[2],'utf8'),Number(process.argv[3]),process.argv[4],.05)))",[f,minutes,grid]));b=evaluate(f,minutes,grid)
  assert a['status']==b['status'];assert len(a['rows'])==len(b['rows']);d=0
  for ar,br in zip(a['rows'],b['rows']):
   assert ar['label']==br['label']
   for key in ('E_kWh','P_kW','g_pp','rho_pct','rho_pv_pct'):d=max(d,abs(ar[key]-br[key]))
  if a['status']=='OK':
   for k in ('transferred_loss_pct','local_floor_pct','selection_excess_pp','percentile_pct'):d=max(d,abs(a[k]-b[k]))
   assert a['n_exact_subsets']==b['n_exact_subsets'] and a['beaten_subsets']==b['beaten_subsets'] and a['state']==b['state']
  assert d<1e-8,(case,minutes,grid,d);mx=max(mx,d);checks.append({'case':case,'minutes':minutes,'grid':grid,'max_abs_difference':d,'status':'PASS'})
 for mins in (1,15,30,60):
  sample=js('process.stdout.write(p.example(Number(process.argv[2])))',[mins]);
  for g in ('3x3','5x5'):compare(sample,mins,g,'synthetic_example')
  if mins==60:(root/'docs/example.csv').write_text(sample)
 sample=(root/'docs/example.csv').read_text();s=io.StringIO(sample);r=list(csv.reader(s));out=io.StringIO();w=csv.writer(out,lineterminator='\n');w.writerow(r[0]);w.writerows([[a,b,c,'0'] for a,b,c,d in r[1:]]);compare(out.getvalue(),60,'5x5','zero_pv_undefined')
 for name,bad in [('duplicate',sample+sample.splitlines()[1]+'\n'),('missing', '\n'.join(sample.splitlines()[:-1])),('negative',sample.replace(',0.000000,0.000000',',-1,0',1))]:
  f=p/'bad.csv';f.write_text(bad);assert js("try{p.evaluate(require('fs').readFileSync(process.argv[2],'utf8'),60,'5x5',.05);console.log('FAIL')}catch(e){console.log('PASS')}",[f]).strip()=='PASS';checks.append({'case':name,'status':'PASS_REJECTED'})
 print(json.dumps({'status':'PASS','checks':checks,'maximum_abs_numeric_difference':mx},indent=2))
