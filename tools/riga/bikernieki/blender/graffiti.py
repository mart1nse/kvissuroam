"""Biķernieki's painted walls (Martin, 24 Dec 2026: "go frame by frame to add all the details in blender, as much as you can see ... a bit of an
artsy vaporwave look ... Still keep realism"), measured on street photographs; what is painted on them is made up in tools/riga/bikernieki/graffiti.py
(run that first: one picture, part `graff`, its cells and outlines read from there). No real piece, tag or name.

    /path/to/python-with-bpy tools/riga/bikernieki/blender/graffiti.py [names]        -> public/data/riga/bake/bikgraffiti.bin

    gwall1 .. gwall6     4.60   the high yard wall on the left before the last bend: one precast panel, 1.98 m, painted from 0.62 m up (white blocks
                                stand before its foot), a coping of 8 cm that is 5 cm proud and has taken some of the paint, a joint of 2 cm at its -u end. gwallNfar the same six; gwallfar
                                one for all of them in the picture's mean colours
    creeper1, creeper2   2.50   Virginia creeper over that coping (its origin on the wall's face line, at the wall's foot): 1 green with the first
                                reds, 2 in autumn's reds; creeper1far, creeper2far, creeperfar the two together
    gravwall             4.10   the low smooth wall round the gravel on the right, 0.95 m over the stones; gravwallfar
    gravpiece1 .. 5             single painted pieces, cut out round their paint, 12 mm before a wall's face: 1 fills a whole panel (4.1 m)
    gwallcap, gravcap           the ends of the two walls: what is seen of the cut, looking to -v
    greenpatch, redstripes, twostripes, orangepatch, neonmark, scrawl, scrawlgreen, startflake   flat marks on other walls' blocks

A panel lies along u from -L/2 to L/2; who faces it has +u at his left, so a picture's left lies at +u.
"""
import importlib.util

from bik import *

_s = importlib.util.spec_from_file_location('bik_graffiti_picture', os.path.join(ROOT, 'tools', 'riga', 'bikernieki', 'graffiti.py'))
pic = importlib.util.module_from_spec(_s); _s.loader.exec_module(pic)
parts.GRAIN['graff'] = 1.0                                         # (a corner's place in the picture as it is, 0 to 1)
L, TOP, COPE, PAINTED, DEEP = 4.60, 1.98, 0.08, 0.62, 0.16         # the high wall: panel, height, its coping's, where the paint begins, how thick
G, GTOP, GDEEP = 4.10, 0.95, 0.18                                  # the wall round the gravel
OFF = -0.012                                                       # (a flat mark stands this far before the wall it is on)
BROWN, BROWN2, BARE, SEAM = 0x8f8375, 0x86705f, 0xd8d8d2, 0x5f5a53


def noise(x, seed=0.0):
    def h(i): q = math.sin(i * 127.1 + seed * 311.7) * 43758.5453; return q - math.floor(q)
    i = math.floor(x); f = x - i; f = f * f * (3 - 2 * f); return h(i) * (1 - f) + h(i + 1) * f


def at(cell, fx, fy):
    """A place in a cell of the picture (0..1 from its left, 0..1 from its top) as the shape wants it, a pixel and a half inside."""
    x0, y0, x1, y1 = pic.CELLS[cell]; return ((x0 + 1.5 + (x1 - x0 - 3) * fx) / pic.W, 1 - (y0 + 1.5 + (y1 - y0 - 3) * fy) / pic.H)


# ---------------------------------------------------------------- the high wall
def cope(u, seed): n = noise(u * 1.7 + 9, seed); return mixed(mixed(BROWN, BROWN2, n), MOSS2 if noise(u * 0.9, seed + 3) > 0.62 else BROWN, 0.45)


def painted(i, u, _a={}):
    """The colour the painting has at its upper edge there: whoever painted the wall went over the coping's face too (street photographs)."""
    if not _a:
        import numpy as np
        from PIL import Image
        _a['p'] = np.asarray(Image.open(pic.OUT).convert('RGB'), np.float32)
    x0, y0, x1, y1 = pic.CELLS[f'gwall{i}']; m = min(x1 - 40, max(x0 + 40, x0 + (x1 - x0) * (0.5 - u / L))); q = _a['p'][y0 + 8:y0 + 40, int(m) - 40:int(m) + 40].mean((0, 1)) * 1.12
    return sum(min(255, int(v)) << b for v, b in zip(q, (16, 8, 0)))


