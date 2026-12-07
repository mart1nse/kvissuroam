import json, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, median_filter
import sys
D=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/tmp/rx/rx.json')); R=np.array(D['R']); L=np.array(D['L']); Rt=np.array(D['Rt']); K=np.array(D['K'])
M=json.load(open('/tmp/rx/martin_lines.json'))
n=len(R)
t=np.gradient(R,axis=0); t/=np.hypot(t[:,0],t[:,1])[:,None]; N=np.c_[t[:,1],-t[:,0]]
WL=np.hypot(*(L-R).T); WR=np.hypot(*(Rt-R).T)
def pts(col): return np.vstack([np.array(s['pts']) for s in M[col]])
trees={c:cKDTree(pts(c)) for c in M}
ctree=cKDTree(R)
hit={c:np.full((n,2),np.nan) for c in M}
D=np.arange(0.3,14,0.1)
SIDE={'cyan':(1,),'yellow':(0,),'magenta':(0,1)}
for c,tr in trees.items():
  P=tr.data
  for i in range(n):
    for a,sg in enumerate((1,-1)):
      if a not in SIDE[c]: continue
      Q=R[i]+np.outer(D,N[i]*sg)
      d,j=tr.query(Q)
      k=np.where(d<0.3)[0]
      if not len(k): continue
      q=P[j[k[0]]]
      # the drawn point must belong to this part of the course
      _,ci=ctree.query(q)
      if min(abs(ci-i),n-abs(ci-i))>(30 if c!="magenta" else 12): continue
      hit[c][i,a]=D[k[0]]
for c in hit: print(c,'left',int(np.isfinite(hit[c][:,0]).sum()),'right',int(np.isfinite(hit[c][:,1]).sum()))
# which side each colour is on along the gravel
gv=np.isfinite(hit['cyan']).any(1)|np.isfinite(hit['yellow']).any(1)
idx=np.where(gv)[0]; print('gravel drawn', idx.min(), idx.max())
json.dump({c:hit[c].tolist() for c in hit},open('/tmp/rx/hits.json','w'))
