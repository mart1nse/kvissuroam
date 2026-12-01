import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, numpy as np, math
import os; REPO=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..','..'))
from frame import at, to, SS
V=json.load(open(REPO+'/public/data/tln/vectors.json'))
NS=int(SS[-1])+1
lo=np.full(NS,np.inf); hi=np.full(NS,-np.inf)
used=[]
for r in V['roads']:
  nm=(r.get('name') or ''); lb=(r.get('label') or '')
  if r['type'] in ('Rada','Kergliiklustee'): continue
  if lb in ('Narva maantee','Jõe tänav'): continue
  if not ('Tartu' in nm or 'Tartu' in lb): continue
  if nm.startswith('Tartu mnt MS'): continue    # slip roads
  pts=np.array(r['pts'],float)
  seg=[]
  for a,b in zip(pts[:-1],pts[1:]):
    n=max(1,int(math.dist(a,b)))
    for t in np.linspace(0,1,n+1): seg.append(a+(b-a)*t)
  seg=np.array(seg); s,o,d=to(seg[:,0],seg[:,1])
  ok=d<45
  if ok.sum()<3: continue
  used.append(nm+'|'+lb+'|'+str(r['w']))
  hw=r['w']/2
  for si,oi in zip(s[ok],o[ok]):
    k=int(round(si))
    if 0<=k<NS: lo[k]=min(lo[k],oi-hw); hi[k]=max(hi[k],oi+hw)
print(len(used))
json.dump({'lo':[None if not np.isfinite(v) else round(v,2) for v in lo],'hi':[None if not np.isfinite(v) else round(v,2) for v in hi]},open('core.json','w'))
for k in range(0,NS,100): print(k, lo[k], hi[k])
