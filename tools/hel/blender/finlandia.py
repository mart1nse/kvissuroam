"""Finlandia Hall (Alvar Aalto, 1971 and 1975): a long house of white marble by Töölö Bay, the great auditorium rising over its roof as a fan, the congress wing with its
scalloped side. The roofs' heights off the laser scan, the outline off the map, the windows off photographs.
    <Blender python> tools/hel/blender/finlandia.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import LineString, Polygon  # noqa: E402
from hel import Kit, M, Site, dim  # noqa: E402
from shapes import flat  # noqa: E402

O = (-640.0, 9205.0); S = Site('finlandia', O, 4.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 0.0, f); F = T.small(); W = lambda x, z: (x - O[0], z - O[1]); G = M.ground
S.house(168, -640, 9200, hide=True, r=130, reach=145)
MARBLE, DARK, ROOF, COPPER, BLACK, GLASS = 0xf3f2ee, 0x4c565e, 0xbdbdb8, 0x6b6768, 0x3a393c, 0x55636d
ca, sa = math.cos(math.radians(75.5)), math.sin(math.radians(75.5)); C = (-603.7, 9246.0); uv = lambda x, z: ((x - C[0]) * ca + (z - C[1]) * sa, -(x - C[0]) * sa + (z - C[1]) * ca); xz = lambda u, v: (C[0] + u * ca - v * sa, C[1] + u * sa + v * ca)
MAIN = [(-688.4, 9166.1), (-659.6, 9132.1), (-656.3, 9134.9), (-636.7, 9112.0), (-626.3, 9152.1), (-621.6, 9170.5), (-603.9, 9239.5), (-602.5, 9246.0), xz(1.0, 18.5), xz(-20, 25.0), xz(-32, 33.5), xz(-46, 45.0)]
WING = [(-602.5, 9246.0), (-597.9, 9261.8), (-594.0, 9266.9), (-591.0, 9278.0), (-592.7, 9278.5), (-587.7, 9297.9), (-586.7, 9305.3), (-614.6, 9302.9), (-614.3, 9297.6), (-615.1, 9295.4), (-614.2, 9292.4), (-615.4, 9289.1), (-618.0, 9287.4), (-617.1, 9283.6), (-618.1, 9281.6), (-616.8, 9278.8), (-617.9, 9276.2), (-620.1, 9275.2), (-617.3, 9272.1), (-616.2, 9269.7), (-617.2, 9266.9), (-619.4, 9265.8), (-618.2, 9261.0), (-623.6, 9250.6), xz(1.0, 18.5)]


def ways(P):
    """The outline's edges, each with the way out of the house."""
    A = Polygon(P); s = 1 if A.exterior.is_ccw else -1
    for a, b in zip(P, P[1:] + P[:1]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L > 0.05: yield a, b, L, (s * (b[1] - a[1]) / L, -s * (b[0] - a[0]) / L)


slab = lambda P, y, col, part='plaster', cell=8.0, h=None: flat(T, P, y, col, part, cell, h, W)


def side(a, b, o, L, bands, top, every=4.0):
    """A wall of slabs of marble from a to b: bands [(y0, y1, part, colour, out)...] bottom up; a band called 'win' is a row of tall narrow windows between fins."""
    n = max(1, round(L / every)); P = lambda t, w=0.0: W(a[0] + (b[0] - a[0]) * t + o[0] * w, a[1] + (b[1] - a[1]) * t + o[1] * w); q = lambda y, t: y(t) if callable(y) else y
    for i in range(n):
        s, t = i / n, (i + 1) / n
        for y0, y1, kind, col, w in bands:
            Y = lambda y, e: q(y, e); part = 'glass' if kind in ('win', 'glass') else 'plaster'; c = dim(col, 0.975 + 0.04 * ((i * 5 + int(q(y0, s) * 3)) % 4) / 3)
            T.face(part, [(*P(s, w), Y(y0, s)), (*P(t, w), Y(y0, t)), (*P(t, w), Y(y1, t)), (*P(s, w), Y(y1, s))], c, (*o, 0))
            if kind == 'win':
                m = max(1, round(L / n / 1.05))
                for e in range(m): r = s + (t - s) * (e + 0.5) / m; h = 0.42 / L; k.face('plaster', [(*P(r - h, 0), Y(y0, r)), (*P(r + h, 0), Y(y0, r)), (*P(r + h, 0), Y(y1, r)), (*P(r - h, 0), Y(y1, r))], MARBLE, (*o, 0)) if e % 2 == 0 else [F.bar('plaster', (*P(r + g * h, w), Y(y0, r)), (*P(r + g * h, w), Y(y1, r)), 0.06, 0.1, MARBLE, 'az') for g in (-1, 1)]
            if kind == 'glass':
                for e in range(3): r = s + (t - s) * e / 3; F.bar('paint', (*P(r, w + 0.04), Y(y0, r)), (*P(r, w + 0.04), Y(y1, r)), 0.08, 0.1, BLACK, 'az')
        for (y0, y1, _, _, w), (y2, _, _, _, w2) in zip(bands, bands[1:]):
            if abs(w - w2) > 0.05: lo, hi = min(w, w2), max(w, w2); T.face('plaster', [(*P(s, lo), q(y2, s)), (*P(t, lo), q(y2, t)), (*P(t, hi), q(y2, t)), (*P(s, hi), q(y2, s))], dim(MARBLE, 0.8 if w2 > w else 1.0), (0, 0, -1 if w2 > w else 1))
    T.bar('plaster', (*P(0, 0.05), q(top, 0) + 0.12), (*P(1, 0.05), q(top, 1) + 0.12), 0.5, 0.26, MARBLE)


cut = lambda P, u0, u1: Polygon(P).buffer(0).intersection(Polygon([xz(u0, -40), xz(u1, -40), xz(u1, 90), xz(u0, 90)]))
hi = 19.0; lo = 17.0; STEP = -52.5
roof = lambda x, z: hi if uv(x, z)[0] < STEP else lo
# the long house: to the bay a dark open floor behind pillars, a row of windows, marble over it; to the park glass under a canopy
for a, b, L, o in ways(MAIN):
    if uv(*a)[0] > 0 and uv(*b)[0] > 0 or (abs(uv(*a)[0]) < 3 and abs(uv(*b)[0]) < 3): continue
    ln = LineString([a, b]); parts_ = [ln]; ua, ub = uv(*a)[0], uv(*b)[0]
    if min(ua, ub) < STEP - 0.5 and max(ua, ub) > STEP + 0.5: t = (STEP - ua) / (ub - ua); m = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); segs = [(a, m), (m, b)]
    else: segs = [(a, b)]
    for p, q in segs:
        l = math.hypot(q[0] - p[0], q[1] - p[1]); top = hi if (uv(*p)[0] + uv(*q)[0]) / 2 < STEP else lo; g = min(G(p[0] + o[0], p[1] + o[1]), G(q[0] + o[0], q[1] + o[1])) - 0.5; east = o[0] > 0.8
        if east:
            side(p, q, o, l, [(g, 6.4, 'plaster', 0x5e5a58, -2.6), (6.4, 8.6, 'plaster', MARBLE, 0), (8.6, 11.8, 'win', DARK, -0.45), (11.8, 13.2, 'plaster', MARBLE, 0), (13.2, 14.6, 'win', DARK, -0.35), (14.6, top, 'plaster', MARBLE, 0)], top); n = round(l / 5.4)
            for i in range(n + 1): t = min(max(i / n, 0.4 / l), 1 - 0.4 / l); x, z = W(p[0] + (q[0] - p[0]) * t - o[0] * 0.45, p[1] + (q[1] - p[1]) * t - o[1] * 0.45); T.lathe('plaster', x, z, [(0.32, g), (0.32, 6.4)], 0x8d8983, 8, False)
        elif o[0] < -0.2 and l > 9: side(p, q, o, l, [(g, 6.9, 'plaster', 0x6b6661, 0), (6.9, 9.6, 'glass', GLASS, -0.3), (9.6, 11.4, 'plaster', MARBLE, 0), (11.4, 13.6, 'win', DARK, -0.4), (13.6, top, 'plaster', MARBLE, 0)], top)
        else: side(p, q, o, l, [(g, 9.0, 'plaster', MARBLE, 0), (9.0, 11.0, 'win', DARK, -0.4), (11.0, top, 'plaster', MARBLE, 0)], top)
