"""What stands in the streets of today beside the Helsinki Thunder lap, after street photographs of 2023 to 2026: the footbridges' own beams and panels, road signs
on their gantries, lamps hung on wires over the streets, bollards, chain fences, screens, a tram stop, transformer boxes. The recipes thunder_*.py call these for
their own neighbourhood; nothing here has a file of its own. Everything stands outside the course's walls (`off` says so, or stops the bake), its names are made for the game."""
import json
import math
import os

import bpy

from blocks import C, DARK, SHAPE, STEEL, WHITE, Fr, M, Point, Polygon, dim, hel, mixed

L, R = SHAPE['L'], SHAPE['R']; N = len(L)
COURSE = [Polygon([L[i], L[(i + 1) % N], R[(i + 1) % N], R[i]]).buffer(0.02) for i in range(N)]
DECKS = json.load(open(os.path.join(hel.ROOT, 'public', 'data', 'hel', 'vectors.json')))['decks']
CONCRETE, GALV, NAVY = 0xb5a995, 0xaab2b8, 0x2c5fae


def off(x, z, r=0.75):
    """A place, if it stands clear of the course."""
    d = min(p.distance(Point(x, z)) for p in COURSE if abs(p.centroid.x - x) + abs(p.centroid.y - z) < 60) if any(abs(p.centroid.x - x) + abs(p.centroid.y - z) < 60 for p in COURSE) else 99
    assert d > r, f'({x:.1f}, {z:.1f}) stands {d:.2f} m from the course'; return x, z


def edge(side, st, out=0.0):
    """That station's edge, `out` metres behind it: 1 the driver's left, -1 the right (world x, z)."""
    i = int(st) % N; f = st - int(st); j = (i + 1) % N; E, F = (L, R) if side == 1 else (R, L); a = [E[i][q] + (E[j][q] - E[i][q]) * f for q in (0, 1)]; b = [F[i][q] + (F[j][q] - F[i][q]) * f for q in (0, 1)]; d = math.dist(a, b)
    return a[0] + (a[0] - b[0]) / d * out, a[1] + (a[1] - b[1]) / d * out


def ring(k, S, x, z, prof, col, part='metal', n=8): k.lathe(part, *S.uv((x, z)), prof, col, n)


# ---- the city's footbridges: a deck's line, its half width and its height at each point
def deck(at):
    """The deck that begins at a place (its number in the list changes with every round of the city's bridges)."""
    d = min(DECKS, key=lambda d: math.dist(d['pts'][0][:2], at)); assert math.dist(d['pts'][0][:2], at) < 2, f'no deck begins at {at}'; W = d.get('ws') or [d['hw']] * len(d['pts']); return [(p[0], p[1], (p[2] + p[3]) / 2, w) for p, w in zip(d['pts'], W)]


