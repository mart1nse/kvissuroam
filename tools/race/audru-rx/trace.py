import json, numpy as np
import os
FR=float(os.environ.get("FR","0.5"))
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates, gaussian_filter
c=np.load('/tmp/rx/roi.npy').astype(float)
RX0,RZ0,PPM=-80,-200,6.4
lum=gaussian_filter(c.mean(2),1.5)
def samp(x,z): return map_coordinates(lum,[(np.asarray(z)-RZ0)*PPM,(np.asarray(x)-RX0)*PPM],order=1)
G=[(111.7,-115.3),(129.3,-123.1),(148.8,-126.1),(164.5,-125.1),(178.1,-119.2),(187.9,-111.4),(192.8,-101.6),(193.8,-91.9),(190.8,-82.1),(184,-72.3),(176.2,-64.5),(167.4,-56.7),(163.5,-48.9),(164.5,-37.2),(168.4,-27.4),(178.1,-17.7),(193.8,-9.8),(209.4,-2.0),(221.1,3.8),(228.9,11.6),(232.7,29.8),(234.7,49.3),(234.7,68.8),(234.7,84.5),(238.6,94.2),(246.4,98.1),(262,100.1),(275.7,103),(283.5,111.8),(289.4,121.6),(295.2,133.3),(301.1,147),(307,154.8)]
G=np.array(G[::-1])  # travel direction: from hook north... (reversed: hook end first)
def resample(R,step=1.0):
  s=np.r_[0,np.cumsum(np.hypot(*np.diff(R,axis=0).T))]; q=np.arange(0,s[-1],step)
  return np.c_[np.interp(q,s,R[:,0]),np.interp(q,s,R[:,1])]
def normal(R):
  t=np.gradient(R,axis=0); t/=np.hypot(t[:,0],t[:,1])[:,None]; return np.c_[t[:,1],-t[:,0]]
R=resample(G); R=np.c_[gaussian_filter1d(R[:,0],3,mode='nearest'),gaussian_filter1d(R[:,1],3,mode='nearest')]
D=np.arange(-9,9.01,0.2)
for it in range(6):
  N=normal(R); W=np.zeros((len(R),2))
  for i,(p,n) in enumerate(zip(R,N)):
    pr=samp(p[0]+n[0]*D,p[1]+n[1]*D); pr=gaussian_filter1d(pr,2)
    base=np.median(np.r_[pr[:10],pr[-10:]]); peak=np.median(pr[(abs(D)<1.5)])
    half=base+(peak-base)*FR; mid=len(D)//2
    l=mid
    while l<len(D)-1 and pr[l]>half: l+=1
    r=mid
    while r>0 and pr[r]>half: r-=1
    W[i]=[D[l],-D[r]]
  Ws=np.c_[gaussian_filter1d(W[:,0],4,mode='nearest'),gaussian_filter1d(W[:,1],4,mode='nearest')]
  sh=gaussian_filter1d((Ws[:,0]-Ws[:,1])/2,4,mode='nearest')
  R=R+N*np.clip(sh,-1,1)[:,None]
  R=resample(R); R=np.c_[gaussian_filter1d(R[:,0],2,mode='nearest'),gaussian_filter1d(R[:,1],2,mode='nearest')]
  print(it, np.round(np.percentile(Ws,[5,50,95],axis=0),2).tolist(), round(float(abs(sh).mean()),2))
np.save('/tmp/rx/gravel.npy',np.c_[R,Ws[:len(R)] if len(Ws)==len(R) else np.zeros((len(R),2))])
json.dump({'R':R.tolist(),'W':W.tolist()},open('/tmp/rx/gravel.json','w'))
