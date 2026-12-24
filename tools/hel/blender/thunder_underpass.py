"""Under Itäväylä at Kalasatama, on the driver's right as the Helsinki Thunder lap comes out from under the bridge (24 Dec 2026): what street photographs of 2024
and 2025 and the city's 5 cm air photo of 2026 show there. One place, `thunderpass`:

 - the wall of yellow punched steel along the bridge's whole width, 37 m: a wide-holed band on top that stands out over three bays set back in it, two flared
   blocks between them, bicycle parking behind doors in the bays;
 - the slope of round field stones at its south end, up beside the grass bank, and the bridge's own pale edge over it;
 - the bridge from below: beams across the road to a row of round steel pillars, pale concrete between them, pipes, a cable ladder, square lamps, and past the
   pillars over the trams a smooth ceiling with points of light;
 - Kalasatama's metro entrance beside it: two towers of dark brick and green glass with the stairs in them, concrete frames and a fat round pillar between, the
   station's red and white signs over the doors.

Measured in a frame along the road: s metres on from station 1060 towards the station, t metres out from the course's edge, y N2000. The ground before the
wall is tools/hel/thunder/foot.py's. Nothing a car can reach from the course changes; the pillars stop one that has left it.

  /home/user/venv/bin/python tools/hel/blender/thunder_underpass.py
"""
import math

from shapely.geometry import LineString

from blocks import HOLD, Block, Fr, Kit, M, Polygon, Site, dim, finish, mixed, parts
from thunder_things import DECKS, facing, off, rubble, sides, strip

YELLOW, SEAM, BRICK = 0xffdb26, 0xf6c418, 0x86695c
S = Site('thunderpass', (1806.0, 8010.0), 4.0); k, f = Kit(S.y0), Kit(S.y0, seed=5)
F = Fr(S, (1809.6, 8015.2), (0.293, -0.956), (-0.956, -0.293)); P = F.P; ROAD = F.way(0, -1); NORTH, SOUTH = F.way(1, 0), F.way(-1, 0)
g = lambda s, t: M.ground(*F.xz(s, t))
WALL, BAND, FOOT, TOP, BRIM = 5.3, 3.95, 3.45, 10.5, 9.2         # (t of the bays' back, of the band and of a block's foot; the wall's top, the band's lower edge)
SOFFIT, DEEP = 11.33, 0.86                                         # (the bridge's slab from below, and how far its beams hang)


def bright(fn, hold=0.3):
    """What fn makes keeps more of its colour than the houses do: the wall is as yellow as a post box."""
    parts.hold(hold)
    try: fn()
    finally: parts.hold(HOLD)


# ---- the yellow wall
def sheet(a, b, way, wide=False, y0=None, y1=None, col=YELLOW):
    """A piece of punched steel from a to b, each (s, t at its foot, t at its top), a panel every 1.25 m; wide: the band's holes."""
    l = math.hypot((b[0] - a[0]), (b[1] - a[1])); n = max(1, round(l / 2.5)); foot = lambda s, t: g(s, t) - 0.12 if y0 is None else y0; top = BRIM if y1 is None else y1; m = max(1, round(l / 1.25))
    lerp = lambda u: tuple(p + (q - p) * u for p, q in zip(a, b))
    lo, hi = (1.92, 2.56) if wide else (0.0, 1.92)
    for i in range(n):
        p, q = lerp(i / n), lerp((i + 1) / n); yp, yq = foot(p[0], p[1]), foot(q[0], q[1]); rows = 1 if wide else 3
        for j in range(rows):
            c, d = j / rows, (j + 1) / rows; at = lambda e, y, w: P(e[0], e[1] + (e[2] - e[1]) * w, y + (top - y) * w)
            k.face('punched', [at(p, yp, c), at(q, yq, c), at(q, yq, d), at(p, yp, d)], dim(col, 1.0 if wide else 0.92 + 0.08 * d), way, uv=[(l * i / n, lo + (hi - lo) * c), (l * (i + 1) / n, lo + (hi - lo) * c), (l * (i + 1) / n, lo + (hi - lo) * d), (l * i / n, lo + (hi - lo) * d)])
    o = tuple(x * 0.02 for x in way)
    for i in range(m + 1):
        p = lerp(i / m); y = foot(p[0], p[1]); A, B = P(p[0], p[1], y), P(p[0], p[2], top); f.bar('paint', tuple(x + w for x, w in zip(A, o)), tuple(x + w for x, w in zip(B, o)), 0.055, 0.055, SEAM, skip='az')
    if not wide:
        w = (2.15 - 0) / (BRIM - 4.7); y = g(a[0], a[1]) + 2.15; f.bar('paint', *[tuple(x + 0.01 * v for x, v in zip(P(e[0], e[1] + (e[2] - e[1]) * w, y), way)) for e in (a, b)], 0.03, 0.03, dim(YELLOW, 0.5), skip='az')


