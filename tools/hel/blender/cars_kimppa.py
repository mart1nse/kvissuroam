"""A shared garage in Tattarisuo (24 Dec 2026). The real one is a hall behind a hall that hobbyists rent by the hour with a door code of their own, day and night: a place to
wash, to polish and to tinker when one has no garage, with other people's winter tyres on its racks. What is built is what one finds there on a late evening: a dark drive
along two halls with one lamp in it, and at its end the only light for a long way, a door shaped as a hexagon with a honeycomb of white polishing tubes behind it, and beside
it a hatchback under pink snow foam. The wing across the drive's end is made up, joined to the real hall's corner; the drive itself stays open from the gate to the doors.
    <Blender python> tools/hel/blender/cars_kimppa.py"""
import json, math, os, struct

import numpy as np

from tunerlife import AMBER, CYAN, DARK, LIME, Life, M, PINK, STEEL, VIOLET, WARM, WHITE, dim, hold, mixed, noise
from parts import soft

L = Life('cars_kimppa', (6785.0, 9.0)); R = L.r; BLACK = 0x26272f; LANE = 70.6               # (70.6: back down the drive to the street; 160.6 across it to the north)
Q = lambda s, l: (6816.35 - 0.9434 * s - 0.3316 * l, 6.1 + 0.3316 * s - 0.9434 * l)          # (s metres down the drive from the hall's north-east corner, l metres out from its wall)
g = lambda T, u, v: L.gy(T, u, v)


# ================================================================ the wing across the end of the drive: wash, polish, and a third door that is somebody's own business
a, b, h = 7.5, 4.5, 4.75; X, Z = Q(4.6, 7.56); T = L.T(X, Z, LANE); F = T.small(); lo, y = L.foot(T, -a, a, -b, b + 0.4); y += 0.04; top = y + h; t = 0.16; OUT, TRIM = 0x4b5361, 0xe9e2d6
L.S.clear(*[L.xz(T, *p) for p in ((-a - 3.4, -b - 3.4), (a - 0.2, -b - 3.4), (a - 0.2, b + 1), (-a - 3.4, b + 1))])
FO, HE, CL, HR = -5.05, 0.15, 5.2, 2.25; HH = HR * math.sqrt(3); DH = 3.4; hold(0.75)       # (the foam's door, the hexagon, the closed one; the hexagon's radius and height)
T.box('concrete', -a, a, -b, b, lo - 0.6, y, 0x9b978f, 'b'); keep = lambda c: ''.join(q for q in 'wensbt' if q != c)
T.box('panels', -a, a, -b, -b + t, y - 0.3, top, OUT, keep('n')); T.box('panels', -a, -a + t, -b, b, y - 0.3, top, OUT, keep('w')); T.box('panels', a - t, a, -b, b, y - 0.3, top, OUT, keep('e'))
P1, P2 = -2.75, 3.05                                                                       # (the walls between the bays)
AQ, DK = 0xd3e8e6, 0x353945
for u0, u1, c in ((-a + t, P1 - 0.06, AQ), (P1 + 0.06, P2 - 0.06, DK), (P2 + 0.06, a - t, 0xcfc8bc)):
    T.box('plaster', u0, u1, -b, -b + t, y, top - 0.3, c, keep('s')); T.face('plaster', [(u0, -b + t, y), (u0, b - t, y), (u0, b - t, top - 0.3), (u0, -b + t, top - 0.3)], c, (1, 0, 0)); T.face('plaster', [(u1, -b + t, y), (u1, b - t, y), (u1, b - t, top - 0.3), (u1, -b + t, top - 0.3)], c, (-1, 0, 0))
    T.face('plaster', [(u0, -b, top - 0.3), (u1, -b, top - 0.3), (u1, b, top - 0.3), (u0, b, top - 0.3)], dim(c, 0.8), (0, 0, -1)); T.face('plaster', [(u0, b - t, y + 2.6), (u1, b - t, y + 2.6), (u1, b - t, top - 0.3), (u0, b - t, top - 0.3)], c, (0, -1, 0)) if c != DK else None
for u in (P1, P2): T.box('plaster', u - 0.06, u + 0.06, b - t, b, y, top, OUT, 'wenb')
for u0, u1, q0, q1 in ((-a, FO - 1.75, y - 0.3, top), (FO + 1.75, HE - HR - 0.35, y - 0.3, top), (HE + HR + 0.35, CL - 1.5, y - 0.3, top), (CL + 1.5, a, y - 0.3, top), (FO - 1.75, FO + 1.75, y + DH, top), (CL - 1.5, CL + 1.5, y + 3.0, top), (HE - HR - 0.35, HE + HR + 0.35, y + HH, top)): T.box('panels', u0, u1, b - t, b, q0, q1, OUT, 'bn')
hexa = lambda r: [(HE + r * math.cos(math.radians(60 * i)), y + HH / 2 + r * math.sin(math.radians(60 * i))) for i in range(7)]; H0 = hexa(HR)
for s in (-1, 1):                                                                       # (the sheet round the hexagon, and its deep white reveal)
    e = HE + s * (HR + 0.35); i, j, k = (HE + s * HR / 2, y), (HE + s * HR, y + HH / 2), (HE + s * HR / 2, y + HH)
    T.face('panels', [(e, b, y - 0.3), (i[0], b, y - 0.3), (i[0], b, y), (j[0], b, j[1]), (e, b, j[1])], OUT, (0, 1, 0)); T.face('panels', [(e, b, j[1]), (j[0], b, j[1]), (k[0], b, k[1]), (e, b, k[1])], OUT, (0, 1, 0))
