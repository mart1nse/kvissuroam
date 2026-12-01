# city part: carriageway from colour (grey asphalt vs warm tram strip / pale paving), per column runs inside the ETAK band
import numpy as np, json, sys
from scipy import ndimage as nd
R=0.2; W=40; CH=250
core=json.load(open('core.json')); CLO=core['lo']; CHI=core['hi']
def run(k):
  a=np.load(f'strip/c{k:02d}.npy').astype(np.float32); Rr,G,B=a[...,0],a[...,1],a[...,2]
  lum=(Rr+G+B)/3; warm=Rr-B
  lumS=nd.uniform_filter(lum,(3,15)); warmS=nd.uniform_filter(warm,(3,15))
  shadow=(lumS<105)&(warmS<5)
  green=((G-B)>22)&(lum<165)&(G>=Rr-5)
  asph=(warmS<=21)&(lumS>=100)&(lumS<=200)&~shadow
  asph=nd.binary_closing(asph,np.ones((7,15)))     # markings, cars, poles
  asph&=~nd.binary_opening(green,np.ones((5,9)))
  H,Wd=asph.shape; oo=np.arange(H)*R-W
  out=np.zeros((H,Wd),np.uint8)       # 1 carriageway, 4 shadow-unknown
  for j in range(Wd):
    s=k*CH+j*R; kk=int(round(s))
    if kk>=len(CLO) or CLO[kk] is None: continue
    lo,hi=CLO[kk],CHI[kk]
    col=asph[:,j]; i=0
    while i<H:
      if col[i]:
        i0=i
        while i<H and col[i]: i+=1
        o0,o1=oo[i0],oo[i-1]+R
        if o1-o0>=3 and min(o1,hi+2)-max(o0,lo-2)>=1.5: out[i0:i,j]=1
      else: i+=1
  out[(out==0)&shadow]=4
  return out
if __name__=='__main__':
  from PIL import Image
  for k in range(int(sys.argv[1]),int(sys.argv[2])):
    a=np.load(f'strip/c{k:02d}.npy'); c=run(k); np.save(f'strip/cc{k:02d}.npy',c)
    v=a.astype(np.float32)
    for cl,col in ((1,(255,0,255)),(4,(0,0,255))): m=c==cl; v[m]=v[m]*0.55+np.array(col)*0.45
    Image.fromarray(v.astype(np.uint8)).save(f'strip/cv{k:02d}.jpg',quality=80)