def sides(D, o=0.05):
    """Both edges of a deck, `o` outside it: a list of (x, z, y, way out x, z) each."""
    out = []
    for s in (1, -1):
        E = []
        for i, (x, z, y, w) in enumerate(D):
            a, b = D[max(0, i - 1)], D[min(len(D) - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; n = (-(b[1] - a[1]) / l * s, (b[0] - a[0]) / l * s); E.append((x + n[0] * (w + o), z + n[1] * (w + o), y, *n))
        out.append(E)
    return out


def strip(k, S, E, y0, y1, col, part, i0=0, i1=None, o=0.0):
    """A band along a deck's edge from y0 to y1 over its top."""
    for a, b in zip(E[i0:i1], E[i0 + 1:i1]):
        n = ((a[3] + b[3]) / 2, (a[4] + b[4]) / 2, 0); q = lambda e, y: (*S.uv((e[0] + e[3] * o, e[1] + e[4] * o)), e[2] + y); k.face(part, [q(a, y0), q(b, y0), q(b, y1), q(a, y1)], col, n)


def along(E, step):
    """Points every `step` metres along a deck's edge: (x, z, y, way out, way on, metres)."""
    t = 0.0; need = 0.0
    for a, b in zip(E, E[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        while need <= t + l and l > 0: f = (need - t) / l; yield a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, (a[3], a[4]), ((b[0] - a[0]) / l, (b[1] - a[1]) / l), need; need += step
        t += l


def plainbridge(S, k, f, at, lo=1.4, col=CONCRETE):
    """A concrete footbridge: its beam deep and pale along both edges, a lip under the railing (the railing is the city's own)."""
    D = [p for p in deck(at)]
    for E in sides(D):
        J = [j for j, e in enumerate(E) if e[2] - M.ground(e[0], e[1]) > lo]
        if not J: continue
        a, b = J[0], J[-1] + 1; strip(k, S, E, -0.72, -0.02, lambda u, v, y: dim(col, 0.9 + 0.08 * math.sin(u * 0.8 + v * 0.6)), 'concrete', a, b, 0.0); strip(k, S, E, -0.1, 0.12, dim(col, 1.08), 'concrete', a, b, 0.12)
        for p, q in zip(E[a:b], E[a + 1:b]): k.face('concrete', [(*S.uv((p[0], p[1])), p[2] + 0.12), (*S.uv((q[0], q[1])), q[2] + 0.12), (*S.uv((q[0] + q[3] * 0.12, q[1] + q[4] * 0.12)), q[2] + 0.12), (*S.uv((p[0] + p[3] * 0.12, p[1] + p[4] * 0.12)), p[2] + 0.12)], dim(col, 1.08), (0, 0, 1))


def panelbridge(S, k, f, at, words, col=0xe6e6e2):
    """The footbridge in white panels, a dark seam leaning over every metre and a half, a strip of cloth with words on it on each side."""
    for E in sides(deck(at), 0.12):
        J = [j for j, e in enumerate(E) if e[2] - M.ground(e[0], e[1]) > 1.2]; a, b = J[0], J[-1] + 1; strip(k, S, E, -0.6, 1.28, lambda u, v, y: dim(col, 0.94 + 0.05 * math.sin(u * 0.5 + v * 0.7)), 'panels', a, b); W = E[a:b]
        strip(k, S, W, 1.2, 1.36, 0xc4c7c8, 'metal', o=0.04); strip(k, S, W, -0.68, -0.54, 0xb4b7b8, 'metal', o=0.04)
        for x, z, y, n, t, _ in along(W, 1.45): q = lambda s, h: (*S.uv((x + n[0] * 0.02 + t[0] * s, z + n[1] * 0.02 + t[1] * s)), y + h); f.face('metal', [q(-0.32, -0.56), q(-0.25, -0.56), q(0.29, 1.22), q(0.22, 1.22)], 0x8d9294, (*n, 0))
        c = max(range(len(W) - 1), key=lambda j: math.hypot(W[j + 1][0] - W[j][0], W[j + 1][1] - W[j][1])); p, q = W[c], W[c + 1]; l = math.hypot(q[0] - p[0], q[1] - p[1])
        if l > 7:                                                    # (the cloth: over the longest straight piece)
            F = facing(S, k, ((p[0] + q[0]) / 2 + p[3] * 0.05, (p[1] + q[1]) / 2 + p[4] * 0.05), (p[3], p[4]), 7.4); rise = (q[2] - p[2]) / l * (1 if (q[0] - p[0]) * F.t[0] + (q[1] - p[1]) * F.t[1] > 0 else -1); y = (p[2] + q[2]) / 2
            k.face('metal', [F.P(0, 0.02, y - rise * 3.7 - 0.36), F.P(7.4, 0.02, y + rise * 3.7 - 0.36), F.P(7.4, 0.02, y + rise * 3.7 + 0.72), F.P(0, 0.02, y - rise * 3.7 + 0.72)], 0xc6533f, F.N); F.sign(3.7, y - 0.14, words, 0.62, WHITE, depth=0.05, o=0.03)


def facing(S, k, mid, n, w):
    """A wall `w` wide about a place that looks the way n: signs are written on it."""
    l = math.hypot(*n); n = (n[0] / l, n[1] / l); t = (n[1], -n[0]); d = mid[0] * n[0] + mid[1] * n[1]; return C.Wall(k, n, d, mid[0] * t[0] + mid[1] * t[1] - w / 2, Polygon([(0, 0), (w, 0), (w, 40), (0, 40)]), S.o)


def wide(text):
    """How wide a word in capitals a metre high is, in the font a sign is written with."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = 1 / 0.72; ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update()
    w = ob.dimensions.x; bpy.data.objects.remove(ob); return w


def board(S, k, mid, n, y, w, h, rows, col=NAVY, size=0.42, arrow=None, patch=None):
    """A road sign: a plate with a white line round it, its rows of words, an arrow at its left."""
    W = facing(S, k, mid, n, w); g = lambda a, b, c, d, q, o: k.face('metal', [W.P(a, o, c), W.P(b, o, c), W.P(b, o, d), W.P(a, o, d)], q, W.N, lit=True); g(0, w, y, y + h, 0xf0f1ee, 0.0); g(0.06, w - 0.06, y + 0.06, y + h - 0.06, col, 0.015)
    k.face('metal', [W.P(0, -0.06, y), W.P(w, -0.06, y), W.P(w, -0.06, y + h), W.P(0, -0.06, y + h)], 0x8e979d, (-W.N[0], -W.N[1], 0)); s = 0.0
    if arrow is not None:                                            # (0 straight on, 1 to the left, -1 to the right)
        s = 0.7; a, b = 0.42, y + h / 2; ink = 0xf0f1ee if col != 0xeceae4 else 0x26282c; q = [(a - 0.05, b - 0.45), (a + 0.05, b - 0.45), (a + 0.05, b + 0.18), (a - 0.05, b + 0.18)]; tip = [(a - 0.2, b + 0.12), (a + 0.2, b + 0.12), (a, b + 0.46)]
        turn = lambda p: p if arrow == 0 else (a - (p[1] - b) * arrow * 0.62, b + (p[0] - a)); [k.face('metal', [W.P(u, 0.03, v) for u, v in map(turn, m)], ink, W.N, lit=True) for m in (q, tip)]
    if patch: g(s + 0.12, s + 0.12 + patch[0], y + h - 0.18 - patch[1], y + h - 0.18, patch[2], 0.03); s += patch[0] + 0.12
    step = (h - 0.16) / len(rows); size = min([size] + [(w - s - 0.34) / wide(t) for t in rows]); s -= 0.0 if arrow is None else 0.1
    for i, t in enumerate(rows): W.sign((s + w) / 2, y + h - 0.08 - step * (i + 0.5) - size / 2, t, size, 0xf0f1ee if col != 0xeceae4 else 0x26282c, depth=0.02, o=0.02)


def gantry(S, k, f, st, side, arm, signs, y=6.3, out=1.0, col=GALV):
    """A steel arm over the lanes from a post behind the wall, its signs to those who come the lap's way: [(metres in from the post, w, h, rows, {...})...]."""
    a, c = edge(side, st, out), edge(side, st, out - 6); l = math.dist(a, c); e = ((c[0] - a[0]) / l, (c[1] - a[1]) / l); n = (-e[1], e[0]); p, q = edge(side, st - 3), edge(side, st + 3)
    if n[0] * (p[0] - q[0]) + n[1] * (p[1] - q[1]) < 0: n = (-n[0], -n[1])
    off(*a, 0.5); F = Fr(S, a, e, n); g = M.ground(*a); k.tube('metal', [F.P(0, 0, g - 0.2), F.P(0, 0, y + 0.9)], 0.17, col, 10); k.bar('metal', F.P(-0.2, 0, y + 0.7), F.P(arm, 0, y + 0.7), 0.26, 0.26, col); ring(k, S, *a, [(0.34, g - 0.2), (0.34, g + 0.12), (0.2, g + 0.16)], dim(col, 0.9)); S.post(*a, 0.2, y)
    for m, w, h, rows, o in signs:
        board(S, k, F.xz(m, 0.2), n, y + 0.7 - h * 0.45, w, h, rows, **o)
        for t in (-0.3, 0.3): f.bar('metal', F.P(m + t * w, 0.12, y + 0.7 - h * 0.4), F.P(m + t * w, 0.12, y + 0.7 + h * 0.5), 0.08, 0.06, col)


def wires(S, k, f, pairs, sag=0.7, col=0x4b4f55):
    """Lamps hung over a street: [((x, z, y), (x, z, y), whether each end wants a mast of its own)...]."""
    for a, b, masts in pairs:
        for p, m in zip((a, b), masts):
            if m: off(p[0], p[1], 0.35); g = M.ground(p[0], p[1]); k.tube('metal', [(*S.uv(p[:2]), g - 0.2), (*S.uv(p[:2]), p[2] + 0.25)], 0.09, 0x59616a, 7); S.post(p[0], p[1], 0.14, p[2])
        q = lambda t: (*S.uv((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)), a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)); T = [i / 6 for i in range(7)]
        for t, u in zip(T, T[1:]): k.bar('metal', q(t), q(u), 0.035, 0.035, col, skip='az')
        u, v, y = q(0.5); k.lathe('metal', u, v, [(0.0, y - 0.32), (0.3, y - 0.3), (0.34, y - 0.24), (0.16, y - 0.1), (0.05, y - 0.06), (0.05, y)], 0x9aa1a7, 10); k.lathe('lamp', u, v, [(0.0, y - 0.35), (0.24, y - 0.33)], 0xfff1cf, 10)


def bollards(S, k, f, side, st0, st1, out=1.2, step=1.1, col=0x3a3d44):
    s = st0
    while s <= st1:
        x, z = off(*edge(side, s, out), 0.3); g = M.ground(x, z); (k if int(s * 2) % 3 == 0 else k).lathe('metal', *S.uv((x, z)), [(0.09, g - 0.1), (0.08, g + 0.86), (0.05, g + 0.95), (0.0, g + 0.96)], col, 7)
        for y in (0.58, 0.74): f.lathe('metal', *S.uv((x, z)), [(0.087, g + y), (0.087, g + y + 0.07)], 0xe9e9e4, 7, cap=False)
        s += step


def chainfence(S, k, f, line, h=2.0, col=0xa5abb0, solid=True, sheets=()):
    """A wire fence on steel posts along a line of places, a rail on top; sheets: [(metre, w, h, words, colour)...] cloths tied on it."""
    t0 = 0.0
    for a, b in zip(line, line[1:]):
        l = math.dist(a, b); n = max(1, round(l / 2.6)); q = lambda t, y: (*S.uv((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)), M.ground(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) + y); w = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l)
        for i in range(n):
            t, u = i / n, (i + 1) / n; off(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.25); k.face('mesh', [q(t, 0.05), q(u, 0.05), q(u, h), q(t, h)], col, (*w, 0)); f.bar('metal', q(t, h), q(u, h), 0.05, 0.05, col); k.bar('metal', q(t, -0.1), q(t, h + 0.05), 0.07, 0.07, col, skip='az')
        k.bar('metal', q(1, -0.1), q(1, h + 0.05), 0.07, 0.07, col, skip='az')
        if solid: S.wall(a, b, top=max(q(0, h)[2], q(1, h)[2]), both=True)
        for m, sw, sh, words, c in sheets:
            if t0 <= m < t0 + l:
                x, z = a[0] + (b[0] - a[0]) * (m - t0) / l, a[1] + (b[1] - a[1]) * (m - t0) / l; near = min(range(N), key=lambda i: math.hypot(L[i][0] - x, L[i][1] - z)); d = (L[near][0] - x) * w[0] + (L[near][1] - z) * w[1]; e = (w[0], w[1]) if d > 0 else (-w[0], -w[1])
                F = facing(S, k, (x + e[0] * 0.07, z + e[1] * 0.07), e, sw); g = M.ground(x, z) + 0.35; k.face('metal', [F.P(0, 0, g), F.P(sw, 0, g), F.P(sw, 0, g + sh), F.P(0, 0, g + sh)], c, F.N); [F.sign(sw / 2, g + sh - 0.62 * (i + 1) * sh / len(words) - 0.1 * i, t, sh * 0.42 / len(words) ** 0.6, WHITE, depth=0.02, o=0.02) for i, t in enumerate(words)]
        t0 += l


def case(S, k, x, z, deg, a, b, h, col, part='metal', roof=None, foot=None, solid=True, lift=0.0):
    """A box on the ground: a by b, h high."""
    r = math.radians(deg); F = Fr(S, (x, z), (math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r))); g = min(M.ground(*F.xz(s, t)) for s in (-a / 2, a / 2) for t in (-b / 2, b / 2)) - 0.15 + lift; g1 = M.ground(x, z) + lift + h
    c = [(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)]
    for (p, q), (u, v), n in zip(c, c[1:] + c[:1], ((0, -1), (1, 0), (0, 1), (-1, 0))): k.face(part, [F.P(p, q, g), F.P(u, v, g), F.P(u, v, g1), F.P(p, q, g1)], col, F.way(*n))
    k.face(part, [F.P(*p, g1) for p in c], roof if roof is not None else dim(col, 1.05), (0, 0, 1))
    if solid: S.wall(F.xz(-a / 2, 0), F.xz(a / 2, 0), top=g1, half=b / 2, both=True)
    return F, g1


# ---- each neighbourhood's
def start(S, k, f): plainbridge(S, k, f, (962.9, 8638.4))


def shore(S, k, f):
    gantry(S, k, f, 606, -1, 11.6, [(2.6, 3.3, 2.6, ('LAHTI', 'KOTKA', 'KALASATAMA'), dict(arrow=0, size=0.4)), (6.3, 3.2, 1.9, ('ITÄKESKUS', 'REDI  METRO'), dict(arrow=0, size=0.36)), (9.9, 2.4, 2.4, ('TUUSULA', 'PASILA'), dict(arrow=1, size=0.36, col=0x2b7d58))])
    panelbridge(S, k, f, (1346.1, 8098.2), 'KALASATAMA  *  SUVILAHTI'.replace('*', '-'))
    D = deck((1346.1, 8098.2)); st = max(range(630, 660), key=lambda i: -min(math.hypot(R[i][0] - p[0], R[i][1] - p[1]) for p in D)); x, z = off(*edge(-1, st, 1.9), 1.0); y = min(D, key=lambda p: math.hypot(p[0] - x, p[1] - z))[2]; g = M.ground(x, z)
    ring(k, S, x, z, [(0.55, g - 0.3), (0.62, g + 0.6), (1.25, y - 1.5), (1.45, y - 0.7)], 0xb5483a, 'metal', 18); S.post(x, z, 0.75, y - 0.7)      # (its fat red foot, a cone upside down)
    F = Fr(S, (1351.0, 8101.8), (1, 0), (0, 1)); g = M.ground(1351.0, 8101.8)                                                             # (the red frame round its stair)
    for s, t in ((-3.6, -4.2), (3.6, -4.2), (3.6, 4.8), (-3.6, 4.8)): off(*F.xz(s, t), 0.3); k.bar('metal', F.P(s, t, g - 0.3), F.P(s, t, g + 8.4), 0.22, 0.22, 0xb5483a, skip='a')
    for y in (g + 4.2, g + 8.3):
        c = [(-3.6, -4.2), (3.6, -4.2), (3.6, 4.8), (-3.6, 4.8)]; [k.bar('metal', F.P(*p, y), F.P(*q, y), 0.18, 0.2, 0xb5483a) for p, q in zip(c, c[1:] + c[:1])]


def trooli(S, k, f):
    bollards(S, k, f, -1, 798, 836, 1.3)
    D = deck((1553.8, 7937.9)); E = max(sides(D, 0.12), key=lambda E: sum(e[4] for e in E))                                                              # (the road signs on the bridge's near beam)
    for want, w, rows, o in ((1436.5, 2.6, ('PASILA', 'BÖLE'), dict(arrow=1, patch=(0.5, 0.7, 0xb8392f))), (1442.5, 3.0, ('TUUSULA', 'TUSBY'), dict(arrow=1, col=0x2b7d58)), (1449.5, 3.8, ('KALASATAMA', 'FISKEHAMNEN'), dict(arrow=0, col=0xeceae4))):
        P = list(along(E, 0.25)); x, z, y, n, t, _ = min(P, key=lambda p: abs(p[0] - want)); board(S, k, (x + n[0] * 0.12, z + n[1] * 0.12), n, y - 1.25, w, 1.15, rows, size=0.36, **o)
    # lamps on wires over Lautatarhankatu
    wires(S, k, f, [((*edge(1, s, 3.4), 11.6), (*edge(-1, s, 2.6), 11.2), (False, True)) for s in (806, 822, 838)])


def tyopaja(S, k, f):
    chainfence(S, k, f, [edge(-1, s, 2.6) for s in (908, 916, 924)], 1.9, sheets=((9, 4.2, 1.3, ('KEVA', 'VUOKRATAAN'), 0x2f4a56),))
    wires(S, k, f, [((*edge(1, s, 2.6), 11.0), (*edge(-1, s, 2.2), 10.6), (True, True)) for s in (914, 932, 950, 968, 986)])
    gantry(S, k, f, 1024, 1, 9.2, [(2.8, 3.9, 1.9, ('ITÄKESKUS', 'ÖSTRA CENTRUM'), dict(arrow=0, size=0.36)), (7.0, 3.6, 1.9, ('KESKUSTA', 'CENTRUM'), dict(arrow=-1, size=0.36))], y=6.2)
    for i in range(4): x, z = off(*edge(1, 1027 + i * 0.75, 3.0), 0.8); a, b = edge(1, 1027 + i * 0.75), edge(1, 1028 + i * 0.75); F, y = case(S, k, x, z, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 1.35, 0.5, 1.7, 0x2f4577, solid=False)


def redi(S, k, f):
    # the tram stop south of the station: railings of green glass, a glass shelter
    s = 1052
    while s < 1080:
        a, b = off(*edge(1, s, 2.4), 0.3), off(*edge(1, s + 1, 2.4), 0.3); g, h = M.ground(*a), M.ground(*b); u, v = S.uv(a), S.uv(b); n = (a[1] - b[1], b[0] - a[0], 0); k.face('sheet', [(*u, g + 0.18), (*v, h + 0.18), (*v, h + 0.86), (*u, g + 0.86)], 0x9fc4b4, n); k.bar('metal', (*u, g + 1.0), (*v, h + 1.0), 0.06, 0.06, 0x3c4a4a); k.bar('metal', (*u, g - 0.1), (*u, g + 1.0), 0.06, 0.06, 0x3c4a4a, skip='az'); s += 1
    a, b = edge(1, 1060, 4.6), edge(1, 1064, 4.6); d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); x, z = edge(1, 1062, 4.6); F, y = case(S, k, x, z, d, 7.6, 1.7, 0.16, 0x2e4a44, solid=False, lift=2.5); g = M.ground(x, z)
    for p in (-3.6, -1.2, 1.2, 3.6): k.bar('metal', F.P(p, 0.7, g - 0.1), F.P(p, 0.7, g + 2.5), 0.09, 0.09, 0x2e4a44, skip='az')
    k.face('sheet', [F.P(-3.6, 0.72, g + 0.3), F.P(3.6, 0.72, g + 0.3), F.P(3.6, 0.72, g + 2.3), F.P(-3.6, 0.72, g + 2.3)], 0xa9c9bd, F.way(0, -1))
    wires(S, k, f, [((*edge(1, s, 7.4), 11.2), (*edge(-1, s, 1.6), 10.8), (True, True)) for s in (1056, 1086, 1102)])