def wall():
    s0, s1 = -26.0, 10.4; blocks = ((-17.0, -13.2), (-4.4, -0.8)); bays = ((s0, -17.0), (-13.2, -4.4), (-0.8, s1))
    sheet((s0, BAND, BAND), (s1, BAND, BAND), ROAD, True, BRIM, TOP)
    for a, b in bays:
        sheet((a, WALL, WALL), (b, WALL, WALL), ROAD); n = round((b - a) / 2.5)
        for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; k.face('punched', [P(p, BAND, BRIM), P(q, BAND, BRIM), P(q, WALL, BRIM), P(p, WALL, BRIM)], dim(YELLOW, 0.9), (0, 0, -1), uv=[(p, 1.92), (q, 1.92), (q, 2.56), (p, 2.56)])
    for a, b in blocks:
        sheet((a, FOOT, BAND), (b, FOOT, BAND), ROAD)
        for s, way in ((a, SOUTH), (b, NORTH)): sheet((s, FOOT, BAND), (s, WALL, WALL), way)
        k.face('concrete', [P(a, FOOT + 0.12, g(a, FOOT) - 0.2), P(b, FOOT + 0.12, g(b, FOOT) - 0.2), P(b, FOOT + 0.12, g(b, FOOT)), P(a, FOOT + 0.12, g(a, FOOT))], 0x4a4a4c, ROAD)
    # its south end goes back into the bank, its foot on the stones
    T = [WALL + 0.9 * i for i in range(11)]; low = lambda t: min(TOP, max(g(s0, t), g(s0 - 0.6, t)) - 0.15)
    for t0, t1 in zip(T, T[1:]):
        a, b = low(t0), low(t1)
        if min(a, b) >= TOP - 0.05: break
        v = lambda y: (y - 4.7) / (TOP - 4.7) * 1.92; k.face('punched', [P(s0, t0, a), P(s0, t1, b), P(s0, t1, TOP), P(s0, t0, TOP)], YELLOW, SOUTH, uv=[(t0, v(a)), (t1, v(b)), (t1, v(TOP)), (t0, v(TOP))])
    sheet((s0, BAND, BAND), (s0, WALL, WALL), SOUTH, True, BRIM, TOP); sheet((s1, BAND, BAND), (s1, WALL + 1.6, WALL + 1.6), NORTH, True, BRIM, TOP); sheet((s1, WALL, WALL), (s1, WALL + 1.6, WALL + 1.6), NORTH)
    for a, b in zip(range(-26, 10, 4), range(-22, 14, 4)): b = min(b, s1); k.face('concrete', [P(a, BAND, TOP), P(b, BAND, TOP), P(b, WALL + 3, TOP), P(a, WALL + 3, TOP)], 0x8f8a82, (0, 0, 1)); k.face('concrete', [P(a, WALL + 0.4, TOP), P(b, WALL + 0.4, TOP), P(b, WALL + 0.4, SOFFIT + 0.7), P(a, WALL + 0.4, SOFFIT + 0.7)], 0x9d988f, ROAD)