def gwall(i):
    k = Kit(seed=20 + i); u0, u1, s = -L / 2, L / 2, 0.02; ym = TOP - COPE; name = f'gwall{i}'
    U = [u0 + s, u0 + L * 0.36, u0 + L * 0.68, u1]; Y = [PAINTED, 1.30, ym]
    fx, fy = (lambda u: 1 - (u - U[0]) / (u1 - U[0])), (lambda y: (ym - y) / (ym - PAINTED))
    tone = lambda u, v, y: dim(0xffffff, (0.90 if y > ym - 0.01 else 1.0) * (0.95 + 0.05 * noise(u * 0.8, i)))
    for a, b in zip(U, U[1:]):
        for c, d in zip(Y, Y[1:]): k.face('graff', [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)], tone, FRONT, uv=[at(name, fx(q), fy(r)) for q, r in ((a, c), (b, c), (b, d), (a, d))])
    k.face('concrete', [(u0 + s, 0, -0.2), (u1, 0, -0.2), (u1, 0, PAINTED), (u0 + s, 0, PAINTED)], lambda u, v, y: 0x8d8b76 if y < 0.1 else 0xaaa79c, FRONT)
    k.face('concrete', [(u0, 0.03, -0.1), (u0 + s, 0.03, -0.1), (u0 + s, 0.03, ym), (u0, 0.03, ym)], SEAM, FRONT)                     # the open joint, and the edges of the two panels in it
    for u, o in ((u0 + s, -1), (u0, 1)): k.face('concrete', [(u, 0, -0.1), (u, 0.03, -0.1), (u, 0.03, ym), (u, 0, ym)], dim(CONC2, 0.7), (o, 0, 0))
    V = [u0, u0 + L * 0.27, u0 + L * 0.55, u0 + L * 0.8, u1]; lip = lambda u: -0.05 + (0.012 * (noise(u * 2.3, i + 7) - 0.5) if abs(u) < L / 2 - 0.01 else 0)
    for a, b in zip(V, V[1:]):
        k.face('concrete', [(a, lip(a), ym), (b, lip(b), ym), (b, -0.045, TOP), (a, -0.045, TOP)], lambda u, v, y: dim(cope(u, i) if abs(u) > L / 2 - 0.01 else mixed(cope(u, i), painted(i, u), 0.55), 0.8 if y < ym + 0.01 else 1.0), FRONT)
        k.face('concrete', [(a, -0.045, TOP), (b, -0.045, TOP), (b, 0.21, TOP + 0.015), (a, 0.21, TOP + 0.015)], lambda u, v, y: mixed(cope(u, i), MOSS if v > 0 else BROWN, 0.35), UP)
    k.face('concrete', [(u0, -0.05, ym), (u1, -0.05, ym), (u1, 0, ym), (u0, 0, ym)], dim(BROWN2, 0.7), DOWN)
    k.face('concrete', [(u0, DEEP, -0.1), (u1, DEEP, -0.1), (u1, DEEP, ym), (u0, DEEP, ym)], lambda u, v, y: 0x86876f if y < 0.5 else CONC2, BACK)
    k.face('concrete', [(u0, 0.21, ym), (u1, 0.21, ym), (u1, 0.21, TOP + 0.015), (u0, 0.21, TOP + 0.015)], BROWN2, BACK)
    return shaded(k, 0.8, 0.55, 0.0)


def gwall1(): return gwall(1)
def gwall2(): return gwall(2)
def gwall3(): return gwall(3)
def gwall4(): return gwall(4)
def gwall5(): return gwall(5)
def gwall6(): return gwall(6)


BAREFOOT = lambda u, v, y: 0x84826d if y < 0.1 else 0xa5a297        # (the bare foot of the far forms, as the near one's comes out)