hold(0.4)
for (u0, q0), (u1, q1) in zip(H0, H0[1:]): T.face('paint', [(u0, b + 0.02, q0), (u1, b + 0.02, q1), (u1, b - 0.55, q1), (u0, b - 0.55, q0)], 0xf6f3ee, (HE - (u0 + u1) / 2, 0, y + HH / 2 - (q0 + q1) / 2)) if q0 + q1 > 2 * y + 0.1 else None
hold(0.1)
for r, w, c in ((HR + 0.09, 0.05, 0xf4f8ff), (HR + 0.3, 0.022, PINK)): p = [q for q in hexa(r) if q[1] > y - 0.5]; L.tube(T, [(HE + (u - HE), b + 0.06, max(q, y + 0.03)) for u, q in ((HE + r * math.cos(math.radians(k)), y + HH / 2 + r * math.sin(math.radians(k))) for k in (-60, 0, 60, 120, 180, 240))], c, w)
hold(0.75); T.box('metal', -a - 0.14, a, -b - 0.14, b + 0.14, top, top + 0.24, TRIM, ''); T.box('concrete', -a, a - 0.1, -b, b, top + 0.24, top + 0.28, 0x6a6b73, 'b'); [T.box('metal', u - 0.3, u + 0.3, -1.6, -1.0, top + 0.28, top + 0.8, 0xaeb3ba, 'b') for u in (-5.0, 0.2)]      # (its roof's edge, two fans)
for u0, u1, c in ((-a + 0.2, P1, 0x7f878e), (P1, P2, 0xb9bdc6), (P2, a - 0.2, 0x9b978f)): T.face('concrete', [(u0, b, y), (u1, b, y), (u1, b + 1.1, g(T, u1, b + 1.1) + 0.012), (u0, b + 1.1, g(T, u0, b + 1.1) + 0.012)], 0x928e87, (0, 0, 1)); T.face('concrete', [(u0, -b, y + 0.004), (u1, -b, y + 0.004), (u1, b, y + 0.004), (u0, b, y + 0.004)], c, (0, 0, 1))
L.S.slab([L.xz(T, *p) for p in ((-a, -b), (a, -b), (a, b), (-a, b))], y); W = lambda *p: [L.S.wall(L.xz(T, *q), L.xz(T, *r), top=top, both=True) for q, r in zip(p, p[1:])]
W((-a, b), (-a, -b), (a, -b), (a, b)); W((P1, -b), (P1, b)); W((P2, -b), (P2, b)); W((-a, b), (FO - 1.75, b)); W((FO + 1.75, b), (HE - HR * 0.62, b)); W((HE + HR * 0.62, b), (a, b)); hold(1.0)
L.neon(T, HE, b + 0.03, y + HH + 0.24, 'KIMPPATALLI', 0.52, AMBER, 'slim', 0.02, 0.2, 0x3a3140)

def spill(u, w, far, col, k, wide=0.3):
    """Light that falls out of a door w wide on the uneven drive and opens as it goes: a sheet that follows every hump, gone at its edges and after `far` metres."""
    c = [(((col >> q) & 255) / 255) ** 2.2 * k * 0.34 for q in (16, 8, 0)]; n, m = 10, round(far / 0.8); P = {}
    for i in range(n + 1):
        for j in range(m + 1): e, v = 2 * i / n - 1, far * j / m; q = L.xz(T, u + e * (w / 2 + 0.7 + wide * v), b + 0.05 + v); P[i, j] = ((*L.S.uv(q), M.ground(*q) + 0.05), [p * (1 - e * e) ** 1.5 * (1 - j / m) ** 1.7 for p in c])
    for i in range(n):
        for j in range(m): q = [P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]]; L.raw('glow', [p[0] for p in q], [p[1] for p in q])

# ---- the polishing bay: a honeycomb of white tubes over the car and down both walls
def comb(e, u0, u1, v0, v1):
    """The edges of the whole honeycomb cells of side e that fit into a rectangle, each once."""
    S = set(); k = lambda p: (round(p[0], 3), round(p[1], 3)); nu, nv = int((u1 - u0 - e / 2) / (1.5 * e)), int((v1 - v0) / (math.sqrt(3) * e)); ou, ov = u0 + ((u1 - u0) - (1.5 * e * nu + e / 2)) / 2 + e, v0 + ((v1 - v0) - math.sqrt(3) * e * (nv - 0.5 + 0.5)) / 2 + math.sqrt(3) * e / 2
    for i in range(nu):
        for j in range(nv - (i % 2)):
            c = (ou + 1.5 * e * i, ov + math.sqrt(3) * e * (j + 0.5 * (i % 2))); p = [k((c[0] + e * math.cos(math.radians(60 * m)), c[1] + e * math.sin(math.radians(60 * m)))) for m in range(6)]
            for q, r in zip(p, p[1:] + p[:1]): S.add((min(q, r), max(q, r)))
    return sorted(S)
hold(0.08); TUBE = 0xf5f8ff
for p, q in comb(0.66, P1 + 0.15, P2 - 0.15, -b + 0.4, b - 0.7): F.bar('lamp', (*p, top - 0.52), (*q, top - 0.52), 0.045, 0.045, TUBE, 'az')
for u in (P1 + 0.11, P2 - 0.11):
    for p, q in comb(0.66, -b + 0.4, b - 0.7, 1.05, h - 0.55): F.bar('lamp', (u, p[0], y + p[1]), (u, q[0], y + q[1]), 0.045, 0.045, TUBE, 'az')
