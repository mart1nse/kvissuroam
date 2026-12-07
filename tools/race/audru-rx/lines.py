import numpy as np, json
from PIL import Image
from scipy.ndimage import label
a=np.asarray(Image.open('/mnt/user-data/uploads/8b89780d-image.jpg')).astype(int)
r,g,b=a[...,0],a[...,1],a[...,2]
masks={'cyan':(r<120)&(g>180)&(b>180),'yellow':(r>200)&(g>200)&(b<110),'magenta':(r>200)&(g<120)&(b>200)}
x0,z0,ppm=-60,-160,5.76
out={}
for k,m in masks.items():
  lab,n=label(m,structure=np.ones((3,3)))
  segs=[]
  for i in range(1,n+1):
    ys,xs=np.nonzero(lab==i)
    if len(xs)<40: continue
    segs.append({'n':len(xs),'px':[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],'pts':np.c_[xs/ppm+x0,ys/ppm+z0].round(2).tolist()})
  out[k]=segs
  print(k,[(s['n'],s['px']) for s in segs])
json.dump(out,open('/tmp/rx/martin_lines.json','w'))
