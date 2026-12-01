# python3 zoom.py s0 s1 o0 o1 out.jpg [overlay.json]
import sys, json, numpy as np
from PIL import Image, ImageDraw
R=0.2; W=40; CH=250
def strip(s0,s1):
  ks=range(int(s0//CH),int((s1-0.001)//CH)+1)
  a=np.concatenate([np.load(f'strip/c{k:02d}.npy') for k in ks],1)
  i0=int(round((s0-ks[0]*CH)/R)); return a[:,i0:i0+int(round((s1-s0)/R))]
if __name__=='__main__':
  s0,s1,o0,o1=map(float,sys.argv[1:5]); out=sys.argv[5]
  a=strip(s0,s1)[int((o0+W)/R):int((o1+W)/R)]
  Z=2.5 if len(sys.argv)<8 else float(sys.argv[7])
  im=Image.fromarray(a).resize((int(a.shape[1]*Z),int(a.shape[0]*Z)),Image.BICUBIC); d=ImageDraw.Draw(im,'RGBA')
  px=lambda s,o:((s-s0)/R*Z,(o-o0)/R*Z)
  for o in range(int(o0),int(o1)+1):
    y=px(0,o)[1]; 
    if o%5==0: d.line([(0,y),(im.width,y)],fill=(255,255,0,150)); d.text((2,y-11),str(o),fill=(255,255,0,255)); d.text((im.width-22,y-11),str(o),fill=(255,255,0,255))
    else: d.line([(0,y),(8,y)],fill=(255,255,0,200)); d.line([(im.width-8,y),(im.width,y)],fill=(255,255,0,200))
  for s in range(int(s0),int(s1)+1):
    x=px(s,0)[0]
    if s%10==0: d.line([(x,0),(x,im.height)],fill=(255,0,0,90)); d.text((x+2,2),str(s),fill=(255,60,60,255))
    elif s%2==0: d.line([(x,0),(x,6)],fill=(255,0,0,200))
  if len(sys.argv)>6 and sys.argv[6]!='-':
    F=json.load(open(sys.argv[6]))
    for f in F:
      pts=[px(s,o) for s,o in f['p']]
      c={'road':(255,0,255,255),'isle':(0,255,0,255),'walk':(0,200,255,255),'tram':(255,150,0,255)}.get(f['k'],(255,255,255,255))
      d.line(pts+([pts[0]] if f.get('closed',True) else []),fill=c,width=2)
  im.save(out,quality=88)