def gfar(i):
    k = Kit(); u0, u1, ym = -L / 2, L / 2, TOP - COPE; name = f'gwall{i}'; low = PAINTED
    k.face('graff', [(u0, 0, low), (u1, 0, low), (u1, 0, ym), (u0, 0, ym)], lambda u, v, y: 0xf4f4f4 if y < 1 else 0xe4e4e4, FRONT, uv=[at(name, q, r) for q, r in ((1, 1), (0, 1), (0, 0), (1, 0))])
    k.face('concrete', [(u0, 0, -0.1), (u1, 0, -0.1), (u1, 0, low), (u0, 0, low)], BAREFOOT, FRONT); k.face('concrete', [(u0, -0.05, ym), (u1, -0.05, ym), (u1, -0.05, TOP), (u0, -0.05, TOP)], dim(mixed(cope(0, i), painted(i, 0), 0.4), 0.88), FRONT)
    k.face('concrete', [(u0, -0.05, TOP), (u1, -0.05, TOP), (u1, 0.21, TOP + 0.015), (u0, 0.21, TOP + 0.015)], mixed(cope(0, i), MOSS, 0.2), UP); return k


def gwall1far(): return gfar(1)
def gwall2far(): return gfar(2)
def gwall3far(): return gfar(3)
def gwall4far(): return gfar(4)
def gwall5far(): return gfar(5)
def gwall6far(): return gfar(6)


def gwallfar():
    """One for all six, by its corners' colours alone: the mean of the picture's columns."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(pic.OUT).convert('RGB'), np.float32); k = Kit(); u0, u1, ym = -L / 2, L / 2, TOP - COPE; n = 4
    def mean(j): return sum(int(v) << s for v, s in zip(np.mean([a[y0:y1, x0 + (x1 - x0) * j // (n + 1):x0 + (x1 - x0) * (j + 1) // (n + 1)].mean((0, 1)) for x0, y0, x1, y1 in (pic.CELLS[f'gwall{i}'] for i in range(1, 7))], 0), (16, 8, 0)))
    C = [dim(mean(n - j), 0.92) for j in range(n + 1)]; C[0] = C[n] = mixed(C[0], C[n], 0.5)
    for j in range(n):
        p, q = u0 + L * j / n, u0 + L * (j + 1) / n; k.face('concrete', [(p, 0, PAINTED), (q, 0, PAINTED), (q, 0, ym), (p, 0, ym)], lambda u, v, y: dim(C[round((u - u0) / L * n)], 1.0 if y < 1 else 0.85), FRONT)
    k.face('concrete', [(u0, 0, -0.1), (u1, 0, -0.1), (u1, 0, PAINTED), (u0, 0, PAINTED)], BAREFOOT, FRONT); k.face('concrete', [(u0, -0.05, ym), (u1, -0.05, ym), (u1, -0.05, TOP), (u0, -0.05, TOP)], dim(cope(0, 2), 0.8), FRONT)
    k.face('concrete', [(u0, -0.05, TOP), (u1, -0.05, TOP), (u1, 0.21, TOP + 0.015), (u0, 0.21, TOP + 0.015)], mixed(cope(0, 2), MOSS, 0.2), UP); return k


def gwallcap():
    """The end of the high wall: its cut (16 cm) and the coping's (26 cm), looking to -v; the wall's face is at its left as seen (+u) for an end that faces a coming driver from the left side."""
    k = Kit(); ym = TOP - COPE
    k.face('concrete', [(-DEEP, 0, -0.2), (0, 0, -0.2), (0, 0, ym), (-DEEP, 0, ym)], lambda u, v, y: 0x8d8b76 if y < 0.1 else CONC2, FRONT)
    k.face('concrete', [(-0.21, 0, ym), (0.05, 0, ym), (0.05, 0, TOP), (-0.21, 0, TOP + 0.015)], BROWN2, FRONT); return shaded(k, 0.6, 0.5, 0.0)


# ---------------------------------------------------------------- the creeper on it
GREENS = (0x6c8b52, 0x86a25c, 0x9db56a, 0x587546, 0x7a9455, 0x95a85f); TURNING = (0xb8644f, 0xcf8f56, 0xa9574c); REDS = (0x8f5450, 0xa5635a, 0x7a4a4a, 0xb87a5c, 0x96564f, 0xc4965f)


def leaf(k, P, size, turn, tilt, col, roll=0.0):
    """One leaflet hanging from P: two triangles folded along its rib, its tip down and out, darker at the stem."""
    d = Vector((math.sin(turn), 0, -math.cos(turn))); o = Vector((math.sin(roll), -math.cos(roll), 0)); a = d * math.cos(tilt) + o * math.sin(tilt); n = o * math.cos(tilt) - d * math.sin(tilt); w = a.cross(n)
    P = Vector(P); T = P + a * size; A = P + a * size * 0.46 + w * size * 0.29 - n * size * 0.05; B = P + a * size * 0.46 - w * size * 0.29 - n * size * 0.05
    tint = lambda u, v, y: dim(col, 0.74 if (Vector((u, v, y)) - P).length < 1e-6 else 1.04)
    k.face('paint', [tuple(P), tuple(A), tuple(T)], tint, tuple(n)); k.face('paint', [tuple(P), tuple(T), tuple(B)], lambda u, v, y: dim(tint(u, v, y), 0.94), tuple(n))


CREEP = {1: dict(tongues=((-0.50, 0.46, 0.86), (0.66, 0.34, 0.50), (0.12, 0.16, 0.36)), low=0.22, cols=GREENS, rare=TURNING, share=0.10, under=0x62794a, n=216),
         2: dict(tongues=((0.36, 0.44, 0.74), (-0.80, 0.30, 0.42), (-0.25, 0.14, 0.52)), low=0.20, cols=REDS, rare=(0x8b9a5c, 0xa3a860, 0x748c50), share=0.45, under=0x6e5a44, n=216)}


def hang(u, c):
    """How far under the coping's top the plant reaches at u."""
    h = c['low'] + 0.07 * math.sin(u * 2 * math.pi / 2.5 * 3 + 1) + 0.04 * math.sin(u * 2 * math.pi / 2.5 * 7)
    for m, w, l in c['tongues']: h = max(h, l * max(0, 1 - ((u - m) / w) ** 2) ** 0.6)
    return max(0.05, h)


