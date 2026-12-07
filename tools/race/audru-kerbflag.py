#!/usr/bin/env python3
"""The Audru kerbs' flag bands, read off the air photo (Martin 7 Dec 2026: "btw the kerbs have the estonian flag theme in
the audru circuit", with an air photo of two kerbs: blue, black and white bands of about 2.3 m, one after another).

  python3 tools/race/audru-kerbflag.py [cache dir]     -> `f` on every kerb of src/world/prn/audru-dress.json

Run it after audru-dress.py and audru-hand.py (they write the kerbs; this only adds `f` to each). It fetches each kerb's
piece of the Land Board's air photo (WMS fotokaart, layer EESTIFOTO, 0.125 m a pixel; kept in the cache dir, default
/tmp/audru-kerbflag) and reads it every 10 cm along the kerb's painted middle: white (light), black (dark and yellowish:
the early spring photo's black paint) or blue (bluer than the rest). The bands are laid evenly, so each kerb gets the
evenly repeating pattern that agrees best with what was read:
  f = [band, offset, order]   band m along the kerb's own middle (as audru.js lays it: on the outside of a bend that is
                              longer than the lap's 2 m a point), offset m the pattern is moved on at the kerb's start, order 0 = white, black, blue in the lap's direction,
                              1 = white, blue, black (the photo has both: kerbs were laid from either end)
Where the photo is too worn to tell (the hand-laid kerbs of the hairpin and the pit exit) the band is the usual 2.42 m
and only where it starts and its order are fitted.
"""
import json, os, sys, io, urllib.request
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
DRESS = os.path.join(ROOT, 'src/world/prn/audru-dress.json')
LAP = os.path.join(ROOT, 'src/race/audru.json')
CACHE = sys.argv[1] if len(sys.argv) > 1 else '/tmp/audru-kerbflag'
WIDER = 0.1                     # m a kerb is laid past the photo's paint (tools/race/audru-dress.py)
RES = 0.125
BAND = 2.42                     # m the band the clear kerbs read (2.38 to 2.54)
WMS = ('https://kaart.maaamet.ee/wms/fotokaart?service=WMS&version=1.1.1&request=GetMap'
       '&layers=EESTIFOTO&styles=&srs=EPSG:3301&format=image/png')
os.makedirs(CACHE, exist_ok=True)

lap = json.load(open(LAP))
P = np.array(lap['pts'], float)[:, :2]; HW = np.array(lap['hw'], float); N = len(P)
T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]
NL = np.stack([T[:, 1], -T[:, 0]], 1)


def at(i, f, off, s):           # as audru.js atF: f lap points on from point i, off m past the half width, side s
    a, b = i % N, (i + 1) % N
    h = HW[a] + (HW[b] - HW[a]) * f + off
    return P[a] + (P[b] - P[a]) * f + (NL[a] + (NL[b] - NL[a]) * f) * s * h


def photo(ki, k):
    path = os.path.join(CACHE, f'k{ki}_{k["s"]}_{k["a"]}_{k["n"]}.png')
    pts = np.array([at(k['a'] + j, 0, o, k['s']) for j in range(k['n'] + 1) for o in (-1, k['w'] + 1)])
    x0, z0 = pts.min(0) - 2; x1, z1 = pts.max(0) + 2
    if not os.path.exists(path):
        E0, E1, N0, N1 = x0 + 526300, x1 + 526300, 6473800 - z1, 6473800 - z0
        url = WMS + f'&bbox={E0},{N0},{E1},{N1}&width={int((E1 - E0) / RES)}&height={int((N1 - N0) / RES)}'
        Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=60).read())).convert('RGB').save(path)
    return np.asarray(Image.open(path)).astype(float), x0, z0


def read(ki, k):
    im, x0, z0 = photo(ki, k)
    paint = max(0.3, k['w'] - WIDER)
    cls, arc, last = [], [], None
    for t in np.arange(0.05, k['n'] * 2.0, 0.1):
        q = at(k['a'] + int(t / 2.0), t / 2.0 - int(t / 2.0), k['w'] / 2, k['s'])
        arc.append(0.0 if last is None else arc[-1] + float(np.hypot(*(q - last)))); last = q
        f = t / 2.0; i = k['a'] + int(f); fr = f - int(f)
        v = []
        for o in np.linspace(0.25 * paint, 0.75 * paint, 5):
            q = at(i, fr, o, k['s']); x, y = int((q[0] - x0) / RES), int((q[1] - z0) / RES)
            if 0 <= y < im.shape[0] and 0 <= x < im.shape[1]: v.append(im[y, x])
        v = np.median(np.array(v), 0); lum, br = v.mean(), v[2] - v[0]
        cls.append(0 if lum > 168 else 2 if (br > -5 and lum > 118) else 1 if (lum < 126 and br < -11) else -1)
    return np.array(cls), np.array(arc)        # 0 white, 1 black, 2 blue, -1 unsure (mostly faded blue)


def fit(c, t, bands=np.arange(2.0, 2.801, 0.02)):
    t = t + 0.05
    best = (-1e9, 2.3, 0.0, 0)
    for band in bands:
        for off in np.arange(0, 3 * band, 0.05):
            idx = np.floor((t + off) / band).astype(int) % 3
            for order in (0, 1):
                want = idx if order == 0 else np.array([0, 2, 1])[idx]          # 0 white, 1 black, 2 blue
                sc = np.sum((c == want) * np.where(c == 2, 1.5, 1.0)) + 0.3 * np.sum((c == -1) & (want == 2)) - 0.5 * np.sum((c >= 0) & (c != want))
                if sc > best[0]: best = (sc, band, off, order)
    return best


d = json.load(open(DRESS))
for ki, k in enumerate(d['kerbs']):
    c, t = read(ki, k)
    sc, band, off, order = fit(c, t)
    if sc / len(c) < 0.3: sc, band, off, order = fit(c, t, [BAND])      # (too worn to tell the band: the usual one)
    k['f'] = [round(float(band), 2), round(float(off), 2), order]
    print(f"kerb {ki:2d} side {k['s']:2d} at {k['a']:4d} {k['n']*2:3d} m  band {band:.2f} offset {off:.2f} {'W K B' if order == 0 else 'W B K'}"
          f"  agree {np.mean(c >= 0):.2f} read, score {sc / len(c):.2f}")
json.dump(d, open(DRESS, 'w'), separators=(',', ':'))
