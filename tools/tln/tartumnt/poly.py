import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# class rasters -> polygons in map coordinates, pieces of 30 m along the road
import os; REPO=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..','..'))
import numpy as np, cv2, json
from frame import at
R=0.2; W=40; CH=250
SA,SB=440,6224
COLS={1:'car',2:'grass',3:'pave',4:'walk',5:'isle',6:'tram'}
M=np.concatenate([np.load(f'strip/m{k:02d}.npy') for k in range(25)],1)
A=np.concatenate([np.load(f'strip/c{k:02d}.npy') for k in range(25)],1).astype(np.float32)
NJ=M.shape[1]
def polys(mask,eps):
  cs,_=cv2.findContours(mask.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
  out=[]
  for c in cs:
    if cv2.contourArea(c)<12: continue          # under 0.5 m2
    c=cv2.approxPolyDP(c,eps,True)[:,0,:]
    if len(c)<3: continue
    out.append(c)
  return out
def tomap(c,j0):
  s=(j0+c[:,0])*R; o=c[:,1]*R-W
  x,z=at(s,o); return [[round(float(a),1),round(float(b),1)] for a,b in zip(x,z)]
paint={k:[] for k in COLS.values()}
lumw=lambda px: px
for s0 in np.arange(SA,SB,30.0):
  j0=int(s0/R); j1=min(NJ,int((s0+30)/R)+3)
  sub=M[:,j0:j1]
  for cl,name in COLS.items():
    m=sub==cl
    if m.sum()<30: continue
    for c in polys(m,0.75):
      pts=tomap(c,j0)
      item={'p':pts}
      if name in ('car','pave','tram'):
        # the photo's shade of this piece (markings and cars left out)
        pm=np.zeros(m.shape,np.uint8); cv2.fillPoly(pm,[c.astype(np.int32)],1)
        px=A[:,j0:j1][pm==1]; l=px.mean(1); keep=(l>90)&(l<205); px=px[keep] if keep.sum()>20 else px
        mr=px.mean(0); item['t']=[int(round(mr.mean())),int(max(0,min(255,128+mr[0]-mr[2])))]
      paint[name].append(item)
for k,v in paint.items(): print(k,len(v),sum(len(i['p']) for i in v))
# compact file for the game: per class a list of polygons, each [tone lum, tone warm,] x0, z0 (dm), then dx, dz (dm)
def enc(pts):
  q=[(int(round(x*10)),int(round(z*10))) for x,z in pts]
  out=[q[0][0],q[0][1]]
  for (a,b),(c,d) in zip(q[:-1],q[1:]): out+= [c-a,d-b]
  return out
G={}
for name,items in paint.items():
  G[name]=[(it['t'] if 't' in it else [])+enc(it['p']) for it in items]
json.dump(G,open(REPO+'/public/data/tln/tartumnt.json','w'),separators=(',',':'))