def creeper(i):
    c = CREEP[i]; k = Kit(seed=40 + i); r = k.rnd; W = 2.5; m = 9; U = [-W / 2 + W * j / m for j in range(m + 1)]; crest = lambda u: TOP + 0.015 + (0.07 * noise(u * 5 + 20, i) if abs(u) < W / 2 - 0.01 else 0.03)
    pick = c['cols'] + c['rare']; deep = lambda u, v, y: dim(mixed(c['under'], pick[int(noise(u * 4 + 9 + y * 3, 5) * (len(pick) - 0.01)) if abs(u) < W / 2 - 0.01 else 0], 0.45), 0.72 if y < TOP - 0.2 else 0.95 if y < TOP else 1.08)
    crown = [crest(u) + (0.10 if j % 2 else 0.05) + 0.06 * max(0, 1 - ((u - c['tongues'][0][0]) / 0.55) ** 2) for j, u in enumerate(U)]; foot = [TOP - hang(u, c) * (0.92 if j % 2 else 0.66) for j, u in enumerate(U)]; foot[-1] = foot[0]; crown[-1] = crown[0]
    for j in range(m):                                              # the mat behind the leaves: over the coping, out in a belly, back to the wall at its jagged foot
        A, B = U[j], U[j + 1]; ya, yb = TOP - 0.08, TOP - 0.08
        k.face('paint', [(A, -0.115, ya), (B, -0.115, yb), (B, 0.0, crown[j + 1]), (A, 0.0, crown[j])], deep, (0, -0.8, 0.6)); k.face('paint', [(A, -0.07, foot[j]), (B, -0.07, foot[j + 1]), (B, -0.115, yb), (A, -0.115, ya)], deep, FRONT)
    for q, w, l in c['tongues'][:2]:                                # bare stems, hanging on below the leaves
        u = q + r.uniform(-0.1, 0.1); y = TOP - l * 0.75; e = u + r.uniform(-0.12, 0.12); k.face('paint', [(u - 0.008, -0.03, y), (u + 0.008, -0.03, y), (e, -0.012, y - 0.42)], 0x7b6552, FRONT)
    spots, n = [], c['n'] // 3                                      # hands of three leaflets from one stem, evenly over all that is to be covered
    A, B = 18, 28; T = [q for q, t in enumerate(c['tongues']) for _ in range(round(t[1] * t[2] * 26))]
    for j in range(A): spots.append(((-W / 2 + W * (j + r.uniform(0.2, 0.8)) / A, r.uniform(-0.07, 0.04), TOP + r.uniform(0.11, 0.19)), r.uniform(0.55, 0.95)))                       # (on the coping, looking up)
    for j in range(B): u = -W / 2 + W * (j + r.uniform(0.25, 0.75)) / B; spots.append(((u, -0.125 - r.uniform(0, 0.04), TOP + 0.05 - (c['low'] * (0.95 if j % 2 else 0.35))), r.uniform(0.15, 0.45)))
    for j in range(n - A - B):                                      # (down the tongues, one below the other)
        q, w, l = c['tongues'][T[int((j + 0.5) / (n - A - B) * len(T))]]; g = T.index(T[int((j + 0.5) / (n - A - B) * len(T))]) / len(T) * (n - A - B); h = T.count(T[int((j + 0.5) / (n - A - B) * len(T))]) / len(T) * (n - A - B)
        f = min(1, max(0, (j - g + 0.6) / h)); spots.append(((q + w * (0.62 - 0.45 * f) * (1 if j % 2 else -1) * r.uniform(0.5, 1), -0.115 - r.uniform(0, 0.05), TOP - c['low'] * 0.7 - (l - c['low'] * 0.7 - 0.12) * f), r.uniform(0.10, 0.35)))
    for P, tilt in spots:
        size = r.uniform(0.115, 0.165); turn = r.uniform(-0.45, 0.45); col = dim(r.choice(c['rare'] if r.random() < c['share'] else c['cols']), r.uniform(0.88, 1.10)); roll = r.uniform(-0.3, 0.3)
        for q in (-1, 0, 1): leaf(k, P, size * (1.0 if q == 0 else 0.84), turn + q * r.uniform(0.75, 1.0), tilt + r.uniform(-0.12, 0.12), dim(col, r.uniform(0.95, 1.05)), roll + q * 0.15)
    return k.shade(reach=0.35, rays=24, strength=0.5, others=[gwall(1)])


