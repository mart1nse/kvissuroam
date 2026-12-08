"""Rääma sild's two approaches graded like a real road (Martin, 8 Dec 2026: "both sided onramps are not smooth, try to make
them like a real road").

The bridge (opened after the Land Board's lidar was flown) stands on new embankments the elevation model does not have: the
baked ground at its south end lay 1.1 m under the deck's first metres, and at its north end it dipped 1.2 m between the deck
and the Raba/Rääma roundabout, so the car met a step at both ends. Here:

  - south (Pargi tn's two carriageways and the paths beside them, z 1631..1760): one smooth curve from the deck's end
    (6.77 m, rising 1.2 % onto the bridge) down to the ground at z 1756 (3.12 m, level), at most 4.3 % on the way;
  - north (z 1318..1350): a straight 1.6 % grade from the deck's end (6.72 m) to the roundabout's ring (6.35 m at z 1324),
    faded into the ring over the next 6 m;
  - full within 15 m (south; 9 m by the abutment) / 14 m (north) of the axis x 3476.5, fading to what is there over the
    next 6 / 9 m, and nothing over 2.2 m away from what is there (a bank beside the abutment stays a bank);
  - the deck's first points (public/data/prn/vectors.json, deck 'Pargi kergliiklustee L3' at x 3476) put on the same curve,
    so deck and ground meet without a step.

Trees in the changed ground follow it. Run once after a new bake of square 6_3 (it is not idempotent for the deck: it sets
heights, so running twice changes nothing more; the ground is set, not raised, so twice is the same as once):

  python3 tools/prn/raama-sild.py [check]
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
SX, SZ = 6, 3
X0, Z0 = G0 + SX * SIZE, G0 + SZ * SIZE
AXIS = 3476.5

S0, S1, H0, G_S, H1 = 1628.6, 1756.0, 6.77, -0.012, 3.12      # south: deck end, ground end, deck slope dh/dz
N0, N1, HN0, HN1 = 1346.6, 1324.0, 6.72, 6.35                 # north: deck end and the ring


def south(z):
    L = S1 - S0
    t = np.clip((z - S0) / L, 0, 1)
    h00, h10, h01 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2
    return h00 * H0 + h10 * L * G_S + h01 * H1


def north(z):
    return HN1 + (HN0 - HN1) * (z - N1) / (N0 - N1)


def target(x, z):
    """(height, weight) of the graded road at x, z"""
    d = abs(x - AXIS)
    if 1626 <= z < 1631:                         # under the deck's first metres: a hump of the old ground stood through it
        return south(S0) - 0.1, (1.0 if d <= 9 else max(0.0, 1 - (d - 9) / 6))
    if 1631 <= z <= 1762:
        wz = 1.0 if z <= 1744 else max(0.0, (1762 - z) / 18)
        full = 15 if z >= 1642 else 9            # by the abutment only the carriageway: the bank falls away beside it
        wx = 1.0 if d <= full else max(0.0, 1 - (d - full) / 6)
        return south(z), wz * wx
    if 1318 <= z <= 1347:
        wz = 1.0 if z >= 1324 else (z - 1318) / 6
        wx = 1.0 if d <= 14 else max(0.0, 1 - (d - 14) / 9)
        return north(z), wz * wx
    return 0.0, 0.0


raw = gzip.open(f'{OUT}/sec/{SX}_{SZ}.kvs').read()
Hq = np.frombuffer(raw, '<u2', HN * HN, 32).reshape(HN, HN).copy()
H = Hq * Q + OFF
H2 = H.copy()
for r in range(HN):
    z = Z0 + r * HRES
    if not (1318 <= z <= 1762):
        continue
    for c in range(HN):
        x = X0 + c * HRES
        if abs(x - AXIS) > 27:
            continue
        h, w = target(x, z)
        if w > 0:
            w *= min(1.0, max(0.0, (2.2 - abs(h - H[r, c])) / 0.8))     # never a bank or a ditch made into road
            H2[r, c] = H[r, c] + w * (h - H[r, c])
ci = int(round((AXIS - X0) / HRES))
for z in list(range(1760, 1626, -8)) + list(range(1350, 1316, -4)):
    r = int(round((z - Z0) / HRES))
    print(f'z {z}: ground {H[r, ci]:.2f} -> {H2[r, ci]:.2f}')
dH = np.abs(H2 - H)
r_, c_ = np.unravel_index(dH.argmax(), dH.shape)
print('nodes changed', int((dH > 0.005).sum()), 'most', round(float(dH.max()), 2), 'm at', X0 + c_ * HRES, Z0 + r_ * HRES)

# the deck's ends on the same curve
vec_path = f'{OUT}/vectors.json'
vtxt = open(vec_path).read()
deck = next(d for d in json.loads(vtxt)['decks'] if abs(d['pts'][0][0] - 3475.6) < 3 and abs(d['pts'][0][1] - 1635.1) < 3)
fmt = lambda p: '[' + ','.join(json.dumps(v) for v in p) + ']'
for p in deck['pts']:                            # edited in the text, so the rest of the file stays byte for byte
    z, was = p[1], fmt(p)
    h = south(z) if z > S0 - 0.01 else north(z) if z < N0 + 0.01 else None
    if h is None:
        continue
    p[2] = p[3] = round(float(h), 2)
    assert vtxt.count(was) == 1, was
    vtxt = vtxt.replace(was, fmt(p))
print('deck ends', [p[2] for p in deck['pts'][:4]], [p[2] for p in deck['pts'][-3:]])
if CHECK:
    sys.exit()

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
    print('trees that follow the ground', int(mv.sum()))
    new = new[:o_t] + tr.astype('<f4').tobytes() + new[o_t + nt * 24:]
assert len(new) == len(raw)
open(f'{OUT}/sec/{SX}_{SZ}.kvs', 'wb').write(gzip.compress(new, 6))
open(vec_path, 'w').write(vtxt)
print('written')