def pictogram(s, t, y, size):
    """A bicycle drawn on a door."""
    Q = lambda a, b: P(s + a * size, t - 0.03, y + b * size); bar = lambda a, b, w=0.05: f.bar('paint', Q(*a), Q(*b), w * size, w * size, 0x22242a, skip='az')
    for c in (-0.36, 0.36):
        R = [(c + 0.24 * math.cos(i * math.pi / 7), 0.24 + 0.24 * math.sin(i * math.pi / 7)) for i in range(15)]; [bar(a, b, 0.045) for a, b in zip(R, R[1:])]
    for a, b in (((-0.36, 0.24), (-0.16, 0.6)), ((-0.16, 0.6), (0.22, 0.6)), ((0.22, 0.6), (0.0, 0.24)), ((0.0, 0.24), (-0.36, 0.24)), ((0.0, 0.24), (-0.2, 0.7)), ((0.36, 0.24), (0.2, 0.74)), ((0.2, 0.74), (0.32, 0.78)), ((-0.28, 0.7), (-0.12, 0.7))): bar(a, b)


def doors():
    for a, w in ((-18.8, 1.55), (-0.75, 1.55)):
        y = g(a, WALL); t = WALL - 0.05; q = lambda s0, s1, y0, y1, c, d=0.0, part='paint', K=k: K.face(part, [P(s0, t - d, y0), P(s1, t - d, y0), P(s1, t - d, y1), P(s0, t - d, y1)], c, ROAD)
        q(a - 0.06, a + w + 0.06, y - 0.05, y + 2.36, 0x2b2c30); q(a, a + w, y, y + 2.3, dim(YELLOW, 0.93), 0.02); facing(S, k, F.xz(a + 0.42, t), ROAD, 1).sign(0.5, y + 1.62, 'P', 0.5, 0x22242a, depth=0.02, o=0.03); pictogram(a + w * 0.55, t, y + 0.22, 1.1)
        b = a - 1.1 if a < -5 else a + 2.4; q(b, b + 0.62, y + 0.55, y + 1.85, 0xeeeae0, 0.03, 'metal'); [q(b + 0.08, b + 0.54 - 0.12 * (i % 3), y + 1.62 - i * 0.14, y + 1.67 - i * 0.14, 0x7d868f, 0.045, 'metal', f) for i in range(7)]; q(b + 0.08, b + 0.54, y + 1.7, y + 1.8, 0x3f74b5, 0.045, 'metal', f)
    y = g(-14.6, FOOT) + 1.0                                       # (a small blue sign and a poster of the game's own)
    for s, w, h, c in ((-16.6, 0.3, 0.42, 0x2f62b0), (-14.3, 0.5, 0.72, 0x2a2540)): u = (y - g(s, FOOT)) / (BRIM - g(s, FOOT)); t = FOOT + (BAND - FOOT) * u - 0.03; k.face('paint', [P(s, t, y), P(s + w, t, y), P(s + w, t + 0.05, y + h), P(s, t + 0.05, y + h)], c, ROAD)
    k.lathe('paint', *S.uv(F.xz(-14.05, FOOT + 0.02)), [(0.0, y + 0.24), (0.17, y + 0.3), (0.2, y + 0.42), (0.17, y + 0.54), (0, y + 0.6)], 0xb9a7d8, 10)
    for s, t in ((3.2, WALL - 0.5), (-27.6, 3.0)):                  # (bins)
        c = S.uv(F.xz(s, t)); y = g(s, t); k.lathe('metal', *c, [(0.26, y - 0.05), (0.27, y + 0.85), (0.29, y + 0.88), (0.2, y + 0.98), (0.0, y + 1.0)], 0x3a3f45, 10)
    # a poster column of light by the kerb, the race's own on it
    s, t = 6.4, 2.5; off(*F.xz(s, t), 1.1); y = g(s, t); c = [(s - 0.1, t - 0.52), (s + 0.1, t - 0.52), (s + 0.1, t + 0.52), (s - 0.1, t + 0.52)]
    for (a, b), (d, e), w in zip(c, c[1:] + c[:1], ((0, -1), (1, 0), (0, 1), (-1, 0))): k.face('metal', [P(a, b, y - 0.1), P(d, e, y - 0.1), P(d, e, y + 2.5), P(a, b, y + 2.5)], 0x1f2126, F.way(*w))
    k.face('metal', [P(*p, y + 2.5) for p in c], 0x1f2126, (0, 0, 1))
    for o, w in ((-0.115, SOUTH), (0.115, NORTH)):
        k.face('lamp', [P(s + o, t - 0.43, y + 0.62), P(s + o, t + 0.43, y + 0.62), P(s + o, t + 0.43, y + 2.38), P(s + o, t - 0.43, y + 2.38)], lambda u, v, h: mixed(0xe86a5c, 0x3a3f9a, min(1, max(0, (h - y - 0.62) / 1.76))), w, lit=True)
        W = facing(S, k, F.xz(s + o, t), w, 1); W.sign(0.5, y + 1.95, 'HELSINKI', 0.15, 0xf6f0e4, depth=0.01, o=0.012); W.sign(0.5, y + 1.72, 'THUNDER', 0.16, 0xffd24a, depth=0.01, o=0.012); W.sign(0.5, y + 0.8, '1997', 0.22, 0xf6f0e4, depth=0.01, o=0.012)
    S.post(*F.xz(s, t), 0.4, y + 2.5)


