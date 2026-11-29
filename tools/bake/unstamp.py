#!/usr/bin/env python3
"""Take the Land Board's stamped name out of the baked ground photo tiles (29 Nov 2026, Martin: no text on the ground).

The WMS (kaart.maaamet.ee/wms/fotokaart, EESTIFOTO) writes 'Maa- ja Ruumiamet' (in Tallinn also 'Tallinna
Strateegiakeskus') at fixed pixel spots of every picture it returns: at (48 + 400 i, 96 + 400 j) for i - j in {0, 1},
along the bottom row at x 48 and, in Tallinn, at x 644. Each stamp's box is asked again from the same WMS, placed in a
stamp-free part of a small reply, and feathered in. Run it after fetch_ortho.py and coarse.py:

  CITY=tallinn python3 tools/bake/unstamp.py public/data/tln/ortho [names...]
  python3 tools/bake/unstamp.py public/data/ortho [names...]

It patches the tiles in place (run it once: a tile done twice only loses a little to the JPEG); the overview (4 x 4
WMS pieces in Tallinn, 2 x 2 in Tartu) was patched the same way by hand. Road lines measured on the photo drop runs
lying in a stamp's box: tools/tln/stamps.py.
"""
import collections, io, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import E0, N0, CITY  # noqa

WMS = ('https://kaart.maaamet.ee/wms/fotokaart?service=WMS&version=1.1.1&request=GetMap'
       '&layers=EESTIFOTO&styles=&srs=EPSG:3301&format=image/png')
RW, RH, RX, RY = 420, 170, 180, 50       # reply size and where the box lands in it (stamps at x 48-157 and the bottom rows only)
PAD, RING, FEA = 5, 10, 3
TLN = CITY == 'tallinn'


def labs(w, h):
    L = [(48 + 400 * i, 96 + 400 * j, 106, 10) for j in range(6) for i in (j, j + 1) if 48 + 400 * i < w and 96 + 400 * j + 10 < h - 30]
    L += [(48, h - 18, 109, 13)]
    if TLN: L += [(644, h - 16, 139, 12)]
    return L


def wms(E_a, N_a, m, w, h):
    url = f'{WMS}&bbox={E_a},{N_a - h * m},{E_a + w * m},{N_a}&width={w}&height={h}'
    for k in range(6):
        p = subprocess.run(['curl', '-s', '-f', '--max-time', '90', url], capture_output=True)
        if p.returncode == 0 and p.stdout:
            try: return np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(np.float32)
            except Exception: pass
    return None


def patch(a, E_org, N_org, m, ox, oy, qw, qh):
    """a: the tile; E_org, N_org: its top left corner; m: metres a pixel; (ox, oy, qw, qh): the WMS reply this part
    of the tile came from (its stamps sit relative to it)"""
    H, W = a.shape[:2]
    for (lx, ly, lw, lh) in labs(qw, qh):
        bx0, by0, bx1, by1 = ox + lx - PAD, oy + ly - PAD, ox + min(qw, lx + lw + PAD), oy + min(qh, ly + lh + PAD)
        cx0, cy0, cx1, cy1 = max(0, bx0 - RING), max(0, by0 - RING), min(W, bx1 + RING), min(H, by1 + RING)
        r = wms(E_org + (cx0 - RX) * m, N_org - (cy0 - RY) * m, m, RW, RH)
        if r is None: print('  no reply', E_org, N_org, lx, ly, flush=True); continue
        b = r[RY:RY + cy1 - cy0, RX:RX + cx1 - cx0]
        yy, xx = np.mgrid[cy0:cy1, cx0:cx1]
        d = np.maximum(np.maximum(np.maximum(bx0 - xx, xx - (bx1 - 1)), 0), np.maximum(np.maximum(by0 - yy, yy - (by1 - 1)), 0))
        wgt = np.clip(1 - d / (FEA + 1), 0, 1)[..., None]
        a[cy0:cy1, cx0:cx1] = a[cy0:cy1, cx0:cx1] * (1 - wgt) + b * wgt


if __name__ == '__main__':
    D = sys.argv[1]
    MX = collections.defaultdict(int)                  # a sector's tile grid, from the tiles there
    for f in os.listdir(D):
        q = re.match(r'(-?\d+)_(-?\d+)_(\d+)_(\d+)\.jpg$', f)
        if q: MX[(int(q[1]), int(q[2]))] = max(MX[(int(q[1]), int(q[2]))], int(q[3]), int(q[4]))
    names = sys.argv[2:] or sorted(f[:-4] for f in os.listdir(D) if re.match(r'-?\d+_-?\d+_\d+_\d+\.jpg$', f)) + \
        (['x/' + f[:-4] for f in sorted(os.listdir(D + '/x'))] if os.path.isdir(D + '/x') else [])

    def one(nm):
        x = nm.startswith('x/')
        sx, sz, i, j = map(int, (nm[2:] if x else nm).split('_'))
        t = 640 / {0: 1, 1: 2, 2: 4, 3: 4}[MX[(sx, sz)]]
        x0, z0 = -800 + sx * 640 + i * t, -800 + sz * 640 + j * t
        a = np.asarray(Image.open(f'{D}/{nm}.jpg').convert('RGB')).astype(np.float32)
        n = a.shape[0]; m = t / n
        if x:                                          # fetched as 2 x 2 quarters
            for b in range(2):
                for c in range(2): patch(a, E0 + x0, N0 - z0, m, c * n // 2, b * n // 2, n // 2, n // 2)
        else:
            patch(a, E0 + x0, N0 - z0, m, 0, 0, n, n)
        Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(f'{D}/{nm}.jpg', quality=82 if x else 80)
        return nm
    with ThreadPoolExecutor(16) as ex:
        for k, nm in enumerate(ex.map(one, names)):
            if k % 100 == 0: print(k, '/', len(names), nm, flush=True)
