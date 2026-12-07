import json, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter1d
Image.MAX_IMAGE_PIXELS=None
exec(open('/tmp/rx/assemble.py').read().split("G=json.load")[0])   # helpers
D=json.load(open('/tmp/rx/rx.json')); R=np.array(D['R']); L=np.array(D['L']); Rt=np.array(D['Rt']); K=np.array(D['K'])
# start corridor: middle line, its two edges from the map's tarmac
C=sm(resample(np.array([(95,139.6),(105,138.2),(112,136.9),(125,134.5),(140,131.4),(155,128.6),(168,127.0),(180,128.2),(192,129.6)])),2)
CN=normal(C); CW=np.zeros((len(C),2))
for i,(p,nn) in enumerate(zip(C,CN)):
  for a,sg in enumerate((1,-1)):
    w=0
    while w<9 and tar(*(p+nn*sg*(w+0.25))): w+=0.25
    CW[i,a]=w
CW=np.c_[gaussian_filter1d(CW[:,0],2,mode='nearest'),gaussian_filter1d(CW[:,1],2,mode='nearest')]
CL=C+CN*CW[:,0:1]; CR=C-CN*CW[:,1:2]
gore=next(i for i in range(len(C)) if CW[i,0]>8.5)         # the corridor's left edge meets the circuit's
CL=CL[:gore-1]
from matplotlib.path import Path as _P
Rt0=np.array(json.load(open('/tmp/rx/rx.json'))['Rt'])
dR=np.array([np.min(np.hypot(Rt0[:,0]-p[0],Rt0[:,1]-p[1])) for p in CR])
end=next((i for i in range(len(CR)) if C[i,0]>150 and dR[i]<0.4),len(CR)-1); CR=CR[:end+1]
spawn_i=int(np.argmin(abs(C[:,0]-112)))
json.dump({'C':C.round(2).tolist(),'CL':CL.round(2).tolist(),'CR':CR.round(2).tolist(),'spawn':spawn_i},open('/tmp/rx/corridor.json','w'))
im=Image.open('/tmp/rx/mosaic.jpg'); X0,Z0=-480,-320; ppm=6.4
def render(x0,z0,x1,z1,sc,out,labels=True,lw=3):
  c=im.crop((int((x0-X0)*ppm),int((z0-Z0)*ppm),int((x1-X0)*ppm),int((z1-Z0)*ppm))).convert('RGBA'); c=c.resize((int(c.width*sc),int(c.height*sc)),Image.LANCZOS)
  k=ppm*sc; f=lambda P:[((x-x0)*k,(z-z0)*k) for x,z in P]
  ov=Image.new('RGBA',c.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
  n=len(R)
  for i in range(n):                        # fill between the borders: pink asphalt, blue gravel
    j=(i+1)%n
    col=(80,140,255,70) if K[i]=='g' else (255,90,220,60)
    d.polygon(f([L[i],L[j],Rt[j],Rt[i]]),fill=col)
  d.polygon(f(list(CL)+list(CR[::-1])),fill=(255,90,220,40))
  c=Image.alpha_composite(c,ov); d=ImageDraw.Draw(c)
  d.line(f(list(L)+[L[0]]),fill=(255,235,0,255),width=lw)       # left border yellow
  mouth=_P(np.array(list(CL)+list(CR[::-1])))
  inm=np.array([mouth.contains_point(p) or np.min(np.hypot(CR[:,0]-p[0],CR[:,1]-p[1]))<1.0 and p[0]<CR[-1,0]-0.5 for p in Rt])
  inm=inm|((Rt[:,0]>CL[-1,0]-1)&(Rt[:,0]<CR[-1,0])&(abs(Rt[:,1]-125)<8))
  for i in range(len(Rt)):
    j=(i+1)%len(Rt)
    if inm[i] or inm[j]:
      if (i//2)%2==0: d.line(f([Rt[i],Rt[j]]),fill=(0,255,255,255),width=1)
    else: d.line(f([Rt[i],Rt[j]]),fill=(0,255,255,255),width=lw)
  d.line(f(CL),fill=(255,235,0,255),width=lw); d.line(f(CR),fill=(0,255,255,255),width=lw)
  d.line(f(C[spawn_i:]),fill=(255,255,255,160),width=1)
  # spawn line across the corridor
  p,nn=C[spawn_i],CN[spawn_i]; d.line(f([p+nn*CW[spawn_i,0],p-nn*CW[spawn_i,1]]),fill=(255,255,255,255),width=lw+1)
  # finish: red line across at the loop's point 0
  nn0=normal(R)[0]; d.line(f([R[0]+nn0*D['W'][0][0],R[0]-nn0*D['W'][0][1]]),fill=(255,30,30,255),width=lw+2)
  # direction arrows every 60 m
  NN=normal(R)
  for i in range(30,n,60):
    t=R[(i+2)%n]-R[i-2]; t/=np.linalg.norm(t); p=R[i]
    pp=np.array([t[1],-t[0]])
    a=[p-t*2+pp*2.6, p+t*1.5, p-t*2-pp*2.6]
    d.line(f(a),fill=(255,255,255,255),width=lw+1,joint='curve')
  if labels:
    try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(14*max(1,sc*1.4)))
    except: font=None
    for txt,(x,z) in labels:
      X,Z=f([(x,z)])[0]; d.text((X,Z),txt,fill=(255,255,255,255),font=font,stroke_width=3,stroke_fill=(0,0,0,255))
  c.convert('RGB').save(out,quality=90); print(out,c.size)
LAB=[('FINISH',(262,118)),('START CORRIDOR',(40,160)),('spawn',(104,142)),('gravel',(240,40)),('gravel',(200,-140)),('asphalt',(-30,-20)),('asphalt',(60,-125)),('hairpin',(316,186))]
render(-60,-160,340,215,0.45,'/tmp/rx/overview.jpg',LAB,3)
render(150,90,330,205,1.0,'/tmp/rx/zoom_finish_hairpin.jpg',[('FINISH',(256,120)),('hairpin',(318,180))],3)
render(40,-150,210,-20,0.9,'/tmp/rx/zoom_north.jpg',[('asphalt link',(55,-120)),('gravel',(160,-140))],3)
render(50,105,240,165,1.0,'/tmp/rx/zoom_start.jpg',[('spawn line',(104,149)),('START CORRIDOR',(60,152)),('FINISH',(245,118))],3)
render(140,-80,300,110,0.8,'/tmp/rx/zoom_gravel_east.jpg',[],3)