def gasworks(S, k, f):
    # crowd barriers with striped boards along the old street, some fallen out of line
    for side, s0, s1 in ((-1, 1186, 1216), (1, 1222, 1256)):
        s = s0; i = 0
        while s < s1:
            a, b = edge(side, s, 1.9 + 0.25 * math.sin(i * 2.1)), edge(side, s + 1.15, 1.9 + 0.25 * math.sin(i * 1.7 + 1)); off(*a, 0.4); g = M.ground(*a); u, v = S.uv(a), S.uv(b); n = (a[1] - b[1], b[0] - a[0], 0)
            for y in (0.25, 1.08): k.bar('metal', (*u, g + y), (*v, g + y), 0.045, 0.045, 0xb4babd, skip='az')
            for e in (u, v): k.bar('metal', (*e, g - 0.05), (*e, g + 1.08), 0.045, 0.045, 0xb4babd, skip='az')
            for j in range(1, 12): t = j / 12; q = (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t); f.bar('metal', (*q, g + 0.25), (*q, g + 1.08), 0.02, 0.02, 0xb4babd, skip='az')
            if i % 3 == 0:
                for j in range(6): t0, t1 = j / 6, (j + 1) / 6; q = lambda t, y: (u[0] + (v[0] - u[0]) * t + n[0] * 0.03, u[1] + (v[1] - u[1]) * t + n[1] * 0.03, g + y); k.face('sheet', [q(t0, 0.78), q(t1, 0.78), q(t1, 0.98), q(t0, 0.98)], (0xc7463a, 0xe8cf5a)[j % 2], n)
            s += 1.35; i += 1
    # a ridge tent of white sheet, eleven bays long, a lettered cloth on the wire fence before it (street photographs of 2024)
    F = Fr(S, (1686.0, 8146.0), (0.97, 0.243), (-0.243, 0.97)); g = min(M.ground(*F.xz(s, t)) for s in (-20, 0, 20) for t in (0, 20)); P = F.P; E, T = g + 6.0, g + 12.5
    for i in range(8):
        s0, s1 = -21 + i * 5.25, -21 + (i + 1) * 5.25; bow = -0.25
        for t0, y0, t1, y1, n in ((0, E, 11, T, (0, -0.55, 0.8)), (22, E, 11, T, (0, 0.55, 0.8))): m = (s0 + s1) / 2; [k.face('sheet', [P(a, t0, y0 + c), P(b, t0, y0 + d), P(b, t1, y1 + d), P(a, t1, y1 + c)], dim(0xf2f3f4, 0.99 if a == s0 else 0.95), F.way(0, n[1], n[2])) for a, b, c, d in ((s0, m, 0, bow), (m, s1, bow, 0))]
        for t, w in ((0, -1), (22, 1)): k.face('sheet', [P(s0, t, g - 0.4), P(s1, t, g - 0.4), P(s1, t, E), P(s0, t, E)], 0xd3dae2, F.way(0, w)); k.bar('metal', P(s0, t + 0.06 * w, g - 0.3), P(s0, t + 0.06 * w, E), 0.14, 0.1, 0xb9c0c6, skip='az')
    for s, w in ((-21, -1), (21, 1)): k.face('sheet', [P(s, 0, g - 0.4), P(s, 22, g - 0.4), P(s, 22, E), P(s, 11, T), P(s, 0, E)], 0xdfe4e9, F.way(w, 0))
    # (its legs show through the sheet at each bay; windows of clear plastic with arched heads along the sides, a ply door and a lettered strip in the ends)
    for i in range(9):
        s = -21 + i * 5.25
        for q, w in ((-0.05, -1), (22.05, 1)): k.face('sheet', [P(s - 0.07, q, g - 0.3), P(s + 0.07, q, g - 0.3), P(s + 0.07, q, E), P(s - 0.07, q, E)], 0xaab2bb, F.way(0, w))
        if i < 8 and i % 3 != 1:
            for q, w in ((-0.06, -1), (22.06, 1)):
                arch = [(s + 2.62 + 1.7 * math.cos(b), g + 3.1 + 0.9 * math.sin(b)) for b in (math.pi * j / 8 for j in range(9))]
                k.face('glass', [P(s + 0.92, q, g + 1.3), P(s + 4.32, q, g + 1.3), *[P(a, q, b) for a, b in arch]], 0x8fa3b4, F.way(0, w))
                for a in (1.77, 2.62, 3.47): f.face('sheet', [P(s + a - 0.03, q + 0.02 * w, g + 1.3), P(s + a + 0.03, q + 0.02 * w, g + 1.3), P(s + a + 0.03, q + 0.02 * w, g + 3.7), P(s + a - 0.03, q + 0.02 * w, g + 3.7)], 0xdfe4e9, F.way(0, w))
    for s, w in ((-21.05, -1), (21.05, 1)):
        for q in (0.1, 5.5, 11, 16.5, 21.9): h = E + (T - E) * (1 - abs(q - 11) / 11); k.face('sheet', [P(s, q - 0.08, g - 0.3), P(s, q + 0.08, g - 0.3), P(s, q + 0.08, h), P(s, q - 0.08, h)], 0xaab2bb, F.way(w, 0))
        k.face('sheet', [P(s, 0, E - 0.09), P(s, 22, E - 0.09), P(s, 22, E + 0.09), P(s, 0, E + 0.09)], 0xaab2bb, F.way(w, 0))
        k.face('boards', [P(s + 0.03 * w, 6.4, g - 0.2), P(s + 0.03 * w, 10.1, g - 0.2), P(s + 0.03 * w, 10.1, g + 2.9), P(s + 0.03 * w, 6.4, g + 2.9)], 0xb79a74, F.way(w, 0))
        for q in (6.4, 8.25, 10.1): f.face('sheet', [P(s + 0.05 * w, q - 0.05, g - 0.2), P(s + 0.05 * w, q + 0.05, g - 0.2), P(s + 0.05 * w, q + 0.05, g + 2.95), P(s + 0.05 * w, q - 0.05, g + 2.95)], 0x7d6a52, F.way(w, 0))
    S.wall(F.xz(-21, 11), F.xz(21, 11), top=E, half=11, both=True)
    # an electric kiosk somebody has painted blue and white
    F, y = case(S, k, 1500.5, 8206.5, 38, 2.6, 1.5, 2.3, 0x4d86bd, roof=0x9a9da0)
    for i, (s, q, w, h, c) in enumerate(((-1.2, 0.2, 0.8, 0.9, 0xe9eef2), (-0.3, 0.7, 0.7, 1.1, 0x2f5d97), (0.45, 0.3, 0.7, 0.8, 0xe9eef2), (-0.9, 1.35, 1.7, 0.5, 0x9cc4e4))): g = y - 2.3; f.face('metal', [F.P(s, -0.77, g + q), F.P(s + w, -0.77, g + q + 0.15), F.P(s + w * 0.85, -0.77, g + q + h), F.P(s + 0.1, -0.77, g + q + h - 0.1)], c, F.way(0, -1))


