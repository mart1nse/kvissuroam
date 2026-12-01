import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# city part (s 440-1960) as class rasters in the strip's frame, written into strip/m{k}.npy over the highway ones
#  1 carriageway (kerbed tarmac), 2 grass/tree island (photo shows), 3 paving in ETAK's band, 4 footway (paving stones),
#  5 paved island (paving stones), 6 tram strip
import json, numpy as np, cv2
from scipy import ndimage as nd
from scipy.signal import medfilt
R=0.2; W=40; CH=250
SA,SB=440,1960
E=json.load(open('cityedge.json')); S0=E['s0']; N=np.array(E['N']); S=np.array(E['S'])
F=json.load(open('cityfeat.json'))
core=json.load(open('core.json')); CLO=core['lo']; CHI=core['hi']
DROP={1,4,7,8,13,15,16,17}
oo=np.arange(400)*R-W
def edge(arr,s): i=np.clip(s-S0,0,len(arr)-1); f=s-S0-np.floor(s-S0); i0=int(np.floor(i)); i1=min(i0+1,len(arr)-1); return arr[i0]*(1-f)+arr[i1]*f
# islands raster in (s at 0.2, o at 0.2) over the city
L=int((SB-SA)/R); isl=np.zeros((400,L),np.uint8)
for i,f in enumerate(F):
  if f['k']!='isle' or i in DROP: continue
  pts=np.array([[(s-SA)/R,(o+W)/R] for s,o in f['p']],np.int32)
  cv2.fillPoly(isl,[pts],1)
# isle 2: the separator only to s 528; isle 3 (the tree-lined median) from s 660
isl[:, int((528-SA)/R):int((660-SA)/R)] &= 0     # (and the junction's crossing before the long median)
def feats(k):
  a=np.load(f'strip/c{k:02d}.npy').astype(np.float32); Rr,G,B=a[...,0],a[...,1],a[...,2]
  lum=(Rr+G+B)/3; warm=Rr-B
  lumS=nd.uniform_filter(lum,(3,15)); warmS=nd.uniform_filter(warm,(3,15))
  green=nd.uniform_filter((((G-B)>22)&(lum<165)&(G>=Rr-5)).astype(np.float32),(7,15))>0.5
  shadow=(lumS<105)&(warmS<5)
  tram=nd.binary_closing((warmS>30)&~green,np.ones((7,25)))
  pale=nd.binary_closing((lumS>160)&(warmS>3)&(warmS<=32)&~green,np.ones((5,25)))|shadow
  return a,green,tram,pale
def widths(k,a,tram,pale):
  Wd=a.shape[1]; tw=np.zeros(Wd); wn=np.zeros(Wd); ws=np.zeros(Wd)
  for j in range(Wd):
    s=k*CH+j*R
    if s<SA or s>=SB: continue
    n,sv=edge(N,s),edge(S,s); i0=int((n+W)/R)
    # tram strip: warm ground from within 1.6 m of the kerb outward, up to 14 m
    t0=i0
    while t0>0 and (i0-t0)*R<1.6 and not tram[t0-1,j]: t0-=1
    t=t0
    while t>0 and (i0-t)*R<15 and tram[t-1,j]: t-=1
    if (t0-t)*R>=4: tw[j]=(i0-t)*R
    st=i0-int(tw[j]/R); u=st
    while u>0 and (st-u)*R<7 and pale[u-1,j]: u-=1
    wn[j]=(st-u)*R
    st=int((sv+W)/R); u=st
    while u<399 and (u-st)*R<7 and pale[u,j]: u+=1
    ws[j]=(u-st)*R
  return tw,wn,ws
# all chunks' widths first, then smoothed along the road
K=list(range(int(SA//CH),int(SB//CH)+1)); data={}
for k in K:
  a,green,tram,pale=feats(k); data[k]=(green,)+widths(k,a,tram,pale)
cat=lambda i: np.concatenate([data[k][i] for k in K])
def sm(v,n=105):
  out=medfilt(v,n); out[out<2]=0; return out
TW,WN,WS=sm(cat(1)),sm(cat(2)),sm(cat(3))
TW[TW<4]=0
SSV=np.concatenate([k*CH+np.arange(data[k][0].shape[1])*R for k in K])
def fill(v,gap):
  nz=np.flatnonzero(v>0)
  for a,b in zip(nz[:-1],nz[1:]):
    if 1<b-a<=gap/R: v[a:b]=np.minimum(v[a],v[b])
  return v
TW=fill(TW,60); TW[SSV>1478]=0
WN=fill(WN,30); WS=fill(WS,30)
off={}; o=0
for k in K: off[k]=o; o+=data[k][0].shape[1]
def run(k):
  a=np.load(f'strip/c{k:02d}.npy').astype(np.float32); green=data[k][0]
  m=np.load(f'strip/m{k:02d}.npy')
  for j in range(m.shape[1]):
    s=k*CH+j*R
    if s<SA or (s>=SB and s<2240): m[:,j]=0
    if s<SA or s>=SB: continue
    g=off[k]+j; n,sv=edge(N,s),edge(S,s)
    c=np.zeros(400,np.uint8)
    c[(oo>=n)&(oo<sv)]=1
    t=n-TW[g]
    if TW[g]>0: c[(oo>=t)&(oo<n)]=6
    if WN[g]>0: c[(oo>=t-WN[g])&(oo<t)]=4
    if WS[g]>0: c[(oo>=sv)&(oo<sv+WS[g])]=4
    lo,hi=CLO[int(s)],CHI[int(s)]
    if lo is not None: c[(oo>=lo-1)&(oo<hi+1)&(c==0)]=3
    jj=int((s-SA)/R)
    if 0<=jj<L:
      ii=isl[:,jj]==1
      c[ii&green[:,j]]=2; c[ii&~green[:,j]]=5
    m[:,j]=c
  np.save(f'strip/m{k:02d}.npy',m)
  v=a.copy()
  for cl,col in ((1,(255,0,255)),(2,(0,255,0)),(3,(0,200,255)),(4,(255,255,0)),(5,(255,128,0)),(6,(255,0,0))):
    mm=m==cl; v[mm]=v[mm]*0.55+np.array(col)*0.45
  from PIL import Image; Image.fromarray(v.astype(np.uint8)).save(f'strip/mv{k:02d}.jpg',quality=80)
for k in range(int(SA//CH),int(SB//CH)+1): run(k); print(k,flush=True)
# the Ülemiste junction under the flyovers: left as the map had it
for k in range(int(SB//CH),int(2240//CH)+1):
  m=np.load(f'strip/m{k:02d}.npy'); s=k*CH+np.arange(m.shape[1])*R
  m[:,(s>=SB)&(s<2240)]=0; np.save(f'strip/m{k:02d}.npy',m)