for g_, y in ((cut(MAIN, -200, STEP), hi), (cut(MAIN, STEP, 40), lo)): [slab(list(q.exterior.coords)[:-1], y, ROOF) for q in getattr(g_, 'geoms', [g_])]
e = [p for p in cut(MAIN, STEP - 0.02, STEP + 0.02).exterior.coords]; vs = [uv(*p)[1] for p in e]; side(xz(STEP, min(vs)), xz(STEP, max(vs)), (ca, sa), max(vs) - min(vs), [(lo, hi, 'plaster', MARBLE, 0)], hi)


def crown(P, y, h0, ribs=3.0, col=COPPER, band=None):
    """A hall over the roofs: walls of marble folded like organ pipes from h0 up to its sloping copper roof."""
    for a, b, L, o in ways(P):
        n = max(1, round(L / ribs))
        for i in range(n):
            s, t = i / n, (i + 1) / n; w = 0.5 if i % 2 else 0.0; Q = lambda t_, w_: (a[0] + (b[0] - a[0]) * t_ + o[0] * w_, a[1] + (b[1] - a[1]) * t_ + o[1] * w_); p, q = Q(s, w), Q(t, w); up = 0.9 if i % 2 else 0.35; ys, yt = y(*Q(s, 0)) + up, y(*Q(t, 0)) + up; m = max(1, round((min(ys, yt) - h0) / 7))
            for j in range(m): r0, r1 = j / m, (j + 1) / m; T.face('plaster', [(*W(*p), h0 + (ys - h0) * r0), (*W(*q), h0 + (yt - h0) * r0), (*W(*q), h0 + (yt - h0) * r1), (*W(*p), h0 + (ys - h0) * r1)], dim(MARBLE, 0.975 + 0.035 * ((i + j) % 3) / 2), (*o, 0))
            for t_, sg, yy in ((s, -1, ys), (t, 1, yt)):
                if i % 2: p0, p1 = Q(t_, 0), Q(t_, 0.5); T.face('plaster', [(*W(*p0), h0), (*W(*p1), h0), (*W(*p1), yy), (*W(*p0), yy)], dim(MARBLE, 0.95), ((b[0] - a[0]) / L * sg, (b[1] - a[1]) / L * sg, 0))
            c, d = Q(s, -0.45), Q(t, -0.45); T.face('plaster', [(*W(*p), ys), (*W(*q), yt), (*W(*d), yt), (*W(*c), ys)], MARBLE, (0, 0, 1)); T.face('plaster', [(*W(*c), y(*c) - 0.2), (*W(*d), y(*d) - 0.2), (*W(*d), yt), (*W(*c), ys)], dim(MARBLE, 0.92), (-o[0], -o[1], 0))
    slab(P, 0, col, h=y, cell=6.0)


