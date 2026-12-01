import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, numpy as np
from scipy.spatial import cKDTree
P=np.array(json.load(open('line.json'))); N=len(P)
SS=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))])
T=np.gradient(P,axis=0); T/=np.hypot(T[:,0],T[:,1])[:,None]
KD=cKDTree(P)
def at(s,o):
  s=np.asarray(s,float); o=np.asarray(o,float)
  i=np.clip(np.searchsorted(SS,s)-1,0,N-2); t=(s-SS[i])/(SS[i+1]-SS[i])
  p=P[i]+(P[i+1]-P[i])*t[...,None]; tg=T[i]+(T[i+1]-T[i])*t[...,None]; tg/=np.hypot(tg[...,0],tg[...,1])[...,None]
  return p[...,0]-tg[...,1]*o, p[...,1]+tg[...,0]*o
def to(x,z):
  x=np.atleast_1d(x).astype(float); z=np.atleast_1d(z).astype(float)
  d,i=KD.query(np.stack([x,z],-1)); s=SS[i].copy()
  for _ in range(3):
    px,pz=at(s,0*s); j=np.clip(np.searchsorted(SS,s)-1,0,N-2); tg=T[j]
    s=s+(x-px)*tg[:,0]+(z-pz)*tg[:,1]
  px,pz=at(s,0*s); j=np.clip(np.searchsorted(SS,s)-1,0,N-2); tg=T[j]
  o=-(x-px)*tg[:,1]+(z-pz)*tg[:,0]
  return s,o,d