# ---- the stones at its south end
def stones():
    rubble(k, f, S, [F.xz(s, t) for s, t in ((-25.9, 4.6), (-29.2, 4.6), (-29.2, 15.3), (-25.9, 15.3))], 0.8)


# ---- the bridge from below
def bridge():
    ROWS = [5.9, 0.5, -4.0, -8.0, -11.0, -13.0]; beam, pale = 0xe2d8c6, 0xf6ecda; E = [-25.2 + 3.0 * i for i in range(12)] + [10.1]
    w, low = 0.2, SOFFIT - DEEP
    for n, s in enumerate(E):
        for a, b in zip(ROWS, ROWS[1:]):
            for e, way in ((-w, SOUTH), (w, NORTH)): k.face('concrete', [P(s + e, a, low), P(s + e, b, low), P(s + e, b, SOFFIT), P(s + e, a, SOFFIT)], beam, way)
            k.face('concrete', [P(s - w, a, low), P(s + w, a, low), P(s + w, b, low), P(s - w, b, low)], beam, (0, 0, -1))
            if n < len(E) - 1:
                u = E[n + 1]; k.face('concrete', [P(s + w, a, SOFFIT - 0.02), P(u - w, a, SOFFIT - 0.02), P(u - w, b, SOFFIT - 0.02), P(s + w, b, SOFFIT - 0.02)], pale, (0, 0, -1))
    # along the pillars a deep beam, and past it over the trams a smooth ceiling with points of light in it
    s0, s1, y = -25.4, 10.3, 9.86; M_ = [s0 + (s1 - s0) * i / 9 for i in range(10)]; C = [(-13.9, 10.2), (-17.0, 11.0), (-27.0, 11.25), (-38.5, 11.3)]
    for a, b in zip(M_, M_[1:]):
        k.face('concrete', [P(a, -12.7, y), P(b, -12.7, y), P(b, -12.7, SOFFIT), P(a, -12.7, SOFFIT)], beam, F.way(0, 1)); k.face('concrete', [P(a, -12.7, y), P(b, -12.7, y), P(b, -13.9, y), P(a, -13.9, y)], beam, (0, 0, -1)); k.face('concrete', [P(a, -13.9, y), P(b, -13.9, y), P(b, -13.9, 10.2), P(a, -13.9, 10.2)], beam, ROAD)
        for (t0, y0), (t1, y1) in zip(C, C[1:]): k.face('panels', [P(a, t0, y0), P(b, t0, y0), P(b, t1, y1), P(a, t1, y1)], 0xb9bbc2, (0, 0, -1), uv=[(a, t0), (b, t0), (b, t1), (a, t1)])
    for s, way in ((s0, SOUTH), (s1, NORTH)):
        k.face('concrete', [P(s, -12.7, y), P(s, -13.9, y), P(s, -13.9, SOFFIT), P(s, -12.7, SOFFIT)], beam, way)
        for (t0, y0), (t1, y1) in zip(C, C[1:]): k.face('metal', [P(s, t0, y0), P(s, t1, y1), P(s, t1, y1 + 0.3), P(s, t0, max(SOFFIT, y0 + 0.3))], 0xc3c9ce, way)
    for i in range(16):
        for j in range(8):
            t = -15.6 - 2.7 * j + 0.5 * (i % 2); s = s0 + 1.2 + 2.2 * i; y0 = next(a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]) for a, b in zip(C, C[1:]) if b[0] <= t) - 0.012; f.face('lamp', [P(s - 0.05, t - 0.05, y0), P(s + 0.05, t - 0.05, y0), P(s + 0.05, t + 0.05, y0), P(s - 0.05, t + 0.05, y0)], 0xfff4dc, (0, 0, -1), lit=True)
    for s in (-20.7, -13.2, 2.2, 7.6):                             # (the row of pillars between the road and the trams, clear of the tram stop)
        x, z = off(*F.xz(s, -13.3), 1.6); y = M.ground(x, z); h = 9.88; k.lathe('metal', *S.uv((x, z)), [(0.95, y - 0.3), (0.95, y + 0.16), (0.5, y + 0.2), (0.5, h - 0.5), (0.62, h)], 0xc6cacd, 14); S.post(x, z, 0.95, y + 0.2); S.post(x, z, 0.5, h)
        for q in (1.1, 3.4): f.lathe('metal', *S.uv((x, z)), [(0.505, y + q), (0.505, y + q + 0.04)], 0x7e868c, 14, cap=False)
    for s, d, c in ((-20.6, 0.17, 0xe0dccf), (-17.7, 0.12, 0xd3cfc4)):
        k.tube('metal', [P(s, 5.7, SOFFIT - 0.42), P(s, -12.7, SOFFIT - 0.42)], d, c, 8)
        for t in range(-11, 6, 4): f.lathe('metal', *S.uv(F.xz(s, t)), [(0.02, SOFFIT - 0.3), (0.02, SOFFIT)], 0x6b7176, 4, cap=False)
    for e in (-0.22, 0.22): k.bar('metal', P(-23.6 + e, 5.7, SOFFIT - 0.4), P(-23.6 + e, -12.7, SOFFIT - 0.4), 0.04, 0.12, 0xb4babd)
    for i in range(36): t = 5.5 - 0.5 * i; f.bar('metal', P(-23.82, t, SOFFIT - 0.42), P(-23.38, t, SOFFIT - 0.42), 0.05, 0.03, 0xb4babd)
    for i, c in enumerate((0x2c2d31, 0xa04a36, 0x2c2d31)): f.bar('paint', P(-23.72 + i * 0.1, 5.7, SOFFIT - 0.37), P(-23.72 + i * 0.1, -12.7, SOFFIT - 0.37), 0.06, 0.05, c)
    for s in (-14.7, -5.7, 3.3):                                     # (square lamps between the beams)
        for t in (2.6, -4.6): lamp(s, t, SOFFIT - 0.45)