fan = lambda x, z: 34.9 - 0.37 * (uv(x, z)[1] - 12) - 0.12 * (uv(x, z)[0] + 100)
crown([(-680.0, 9163.5), (-652.9, 9129.6), (-640.0, 9140.4), (-636.0, 9157.3), (-638.5, 9171.2), (-670.8, 9178.8)], fan, hi)
crown([(-659.4, 9209.6), (-652.3, 9203.4), (-642.1, 9202.8), (-639.0, 9211.2), (-640.0, 9219.5), (-647.6, 9224.4), (-655.4, 9217.3)], lambda x, z: 20.1, lo, 2.4)
for u, v, w, d, h in ((-122, 30, 5, 3, 1.6), (-66, 14, 8, 4, 1.8), (-66, 34, 6, 5, 1.4), (-18, 9, 9, 4, 1.7)): p = W(*xz(u, v)); t = T.turn(p, 75.5); t.box('plaster', -w / 2, w / 2, -d / 2, d / 2, hi if u < STEP else lo, (hi if u < STEP else lo) + h, 0xd6d5d0)
# the congress wing: its roof rises to the park, its side there in scallops between the trees
wr = lambda x, z: 19.5 + 0.115 * max(0.0, uv(x, z)[1])
for a, b, L, o in ways(WING):
    if min(uv(*a)[0], uv(*b)[0]) < 3.0 and abs(uv(*a)[0] - uv(*b)[0]) < 5 and abs(uv(*a)[1] - uv(*b)[1]) > 6: continue
    top = (lambda a, b: lambda t: wr(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))(a, b); g = min(G(a[0] + o[0], a[1] + o[1]), G(b[0] + o[0], b[1] + o[1])) - 0.6; east = o[0] > 0.5
    if east and L > 3: side(a, b, o, L, [(g, 8.6, 'plaster', 0x8b867f, 0), (8.6, 11.6, 'glass', GLASS, -0.3), (11.6, 13.6, 'plaster', MARBLE, 0), (13.6, 15.8, 'win', DARK, -0.4), (15.8, top, 'plaster', MARBLE, 0)], top)
    elif L > 2.4 and not east: side(a, b, o, L, [(g, 10.0, 'plaster', dim(MARBLE, 0.97), 0), (10.0, 12.6, 'win', DARK, -0.4), (12.6, top, 'plaster', MARBLE, 0)], top, 3.0)
    else: side(a, b, o, L, [(g, top, 'plaster', MARBLE, 0)], top)
