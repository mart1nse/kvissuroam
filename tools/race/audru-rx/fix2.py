import json, numpy as np
from scipy.ndimage import gaussian_filter1d
import sys
D=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/tmp/rx/rx.json')); R=np.array(D['R']); K=np.array(D['K']); W=np.array(D['W'])
H={c:np.array(v) for c,v in json.load(open('/tmp/rx/hits.json')).items()}
n=len(R)
t=np.gradient(R,axis=0); t/=np.hypot(t[:,0],t[:,1])[:,None]; N=np.c_[t[:,1],-t[:,0]]
WL=W[:,0].copy(); WR=W[:,1].copy()
newL=np.where(np.isfinite(H['yellow'][:,0]),H['yellow'][:,0],H['magenta'][:,0])
newR=np.where(np.isfinite(H['cyan'][:,1]),H['cyan'][:,1],H['magenta'][:,1])
def merge(old,new):
  out=old.copy(); m=np.isfinite(new)
  # fill short gaps (< 6 m) inside a drawn stretch
  idx=np.where(m)[0]
  for a,b in zip(idx[:-1],idx[1:]):
    if 1<b-a<=22: new[a+1:b]=np.interp(np.arange(a+1,b),[a,b],[new[a],new[b]]); m[a+1:b]=True
  out[m]=new[m]
  # ease into the drawn line over 5 m at each end of a drawn stretch
  edges=np.where(np.diff(m.astype(int))!=0)[0]
  for e in edges:
    inside=e+1 if m[e+1] else e
    outside=e if m[e+1] else e+1
    step=1 if outside>inside else -1
    d=out[inside]-old[outside]
    for k in range(5):
      j=outside+step*k
      if 0<=j<n and not m[j]: out[j]=old[j]+d*(1-(k+1)/6)
  return out,m
WL2,mL=merge(WL,newL); WR2,mR=merge(WR,newR)
from scipy.ndimage import median_filter
WL2=median_filter(WL2,5,mode='wrap'); WR2=median_filter(WR2,5,mode='wrap')
WL2=gaussian_filter1d(WL2,1.2,mode='wrap'); WR2=gaussian_filter1d(WR2,1.2,mode='wrap')
L=R+N*WL2[:,None]; Rt=R-N*WR2[:,None]
L=np.c_[gaussian_filter1d(L[:,0],1.5,mode='wrap'),gaussian_filter1d(L[:,1],1.5,mode='wrap')]
Rt=np.c_[gaussian_filter1d(Rt[:,0],1.5,mode='wrap'),gaussian_filter1d(Rt[:,1],1.5,mode='wrap')]
# gravel: where the cyan line is drawn (the gravel's outer edge, his blue)
cy=np.isfinite(H['cyan'][:,1]); idx=np.where(cy)[0]
g0,g1=int(idx.min()),int(idx.max())
print('gravel',g0,g1,'len',g1-g0,'m; L drawn',mL.sum(),'R drawn',mR.sum(), 'width pct',np.percentile(WL2+WR2,[5,50,95]).round(1))
C=(L+Rt)/2
from scipy.ndimage import gaussian_filter1d as gf
C=np.c_[gf(C[:,0],3,mode='wrap'),gf(C[:,1],3,mode='wrap')]
tc=np.gradient(C,axis=0); tc/=np.hypot(tc[:,0],tc[:,1])[:,None]; NC=np.c_[tc[:,1],-tc[:,0]]
WLc=np.einsum('ij,ij->i',L-C,NC); WRc=np.einsum('ij,ij->i',C-Rt,NC)
json.dump({'R':C.round(2).tolist(),'L':(C+NC*WLc[:,None]).round(2).tolist(),'Rt':(C-NC*WRc[:,None]).round(2).tolist(),'K':K.tolist(),'W':np.c_[WLc,WRc].round(2).tolist(),'gravel':[g0,g1]},open('/tmp/rx/rx_c.json','w'))
json.dump({'R':R.round(2).tolist(),'L':L.round(2).tolist(),'Rt':Rt.round(2).tolist(),'K':K.tolist(),'W':np.c_[WL2,WR2].round(2).tolist(),'gravel':[g0,g1]},open('/tmp/rx/rx2.json','w'))
