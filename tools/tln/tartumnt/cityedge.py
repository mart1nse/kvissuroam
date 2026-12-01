# city: per metre along s, the carriageway's outer edges N (low o) and S (high o) and its inner gaps, smoothed
import numpy as np, json
from scipy import ndimage as nd
from scipy.signal import medfilt
R=0.2; W=40; CH=250
core=json.load(open('core.json')); CLO=core['lo']; CHI=core['hi']
S0,S1=380,1960
cc={}
def col(s):
  k=int(s//CH); 
  if k not in cc: cc[k]=np.load(f'strip/cc{k:02d}.npy')
  j=int(round((s-k*CH)/R)); j=min(j,cc[k].shape[1]-3)
  c=cc[k][:,j-2:j+3]
  return (c==1).mean(1)>=0.5, (c==4).mean(1)>=0.5
oo=np.arange(400)*R-W
ss=np.arange(S0,S1)
N=np.full(len(ss),np.nan); S=np.full(len(ss),np.nan); uN=np.zeros(len(ss),bool); uS=np.zeros(len(ss),bool)
gaps={}
for i,s in enumerate(ss):
  car,sh=col(s); lo,hi=CLO[s],CHI[s]
  if lo is None: continue
  idx=np.flatnonzero(car&(oo>lo-6)&(oo<hi+6))
  if len(idx)==0: continue
  # runs
  br=np.flatnonzero(np.diff(idx)>1); starts=np.r_[idx[0],idx[br+1]]; ends=np.r_[idx[br],idx[-1]]
  runs=[(oo[a],oo[b]+R) for a,b in zip(starts,ends) if (b-a+1)*R>=2.5]
  if not runs: continue
  N[i]=runs[0][0]; S[i]=runs[-1][1]
  a0=starts[0]; b1=ends[-1]
  uN[i]=sh[max(0,a0-3):a0].any(); uS[i]=sh[b1+1:b1+4].any()
  gaps[int(s)]=[(round(p[1],1),round(q[0],1)) for p,q in zip(runs[:-1],runs[1:])]
def smooth(E,U):
  E=E.copy(); E[U]=np.nan
  ok=~np.isnan(E); x=np.arange(len(E))
  Ei=np.interp(x,x[ok],E[ok])
  base=medfilt(Ei,41)
  out=np.where(np.abs(Ei-base)<1.0,Ei,base)
  return medfilt(out,7)
Ns=smooth(N,uN)
# the far edge in shadow: from the width where both edges are seen
Wd=S-N; rel=(~uS)&(~uN)&~np.isnan(Wd)
x=np.arange(len(Wd)); Wi=np.interp(x,x[rel],Wd[rel]); Wb=medfilt(Wi,61)
S2=np.where(uS|np.isnan(S),Ns+Wb,S)
Ss=smooth(S2,np.zeros(len(S2),bool))
json.dump({'s0':S0,'N':[round(v,2) for v in Ns],'S':[round(v,2) for v in Ss],'gaps':gaps},open('cityedge.json','w'))
print('ok')