def hanasaari(S, k, f):
    chainfence(S, k, f, [edge(-1, s, 2.4) for s in (1344, 1352, 1360, 1368)], 2.0, 0x6b4c42)                                                 # (brown steel before the brick hall)
    chainfence(S, k, f, [edge(1, s, 2.2) for s in (1326, 1331)], 2.0, 0x4f74a8)                                                                # (blue gates)
    for i, (s, o) in enumerate(((1384, 5.0), (1387.4, 5.2), (1390.8, 5.0))):                                                                # (transformers in black boxes on their feet, a step before each)
        x, z = off(*edge(-1, s, o), 1.6); a, b = edge(-1, s - 1), edge(-1, s + 1); d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); F, y = case(S, k, x, z, d, 5.4, 2.4, 2.7, 0x2f3236, roof=0x3b3e42); g = y - 2.7
        for j in range(8): f.face('metal', [F.P(-2.5 + j * 0.62, -1.21, g + 0.4), F.P(-2.2 + j * 0.62, -1.21, g + 0.4), F.P(-2.2 + j * 0.62, -1.21, g + 2.4), F.P(-2.5 + j * 0.62, -1.21, g + 2.4)], 0x3d4146, F.way(0, -1))
    for i in range(3):                                                                                                                     # (chargers, yellow and white)
        x, z = off(*edge(-1, 1400 + i * 1.6, 3.4), 0.5); F, y = case(S, k, x, z, 0, 0.8, 0.5, 2.1, 0xece9e0, solid=False); g = y - 2.1; k.face('metal', [F.P(-0.41, 0.26, g + 1.3), F.P(0.41, 0.26, g + 1.3), F.P(0.41, 0.26, g + 2.0), F.P(-0.41, 0.26, g + 2.0)], 0xe6bf3a, F.way(0, 1)); k.face('metal', [F.P(-0.41, -0.26, g + 1.3), F.P(0.41, -0.26, g + 1.3), F.P(0.41, -0.26, g + 2.0), F.P(-0.41, -0.26, g + 2.0)], 0xe6bf3a, F.way(0, -1))


