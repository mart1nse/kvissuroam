import numpy as np, os, sys
from PIL import Image
ROOT='/home/user/kvissuroam/public/data/prn/ortho'
G0=-800; S=640; T=160; PX=1024
X0,Z0,X1,Z1=-480,-320,480,800
ppm=PX/T
W=int((X1-X0)*ppm); H=int((Z1-Z0)*ppm)
out=Image.new('RGB',(W,H),(0,0,0))
for sx in range(-1,3):
  for sz in range(-1,3):
    for tx in range(4):
      for ty in range(4):
        f=f'{ROOT}/{sx}_{sz}_{tx}_{ty}.jpg'
        if not os.path.exists(f): continue
        x0=G0+sx*S+tx*T; z0=G0+sz*S+ty*T
        if x0+T<X0 or x0>X1 or z0+T<Z0 or z0>Z1: continue
        im=Image.open(f).convert('RGB')
        if im.size[0]!=PX: im=im.resize((PX,PX))
        out.paste(im,(int((x0-X0)*ppm),int((z0-Z0)*ppm)))
out.save('/tmp/rx/mosaic.jpg',quality=90)
print(W,H)
