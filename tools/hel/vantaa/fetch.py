import sys,subprocess,os,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
src=sys.argv[1]; e0,e1,n0,n1,res=map(float,sys.argv[2:7]); out=sys.argv[7]
url,layer={'hsy':('https://kartta.hsy.fi/geoserver/wms','taustakartat_ja_aluejaot:Ortoilmakuva_2023'),'cir':('https://kartta.hsy.fi/geoserver/wms','taustakartat_ja_aluejaot:Vaaravariortoilmakuva_2023'),'v26':('https://gis.vantaa.fi/geoserver/wms','taustakartta:orto_2026')}[src]
T=2048; W=int(round((e1-e0)/res)); H=int(round((n1-n0)/res)); big=np.zeros((H,W,3),np.uint8)
def get(a):
    x,y=a; w=min(T,W-x); h=min(T,H-y)
    b=(386000+e0+x*res,6690000+n1-(y+h)*res,386000+e0+(x+w)*res,6690000+n1-y*res)
    f=f'/tmp/vk/tile_{src}_{x}_{y}.jpg'
    for k in range(4):
        r=subprocess.run(['curl','-sS','-m','90','-o',f,f'{url}?service=WMS&version=1.1.1&request=GetMap&layers={layer}&styles=&srs=EPSG:3067&bbox={b[0]},{b[1]},{b[2]},{b[3]}&width={w}&height={h}&format=image/jpeg'],capture_output=True,text=True)
        im=cv2.imread(f)
        if im is not None: big[y:y+h,x:x+w]=im; os.remove(f); return
    print('failed',a,r.stderr[:200],open(f,'rb').read(300) if os.path.exists(f) else '')
with ThreadPoolExecutor(4) as p: list(p.map(get,[(x,y) for y in range(0,H,T) for x in range(0,W,T)]))
cv2.imwrite(out,big,[1,95]); print(out,big.shape,big.mean())
