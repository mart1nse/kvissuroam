import sys, numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
im=Image.open('/tmp/rx/mosaic.jpg'); X0,Z0=-480,-320; ppm=6.4
x0,z0,x1,z1,sc=[float(a) for a in sys.argv[1:6]]; out=sys.argv[6]
c=im.crop((int((x0-X0)*ppm),int((z0-Z0)*ppm),int((x1-X0)*ppm),int((z1-Z0)*ppm)))
c=c.resize((int(c.width*sc),int(c.height*sc)),Image.LANCZOS)
d=ImageDraw.Draw(c); k=ppm*sc
for x in range(int(x0//10*10),int(x1)+1,10):
  if x<x0: continue
  X=(x-x0)*k; d.line([(X,0),(X,c.height)],fill=(255,255,255) if x%50 else (255,80,80),width=1)
  if x%50==0: d.text((X+2,2),str(x),fill=(255,80,80))
for z in range(int(z0//10*10),int(z1)+1,10):
  if z<z0: continue
  Z=(z-z0)*k; d.line([(0,Z),(c.width,Z)],fill=(255,255,255) if z%50 else (255,80,80),width=1)
  if z%50==0: d.text((2,Z+2),str(z),fill=(255,80,80))
c.save(out,quality=88); print(c.size)
