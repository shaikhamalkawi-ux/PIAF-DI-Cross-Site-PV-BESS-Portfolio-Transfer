"""Python reproduction of the HTML screen using the archived R6R8 core."""
import argparse,csv,datetime,json,math,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent/'r6r8'))
from piaf_common import QUANTILES,FROZEN,unconstrained_daily_duties,dispatch_candidate,pareto_requirements,exact_portfolio_summary,quantile_label

def evaluate(path,minutes,grid,tau=.05):
    if minutes not in (1,15,30,60) or grid not in QUANTILES or not 0<=tau<=1:raise ValueError('Invalid settings')
    days={}; n=1440//minutes
    with open(path,encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f)
        if next(reader)!=['day','interval','ev_kwh','pv_kwh']:raise ValueError('Invalid header')
        for row in reader:
            if len(row)!=4 or not all(x.strip() for x in row):raise ValueError('Invalid row')
            date=datetime.date.fromisoformat(row[0]); k=int(row[1]);ev,pv=map(float,row[2:])
            if not 0<=k<n or not all(math.isfinite(x) and 0<=x<=1e6 for x in (ev,pv)):raise ValueError('Invalid value')
            d=days.setdefault(date,{})
            if k in d:raise ValueError('Duplicate interval')
            d[k]=(ev,pv)
    if any(set(x)!=set(range(n)) for x in days.values()):raise ValueError('Incomplete day')
    active=sorted(d for d,v in days.items() if sum(x[0] for x in v.values())>0)
    if len(active)<10:raise ValueError('At least ten complete active days required')
    arr=np.array([days[d][i] for d in active for i in range(n)]);datearr=np.repeat(np.array(active),n);cut=int(.7*len(active));cal,test=active[:cut],active[cut:];dt=minutes/60
    E,P=unconstrained_daily_duties(arr[:,0],arr[:,1],datearr,cal,dt);rows=[]
    for qe in QUANTILES[grid]:
        for qp in QUANTILES[grid]:
            e=float(np.round(np.quantile(E,qe),3));p=float(np.round(np.quantile(P,qp),3));g,rho,rhopv,v=dispatch_candidate(arr[:,0],arr[:,1],datearr,test,e,p,dt)
            rows.append(dict(label=f'E{quantile_label(qe)}-P{quantile_label(qp)}',E_kWh=e,P_kW=p,g_pp=g,rho_pct=rho,rho_pv_pct=rhopv,violation=v))
    if not pareto_requirements(rows):return {'status':'NO_POSITIVE_REQUIREMENTS','rows':rows}
    s=exact_portfolio_summary(rows,grid);s['percentile_pct']=s['same_budget_percentile_pct'];s['status']='OK';s['rows']=rows
    s['state']='Representation/budget limit' if s['local_floor_pct']>tau*100 else 'Selection excess' if s['transferred_loss_pct']>tau*100 else 'Low transferred loss'
    return s
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('csv');p.add_argument('--minutes',type=int,default=60);p.add_argument('--grid',choices=list(QUANTILES),default='5x5');p.add_argument('--threshold',type=float,default=5);a=p.parse_args();print(json.dumps(evaluate(a.csv,a.minutes,a.grid,a.threshold/100),indent=2,allow_nan=False))