def rubble(k, f, S, ring, cell=1.0, loose=150, col=0xd8d4ca, lift=0.12):
    """A bank of field stones over the ground inside a ring: the stones' picture on uneven cells, and round ones lying proud of it here and there (fine)."""
    A = Polygon(ring); r = k.rnd; x0, z0, x1, z1 = A.bounds; x0, z0 = (math.floor(v / 2) * 2 + cell / 2 for v in (x0, z0)); n, m = int((x1 - x0) / cell) + 2, int((z1 - z0) / cell) + 2; at = lambda i, j: (x0 + (i - 0.5) * cell, z0 + (j - 0.5) * cell)
    H = {}
    def drawn(x, z):                                                 # (the ground is drawn as triangles 2 m wide: the higher of a square's two ways to be cut)
        a, b = math.floor(x / 2) * 2, math.floor(z / 2) * 2; u, v = (x - a) / 2, (z - b) / 2; g = lambda i, j: M.ground(a + 2 * i, b + 2 * j); p, q, s, t = g(0, 0), g(1, 0), g(0, 1), g(1, 1)
        return max(p + (q - p) * u + (t - q) * v if u > v else p + (s - p) * v + (t - s) * u, p + (q - p) * u + (s - p) * v if u + v < 1 else t + (s - t) * (1 - u) + (q - t) * (1 - v))
    def P(i, j):
        if (i, j) not in H: x, z = at(i, j); H[i, j] = (*S.uv((x, z)), drawn(x, z) + lift + r.uniform(0, 0.06))
        return H[i, j]
    for i in range(n):
        for j in range(m):
            c = at(i + 0.5, j + 0.5)
            if A.contains(Point(*c)): q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; k.face('rubble', [q[0], q[1], q[2]], col, (0, 0, 1)); k.face('rubble', [q[0], q[2], q[3]], col, (0, 0, 1))
    while loose > 0:
        x, z = r.uniform(x0, x1), r.uniform(z0, z1)
        if not A.contains(Point(x, z)): continue
        loose -= 1; a, th, n5, c = r.uniform(0.1, 0.2), r.random() * 6, 5, dim(col, r.uniform(0.78, 1.08)); y = drawn(x, z) + lift; q = [(*S.uv((x + a * math.cos(th + 6.283 * i / n5) * 1.2, z + a * math.sin(th + 6.283 * i / n5))), y) for i in range(n5)]; top = (*S.uv((x, z)), y + a * 0.75)
        for i in range(n5): u, v = q[i], q[(i + 1) % n5]; f.face('stone', [u, v, top], c, ((u[0] + v[0]) / 2 - top[0], (u[1] + v[1]) / 2 - top[1], 0.12))