for p, q in comb(0.5, P1 + 0.3, P2 - 0.3, 2.35, h - 0.5): F.bar('lamp', (p[0], -b + t + 0.05, y + p[1]), (q[0], -b + t + 0.05, y + q[1]), 0.04, 0.04, TUBE, 'az')
hold(1.0); L.pool3(T, HE, 0.2, y + 0.016, 2.6, 4.2, 0xeef3ff, 0.55, 16); spill(HE, 3.2, 15.0, 0xf2f4ff, 1.0)
x, z = L.xz(T, HE, 0.35); L.car(x, z, LANE, 's14 ~1b2738', round(y - M.ground(x, z), 2))
# its wall of bottles: every colour of the soap shop, lit from behind
hold(0.5); v = -b + t; F.box('paint', HE - 1.9, HE + 1.9, v, v + 0.03, y + 0.95, y + 2.2, 0x20222b, 'n'); hold(0.12); [F.box('lamp', HE - 1.86, HE + 1.86, v + 0.03, v + 0.05, y + 0.98 + 0.4 * i, y + 1.01 + 0.4 * i, 0xffdff0, 'nwe', True) for i in range(3)]; hold(0.5)
for i in range(3):
    F.box('metal', HE - 1.9, HE + 1.9, v + 0.02, v + 0.27, y + 0.92 + 0.4 * i, y + 0.95 + 0.4 * i, 0xb9bdc6, 'n'); u = HE - 1.8
    while u < HE + 1.78:
        k = R.choice((0xff6fa8, 0x5fd0e0, 0xf2c23e, 0x8d6fe0, 0x6fce7a, 0xff8a4c, 0xf3f1ec, 0x4f86d9)); w, e = R.choice(((0.045, 0.2), (0.055, 0.24), (0.06, 0.16), (0.04, 0.26))); c = R.choice((WHITE, BLACK, k)); q = y + 0.95 + 0.4 * i
        F.lathe('paint', u + w, v + 0.15, [(w, q), (w, q + e * 0.75), (0.018, q + e)], k, 6, False); F.box('paint', u + w - 0.022, u + w + 0.022, v + 0.12, v + 0.2, q + e, q + e + 0.045, c, 'bn'); u += 2 * w + R.uniform(0.02, 0.09)
T.box('metal', HE - 1.95, HE + 1.95, v, v + 0.55, y + 0.78, y + 0.84, 0xc9ccd4, ''); T.box('paint', HE - 1.9, HE + 1.9, v, v + 0.5, y + 0.1, y + 0.78, 0x3f4456, 'nb'); [F.box('metal', HE - 1.9 + 0.95 * i + 0.3, HE - 1.9 + 0.95 * i + 0.65, v + 0.5, v + 0.52, y + 0.66, y + 0.69, 0xd6d8dc, 'n') for i in range(4)]
for i, c in enumerate((0xf2c23e, 0x5fd0e0, 0xff8ab8, 0x8d6fe0)): F.box('sheet', HE - 1.6 + 0.36 * i, HE - 1.32 + 0.36 * i, v + 0.12, v + 0.4, y + 0.84, y + 0.92 + 0.03 * (i % 3), c, 'b')      # (folded cloths)
hold(1.0); B = L.T(*L.xz(T, HE + 2.05, 1.6), LANE + 280); q = y; F1 = B.small(); hold(0.5)                                # (the trolley with the polishing machine, a stool, a lamp on a stand)
[F1.box('metal', -0.32, 0.32, -0.22, 0.22, q + e, q + e + 0.03, 0x8d6fe0 if e > 0.5 else 0x6a55b0, '') for e in (0.2, 0.52, 0.84)]; [F1.box('metal', s * 0.31 - 0.012, s * 0.31 + 0.012, r * 0.21 - 0.012, r * 0.21 + 0.012, q + 0.06, q + 0.86, STEEL, 'bt') for s in (-1, 1) for r in (-1, 1)]
F1.bar('paint', (-0.22, 0, q + 0.95), (0.14, 0.02, q + 0.97), 0.08, 0.08, 0xf2c23e, 'az'); F1.lathe('paint', 0.16, 0.02, [(0.09, q + 0.87), (0.09, q + 0.91), (0.04, q + 0.96)], 0xff8ab8, 9); [F1.lathe('paint', u, 0.08, [(0.04, q + 0.55), (0.04, q + 0.7), (0.015, q + 0.75)], c, 6, False) for u, c in ((-0.2, 0xff6fa8), (-0.08, 0x5fd0e0), (0.06, WHITE))]
B = L.T(*L.xz(T, HE - 2.15, 2.6), LANE + 60); F1 = B.small(); [F1.bar('metal', (0.34 * math.cos(k), 0.34 * math.sin(k), y), (0, 0, y + 0.5), 0.025, 0.025, DARK, 'az') for k in (0.3, 2.4, 4.5)]; F1.bar('metal', (0, 0, y + 0.45), (0, 0, y + 1.5), 0.03, 0.03, DARK, 'az'); hold(0.1); F1.box('lamp', -0.2, 0.2, 0.03, 0.05, y + 1.35, y + 1.6, 0xfff3dc, 'n', True); hold(0.5); F1.box('metal', -0.22, 0.22, -0.03, 0.03, y + 1.33, y + 1.62, 0xf2c23e, ''); F.lathe('paint', HE + 1.75, -1.7, [(0.17, y + 0.42), (0.17, y + 0.48)], 0xc05a4c, 9); F.lathe('metal', HE + 1.75, -1.7, [(0.2, y), (0.025, y + 0.05), (0.025, y + 0.42)], STEEL, 7); hold(1.0)

