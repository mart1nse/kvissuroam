"""The birds of the harbours and squares under the northern lights, made in Blender (Martin, 26 Dec 2026, of ten things for Hämeenlinna and
Helsinki: "birds" - gulls asleep on the posts of a harbour, crows that lift off a square as one comes near; Riga's squares take them too).

    /path/to/python-with-bpy tools/fin/blender/birds.py [--look <dir>]

public/data/nature/birds.bin, read by src/world/birds.js: how many units (Uint32), then each: its name's length (Uint8), its name, how many corners
and how many of the list (2 Uint32), then a corner each

  Int16 x, y, z as it stands (1/20000 m), how much of the head it is (0 to 32767)
  Int16 x, y, z as it flies, where along the wing it is (0 the shoulder, +-32767 its tip, by the side)
  Int8 normal as it stands, 0      Int8 normal as it flies, 0      Uint8 sRGB colour, 255 where the copy's own tint takes hold

then the triangles' list, Uint16. x ahead, y up, the feet at 0. A bird is one skin in two shapes, standing with its wings laid along its back and
flying with them out; the corners' program goes from one to the other. The body is a loft of rings along its spine, a wing a sheet of 8 by 4.
  gull     a herring gull: white, a pale grey back, black tips with a white spot; 60 cm, 1.38 m across
  crow     a hooded crow, Finland's own: ash grey, its head, wings and tail black; 48 cm, 0.95 m
  pigeon   a town pigeon: blue grey, two bars on the wing, a neck that shines green and violet; 33 cm, 0.66 m
  post     (not a bird) a harbour's mooring post, 3.4 m: weathered at its head, an iron band, green where the water stands
"""
import math
import os
import struct
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'data', 'nature')
LOOK = sys.argv[sys.argv.index('--look') + 1] if '--look' in sys.argv else None
STEP = 20000
lin = lambda c: np.where(np.asarray(c) <= 0.04045, np.asarray(c) / 12.92, ((np.asarray(c) + 0.055) / 1.055) ** 2.4)
enc = lambda c: np.where(np.asarray(c) <= 0.0031308, 12.92 * np.asarray(c), 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
rgb = lambda h: np.array([(h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255])
RING = 8


def smooth(l, n):
    """n stations along a list of them, by Catmull-Rom's curve."""
    l = np.asarray(l, float); out = []
    for t in np.linspace(0, len(l) - 1, n):
        i = min(int(t), len(l) - 2); f = t - i; p = [l[max(0, i - 1)], l[i], l[i + 1], l[min(len(l) - 1, i + 2)]]
        out.append(0.5 * (2 * p[1] + (p[2] - p[0]) * f + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * f * f + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * f ** 3))
    return np.array(out)


def skin(spine):
    """Rings round a spine of (x, z, half its width, half its height), each square to the way the spine goes there."""
    V = []; way = np.gradient(spine[:, :2], axis=0); way /= np.linalg.norm(way, axis=1)[:, None] + 1e-9
    for (x, z, w, h), (dx, dz) in zip(spine, way):
        for k in range(RING):
            a = 2 * math.pi * k / RING + math.pi / RING; y, u = math.cos(a) * w, math.sin(a) * h; V.append((x - dz * u, y, z + dx * u))
    F = []
    for i in range(len(spine) - 1):
        for k in range(RING):
            a, b = i * RING + k, i * RING + (k + 1) % RING; F += [[a, b, b + RING], [a, b + RING, a + RING]]
    return np.array(V), F


def bird(sit, fly, head, body, wing, legs, bill):
    """sit, fly: the spine's stations, from the tail's end to the bill's; head: from which station on it is the head; body(i, u, side): a ring's colour;
    wing: its planform and colours; legs: (x, half apart, top z, colour); bill: (the last two stations are its), colour."""
    n = 15; S, L = smooth(sit, n), smooth(fly, n); (A, F), (B, _) = skin(S), skin(L); C, H = [], []
    for i in range(n):
        t = i / (n - 1) * (len(sit) - 1)
        for k in range(RING):
            a = 2 * math.pi * k / RING + math.pi / RING; C.append(body(t, math.sin(a), abs(math.cos(a)))); H.append(min(1, max(0, (t - head + 0.6) / 1.2)))
    W = [0.0] * len(A); V, G = [A], [B]; T = [0] * len(A)
    # ---- the wings: s along the span, c across it from the front edge to the back one
    ns, nc = 9, 4; o = len(A)
    for side in (1, -1):
        for i in range(ns):
            s = i / (ns - 1); y0, lead, trail, up = wing['plan'](s)
            for j in range(nc):
                c = j / (nc - 1)
                # out: the hand a little back and down, the sheet arched from front to back
                G.append([(wing['at'][0] + lead + (trail - lead) * c, side * (wing['at'][1] + y0), wing['at'][2] + up + 0.10 * (lead - trail) * 4 * c * (1 - c) - 0.02 * c)])
                # laid: along the body from the shoulder past the rump, its front edge low on the flank, its back edge on the back
                fx, fw, fz, fh = wing['fold'](s); a = (-0.30 + 1.42 * c) * math.pi / 2 * (1 - 0.35 * s)
                V.append([(fx - 0.03 * c * (1 - s), side * (fw * math.cos(a) + 0.004), fz + fh * math.sin(a) + 0.004 * s)])
                C.append(wing['paint'](s, c)); W.append(side * max(s, 0.001)); H.append(0); T.append(1 if wing.get('tint') else 0)
        for i in range(ns - 1):
            for j in range(nc - 1):
                a = o + i * nc + j; F += [[a, a + 1, a + nc + 1], [a, a + nc + 1, a + nc]] if side > 0 else [[a, a + nc + 1, a + 1], [a, a + nc, a + nc + 1]]
        o += ns * nc
    # ---- the legs: two thin sheets crossed and a foot, under the tail as it flies
    lx, ly, lz, col = legs
    for side in (1, -1):
        for q in (0, 1):
            r = 0.0045; d = (r, 0) if q else (0, r)
            P = [(lx - d[0], side * ly - d[1], lz), (lx + d[0], side * ly + d[1], lz), (lx + d[0] + 0.006, side * ly + d[1], 0.004), (lx - d[0] + 0.006, side * ly - d[1], 0.004)]
            a = sum(len(v) for v in V); V.append(P); G.append([(-0.10 - 0.5 * (lz - z), y * 0.5, L[4, 1] - L[4, 3] + 0.004) for x, y, z in P]); C += [col] * 4; W += [0] * 4; H += [0] * 4; T += [0] * 4; F += [[a, a + 1, a + 2], [a, a + 2, a + 3]]
        a = sum(len(v) for v in V); f = legs[2] * 0.42 + 0.012; P = [(lx - 0.008, side * ly, 0.005), (lx + f, side * ly + f * 0.55, 0.003), (lx + f * 1.15, side * ly, 0.004), (lx + f, side * ly - f * 0.55, 0.003)]
        V.append(P); G.append([(-0.10 - 0.5 * lz - 0.02 * i, side * ly * 0.5, L[4, 1] - L[4, 3] + 0.002) for i in range(4)]); C += [col] * 4; W += [0] * 4; H += [0] * 4; T += [0] * 4; F += [[a, a + 1, a + 2], [a, a + 2, a + 3]]
    C = np.array(C); nb = n * RING
    for i in range(nb):                                                                    # the bill, and an eye on each side of the head
        t = (i // RING) / (n - 1) * (len(sit) - 1)
        if t > bill[0]:
            C[i] = bill[1]
    V, G = np.concatenate([np.asarray(v) for v in V]), np.concatenate([np.asarray(v) for v in G])
    for side in (1, -1):
        e = bill[2]; a = len(V); k, y, z, m = e
        P = [(k + 0.55 * m, side * (y - 0.001), z), (k, side * (y + 0.0015), z + m), (k - 0.6 * m, side * y, z), (k, side * (y + 0.0015), z - m)]; dx, dz = L[-3, 0] - S[-3, 0], L[-3, 1] - S[-3, 1]
        V = np.concatenate([V, P]); G = np.concatenate([G, [(x + dx, y, z + dz) for x, y, z in P]]); C = np.concatenate([C, [bill[3]] * 4]); W += [0] * 4; H += [1] * 4; T += [0] * 4; F += [[a, a + 1, a + 2], [a, a + 2, a + 3]] if side < 0 else [[a, a + 2, a + 1], [a, a + 3, a + 2]]
    return V, G, F, C, np.array(H), np.array(W), np.array(T), nb


def planform(span, chord, hand, sweep, tip):
    """A wing's plan: how far out, its front and its back edge ahead of the shoulder, how much lower the hand hangs. chord: at the shoulder; hand: at the wrist; tip."""
    def f(s):
        y = span * s; lead = sweep * math.sin(min(1, s / 0.42) * math.pi / 2) - (0.62 * max(0, s - 0.42)) ** 1.35 * span * 1.15
        c = chord + (hand - chord) * s / 0.45 if s < 0.45 else hand + (tip - hand) * ((s - 0.45) / 0.55) ** 1.5
        return y, lead, lead - c, 0.055 * math.sin(s * math.pi * 0.8) * span / 0.6 - 0.05 * s * s * span
    return f


def gull():
    white, grey, black = rgb(0xf0f1ef), rgb(0xa3abb2), rgb(0x1d1f23)
    sit = [(-0.315, 0.165, 0.030, 0.006), (-0.235, 0.182, 0.045, 0.018), (-0.13, 0.205, 0.066, 0.052), (0.0, 0.215, 0.084, 0.082), (0.105, 0.245, 0.076, 0.080), (0.158, 0.315, 0.046, 0.050), (0.188, 0.376, 0.040, 0.042), (0.222, 0.386, 0.026, 0.028), (0.246, 0.379, 0.0105, 0.014), (0.272, 0.374, 0.0085, 0.0125), (0.293, 0.360, 0.001, 0.002)]
    fly = [(-0.33, 0.0, 0.062, 0.004), (-0.245, 0.004, 0.044, 0.014), (-0.14, 0.004, 0.058, 0.046), (-0.01, 0.0, 0.076, 0.070), (0.10, 0.004, 0.068, 0.066), (0.175, 0.018, 0.046, 0.046), (0.225, 0.030, 0.038, 0.038), (0.258, 0.030, 0.025, 0.026), (0.283, 0.026, 0.0105, 0.013), (0.308, 0.022, 0.0085, 0.0115), (0.330, 0.010, 0.001, 0.002)]
    def body(t, up, side):
        return white * (0.93 + 0.07 * up)
    def paint(s, c):
        if s > 0.80:
            return white if s > 0.97 and c < 0.5 else black
        return (white if c > 0.93 and s < 0.7 else grey * (1.0 - 0.10 * c)) if s < 0.72 else grey * 0.45
    def fold(s):
        x = 0.10 - 0.46 * s; w = 0.088 * (1 - s) ** 0.55 + 0.018; return x, w, 0.222 - 0.030 * s, 0.082 * (1 - s) ** 0.8 + 0.010
    return bird(sit, fly, 5.2, body, dict(plan=planform(0.64, 0.17, 0.155, 0.055, 0.03), at=(0.095, 0.045, 0.045), fold=fold, paint=paint), (0.005, 0.030, 0.15, rgb(0xc99a94)), (7.7, rgb(0xd9a93a), (0.206, 0.0365, 0.392, 0.0062), rgb(0x16150f)))


def crow():
    ash, black = rgb(0x8e9096), rgb(0x17181c)
    sit = [(-0.255, 0.115, 0.030, 0.005), (-0.185, 0.142, 0.036, 0.014), (-0.105, 0.172, 0.052, 0.044), (-0.01, 0.198, 0.066, 0.066), (0.072, 0.236, 0.060, 0.062), (0.112, 0.288, 0.040, 0.042), (0.134, 0.322, 0.034, 0.035), (0.160, 0.327, 0.024, 0.024), (0.180, 0.322, 0.0115, 0.0135), (0.203, 0.314, 0.0085, 0.0105), (0.224, 0.300, 0.001, 0.002)]
    fly = [(-0.275, 0.0, 0.058, 0.004), (-0.20, 0.002, 0.036, 0.012), (-0.12, 0.002, 0.048, 0.040), (-0.01, 0.0, 0.060, 0.056), (0.078, 0.004, 0.054, 0.052), (0.130, 0.014, 0.038, 0.038), (0.162, 0.021, 0.033, 0.033), (0.190, 0.021, 0.022, 0.023), (0.210, 0.017, 0.0115, 0.0125), (0.232, 0.012, 0.0085, 0.010), (0.252, 0.002, 0.001, 0.002)]
    def body(t, up, side):
        if t < 1.5 or t > 5.35:
            return black
        if t > 4.2 and up < -0.3:                                                          # (the bib)
            return black * 1.3
        return ash * (0.92 + 0.08 * up)
    def paint(s, c):
        return black * (1.0 + 0.5 * (1 - c) * (1 - s))
    def fold(s):
        x = 0.078 - 0.345 * s; w = 0.069 * (1 - s) ** 0.55 + 0.014; return x, w, 0.202 - 0.082 * s ** 1.15, 0.066 * (1 - s) ** 0.8 + 0.008
    return bird(sit, fly, 5.0, body, dict(plan=planform(0.44, 0.155, 0.150, 0.035, 0.075), at=(0.07, 0.036, 0.035), fold=fold, paint=paint), (-0.005, 0.026, 0.145, rgb(0x1a1a1c)), (7.6, rgb(0x141416), (0.148, 0.0315, 0.333, 0.0048), rgb(0x050505)))


def pigeon():
    blue, dark = rgb(0x8d97a6), rgb(0x3d434e)
    sit = [(-0.170, 0.072, 0.024, 0.004), (-0.118, 0.090, 0.030, 0.013), (-0.066, 0.113, 0.044, 0.038), (-0.004, 0.128, 0.056, 0.056), (0.052, 0.153, 0.050, 0.052), (0.076, 0.200, 0.026, 0.029), (0.088, 0.234, 0.021, 0.023), (0.106, 0.240, 0.0155, 0.0165), (0.119, 0.236, 0.0065, 0.0075), (0.129, 0.231, 0.0045, 0.0055), (0.139, 0.225, 0.001, 0.001)]
    fly = [(-0.180, 0.0, 0.050, 0.003), (-0.125, 0.002, 0.030, 0.011), (-0.072, 0.002, 0.042, 0.036), (-0.004, 0.0, 0.052, 0.050), (0.054, 0.004, 0.046, 0.045), (0.088, 0.014, 0.026, 0.027), (0.112, 0.022, 0.021, 0.022), (0.130, 0.023, 0.0155, 0.016), (0.143, 0.019, 0.0065, 0.0075), (0.153, 0.015, 0.0045, 0.0055), (0.163, 0.010, 0.001, 0.001)]
    def body(t, up, side):
        if t < 0.55:
            return dark
        if 4.1 < t < 5.7:                                                                  # the neck's shine
            return rgb(0x3f7d63) * (1 if up > -0.2 else 0.8) if t > 4.7 else rgb(0x75597d)
        return blue * (0.95 + 0.05 * up) if t < 5.7 else dark * 1.25
    def paint(s, c):
        if s > 0.62:
            return dark
        return dark if (0.52 < c < 0.8 or c > 0.95) and s < 0.55 else blue * 1.12
    def fold(s):
        x = 0.056 - 0.222 * s; w = 0.058 * (1 - s) ** 0.55 + 0.011; return x, w, 0.132 - 0.046 * s, 0.056 * (1 - s) ** 0.8 + 0.006
    return bird(sit, fly, 5.0, body, dict(plan=planform(0.305, 0.115, 0.105, 0.030, 0.022), at=(0.05, 0.030, 0.028), fold=fold, paint=paint, tint=True), (0.0, 0.020, 0.085, rgb(0xb5555a)), (7.7, rgb(0x55504f), (0.098, 0.0195, 0.243, 0.0040), rgb(0xd0702a)))


def post():
    """x and y round it, z up; its foot 2 m under the water's face, which is at 0; its head at 1.4 m."""
    rnd = np.random.default_rng(7); m = 14; V, C, F = [], [], []; wood, wet, iron, lime = rgb(0xa39c90), rgb(0x4d5a42), rgb(0x6e574a), rgb(0xdedbd2)
    Z = [(-2.0, 1.04), (-0.05, 1.04), (0.12, 1.03), (0.42, 1.0), (1.02, 1.0), (1.021, 1.07), (1.10, 1.07), (1.101, 1.0), (1.22, 1.0), (1.34, 0.99), (1.40, 0.90)]; edge = rnd.uniform(0.955, 1.045, m)
    for i, (z, k) in enumerate(Z):
        for j in range(m):
            a = 2 * math.pi * j / m; r = 0.17 * k * (1 if i in (5, 6) else edge[j]); V.append((r * math.cos(a), r * math.sin(a), z + (rnd.uniform(-0.025, 0.02) if i >= 8 else 0)))
            q = iron * rnd.uniform(0.8, 1.2) if i in (5, 6) else (wet if z < 0.2 else wet * 0.45 + wood * 0.55 if z < 0.5 else wood) * rnd.uniform(0.74, 1.12)
            if z > 1.05 and (z > 1.36 or j in (2, 3, 8, 11)):                              # (what the gulls leave: white over its head and in streaks down it)
                q = q * 0.35 + lime * 0.65
            C.append(q)
    for i in range(len(Z) - 1):
        for j in range(m):
            a, b = i * m + j, i * m + (j + 1) % m; F += [[a, b, b + m], [a, b + m, a + m]]
    c = len(V); V.append((0, 0, 1.375)); C.append(wood * 0.3 + lime * 0.7); o = (len(Z) - 1) * m; F += [[o + j, o + (j + 1) % m, c] for j in range(m)]
    V = np.array(V); return V, V.copy(), F, np.array(C), np.zeros(len(V)), np.zeros(len(V)), np.zeros(len(V), int), 0


def normals(v, F, closed):
    """closed: how many corners belong to the body, whose faces know their outside; the others are sheets, lit from above."""
    N = np.zeros_like(v)
    for q in F:
        n = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
        for p in q:
            N[p] += n
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-15
    return N


def shade(v, N, F, rays=48, reach=0.12):
    """How open the sky is over a corner."""
    tree = BVHTree.FromPolygons([Vector(p) for p in v], F, all_triangles=True); rnd = np.random.default_rng(1); d = rnd.normal(size=(rays * 2, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; S = np.ones(len(v))
    for i, p in enumerate(v):
        w = d @ N[i]; on = w > 0.05; hit = 0.0
        for q, k in zip(d[on], w[on]):
            if tree.ray_cast(Vector(p + N[i] * 0.004 + q * 0.003), Vector(q), reach)[0] is not None:
                hit += k
        S[i] = 1 - hit / max(w[on].sum(), 1e-6)
    return S


def outward(v, F, n):
    """The body's faces turned to the outside."""
    out = []
    for q in F:
        if max(q) < n:
            i = min(q) // RING; mid = v[i * RING:(i + 2) * RING].mean(axis=0); nn = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
            if np.dot(nn, v[list(q)].mean(axis=0) - mid) < 0:
                q = [q[0], q[2], q[1]]
        out.append(q)
    return out


def main():
    os.makedirs(OUT, exist_ok=True); units = [('gull', gull), ('crow', crow), ('pigeon', pigeon), ('post', post)]; data = bytearray(struct.pack('<I', len(units))); made = {}
    for name, make in units:
        v, g, F, c, H, W, T, nb = make(); F = outward(v, F, nb); N, M = normals(v, F, nb), normals(g, F, nb)
        for i in range(nb, len(v)):                                                       # (a laid wing is lit as the back it lies on, a wing that is out from above)
            if W[i]:
                a = v[i] - np.array([v[i][0], 0, v[i][2] - 0.02]); N[i] = np.array([0, a[1], abs(a[1]) * 0.6 + 0.02]); N[i] /= np.linalg.norm(N[i]); M[i] = np.array([0, 0, 1.0])
        S = shade(v, N, F); low = np.clip(0.5 + 0.5 * N[:, 2], 0, 1); c = enc(lin(np.clip(c, 0, 1)) * ((0.45 + 0.55 * S) * (0.72 + 0.28 * low))[:, None]); nm = name.encode()
        data += struct.pack('<B', len(nm)) + nm + struct.pack('<II', len(v), len(F) * 3); s8 = lambda n: [max(-127, min(127, int(round(127 * x)))) for x in (n[0], n[2], -n[1])]
        for i in range(len(v)):
            k = STEP if name != 'post' else STEP / 2
            data += struct.pack('<hhhh hhhh bbbb bbbb BBBB', round(v[i][0] * k), round(v[i][2] * k), round(-v[i][1] * k), round(H[i] * 32767), round(g[i][0] * k), round(g[i][2] * k), round(-g[i][1] * k), round(-W[i] * 32767), *s8(N[i]), 0, *s8(M[i]), 0, *(max(0, min(255, int(round(255 * float(x))))) for x in c[i]), 255 if T[i] else 0)
        data += struct.pack(f'<{len(F) * 3}H', *[i for t in F for i in t]); made[name] = (v, g, F, c)
        print(f'{name:7s} {len(F):4d} triangles, {len(v):4d} corners, stands {(np.ptp(v, axis=0) * 100).round(1)} cm, flies {(np.ptp(g, axis=0) * 100).round(1)} cm')
    open(os.path.join(OUT, 'birds.bin'), 'wb').write(data); print('birds.bin', len(data) // 1024, 'KB')
    if LOOK:
        look(made)


def look(made):
    """A picture of them, standing and flying, in Cycles: for the eye only."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.view_settings.view_transform = 'Standard'
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'col'; m.node_tree.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8; x = 0
    for name, (v, g, F, c) in made.items():
        if name == 'post':
            continue
        for p, turn, up in ((v, 0.5, 0), (v, 2.6, 0), (g, 0.6, 0.25), (g, 1.57, 0.25)):
            s = 1 if name != 'pigeon' else 1.6; cz, sz = math.cos(turn), math.sin(turn); q3 = p @ np.array([[cz, sz, 0], [-sz, cz, 0], [0, 0, 1]]) * s; w = np.ptp(q3[:, 0])
            me = bpy.data.meshes.new(name); me.from_pydata((q3 - (q3[:, 0].min() - x, 0, -up)).tolist(), [], F); q = np.ones((len(v), 4), np.float32); q[:, :3] = lin(c); me.attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', q.ravel())
            me.materials.append(m); me.shade_smooth(); sc.collection.objects.link(bpy.data.objects.new(name, me)); x += w + 0.08
    g = bpy.data.meshes.new('g'); g.from_pydata([(-5, -5, 0), (19, -5, 0), (19, 9, 0), (-5, 9, 0)], [], [(0, 1, 2, 3)]); gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.2, 0.2, 0.2, 1); g.materials.append(gm); sc.collection.objects.link(bpy.data.objects.new('g', g))
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 3; l.angle = 0.1; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (math.radians(45), 0, math.radians(25)); sc.collection.objects.link(lo); W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.55, 0.6, 1)
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = x + 0.1; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); d = Vector((0, -1, 0.42)); co.location = Vector((x / 2, 0, 0.25)) + d * 6; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = 1900, 250; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(LOOK, 'birds.png'); bpy.ops.render.render(write_still=True)


main()