def lamp(s, t, y):
    c = [(s - 0.27, t - 0.27), (s + 0.27, t - 0.27), (s + 0.27, t + 0.27), (s - 0.27, t + 0.27)]
    for (a, b), (d, e), w in zip(c, c[1:] + c[:1], ((0, -1), (1, 0), (0, 1), (-1, 0))): k.face('metal', [P(a, b, y), P(d, e, y), P(d, e, y + 0.1), P(a, b, y + 0.1)], 0xd6d8d6, F.way(*w))
    k.face('lamp', [P(s + a * 0.2, t + b * 0.2, y - 0.005) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0xfff0c8, (0, 0, -1), lit=True); k.face('metal', [P(*p, y) for p in c], 0xe2ddd0, (0, 0, -1)); f.lathe('metal', *S.uv(F.xz(s, t)), [(0.02, y + 0.1), (0.02, y + 0.45)], 0x6b7176, 4, cap=False)


def edgebeam():
    """The ramp's outer edge over the road: a pale concrete lip over a deep silver beam."""
    D = next(d for d in DECKS if d.get('n') == 'Itäväylän ramppi'); W = D.get('ws') or [D['hw']] * len(D['pts']); D = [(p[0], p[1], p[2], w) for p, w in zip(D['pts'], W)][:6]; E = max(sides(D, 0.08), key=lambda E: sum(e[1] for e in E))
    strip(k, S, E, -1.55, -0.3, 0xb9c0c5, 'metal'); strip(k, S, E, -0.34, 0.16, 0xd2cec4, 'concrete', o=0.1)
    for a, b in zip(E, E[1:]):
        q = lambda e, o, y: (*S.uv((e[0] + e[3] * o, e[1] + e[4] * o)), e[2] + y); k.face('concrete', [q(a, 0.1, 0.16), q(b, 0.1, 0.16), q(b, -0.25, 0.16), q(a, -0.25, 0.16)], 0xd2cec4, (0, 0, 1)); k.face('metal', [q(a, 0, -1.55), q(b, 0, -1.55), q(b, -0.45, -1.55), q(a, -0.45, -1.55)], 0xa9b0b5, (0, 0, -1)); k.face('concrete', [q(a, 0.1, -0.34), q(b, 0.1, -0.34), q(b, 0, -0.34), q(a, 0, -0.34)], 0x9d988f, (0, 0, -1))


# ---- the metro's west entrance: the map's house 392
def entrance():
    B = Block(S, k, f, 392, 1804, 7990, r=60, simp=0.5); hall = LineString([(1700.0, 7962.8), (1764, 7979.4), (1812, 7991.8), (1858, 8003.7)]).buffer(9.45, cap_style=2)
    base = min(g(12, 4), g(34, 4)) - 0.8
    for name, a, b, t0, t1 in (('south', 11.8, 15.8, 3.25, 17.6), ('north', 30.4, 34.35, 4.15, 18.8)):
        T = Polygon([F.xz(a, t0), F.xz(b, t0), F.xz(b, t1), F.xz(a, t1)]); Up = T.difference(hall); Up = max(getattr(Up, 'geoms', [Up]), key=lambda q: q.area)
        for poly, y0, y1 in ((T, base, 10.45), (Up, 10.45, 17.25)):
            Q = Block(S, k, f, poly=poly, y0=y0, top=y1)
            for w in Q.sides():
                n = w.N[0] * ROAD[0] + w.N[1] * ROAD[1]; e = w.N[0] * NORTH[0] + w.N[1] * NORTH[1]; low = y0 == base
                if n > 0.9 and w.L > 0.8:
                    o = 0.75 if w.L > 3 else 0.3; w.wall('brick', BRICK, [(o, w.L - o, w.g + 0.35 if low else y0, y1)], depth=0.3, frame=0x3b4448, nx=3, ny=5, kind='glass', glass=0x86aaa2, fw=0.09)
                elif e > 0.9 and name == 'north' and w.L > 6:
                    w.wall('brick', BRICK); f0 = (lambda s: s) if w.at(0)[0] > w.at(w.L)[0] else (lambda s: w.L - s)          # (a strip of windows leaning up the wall beside the stairs, s from the street's corner)
                    lean = lambda y: 3.4 + (y - base) * 0.085; a_, b_ = (w.g + 0.6, y1) if low else (y0, y1 - 1.0); c = [(f0(lean(a_)), a_), (f0(lean(a_) + 2.3), a_), (f0(lean(b_) + 2.3), b_), (f0(lean(b_)), b_)]
                    k.face('glass', [w.P(s, 0.04, y) for s, y in c], 0x8fa9a6, w.N); m = 5
                    for i in range(m + 1): y = a_ + (b_ - a_) * i / m; k.bar('metal', w.P(f0(lean(y)), 0.05, y), w.P(f0(lean(y) + 2.3), 0.05, y), 0.07, 0.09, 0x3b4448)
                    for q in (0, 1.15, 2.3): k.bar('metal', w.P(f0(lean(a_) + q), 0.05, a_), w.P(f0(lean(b_) + q), 0.05, b_), 0.07, 0.09, 0x3b4448)
                else: w.wall('brick', BRICK)
            if y1 > 11: Q.roof(0x77716c); Q.coping(0x4a4447, 0.35, 0.08)
    # between them, under the platforms: glass doors, a dark hall over them, the signs
    H = Block(S, k, f, poly=Polygon([F.xz(15.8, 5.45), F.xz(30.4, 5.45), F.xz(30.4, 16.0), F.xz(15.8, 16.0)]), y0=base, top=10.45)
    for w in H.sides():
        if w.N[0] * ROAD[0] + w.N[1] * ROAD[1] < 0.9: continue
        y = w.g; at = lambda s: s - 15.8 if (w.at(0)[0] - F.xz(15.8, 5.45)[0]) ** 2 + (w.at(0)[1] - F.xz(15.8, 5.45)[1]) ** 2 < 1 else 30.4 - s; R = []
        for a, b, y0, y1 in ((16.6, 21.9, y + 0.12, y + 2.75), (24.3, 29.6, y + 0.12, y + 2.75), (16.6, 21.9, y + 4.0, y + 5.4), (24.3, 29.6, y + 4.0, y + 5.4)): R.append((*sorted((at(a), at(b))), y0, y1))
        w.wall('metal', 0x3c4247, R, depth=0.2, frame=0x23272b, nx=4, ny=1, lo=0xb7a58c, hi=0xf2dcb8, cell=1.4)
        for a, b in ((16.4, 22.1), (24.1, 29.8)):
            a, b = sorted((at(a), at(b))); w.box('metal', a, b, 0, 0.5, y + 2.85, y + 3.75, 0xe9ebec, ''); w.box('metal', a, b, 0.5, 0.52, y + 3.3, y + 3.75, 0xd23a30, ''); w.sign((a + b) / 2 - 0.4, y + 3.4, 'M  Kalasatama  Fiskehamnen', 0.24, 0xffffff, depth=0.02, o=0.53)
            for q, c in ((a + 0.12, 0x2458a6), (a + 0.55, 0x2458a6), (b - 0.5, 0x2458a6), (b - 0.95, 0x2458a6)): w.box('metal', q, q + 0.36, 0.5, 0.52, y + 2.92, y + 3.25, c, '')
            for q in (0.2, 0.5, 0.8): s = a + (b - a) * q; k.face('lamp', [w.P(s - 0.09, 0.35, y + 2.84), w.P(s + 0.09, 0.35, y + 2.84), w.P(s + 0.09, 0.5, y + 2.84), w.P(s - 0.09, 0.5, y + 2.84)], 0xfff1d2, (0, 0, -1), lit=True)
    for a, b in ((16.0, 18.0), (28.2, 30.2)):                        # (frames of concrete: two openings one over the other)
        y = g(a, 4.6) - 0.3; put = lambda s0, s1, y0, y1: box3(s0, s1, 4.0, 5.3, y0, y1, 0xb9b3a9)
        put(a, a + 0.42, y, 10.45); put(b - 0.42, b, y, 10.45)
        for y0, y1 in ((y, y + 0.95), (y + 3.7, y + 4.4), (10.45 - 0.7, 10.45)): put(a + 0.42, b - 0.42, y0, y1)
    s, t = 23.1, 4.55; x, z = off(*F.xz(s, t), 2.0); y = g(s, t); k.lathe('concrete', *S.uv((x, z)), [(0.86, y + 2.6), (0.86, 10.5)], 0xaaa49a, 20, cap=False); k.lathe('metal', *S.uv((x, z)), [(0.88, y - 0.2), (0.88, y + 2.6), (0.86, y + 2.62)], 0xb4b2ae, 20, cap=False); S.post(x, z, 0.88, 9.5)
    box3(29.0, 29.5, 3.35, 3.8, g(29, 3.5), g(29, 3.5) + 1.15, 0xe8812e, 'paint')          # (the post's orange box)


def box3(s0, s1, t0, t1, y0, y1, col, part='concrete'):
    c = [(s0, t0), (s1, t0), (s1, t1), (s0, t1)]
    for (a, b), (d, e), w in zip(c, c[1:] + c[:1], ((0, -1), (1, 0), (0, 1), (-1, 0))): k.face(part, [P(a, b, y0), P(d, e, y0), P(d, e, y1), P(a, b, y1)], col, F.way(*w))
    k.face(part, [P(*p, y1) for p in c], dim(col, 1.03), (0, 0, 1)); k.face(part, [P(*p, y0) for p in c], dim(col, 0.85), (0, 0, -1))


bright(wall); bright(doors); stones(); bridge(); edgebeam(); entrance()
finish(S, k, f, rays=14)