def creeper1(): return creeper(1)
def creeper2(): return creeper(2)


def crfar(which):
    """The same outline as a sheet: a jagged foot, a crest, patches of its colours, its top falling back over the coping."""
    k = Kit(seed=60 + which[0]); W = 2.5; n = 9; U = [-W / 2 + W * j / n for j in range(n + 1)]; c = CREEP[which[0]]; r = k.rnd
    pal = [mixed(q, c['under'], 0.30) for w in which for q in CREEP[w]['cols'] + CREEP[w]['rare'][:1]]; r.shuffle(pal); up = [pal[j % len(pal)] for j in range(n + 1)]; low = [pal[(j * 5 + 2) % len(pal)] for j in range(n + 1)]; up[n], low[n] = up[0], low[0]
    foot = [TOP + 0.03 - hang(u, c) * (1.12 if j % 2 else 0.72) for j, u in enumerate(U)]; ridge = [TOP + (0.15 if j % 2 else 0.07) for j in range(n + 1)]; foot[n], ridge[n] = foot[0], ridge[0]
    for j in range(n): k.face('paint', [(U[j], -0.10, foot[j]), (U[j + 1], -0.10, foot[j + 1]), (U[j + 1], -0.05, ridge[j + 1]), (U[j], -0.05, ridge[j])], lambda u, v, y: dim((up if y > TOP else low)[round((u + W / 2) / W * n)], 1.0 if y > TOP else 0.84), FRONT)
    k.face('paint', [(U[0], -0.05, TOP + 0.09), (U[n], -0.05, TOP + 0.09), (U[n], 0.18, TOP + 0.03), (U[0], 0.18, TOP + 0.03)], up[0], UP); return k


def creeper1far(): return crfar((1,))
def creeper2far(): return crfar((2,))
def creeperfar(): return crfar((1, 2))


# ---------------------------------------------------------------- the low wall round the gravel
def streaked(u, v, y):
    """Smooth grey concrete by its corners: rain's lines from the top, algae along the top and the foot."""
    c = dim(BARE, 0.92 + 0.12 * noise(u * 1.9 + 4, 2)); s = noise(u * 3.7 + 1, 5)
    if y > GTOP - 0.02: return mixed(c, 0x8b9570, 0.25 + 0.30 * s)
    if y > GTOP - 0.16: return mixed(c, 0x97968a, 0.08 + 0.5 * max(0, s - 0.35))
    if y > 0.3: return mixed(c, 0xa9a79e, 0.6 * max(0, s - 0.45))
    return mixed(c, 0x8c9470, 0.35 + 0.25 * noise(u * 2.3, 8)) if y < 0.1 else c


