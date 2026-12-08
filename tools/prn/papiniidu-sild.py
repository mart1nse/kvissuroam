"""Papiniidu sild's two ends graded so the road meets the deck without a step (Martin, 8 Dec 2026: "again smoothness of
coming onto and off the bridge").

The Land Board's elevation model is a 2 m grid: by the bridge's ends it falls off the abutments to the road and the river
below, so the baked ground dipped 1.3 m in the last 4 m before the deck's north end (the car dropped into a hole and hit
the deck's edge), and at the south end the deck (9.22 m, falling 1.8 %) met the ground 0.3 m lower. Here, along the deck's
middle as src/world/prn/papiniidu.js moves it (2 m west) and within its 28.5 m width (fading out over the next 6 m):

  - north: one smooth curve from the ground 40 m out (rising 0.3 %) to the deck's first point (10.67 m, rising 0.9 %), and
    the ground under the deck's first 2.5 m set just under it (so no gap opens between the grid's points);
  - south: the same from the deck's last point (9.22 m, falling 1.8 %) to the ground 55 m on (falling 0.5 %);
  - nothing over 2.2 m away from what is there (3.5 m by the deck's ends, where the abutment falls away), and beside the
    road only dips under 1 m filled, so a bank beside the road stays a bank.

Trees in the changed ground follow it. Run once after a new bake of squares 10_5 / 10_6 / 11_5 (it sets heights, so a second run moves only a few
fringe points by centimetres):

  python3 tools/prn/papiniidu-sild.py [check]
"""
import gzip
import json
import os
import struct
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'public/data/prn')
CHECK = len(sys.argv) > 1 and sys.argv[1] == 'check'
meta = json.load(open(f'{OUT}/meta.json'))
HN, Q, OFF, HRES = meta['height']['n'], meta['height']['scale'], meta['height']['offset'], meta['height']['res']
SN, SDFN = meta['surface']['n'], meta['sdf']['n']
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
HW, SHIFT, FADE = 14.25, 2.0, 6.0

vec = json.load(open(f'{OUT}/vectors.json'))
deck = next(d for d in vec['decks'] if d.get('n') == 'Tallinna-Pärnu-Ikla tee' and abs(d['pts'][0][0] - 6223.25) < 3 and abs(d['pts'][0][1] - 2701) < 3)
P = np.array([p[:3] for p in deck['pts']], float)
a, b = P[0, :2], P[-1, :2]
L = np.hypot(*(b - a))
n = np.array([-(b[1] - a[1]), b[0] - a[0]]) / L
P[:, :2] += n * SHIFT                                 # as papiniidu.js moves it
cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))])
LEN = cum[-1]
u0 = (P[1, :2] - P[0, :2]) / np.hypot(*(P[1, :2] - P[0, :2]))       # the deck's direction at its ends (north to south)
u1 = (P[-1, :2] - P[-2, :2]) / np.hypot(*(P[-1, :2] - P[-2, :2]))
S0 = (P[8, 2] - P[0, 2]) / (cum[8] - cum[0])          # the deck's slope at its ends, per metre southwards
S1 = (P[-1, 2] - P[-5, 2]) / (cum[-1] - cum[-5])


def herm(t, L, h0, s0, h1, s1):
    t = np.clip(t / L, 0, 1)
    return (2 * t**3 - 3 * t**2 + 1) * h0 + (t**3 - 2 * t**2 + t) * L * s0 + (-2 * t**3 + 3 * t**2) * h1 + (t**3 - t**2) * L * s1


def deck_y(s):
    return float(np.interp(s, cum, P[:, 2]))


sectors = {}


def sector(sx, sz):
    if (sx, sz) not in sectors:
        raw = gzip.open(f'{OUT}/sec/{sx}_{sz}.kvs').read()
        H = np.frombuffer(raw, '<u2', HN * HN, 32).reshape(HN, HN) * Q + OFF
        sectors[(sx, sz)] = [raw, H, H.copy()]
    return sectors[(sx, sz)]


