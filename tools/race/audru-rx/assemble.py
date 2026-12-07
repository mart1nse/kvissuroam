import json, numpy as np, os
from scipy.ndimage import gaussian_filter1d, map_coordinates, gaussian_filter
R0='/home/user/kvissuroam/'
LAP=json.load(open(R0+'src/race/audru.json')); P=np.array(LAP['pts']); HW=np.array(LAP['hw'])
TAR=np.load('/tmp/rx/tar.npy'); TX0,TZ0,TS=-80,-200,4
c=np.load('/tmp/rx/roi.npy').astype(float); lum=gaussian_filter(c.mean(2),1.5); RX0,RZ0,PPM=-80,-200,6.4
def lsamp(x,z): return map_coordinates(lum,[(np.asarray(z)-RZ0)*PPM,(np.asarray(x)-RX0)*PPM],order=1)
def tar(x,z):
  i=int(round((z-TZ0)*TS)); j=int(round((x-TX0)*TS))
  return 0<=i<TAR.shape[0] and 0<=j<TAR.shape[1] and TAR[i,j]
def resample(R,step=1.0):
  s=np.r_[0,np.cumsum(np.hypot(*np.diff(R,axis=0).T))]; q=np.arange(0,s[-1]+1e-6,step)
  return np.c_[np.interp(q,s,R[:,0]),np.interp(q,s,R[:,1])]
def sm(R,g):
  return np.c_[gaussian_filter1d(R[:,0],g,mode='nearest'),gaussian_filter1d(R[:,1],g,mode='nearest')]
def normal(R):
  t=np.gradient(R,axis=0); t/=np.hypot(t[:,0],t[:,1])[:,None]; return np.c_[t[:,1],-t[:,0]]   # the lap's left
G=json.load(open('/tmp/rx/gravel.json')); GR=np.array(G['R'])
# pieces in driving order from the red line; kind: t = tarmac scan, c = circuit, g = gravel, b = branch (photo)
pieces=[
 ('t',[(254.5,138.3),(258.8,141.5),(264.8,147),(271,154.5),(277,162),(282.8,169.5),(287.5,175.5),(292,180.3),(298,182.8),(305,182),(311,177.5),(314,171),(313.6,164)]),
 ('g',GR[3:].tolist()),
 ('b',[(104,-108.5),(99.8,-102.1),(88.1,-97.3),(76,-91.5)]),
 ('c',P[1119:1315].tolist()),
 ('t',[(225,133.4),(232,134.6),(240.8,135.2),(246.8,136.2),(252.5,137.6)]),
]
pts=[];kind=[]
for k,pp in pieces:
  pts+=list(pp); kind+=[k]*len(pp)
pts=np.array(pts,float)
# resample keeping kinds
s=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; q=np.arange(0,s[-1],1.0)
R=np.c_[np.interp(q,s,pts[:,0]),np.interp(q,s,pts[:,1])]
K=np.array(kind)[np.clip(np.searchsorted(s,q,side='right')-1,0,len(kind)-1)]
R=sm(R,2.5)
N=normal(R); n=len(R); W=np.full((n,2),-1.0)
D=np.arange(-12,12.01,0.2)
for i in range(n):
  p,nn,k=R[i],N[i],K[i]
  if k=='c':
    j=int(np.argmin(np.hypot(P[:,0]-p[0],P[:,1]-p[1]))); off=float(np.dot(p-P[j],nn))
    W[i]=[HW[j]-off,HW[j]+off]; continue
  if k=='t':
    for a,sg in enumerate((1,-1)):
      w=0
      while w<10 and tar(*(p+nn*sg*(w+0.25))): w+=0.25
      if 0<w<9.9: W[i,a]=w
    continue
  pr=gaussian_filter1d(lsamp(p[0]+nn[0]*D,p[1]+nn[1]*D),2)
  base=np.median(np.r_[pr[:12],pr[-12:]]); peak=np.median(pr[abs(D)<1.5]); mid=len(D)//2
  fr=0.25 if k=='g' else 0.5; half=base+(peak-base)*fr
  if peak-base<6: continue
  l=mid
  while l<len(D)-1 and pr[l]>half: l+=1
  r=mid
  while r>0 and pr[r]>half: r-=1
  W[i]=[D[l],-D[r]]
  if k=='g': W[i]=np.maximum(W[i]+0.3,4.0)
for a in (0,1):
  ok=np.where(W[:,a]>0)[0]; W[:,a]=np.interp(np.arange(n),ok,W[ok,a])
from scipy.ndimage import median_filter
W=np.c_[median_filter(W[:,0],7,mode='wrap'),median_filter(W[:,1],7,mode='wrap')]
W=np.c_[gaussian_filter1d(W[:,0],3,mode='wrap'),gaussian_filter1d(W[:,1],3,mode='wrap')]
L=R+N*W[:,0:1]; Rt=R-N*W[:,1:2]
json.dump({'R':R.round(2).tolist(),'L':L.round(2).tolist(),'Rt':Rt.round(2).tolist(),'K':K.tolist(),'W':W.round(2).tolist()},open('/tmp/rx/rx.json','w'))
print(n,'m', {k:int((K==k).sum()) for k in 'tgbc'}, np.percentile(W.sum(1),[5,50,95]).round(1))
