import json, numpy as np
from scipy.ndimage import gaussian_filter1d as gf
D=json.load(open('/tmp/rx/rx.json')); R=np.array(D['R'])
M=json.load(open('/tmp/rx/martin_lines.json'))
segs=[np.array(s['pts']) for s in M['magenta']]
# the two at the link's merge: their boxes in game metres x 30..75, z -90..-64
link=[s for s in segs if 25<s[:,0].mean()<80 and -95<s[:,1].mean()<-60]
print(len(link))
def order(P):
  # along the main axis
  c=P-P.mean(0); u=np.linalg.svd(c,full_matrices=False)[2][0]; t=c@u; o=np.argsort(t); P=P[o]; t=t[o]
  # thin: mean per 0.3 m bin of t
  b=np.round(t/0.3); out=[P[b==k].mean(0) for k in np.unique(b)]
  return np.array(out)
A,B=[order(s) for s in link]
def rs(P,n):
  s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; q=np.linspace(0,s[-1],n); return np.c_[np.interp(q,s,P[:,0]),np.interp(q,s,P[:,1])]
# both from the NE end (where the link comes in) to the SW
for P in (A,B):
  if P[0,0]<P[-1,0]: P[:]=P[::-1]
A=rs(A,40); B=rs(B,40); Mid=(A+B)/2
ia=int(np.argmin(np.hypot(*(R-Mid[0]).T))); ib=int(np.argmin(np.hypot(*(R-Mid[-1]).T)))
print('replace',ia,ib)
s=np.r_[0,np.cumsum(np.hypot(*np.diff(Mid,axis=0).T))]; q=np.linspace(0,s[-1],ib-ia+1)
R[ia:ib+1]=np.c_[np.interp(q,s,Mid[:,0]),np.interp(q,s,Mid[:,1])]
w=np.zeros(len(R)); w[ia-8:ib+9]=1; w=gf(w,3)
Rs=np.c_[gf(R[:,0],2.5,mode='wrap'),gf(R[:,1],2.5,mode='wrap')]
R=R*(1-w[:,None]*0)+0  # keep
R=np.where((w>0.01)[:,None]&((np.arange(len(R))<ia)|(np.arange(len(R))>ib))[:,None],Rs,R)
D['R']=R.round(2).tolist()
json.dump(D,open('/tmp/rx/rx0.json','w'))
# the gravel: the middle between his yellow and cyan, a few passes
from scipy.spatial import cKDTree
Y=cKDTree(np.vstack([np.array(s['pts']) for s in M['yellow']])); Cy=cKDTree(np.vstack([np.array(s['pts']) for s in M['cyan']]))
R=np.array(D['R'])
for it in range(4):
  for i in range(95,548):
    _,a=Y.query(R[i]); _,b=Cy.query(R[i]); m=(Y.data[a]+Cy.data[b])/2
    R[i]=R[i]+(m-R[i])*0.7
  R=np.c_[gf(R[:,0],2,mode='wrap'),gf(R[:,1],2,mode='wrap')]
  s=np.r_[0,np.cumsum(np.hypot(*np.diff(R,axis=0).T))]
print('len',s[-1])
D['R']=R.round(2).tolist()
json.dump(D,open('/tmp/rx/rx0.json','w'))