# ================================================================ the wash: a small dark hatchback under pink snow foam that slides off it and out of the door
def body(kind):
    """A parked car's far form (public/data/parked): corners x to its right, y up, z to its back, and its triangles."""
    d = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../public/data/parked', kind + '.bin'), 'rb').read(); n = struct.unpack_from('<I', d)[0]; H = json.loads(d[4:4 + n]); o = 4 + n; n = H['n']
    P = np.frombuffer(d, '<u2', n * 3, o).reshape(-1, 3).astype(float); o += n * 6; q = np.array(H['box']); P = q[:3] + P / 65535 * (q[3:] - q[:3]); o += (n * 7 + 1) & ~1; return P, np.frombuffer(d, '<u2', H['tri'], o).reshape(-1, 3)

def foam(C, kind, lift, y):
    """Foam over a car that stands in the frame C (its nose at +v): what its own skin is, a hand thicker, in lumps, with holes where it has run off."""
    P, I = body(kind); A3 = P[I]; z0, z1 = P[:, 2].min() + 0.05, P[:, 2].max() - 0.05; m, n = 33, 20; cy = 0.6; ring = []
    for i in range(m):
        zc = z0 + (z1 - z0) * i / (m - 1); s = []
        for q in A3[(A3[:, :, 2].min(1) <= zc) & (A3[:, :, 2].max(1) >= zc)]:
            c = [q[j] + (q[(j + 1) % 3] - q[j]) * (zc - q[j][2]) / (q[(j + 1) % 3][2] - q[j][2]) for j in range(3) if (q[j][2] - zc) * (q[(j + 1) % 3][2] - zc) < 0]
            if len(c) == 2: s.append((c[0][0], c[0][1] - cy, c[1][0], c[1][1] - cy))
        s = np.array(s) if s else np.zeros((0, 4)); r = []
        for j in range(n):
            f = math.radians(-104 + 208 * j / (n - 1)); d = (math.sin(f), math.cos(f)); best = 0.25
            for e in s:                                                                 # (where the ray from the car's middle leaves its skin)
                k = (e[2] - e[0], e[3] - e[1]); den = d[0] * k[1] - d[1] * k[0]
                if abs(den) > 1e-9: r1 = (e[0] * k[1] - e[1] * k[0]) / den; r2 = (e[0] * d[1] - e[1] * d[0]) / den; best = max(best, r1) if -1e-6 <= r2 <= 1 + 1e-6 else best
            r.append(best)
        ring.append((zc, r))
    ring = [(zc, [max(r[j], min(ring[max(0, i - 1)][1][j], ring[min(m - 1, i + 1)][1][j])) for j in range(n)]) for i, (zc, r) in enumerate(ring)]
    def at_(i, j):
        zc, r = ring[i]; f = math.radians(-104 + 208 * j / (n - 1)); k = r[j] + 0.045 + 0.055 * noise(i * 0.9, j * 1.1) + 0.045 * math.sin(i * 0.8 + 0.4) * math.sin(j * 0.95 + 1); return (-k * math.sin(f), -zc * (1 + 0.012 * noise(j, i)), y + lift + cy + k * math.cos(f))
    def nor(i, j):
        p, q, r, s = at_(max(0, i - 1), j), at_(min(m - 1, i + 1), j), at_(i, max(0, j - 1)), at_(i, min(n - 1, j + 1)); a, b = [q[e] - p[e] for e in range(3)], [s[e] - r[e] for e in range(3)]; c = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]); l = math.sqrt(sum(e * e for e in c)) or 1
        f = math.radians(-104 + 208 * j / (n - 1)); l = l if c[0] * -math.sin(f) + c[2] * math.cos(f) > 0 else -l; return tuple(e / l for e in c)
    WH = (1.24, -1.24); hold(0.6)
    for i in range(m - 1):
        for j in range(n - 1):
            zc, f = ring[i][0], abs(-104 + 208 * (j + 0.5) / (n - 1)); low = f > 84
            if low and min(abs(zc - w) for w in WH) < 0.42: continue                      # (the wheels stay out of it)
            if (zc < z0 + 0.3 and f > 40) or (zc < z0 + 0.62 and f > 74) or (zc > z1 - 0.35 and f > 84): continue           # (its face and its tail lamps look out)
            if noise(i // 2 * 1.3 + 3, j * 0.9 + 9) < (0.5 if f > 92 else 0.3 if f > 80 else 0.1): continue
            k = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); C.k._smooth('plaster', [(*C.P(*at_(*q)[:2]), at_(*q)[2]) for q in k], [C.D(nor(*q)) for q in k], [soft(mixed(0xfffafc, 0xf0a0c6, 0.1 + 0.55 * noise(q[0] * 1.7, q[1] * 2.3))) for q in k])
    F = C.small(); q = y + lift
    for i in range(34):                                                                 # (what has dripped: lumps on the wet floor, tears that hang from the sills)
        u, v = R.choice((-1, 1)) * R.uniform(0.85, 1.35), R.uniform(-2.2, 2.5); r = R.uniform(0.07, 0.24); F.lathe('plaster', u, v, [(r, q + 0.008), (r * 0.72, q + 0.05 + r * 0.16), (0.0, q + 0.07 + r * 0.24)], mixed(0xfdf7fa, 0xf5b9d4, R.random() * 0.6), 7, False)
    for i in range(16): j = R.choice((1, n - 2)); k = R.randrange(2, m - 2); p = at_(k, j); l = R.uniform(0.08, 0.2); min(abs(ring[k][0] - w) for w in WH) > 0.45 and F.lathe('plaster', p[0], p[1], [(0.0, p[2] - l), (0.035, p[2] - l * 0.75), (0.05, p[2] + 0.03)], 0xfbeaf2, 5, False)
    hold(1.0)
