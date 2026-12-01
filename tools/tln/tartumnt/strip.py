import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# builds strip.npy: straightened ortho along line.json, s step R, o from -W..W (o>0 = right of travel direction toward Peetri)
import json, math, numpy as np, concurrent.futures as cf
from scipy.ndimage import map_coordinates
from ortho import fetch
R=0.2; W=40
P=np.array(json.load(open('line.json'))); N=len(P)
SS=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))])
T=np.gradient(P,axis=0); T/=np.hypot(T[:,0],T[:,1])[:,None]
def at(s,o):
  i=np.clip(np.searchsorted(SS,s)-1,0,N-2); t=(s-SS[i])/(SS[i+1]-SS[i])
  p=P[i]+(P[i+1]-P[i])*t[...,None]; tg=T[i]+(T[i+1]-T[i])*t[...,None]; tg/=np.hypot(tg[...,0],tg[...,1])[...,None]
  # right of travel: (-tz, tx) for z-down map? use same as piritatee: x - tz*o, z + tx*o
  return p[...,0]-tg[...,1]*o, p[...,1]+tg[...,0]*o
CH=250
def chunk(k):
  s0=k*CH; s=np.arange(s0,min(SS[-1],s0+CH),R); o=np.arange(-W,W,R)
  S,O=np.meshgrid(s,o); X,Z=at(S,O)
  x0,x1,z0,z1=X.min()-2,X.max()+2,Z.min()-2,Z.max()+2
  im=np.asarray(fetch(x0,z0,x1,z1,0.1)).astype(np.float32)
  out=np.stack([map_coordinates(im[...,c],[(Z-z0)/0.1,(X-x0)/0.1],order=1) for c in range(3)],-1)
  np.save(f'strip/c{k:02d}.npy',out.astype(np.uint8)); return k
import os; os.makedirs('strip',exist_ok=True)
n=int(math.ceil(SS[-1]/CH))
with cf.ThreadPoolExecutor(5) as ex: list(ex.map(chunk,range(n)))
print(n)