def gravwall():
    k = Kit(seed=80); u0, u1, s = -G / 2, G / 2, 0.03; n = 7; U = [u0 + s] + [u0 + s + (G - s) * (j + 0.3 * (noise(j, 3) - 0.5)) / n for j in range(1, n)] + [u1]; Y = [-0.3, 0.07, 0.42, GTOP - 0.14, GTOP - 0.015]
    for a, b in zip(U, U[1:]):
        for c, d in zip(Y, Y[1:]): k.face('concrete', [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)], streaked, FRONT)
    k.face('concrete', [(u0 + s, 0, Y[-1]), (u1, 0, Y[-1]), (u1, 0.015, GTOP), (u0 + s, 0.015, GTOP)], lambda u, v, y: mixed(BARE, MOSS, 0.3), (0, -0.7, 0.7))
    for a, b in ((U[0], U[3]), (U[3], u1)): k.face('concrete', [(a, 0.015, GTOP), (b, 0.015, GTOP), (b, GDEEP, GTOP), (a, GDEEP, GTOP)], lambda u, v, y: mixed(BARE, MOSS, 0.15 + 0.4 * noise(u + v * 9, 4)), UP)
    k.face('concrete', [(u0, 0.02, -0.1), (u0 + s, 0.02, -0.1), (u0 + s, 0.02, GTOP - 0.02), (u0, 0.02, GTOP - 0.02)], SEAM, FRONT)
    k.face('concrete', [(u0, GDEEP, -0.2), (u1, GDEEP, -0.2), (u1, GDEEP, GTOP), (u0, GDEEP, GTOP)], lambda u, v, y: 0x8f9276 if y < 0.3 else CONC, BACK)
    return shaded(k, 0.7, 0.4, 0.0)


def gravwallfar():
    k = Kit(); u0, u1 = -G / 2, G / 2
    k.face('concrete', [(u0, 0, -0.3), (u1, 0, -0.3), (u1, 0, 0.42), (u0, 0, 0.42)], lambda u, v, y: 0x9fa189 if y < 0 else 0xcccbc4, FRONT); k.face('concrete', [(u0, 0, 0.42), (u1, 0, 0.42), (u1, 0, GTOP), (u0, 0, GTOP)], lambda u, v, y: 0xcccbc4 if y < 0.5 else 0xb9bba8, FRONT)
    k.face('concrete', [(u0, 0, GTOP), (u1, 0, GTOP), (u1, GDEEP, GTOP), (u0, GDEEP, GTOP)], mixed(BARE, MOSS, 0.3), UP); return k


def gravcap():
    """The square end of that wall, looking to -v, 18 cm wide, its middle at u = 0."""
    k = Kit(); k.face('concrete', [(-GDEEP / 2, 0, -0.3), (GDEEP / 2, 0, -0.3), (GDEEP / 2, 0, GTOP), (-GDEEP / 2, 0, GTOP)], lambda u, v, y: 0x9a9c84 if y < 0.1 else BARE, FRONT); return shaded(k, 0.6, 0.4, 0.0)


# ---------------------------------------------------------------- the single painted pieces
def piece(n, wide, whole=False, high=GTOP - 0.02):
    """One of the picture's small cells on a wall: cut round its paint (a fan of a few triangles), its foot level with the ground."""
    name = f'gravpiece{n}'; x0, y0, x1, y1 = pic.CELLS[name]; w, h = x1 - x0, y1 - y0; k = Kit()
    p = [(1.5, 1.5), (w - 1.5, 1.5), (w - 1.5, h - 1.5), (1.5, h - 1.5)] if whole else pic.hull(name)
    pts = [(wide * (0.5 - a / w), OFF, high * (1 - b / h)) for a, b in p]; uv = [((x0 + a) / pic.W, 1 - (y0 + b) / pic.H) for a, b in p]
    for j in range(1, len(p) - 1): k.face('graff', [pts[0], pts[j], pts[j + 1]], PAINT, FRONT, uv=[uv[0], uv[j], uv[j + 1]])
    return k


def gravpiece1(): return piece(1, 4.04, True)
def gravpiece2(): return piece(2, 2.45)
def gravpiece3(): return piece(3, 2.60)
def gravpiece4(): return piece(4, 3.20)
def gravpiece5(): return piece(5, 2.10)