def flight(k, f, F, a, b, w, col=0xbdb7ab, rail=0xeeefec):
    """A flight of steps in a frame from a to b, each (metres along it, y), w wide, with a white railing of two pipes on each side; a level one is a landing."""
    (s0, y0), (s1, y1) = a, b; n = max(1, round(abs(y1 - y0) / 0.17)); l = (s1 - s0) / n; h = (y1 - y0) / n; way = 1 if s1 > s0 else -1; lo, hi = -w / 2, w / 2
    for i in range(n):
        u, v, y = s0 + i * l, s0 + (i + 1) * l, y0 + h * i; k.face('concrete', [F.P(u, lo, y), F.P(v, lo, y), F.P(v, hi, y), F.P(u, hi, y)], col, (0, 0, 1))
        if h: k.face('concrete', [F.P(v, lo, y + h), F.P(v, hi, y + h), F.P(v, hi, y), F.P(v, lo, y)], dim(col, 0.85), F.way(way, 0))
    for t in (lo, hi):
        k.face('concrete', [F.P(s0, t, y0 - 0.45), F.P(s1, t, y1 - 0.45), F.P(s1, t, y1 + 0.02), F.P(s0, t, y0 + 0.02)], dim(col, 0.9), F.way(0, 1 if t > 0 else -1))
        for q in (0.55, 1.0): (k if q == 1.0 else f).bar('metal', F.P(s0, t, y0 + q), F.P(s1, t, y1 + q), 0.05, 0.05, rail)
        m = max(1, round(abs(s1 - s0) / 1.5))
        for i in range(m + 1): u = i / m; s, y = s0 + (s1 - s0) * u, y0 + (y1 - y0) * u; k.bar('metal', F.P(s, t, y - 0.1), F.P(s, t, y + 1.0), 0.05, 0.05, rail, skip='az')
