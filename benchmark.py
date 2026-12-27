"""Synthetic tank controller and telemetry fault benchmark; no live equipment."""
import csv
from pathlib import Path
import numpy as np

def control(level, previous, emergency=False, sensor_ok=True):
    if emergency or not sensor_ok or not 0<=level<=100 or level>=80:return False
    return level<=30 or previous

def test_interlocks():
    cases=[(20,False,False,True,True),(50,True,False,True,True),(50,False,False,True,False),(85,True,False,True,False),(20,True,True,True,False),(20,True,False,False,False),(-1,True,False,True,False)]
    for *args,expected in cases: assert control(*args)==expected
    return len(cases)

def simulate(loss,seed=42,n=4000):
    rng=np.random.default_rng(seed); level=45.; pump=False; delays=[]; labels=[]; preds=[]
    for t in range(n):
        fault=rng.choice(['normal','equipment','sensor','network'],p=[.85,.05,.05,.05])
        pump=control(level,pump,sensor_ok=fault!='sensor')
        level=np.clip(level+(1.4 if pump else 0)-.6,0,100)
        vibration=rng.normal(3 if fault=='equipment' else 0,1)
        sensor_residual=abs(rng.normal(3 if fault=='sensor' else 0,1))
        latency=max(1,rng.normal(45 if fault=='network' else 8,5))
        received=rng.random()>=loss
        if received:
            delays.append(latency)
            pred='network' if latency>25 else 'sensor' if sensor_residual>2 else 'equipment' if vibration>2 else 'normal'
            labels.append(fault);preds.append(pred)
    y=np.array(labels);p=np.array(preds); f1=[]
    for cls in ('equipment','sensor','network'):
        tp=np.sum((y==cls)&(p==cls));fp=np.sum((y!=cls)&(p==cls));fn=np.sum((y==cls)&(p!=cls));f1.append(2*tp/max(1,2*tp+fp+fn))
    return [loss,n,len(delays),len(delays)/n,*np.percentile(delays,[50,95,99]),*f1,float(np.mean(f1))]

def main():
    print(f'Interlocks: {test_interlocks()}/7 PASS')
    rows=[simulate(loss) for loss in (0,.01,.05,.10)]
    out=Path(__file__).parent/'results.csv'
    with out.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['configured_loss','sent','received','PDR','p50_ms','p95_ms','p99_ms','equipment_F1','sensor_F1','network_F1','macro_fault_F1']);w.writerows(rows)
    for r in rows: print(f'loss={r[0]:.0%} PDR={r[3]:.2%} p95={r[5]:.2f} ms macro fault F1={r[-1]:.3f}')

if __name__=='__main__':main()