# ---------------------------------------------------------------- flat marks on the blocks
def ragged(k, part, pts, col, lean=0.0, seed=1, jag=0.02, fade=None, much=0.45, ring=0.0, off=OFF):
    """A flat patch of paint with a worn edge: pts [(u, y)...] round it, each edge broken at its middle; as a fan from its own middle. fade: what its rim goes
    towards, by `much`; ring: so far out from the middle (0..1) the colour stays whole, as a can's mist does (three times the triangles)."""
    r = random.Random(seed); q = []
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]): q += [(a, b), ((a + c) / 2 + r.uniform(-jag, jag), (b + d) / 2 + r.uniform(-jag, jag))]
    m = (sum(a for a, b in q) / len(q), sum(b for a, b in q) / len(q)); P = lambda a: (a[0], off + a[1] * lean, a[1]); rim = dim(mixed(col, fade or col, much if fade else 0), 0.97); C = {}
    def put(*w): k.face(part, [P(a) for a, _ in w], lambda u, v, y: next(c for a, c in w if abs(a[0] - u) + abs(a[1] - y) < 1e-9), FRONT)
    inner = [(m[0] + (a - m[0]) * ring * (z := r.uniform(0.85, 1.15)), m[1] + (b - m[1]) * ring * z) for a, b in q]
    for i in range(len(q)):
        j = (i + 1) % len(q)
        if ring: put((m, col), (inner[i], col), (inner[j], col)); put((inner[i], col), (q[i], rim), (q[j], rim), (inner[j], col))
        else: put((m, col), (q[i], rim), (q[j], rim))


def ribbon(k, path, w, col, lean=0.0, n=5):
    """A sprayed line, w wide, through points (u, y)."""
    q = pic.smooth(path, n); e = []
    for i, (a, b) in enumerate(q):
        (c, d), (f, g) = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]; l = math.hypot(f - c, g - d) or 1; nx, ny = -(g - d) / l * w / 2, (f - c) / l * w / 2; e.append(((a + nx, OFF + (b + ny) * lean, b + ny), (a - nx, OFF + (b - ny) * lean, b - ny)))
    for (a, b), (c, d) in zip(e, e[1:]): k.face('concrete', [a, b, d, c], col, FRONT)


def greenpatch():
    """A long green lozenge rolled on an old grey block, pointed towards the driving direction (-u on the left)."""
    k = Kit(); ragged(k, 'concrete', [(-0.98, 0.42), (-0.55, 0.62), (0.30, 0.69), (0.86, 0.66), (0.92, 0.40), (0.80, 0.16), (0.10, 0.13), (-0.60, 0.24)], 0x7cbf7e, seed=3, jag=0.035, fade=0x97b98a, ring=0.8); return k


def redstripes():
    """Slanted stripes over two blocks, 5 m, worn off at the foot and in flakes: brown-red ones and off-white ones between them."""
    k = Kit(seed=5); r = k.rnd; y0, y1, n, w, lean = 0.05, 0.82, 9, 0.30, 0.46
    for j in range(n):
        for z, col in ((0.0, 0x9c625c), (w, 0xc2beb4)):
            u = -2.5 + (5.0 - lean) * j / (n - 1) * 0.94 + z * 0.98 + 0.02; a, b = y0 + r.uniform(0, 0.10), y1 - r.uniform(0, 0.03)
            ragged(k, 'concrete', [(u + lean * (a - y0), a), (u + w * 0.94 + lean * (a - y0), a + r.uniform(-0.03, 0.05)), (u + w * 0.94 + lean * (b - y0), b), (u + lean * (b - y0), b)], dim(col, r.uniform(0.90, 1.05)), seed=70 + j, jag=0.018, fade=0xa7a397) if j < n - 1 or z == 0 else None
    return k


def twostripes():
    """Two slanted dark red bars on the first block of a pale old wall."""
    k = Kit(seed=6)
    for j, u in enumerate((-0.52, 0.12)): ragged(k, 'concrete', [(u, 0.06), (u + 0.27, 0.05 + 0.03 * j), (u + 0.57, 0.68), (u + 0.31, 0.70)], 0x8f4a46, seed=90 + j, jag=0.02, fade=0xc9b6aa, ring=0.7)
    return k


