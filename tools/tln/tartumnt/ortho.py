# python3 ortho.py x0 z0 x1 z1 out.jpg [m_per_px=0.2]   (game coords; north up)
import sys, io, urllib.request
from PIL import Image
def fetch(x0, z0, x1, z1, mpp=0.2):
    x0, x1 = min(x0, x1), max(x0, x1); z0, z1 = min(z0, z1), max(z0, z1)
    W = int((x1 - x0) / mpp); H = int((z1 - z0) / mpp)
    out = Image.new('RGB', (W, H))
    T = 2000
    for ty in range(0, H, T):
        for tx in range(0, W, T):
            w = min(T, W - tx); h = min(T, H - ty)
            e0 = 548000 + x0 + tx * mpp; e1 = e0 + w * mpp
            n1 = 6592000 - (z0 + ty * mpp); n0 = n1 - h * mpp
            url = f"https://kaart.maaamet.ee/wms/fotokaart?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS=EESTIFOTO&STYLES=&SRS=EPSG:3301&BBOX={e0},{n0},{e1},{n1}&WIDTH={w}&HEIGHT={h}&FORMAT=image/jpeg"
            for k in range(4):
                try:
                    d = urllib.request.urlopen(url, timeout=60).read(); im = Image.open(io.BytesIO(d)); break
                except Exception as ex:
                    if k == 3: raise
            out.paste(im, (tx, ty))
    return out
if __name__ == '__main__':
    a = sys.argv
    mpp = float(a[6]) if len(a) > 6 else 0.2
    im = fetch(float(a[1]), float(a[2]), float(a[3]), float(a[4]), mpp)
    im.save(a[5], quality=90); print(im.size)