slab(WING, 0, ROOF, h=wr); a, b = xz(1.0, -1.2), xz(1.0, 18.5); side(a, b, (-ca, -sa), 19.7, [(lo, lambda t: wr(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), 'plaster', MARBLE, 0)], lambda t: wr(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
# the canopy along the park's side over the doors, black, on thin posts; the ledge along the bay
CAN = [(-693.3, 9168.7), (-688.4, 9166.1), (-685.9, 9170.5), (-678.1, 9185.6), (-667.5, 9204.7), (-656.9, 9223.7), (-641.2, 9224.8), (-630.2, 9237.0), (-637.0, 9240.5), (-642.8, 9230.2), (-655.2, 9236.9)]; y = 10.4
slab(CAN, y + 0.55, 0x7d7a78); [T.face('paint', [(*W(*a), y), (*W(*b), y), (*W(*b), y + 0.55), (*W(*a), y + 0.55)], BLACK, (*o, 0)) for a, b, L, o in ways(CAN)]
from shapely.ops import triangulate  # noqa: E402
[T.face('plaster', [(*W(*p), y) for p in list(t.exterior.coords)[:-1]], 0xd8d6d0, (0, 0, -1)) for t in triangulate(Polygon(CAN)) if Polygon(CAN).contains(t.representative_point())]
a, b = (-692.0, 9169.6), (-655.4, 9235.4)
for i in range(13): p = W(a[0] + (b[0] - a[0]) * i / 12, a[1] + (b[1] - a[1]) * i / 12); g = G(O[0] + p[0], O[1] + p[1]); T.lathe('paint', *p, [(0.1, g - 0.3), (0.1, y)], BLACK, 6, False); S.post(O[0] + p[0], O[1] + p[1], 0.12, y)
ring = [(-688.4, 9166.1), (-659.6, 9132.1), (-656.3, 9134.9), (-636.7, 9112.0), (-621.6, 9170.5), (-603.9, 9239.5), (-597.9, 9261.8), (-586.7, 9305.3), (-614.6, 9302.9), (-617.5, 9284), (-619.4, 9265.8), (-623.6, 9250.6), xz(-20, 25.0), xz(-32, 33.5), xz(-46, 45.0)]
S.wall(*ring, ring[0], top=17.0, both=True); S.clear(*[(p[0] + (p[0] + 640) * 0.015, p[1] + (p[1] - 9205) * 0.015) for p in ring]); S.clear(*CAN)
k.shade(3.0, 24, 0.7); f.shade(0.5, 8, 0.4)
S.save({'main': k, 'fine': f})