def ground(x, z):
    sx, sz = int((x - G0) // SIZE), int((z - G0) // SIZE)
    H = sector(sx, sz)[1]
    fx, fz = (x - G0 - sx * SIZE) / HRES, (z - G0 - sz * SIZE) / HRES
    c, r = min(int(fx), HN - 2), min(int(fz), HN - 2)
    u, v = fx - c, fz - r
    return (H[r, c] * (1 - u) + H[r, c + 1] * u) * (1 - v) + (H[r + 1, c] * (1 - u) + H[r + 1, c + 1] * u) * v


# the far ends of the two curves: the ground there along the road's line, and its slope
NL, SL = 40.0, 80.0
pn = P[0, :2] - u0 * NL
gN = ground(*pn); sN = (ground(*(pn + u0 * 4)) - ground(*(pn - u0 * 4))) / 8
ps = P[-1, :2] + u1 * SL
gS = ground(*ps); sS = (ground(*(ps + u1 * 4)) - ground(*(ps - u1 * 4))) / 8
print(f'north: ground {gN:.2f} ({sN * 100:+.2f} %) -> deck {P[0, 2]:.2f} ({S0 * 100:+.2f} %) over {NL:.0f} m')
print(f'south: deck {P[-1, 2]:.2f} ({S1 * 100:+.2f} %) -> ground {gS:.2f} ({sS * 100:+.2f} %) over {SL:.0f} m')


def target(x, z):
    """(height, weight, cap) of the graded road at x, z"""
    q = np.array([x, z])
    t = (q - P[0, :2]) @ u0                    # along, from the deck's north end (negative: north of it)
    lat = abs((q - P[0, :2]) @ n)
    if -NL <= t < 2.5 and t > -NL:
        wl = 1.0 if lat <= HW + 1 else max(0.0, 1 - (lat - HW - 1) / FADE)
        if t >= 0:
            return deck_y(t) - 0.015, wl, 3.5
        wt = 1.0 if t >= -NL + 8 else (t + NL) / 8
        return herm(t + NL, NL, gN, sN, P[0, 2], S0), wl * wt, (3.5 if t >= -4 else 2.2)
    t = (q - P[-1, :2]) @ u1                   # along, from the deck's south end (positive: south of it)
    lat = abs((q - P[-1, :2]) @ n)
    if -2.5 < t <= SL:  # noqa
        wl = 1.0 if lat <= HW + 1 else max(0.0, 1 - (lat - HW - 1) / FADE)
        if t <= 0:
            return deck_y(LEN + t) - 0.015, wl, 3.5
        wt = 1.0 if t <= SL - 8 else (SL - t) / 8
        return herm(t, SL, P[-1, 2], S1, gS, sS), wl * wt, (3.5 if t <= 4 else 2.2)
    return 0.0, 0.0, 0.0


box = [P[:, 0].min() - 70, P[:, 0].max() + 70, P[:, 1].min() - 70, P[:, 1].max() + 70]
for sx in range(int((box[0] - G0) // SIZE), int((box[1] - G0) // SIZE) + 1):
    for sz in range(int((box[2] - G0) // SIZE), int((box[3] - G0) // SIZE) + 1):
        if not os.path.exists(f'{OUT}/sec/{sx}_{sz}.kvs'):
            continue
        raw, H, H2 = sector(sx, sz)
        X0, Z0 = G0 + sx * SIZE, G0 + sz * SIZE
        for r in range(HN):
            z = Z0 + r * HRES
            if not (box[2] <= z <= box[3]):
                continue
            for c in range(HN):
                x = X0 + c * HRES
                if not (box[0] <= x <= box[1]):
                    continue
                h, w, cap = target(x, z)
                if 0 < w < 1:
                    cap = min(cap, 1.0)                  # beside the road only small dips are filled
                if w > 0:
                    w *= min(1.0, max(0.0, (cap - abs(h - H[r, c])) / 0.8))     # never a bank or a ditch made into road
                    H2[r, c] = H[r, c] + w * (h - H[r, c])

for (sx, sz), (raw, H, H2) in sorted(sectors.items()):
    dH = np.abs(H2 - H)
    if dH.max() < 0.005:
        continue
    r_, c_ = np.unravel_index(dH.argmax(), dH.shape)
    print(f'{sx}_{sz}: nodes changed', int((dH > 0.005).sum()), 'most', round(float(dH.max()), 2), 'm at', G0 + sx * SIZE + c_ * HRES, G0 + sz * SIZE + r_ * HRES)


def top(x, z, new=True):
    """what a wheel stands on: the deck where it is, the ground otherwise"""
    q = np.array([x, z])
    for i in range(len(P) - 1):
        d = P[i + 1, :2] - P[i, :2]; l2 = d @ d; t = (q - P[i, :2]) @ d / l2
        if -0.01 <= t <= 1.01 and abs((q - P[i, :2]) @ np.array([-d[1], d[0]])) / l2 ** .5 <= HW:
            return P[i, 2] + t * (P[i + 1, 2] - P[i, 2])
    sx, sz = int((x - G0) // SIZE), int((z - G0) // SIZE)
    H = sector(sx, sz)[2 if new else 1]
    fx, fz = (x - G0 - sx * SIZE) / HRES, (z - G0 - sz * SIZE) / HRES
    c, r = int(fx), int(fz); u, v = fx - c, fz - r
    return (H[r, c] * (1 - u) + H[r, c + 1] * u) * (1 - v) + (H[r + 1, c] * (1 - u) + H[r + 1, c + 1] * u) * v


for lat in (-5.0, 5.0):
    for name, p0, u, s0, s1 in (('north', P[0, :2], -u0, -50, 12), ('south', P[-1, :2], u1, -12, 100)):
        prof = [(s, top(*(p0 + u * s + n * lat), False), top(*(p0 + u * s + n * lat))) for s in np.arange(s0, s1, 1.0)]
        d2o = max(abs(prof[i + 1][1] - 2 * prof[i][1] + prof[i - 1][1]) for i in range(1, len(prof) - 1))
        d2n = max(abs(prof[i + 1][2] - 2 * prof[i][2] + prof[i - 1][2]) for i in range(1, len(prof) - 1))
        print(f'{name} lane {lat:+.0f}: worst change of grade per metre {d2o:.3f} -> {d2n:.3f}')
        if '-v' in sys.argv:
            print('   ', ' '.join(f'{s:.0f}:{o:.2f}/{h:.2f}' for s, o, h in prof[::2]))
if CHECK:
    sys.exit()

for (sx, sz), (raw, H, H2) in sorted(sectors.items()):
    if np.abs(H2 - H).max() < 0.005:
        continue
    X0, Z0 = G0 + sx * SIZE, G0 + sz * SIZE
    hq = np.clip(np.round((H2 - OFF) / Q), 0, 65535).astype('<u2').tobytes()
    new = raw[:32] + hq + raw[32 + len(hq):]
    nv, nt = struct.unpack_from('<2I', raw, 16)
    o_t = 32 + len(hq) + SN * SN + SDFN * SDFN + nv * 15
    tr = np.frombuffer(new, '<f4', nt * 6, o_t).reshape(-1, 6).copy()
    if nt:
        fx, fz = (tr[:, 0] - X0) / HRES, (tr[:, 2] - Z0) / HRES
        inb = (fx >= 0) & (fx < HN - 1) & (fz >= 0) & (fz < HN - 1)
        c, r = np.clip(np.floor(fx).astype(int), 0, HN - 2), np.clip(np.floor(fz).astype(int), 0, HN - 2)
        u, v = fx - c, fz - r
        g0 = (H[r, c] * (1 - u) + H[r, c + 1] * u) * (1 - v) + (H[r + 1, c] * (1 - u) + H[r + 1, c + 1] * u) * v
        g1 = (H2[r, c] * (1 - u) + H2[r, c + 1] * u) * (1 - v) + (H2[r + 1, c] * (1 - u) + H2[r + 1, c + 1] * u) * v
        mv = inb & (np.abs(g1 - g0) > 0.03)
        tr[mv, 1] += (g1 - g0)[mv]
        print(f'{sx}_{sz}: trees that follow the ground', int(mv.sum()))
        new = new[:o_t] + tr.astype('<f4').tobytes() + new[o_t + nt * 24:]
    assert len(new) == len(raw)
    open(f'{OUT}/sec/{sx}_{sz}.kvs', 'wb').write(gzip.compress(new, 6))
print('written')