def orangepatch():
    """Ochre and orange sprayed over a white block's face (which leans back 7 cm over its height), its rim thinning into the white."""
    k = Kit(); ragged(k, 'concrete', [(-1.10, 0.30), (-1.02, 0.54), (-0.5, 0.63), (0.2, 0.60), (0.72, 0.64), (1.10, 0.48), (1.06, 0.22), (0.42, 0.13), (-0.35, 0.18)], 0xdf9c56, 0.105, 4, 0.05, 0xe9e6df, 0.72, 0.62)
    ragged(k, 'concrete', [(0.34, 0.56), (0.80, 0.54), (0.90, 0.34), (0.48, 0.24)], 0xd47c58, 0.105, 6, 0.04, 0xdf9c56, 0.85, off=OFF - 0.005); return k


def neonmark():
    """Bright green spray, half a metre."""
    k = Kit(); ragged(k, 'paint', [(-0.22, 0.20), (-0.24, 0.52), (-0.06, 0.66), (0.17, 0.60), (0.24, 0.36), (0.12, 0.16)], 0x9bf052, seed=8, jag=0.03, fade=0xb4b8a0, much=0.6, ring=0.7); return k


def coil(u0, u1, y, r, n, seed):
    """A line written in loops, as a pen is tried: from u0 to u1, n loops of r, each its own size. It says nothing."""
    q = random.Random(seed); z = [q.uniform(0.7, 1.25) for _ in range(n + 1)]; m = n * 7
    return [(u0 + (u1 - u0) * i / m + r * 0.9 * math.sin(2 * math.pi * i / 7) * z[i // 7], y + r * math.cos(2 * math.pi * i / 7) * z[i // 7]) for i in range(m + 1)]


def scrawl():
    """Loops and a stroke under them, in a pale lilac grey."""
    k = Kit(); ribbon(k, coil(0.62, -0.60, 0.47, 0.15, 5, 2), 0.030, 0xc3bbcf, n=2); ribbon(k, [(0.60, 0.22), (0.1, 0.25), (-0.62, 0.20)], 0.030, 0xc3bbcf, n=3); return k


def scrawlgreen():
    """A faded pale green line in long loops that runs on over a white block (leaning as those do)."""
    k = Kit(); ribbon(k, coil(1.05, -1.05, 0.40, 0.17, 5, 7), 0.036, 0xa9cfa4, 0.105, n=2); return k


def startflake():
    """Where the white paint has come off two blocks of the wall after the start: grey concrete in one ragged field and a few islands round it."""
    k = Kit(seed=9); g = 0xb3b1a8
    ragged(k, 'concrete', [(-1.75, 0.34), (-1.55, 0.62), (-1.12, 0.52), (-0.88, 0.74), (-0.42, 0.66), (-0.10, 0.44), (-0.32, 0.20), (-0.80, 0.26), (-1.18, 0.12)], g, seed=31, jag=0.06, fade=0x9d9a90, much=0.4)
    ragged(k, 'concrete', [(-0.22, 0.42), (0.10, 0.66), (0.46, 0.56), (0.92, 0.70), (1.22, 0.46), (1.02, 0.18), (0.52, 0.28), (0.12, 0.14)], dim(g, 0.95), seed=33, jag=0.06, fade=0xa7a59b, much=0.4, off=OFF - 0.003)
    for u, y, z in ((1.52, 0.34, 0.15), (1.42, 0.66, 0.08), (-0.12, 0.76, 0.07)): ragged(k, 'concrete', [(u + z * 1.4 * math.cos(q), y + z * math.sin(q)) for q in (0.3, 1.7, 2.9, 4.3)], g, seed=round(u * 50), jag=z * 0.25)
    return k


if __name__ == '__main__':
    bake('graffiti', {f.__name__: f for f in (gwall1, gwall2, gwall3, gwall4, gwall5, gwall6, gwall1far, gwall2far, gwall3far, gwall4far, gwall5far, gwall6far, gwallfar, gwallcap, creeper1, creeper2, creeper1far, creeper2far, creeperfar,
                                             gravwall, gravwallfar, gravcap, gravpiece1, gravpiece2, gravpiece3, gravpiece4, gravpiece5, greenpatch, redstripes, twostripes, orangepatch, neonmark, scrawl, scrawlgreen, startflake)})