x, z = L.xz(T, FO, 0.1); lift = round(y - M.ground(x, z), 2); L.car(x, z, LANE, 'golf2 #1f8a96', lift); C = L.T(x, z, LANE); foam(C, 'golf2', lift, y - lift)
hold(0.1); [F.box('lamp', u - 0.05, u + 0.05, -b + 0.6, b - 1.1, top - 0.42, top - 0.36, 0xeafcff, 't', True) for u in (FO - 1.3, FO + 1.3)]; hold(0.6); T.box('metal', FO - 1.75, FO + 1.75, b - 0.5, b - 0.17, y + DH - 0.34, y + DH, 0xd9d5cb, 't')
for s in (-1, 1): T.box('metal', *sorted((FO + s * 1.75, FO + s * 1.87)), b, b + 0.05, y, y + DH + 0.13, 0x9fd3cc, 'bn')
T.box('metal', FO - 1.87, FO + 1.87, b, b + 0.05, y + DH, y + DH + 0.14, 0x9fd3cc, 'n'); T.face('concrete', [(FO - 1.5, -b + 0.5, y + 0.012), (FO + 1.5, -b + 0.5, y + 0.012), (FO + 1.6, b, y + 0.012), (FO - 1.6, b, y + 0.012)], 0x565d68, (0, 0, 1)); F.box('metal', FO - 1.5, FO + 1.5, b - 0.75, b - 0.5, y + 0.005, y + 0.02, 0x3a3d48, 'b'); [F.box('metal', FO - 1.44 + 0.2 * i, FO - 1.36 + 0.2 * i, b - 0.73, b - 0.52, y + 0.02, y + 0.024, 0x9aa1a8, 'b') for i in range(15)]
L.tube(T, [(-a + t + 0.06, -b + 0.6, y + 2.35), (-a + t + 0.06, b - 0.5, y + 2.35)], CYAN, 0.025); L.tube(T, [(P1 - 0.12, -b + 0.6, y + 2.35), (P1 - 0.12, b - 0.5, y + 2.35)], CYAN, 0.025); L.pool3(T, FO, 0, y + 0.034, 2.1, 4.2, 0xc9f4ff, 0.4, 14); spill(FO, 3.0, 8.0, 0xc4f0ff, 0.7)
hold(0.5); B = L.T(*L.xz(T, FO + 1.75, -3.2), LANE); F1 = B.small(); F1.box('paint', -0.24, 0.24, -0.2, 0.2, y + 0.14, y + 0.62, 0xf0c23e, 'b'); F1.box('paint', -0.2, 0.2, -0.16, 0.16, y + 0.62, y + 0.84, BLACK, 'b'); [L.wheel(F1, s * 0.27, -0.12, y + 0.13, 0.13, 0.05, 0x8f94a0, 0) for s in (-1, 1)]; F1.bar('metal', (0, -0.2, y + 0.6), (0, -0.28, y + 1.05), 0.36, 0.03, 0x8f94a0, 'az')      # (the pressure washer, its hose, its lance)
F1.tube('paint', [(0.1, 0.2, y + 0.4), (0.3, 0.5, y + 0.05), (-0.2, 1.0, y + 0.03), (0.35, 1.5, y + 0.03), (0.1, 2.2, y + 0.03), (0.3, 2.9, y + 0.05)], 0.018, 0x33343f, 5); F1.tube('metal', [(0.3, 2.9, y + 0.05), (0.42, 3.3, y + 0.1), (0.5, 4.0, y + 0.04)], 0.016, STEEL, 5)
for u, c in ((FO - 1.95, 0xf3f1ec), (FO - 1.9, 0x4f86d9)): e = 1.9 if c == 0xf3f1ec else 1.35; F.lathe('paint', u, e, [(0.13, y), (0.16, y + 0.32), (0.17, y + 0.34), (0.145, y + 0.33), (0.13, y + 0.27)], c, 10, False); F.lathe('plaster', u, e, [(0.15, y + 0.29), (0.1, y + 0.36), (0.0, y + 0.39)], 0xfdf3f8, 8, False)
hold(1.0); L.shelf(T, FO - 0.6, -b + t + 0.24, y, 2.3, 2.5); L.shelf(T, FO + 1.3, -b + t + 0.24, y, 1.2, 1.9, 'boxes')

