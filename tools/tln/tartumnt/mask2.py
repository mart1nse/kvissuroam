# per-chunk class raster in strip coords: 1 carriageway (kerbed tarmac), 2 grass cleared, 3 paved without kerb
import numpy as np, sys, json
from scipy import ndimage as nd
R=0.2; W=40; CH=250
core=json.load(open('core.json')); CLO=core['lo']; CHI=core['hi']
def band(s):
  k=int(round(s)); 
  if k<0 or k>=len(CLO) or CLO[k] is None: return None
  return CLO[k],CHI[k]
def classes(a,k):
  a=a.astype(np.float32); Rr,G,B=a[...,0],a[...,1],a[...,2]
  lum=(Rr+G+B)/3
  green=((G-B)>22)&(lum<165)&(G>=Rr-5)
  g=nd.uniform_filter(green.astype(np.float32),(7,15))>0.5
  g=nd.binary_opening(g,np.ones((5,9)))
  lumS=nd.uniform_filter(lum,(3,25))
  H,Wd=g.shape
  out=np.zeros((H,Wd),np.uint8)
  oo=np.arange(H)*R-W
  for j in range(Wd):
    s=k*CH+j*R; b=band(s)
    if b is None: continue
    lo,hi=b
    col=~g[:,j]; i=0; kept=[]
    while i<H:
      if col[i]:
        i0=i
        while i<H and col[i]: i+=1
        w=(i-i0)*R; o0,o1=oo[i0],oo[i-1]+R
        if (w>=5.5 or (w>=3.0 and lumS[i0:i,j].mean()<185)) and min(o1,hi)-max(o0,lo)>=2.0:
          a0=max(o0,lo-8); a1=min(o1,hi+8); kept.append((a0,a1))
      else: i+=1
    for a0,a1 in kept: out[(oo>=a0)&(oo<a1),j]=1
    if not kept: continue
    # within ETAK's band and between kept runs (gaps < 25 m): grass cleared, other paving without kerb
    zone=(oo>=lo-1)&(oo<hi+1)
    for (p0,p1),(q0,q1) in zip(kept[:-1],kept[1:]):
      if q0-p1<25: zone|=(oo>=p1)&(oo<q0)
    zone|=((oo>=kept[0][0]-2.5)&(oo<kept[0][0]))|((oo>=kept[-1][1])&(oo<kept[-1][1]+2.5))
    rest=zone&(out[:,j]==0)
    out[rest&g[:,j],j]=2
    out[rest&~g[:,j],j]=3
  # tidy: carriageway along the road at least 5 m; small specks of the others into their neighbours
  car=out==1
  car=nd.binary_closing(car,np.ones((1,11))); car=nd.binary_opening(car,np.ones((1,25)))
  gr=(out==2)&~car; gr=nd.binary_opening(gr,np.ones((3,11)))
  pv=(out==3)&~car&~gr; pv=nd.binary_opening(pv,np.ones((3,11)))
  res=np.zeros_like(out); res[pv]=3; res[gr]=2; res[car]=1
  return res
if __name__=='__main__':
  from PIL import Image
  for k in range(int(sys.argv[1]),int(sys.argv[2])):
    a=np.load(f'strip/c{k:02d}.npy'); c=classes(a,k)
    np.save(f'strip/m{k:02d}.npy',c)
    v=a.astype(np.float32)
    for cl,col in ((1,(255,0,255)),(2,(0,255,0)),(3,(0,200,255))): m=c==cl; v[m]=v[m]*0.55+np.array(col)*0.45
    Image.fromarray(v.astype(np.uint8)).save(f'strip/mv{k:02d}.jpg',quality=80)
    print(k,flush=True)