# ---- the third door, down, with light behind its panes, and the way in for whoever has the code
n = 7; hold(0.7); e0, e1 = CL - 1.5, CL + 1.5; dh = 3.0
for j in range(n): q0, q1 = y + dh * j / n, y + dh * (j + 1) / n; T.box('metal', e0, e1, b - 0.12, b - 0.05, q0 + 0.015, q1 - 0.015, dim(0xd9d0c4, 0.95 + 0.05 * (j % 2)), 'nwe'); hold(0.2); [F.box('lamp', e0 + 0.18 + m * 0.67, e0 + 0.72 + m * 0.67, b - 0.05, b - 0.035, q0 + 0.09, q1 - 0.09, 0xffd394, 'nwebt', True) for m in range(4) if j == 4]; hold(0.7)
T.face('metal', [(e0, b - 0.11, y), (e1, b - 0.11, y), (e1, b - 0.11, y + dh), (e0, b - 0.11, y + dh)], 0x8d867c, (0, 1, 0)); [T.box('metal', *sorted((CL + s * 1.5, CL + s * 1.62)), b, b + 0.05, y, y + dh + 0.12, TRIM, 'bn') for s in (-1, 1)]; T.box('metal', CL - 1.62, CL + 1.62, b, b + 0.05, y + dh, y + dh + 0.13, TRIM, 'n')
u = 3.18; F.box('metal', u - 0.11, u + 0.11, b, b + 0.09, y + 1.2, y + 1.55, 0x33343f, 'n'); hold(0.12); F.box('lamp', u - 0.07, u + 0.07, b + 0.09, b + 0.096, y + 1.46, y + 1.51, 0x9dff9a, 'n', True); [F.box('lamp', u - 0.066 + 0.05 * (i % 3), u - 0.034 + 0.05 * (i % 3), b + 0.09, b + 0.095, y + 1.24 + 0.05 * (i // 3), y + 1.272 + 0.05 * (i // 3), 0xd9e6ff, 'n', True) for i in range(12)]; hold(1.0); L.halo(T, u, b + 0.1, y + 1.45, 0.26, 0.26, LIME, 0.2)
F.box('metal', u - 0.16, u + 0.16, b, b + 0.2, y + 1.62, y + 1.65, 0x33343f, 'n'); L.word(F, u, b + 0.012, y + 1.75, '24 H', 0.17, 0xf4efe6, keep=0.5)

def state(u, q, word, col):
    """A small lit box over a door: whose hour it is."""
    hold(0.4); F.box('metal', u - 0.62, u + 0.62, b, b + 0.1, q, q + 0.27, 0x22232b, 'n'); hold(0.1); F.box('lamp', u - 0.57, u - 0.41, b + 0.1, b + 0.106, q + 0.06, q + 0.21, col, 'n', True); hold(1.0); L.word(F, u + 0.09, b + 0.102, q + 0.07, word, 0.13, mixed(col, 0xffffff, 0.45), 'lamp', lit=True, keep=0.15)
state(FO, y + DH + 0.36, 'VARATTU', 0xff4a4a); state(CL, y + dh + 0.36, 'VAPAA 05.00', 0x5fe08a)

# ================================================================ in front of that door: the brake drum's fire, a back seat for a sofa
B = L.T(*Q(11.6, 1.05), 160.6 + 6); y1 = max(g(B, u, v) for u in (-0.7, 0.7) for v in (-0.3, 0.4)); F1 = B.small(); hold(0.55); SE = 0x7d5a86      # (the seat: two backs, two cushions, piping, on two pallets)
for s in (-1, 1): F1.box('wood', -0.8, 0.8, *sorted((s * 0.12, s * 0.42)), y1, y1 + 0.14, 0x9c7c58, 'b')
for s in (-1, 1):
    u0, u1 = sorted((s * 0.02, s * 0.74)); B.box('paint', u0, u1, -0.3, 0.46, y1 + 0.14, y1 + 0.42, SE, 'b'); B.face('paint', [(u0, -0.24, y1 + 0.42), (u1, -0.24, y1 + 0.42), (u1, -0.44, y1 + 1.0), (u0, -0.44, y1 + 1.0)], dim(SE, 1.05), (0, 1, 0.3)); B.face('paint', [(u0, -0.38, y1 + 0.2), (u1, -0.38, y1 + 0.2), (u1, -0.56, y1 + 1.0), (u0, -0.56, y1 + 1.0)], dim(SE, 0.7), (0, -1, 0)); B.face('paint', [(u0, -0.44, y1 + 1.0), (u1, -0.44, y1 + 1.0), (u1, -0.56, y1 + 1.0), (u0, -0.56, y1 + 1.0)], SE, (0, 0, 1))
    F1.box('paint', u0 + 0.05, u1 - 0.05, 0.0, 0.4, y1 + 0.42, y1 + 0.435, 0xb793bd, 'b'); F1.face('paint', [(u0 + 0.06, -0.255, y1 + 0.5), (u1 - 0.06, -0.255, y1 + 0.5), (u1 - 0.06, -0.415, y1 + 0.95), (u0 + 0.06, -0.415, y1 + 0.95)], 0xb793bd, (0, 1, 0.3))
    B.face('paint', [(s * 0.74, -0.24, y1 + 0.42), (s * 0.74, -0.44, y1 + 1.0), (s * 0.74, -0.56, y1 + 1.0), (s * 0.74, -0.38, y1 + 0.2)], dim(SE, 0.85), (s, 0, 0))
hold(1.0); L.solid(B, -0.76, 0.76, -0.5, 0.46, y1 + 0.5)
B = L.T(*Q(11.0, 3.2), LANE); q = g(B, 0, 0); F1 = B.small(); hold(0.5)                    # (the barbecue: a lorry's brake drum on an axle stub, coals, a grate, sausages)
[F1.bar('metal', (0.3 * math.cos(k), 0.3 * math.sin(k), q), (0, 0, q + 0.4), 0.05, 0.05, 0x6b5a50, 'az') for k in (0.4, 2.5, 4.6)]; B.lathe('metal', 0, 0, [(0.07, q + 0.3), (0.08, q + 0.48), (0.25, q + 0.5), (0.27, q + 0.74), (0.3, q + 0.76), (0.29, q + 0.79), (0.25, q + 0.78), (0.23, q + 0.62)], 0x8a6552, 14, False); [F1.box('metal', 0.265 * math.cos(k) - 0.02, 0.265 * math.cos(k) + 0.02, 0.265 * math.sin(k) - 0.02, 0.265 * math.sin(k) + 0.02, q + 0.5, q + 0.74, 0x6e4f42, 'bt') for k in [2 * math.pi * i / 8 for i in range(8)]]; hold(0.1)
[F1.lathe('lamp', 0.15 * math.cos(k * 2.4) * (k % 3) / 2, 0.15 * math.sin(k * 2.4) * (k % 3) / 2, [(0.055, q + 0.66), (0.035, q + 0.72), (0, q + 0.73)], (0xff7a3a, 0xffa24a, 0xd9482a)[k % 3], 5, False) for k in range(9)]; hold(0.5); [F1.bar('metal', (u, -math.sqrt(0.078 - u * u), q + 0.8), (u, math.sqrt(0.078 - u * u), q + 0.8), 0.012, 0.012, STEEL, 'az') for u in (-0.2, -0.12, -0.04, 0.04, 0.12, 0.2)]; [F1.bar('paint', (-0.12 + 0.08 * i, -0.08, q + 0.825), (-0.1 + 0.08 * i, 0.1, q + 0.825), 0.035, 0.035, 0xb0553a) for i in range(4)]; hold(1.0); L.post(B, 0, 0, 0.32, 0.8); L.pool(*L.xz(B, 0, 0), 1.7, 0xff8a4a, 0.5)
L.chair(*Q(9.9, 3.9), 40, 0x5f9ea8); L.chair(*Q(12.3, 4.0), 250, 0xd9a24a); B = L.T(*Q(13.2, 1.2), 150); q = g(B, 0, 0); hold(0.5); B.small().lathe('metal', 0, 0, [(0.29, q), (0.29, q + 0.86), (0.27, q + 0.88)], 0x5a86a8, 12); hold(1.0); L.post(B, 0, 0, 0.29, 0.9); L.boombox(*Q(13.2, 1.2), 155, q + 0.88)
L.cooler(*Q(10.2, 1.0), 170, 0xd97a9c)

# ================================================================ along the hall's own wall: the crew's wheels, and the winter tyres of half the town
S = L.T(*Q(16.2, 0.06), 160.6); F1 = S.small()
for i, (u, r, c, k) in enumerate(((-1.5, 0.31, 0xe7c25a, 6), (-0.78, 0.31, 0xe7c25a, 6), (-0.05, 0.3, 0xf3f1ec, 5), (0.66, 0.3, 0xc05a8c, 5), (1.36, 0.32, 0x9fb4c9, 8))): L.wheel(F1, u, 0.24, g(S, u, 0.24) + r, r, 0.22, c, k)
RK = L.T(*Q(25.0, 0.03), 160.6); F1 = RK.small(); w = 5.4; q0 = max(g(RK, u, 0.5) for u in (-w, 0, w)); hold(0.6); lv = (0.34, 1.12, 1.9)
for i in range(7): u = -w + 2 * w * i / 6; [RK.box('metal', u - 0.04, u + 0.04, v - 0.04, v + 0.04, g(RK, u, v) - 0.05, q0 + 2.75, 0x4f6f9a, 'b') for v in (0.1, 0.78)]
for e in lv: RK.box('metal', -w - 0.04, w + 0.04, 0.76, 0.82, q0 + e - 0.09, q0 + e, 0xe08a3c, ''); RK.box('metal', -w - 0.04, w + 0.04, 0.06, 0.12, q0 + e - 0.09, q0 + e, 0xc2742f, 'n'); [F1.bar('metal', (-w + 2 * w * i / 6 + 0.9, 0.1, q0 + e - 0.03), (-w + 2 * w * i / 6 + 0.9, 0.78, q0 + e - 0.03), 0.05, 0.03, 0x8f94a0) for i in range(6)]
RK.box('metal', -w - 0.3, w + 0.3, 0.0, 1.35, q0 + 2.78, q0 + 2.84, 0x5d6672, ''); RK.box('metal', -w - 0.3, w + 0.3, 1.33, 1.36, q0 + 2.62, q0 + 2.86, 0x9fd3cc, ''); hold(1.0)
def tyre(F, u, v0, y, r, l, tag=None):
    """A tyre on a rack, its tread along the wall: seen from its side, a paper tag on a string."""
    n = 11; k = [(math.cos(2 * math.pi * i / n + u), math.sin(2 * math.pi * i / n + u)) for i in range(n + 1)]; hold(0.3)
    for (a0, b0), (a1, b1) in zip(k, k[1:]):
        F.face('paint', [(u + a0 * r, v0 + l, y + b0 * r), (u + a1 * r, v0 + l, y + b1 * r), (u + a1 * r * 0.6, v0 + l - 0.02, y + b1 * r * 0.6), (u + a0 * r * 0.6, v0 + l - 0.02, y + b0 * r * 0.6)], 0x33343b, (0, 1, 0)); F.face('paint', [(u + a0 * r, v0, y + b0 * r), (u + a1 * r, v0, y + b1 * r), (u + a1 * r, v0 + l, y + b1 * r), (u + a0 * r, v0 + l, y + b0 * r)], 0x26272d, (a0 + a1, 0, b0 + b1))
    F.face('paint', [(u + a0 * r * 0.6, v0 + l - 0.09, y + b0 * r * 0.6) for a0, b0 in k[:-1]], 0x15161a, (0, 1, 0))
    if tag: F.face('sheet', [(u - 0.05, v0 + l + 0.012, y - r * 0.2), (u + 0.06, v0 + l + 0.012, y - r * 0.24), (u + 0.07, v0 + l + 0.012, y - r * 0.24 - 0.16), (u - 0.04, v0 + l + 0.012, y - r * 0.2 - 0.16)], tag, (0, 1, 0))
    hold(1.0)
for j, e in enumerate(lv):
    u = -w + 0.38
    while u < w - 0.3:
        r = R.uniform(0.29, 0.335)
        if R.random() < 0.12: u += 2 * r + 0.1; continue
        tyre(F1, u, 0.3 + R.uniform(0, 0.12), q0 + e + r, r, 0.42, R.choice((WHITE, WHITE, 0xf7d774, 0xf5b9d4, 0xb9e3e6, None))); u += 2 * r + R.uniform(0.02, 0.05)
L.word(RK, 0, 1.365, q0 + 2.96, 'RENGASHOTELLI', 0.36, 0xeaf6ff, 'lamp', 'sans', True, 0.15); F1.bar('metal', (-1.9, 1.34, q0 + 2.92), (1.9, 1.34, q0 + 2.92), 0.05, 0.05, DARK, 'az'); hold(0.1); F1.box('lamp', -w + 0.3, w - 0.3, 1.1, 1.16, q0 + 2.72, q0 + 2.77, 0xffe6c0, 't', True); hold(1.0); L.pool(*L.xz(RK, 0, 1.6), 2.0, WARM, 0.3, 20, 3.0, 160.6); L.solid(RK, -w, w, 0.0, 0.8, q0 + 2.6)

# ================================================================ the drive: one lamp, a pointer at the street, whoever waits for an hour of their own
W0, W1 = (6724.0, 33.0), (6758.25, 21.0); at_ = lambda t: (W1[0] + (W0[0] - W1[0]) * t, W1[1] + (W0[1] - W1[1]) * t)
def bracket(x, z, deg, h, col, r):
    """The drive's lamp on its arm, held by the wall behind it."""
    T = L.T(x, z, deg); F = T.small(); y = g(T, 0, 0.5); hold(0.4); F.box('metal', -0.1, 0.1, 0, 0.06, y + h - 0.5, y + h - 0.1, STEEL, 'n'); F.tube('metal', [(0, 0.05, y + h - 0.3), (0, 0.5, y + h + 0.1), (0, 1.1, y + h + 0.12), (0, 1.35, y + h)], 0.035, 0x5a6470, 6); F.lathe('metal', 0, 1.35, [(0.3, y + h - 0.12), (0.12, y + h + 0.02), (0.05, y + h + 0.06)], 0x5f8f86, 12, False); hold(0.1); F.lathe('lamp', 0, 1.35, [(0.0, y + h - 0.2), (0.09, y + h - 0.14), (0.1, y + h - 0.06)], col, 9, False); hold(1.0); L.pool(*L.xz(T, 0, 2.4), r, col, 0.55, 18)
bracket(*at_(0.42), 160.6, 4.3, 0xffcf8a, 4.4)
B = L.T(*at_(0.90), 160.6); q = g(B, 0, 1); hold(0.5); B.box('metal', -1.5, 1.5, 0.02, 0.12, q + 2.75, q + 3.85, 0x2b2c3a, 'n'); hold(1.0); L.neon(B, 0.38, 0.12, q + 3.08, 'TALLI', 0.46, 0xfff0e0, 'slim', 0.018, 0.0); L.tube(B, [(-0.55, 0.17, q + 3.3), (-1.3, 0.17, q + 3.3)], PINK, 0.024); L.tube(B, [(-1.0, 0.17, q + 3.58), (-1.32, 0.17, q + 3.3), (-1.0, 0.17, q + 3.02)], PINK, 0.024); L.halo(B, 0, 0.13, q + 3.3, 1.9, 0.9, PINK, 0.2); L.word(B, 0.38, 0.125, q + 2.86, 'OVIKOODILLA 24 H', 0.12, 0xffd0e4, 'lamp', lit=True, keep=0.2)
for s, l, r, c, k in ((37.0, 2.55, 164, 'v940 #16382c', None), (40.2, 2.5, 158, 'e36 ~6a2f48', VIOLET), (43.6, 2.6, 163, 'civic #2f8f86', None)): L.car(*Q(s, l), r, c, neon=k)

# ================================================================ the drift crew that came to wash before the drive home: a van, an open carrier, and what stands on it
x, z = Q(26.5, 15.6); L.carrier(x, z, 162.6); L.car(x, z, 72.6, 'v940d white', 0.55); B = L.T(x, z, 162.6); L.car(*L.xz(B, 6.35, 0.05), 74.5, 'hiace #e9e6df')
L.moped(*Q(32.0, 0.75), 165, 0x5fa8a0)
L.tyres(*Q(20.9, 14.4), 4); L.tyres(*Q(20.6, 15.1), 3); L.tyres(*Q(20.2, 14.5), 2); L.cans(*Q(21.6, 13.6), 200, 2); L.jack(*Q(29.6, 13.2), 100); L.rims(*Q(24.4, 13.4), 340, 3, 0xe7c25a)

# ---- wet asphalt from the wash to the drain, the van's oil, a board that says how it goes
[L.skid([L.xz(T, FO + e + 0.2 * math.sin(i * 0.5 + e), b + 0.4 + 0.5 * i) for i in range(n - 1, -1, -1)], w, 0.17) for e, n, w in ((-0.62, 9, 0.36), (-0.15, 13, 0.4), (0.4, 11, 0.4), (0.9, 8, 0.3))]; [L.skid([L.xz(T, HE + s * 0.72 + 0.03 * i * i, b + 1.3 + 0.7 * i) for i in range(11, -1, -1)], 0.19, 0.28) for s in (-1, 1)]
L.aframe(*L.xz(T, -2.6, b + 1.7), LANE + 14, [('VARAA', 0.15, 0xffd2a0), ('TUNTI', 0.19, 0xf4f0e6), ('PESE ITSE', 0.105, 0x9fe0e6)]); L.rubbish(*L.xz(T, -7.0, b + 0.9), 0x5f6a72)
L.done()
