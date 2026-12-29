"""Biķernieki's walls and tyres (Martin, 24 Dec 2026: "go frame by frame to add all the details in blender, as much as you can see"), each kind
measured on street photographs and the two videos and made here from nothing: no picture, no firm's name.

    /path/to/python-with-bpy tools/riga/bikernieki/blender/walls.py [names]        -> public/data/riga/bake/bikwalls.bin

A bay lies along u from -L/2 to L/2, its driver's face at v = 0 (its foot; what leans back leans to +v), its foot 5 cm in the ground. Lengths L
(the length of a real block, so a joint falls at every bay's end):

    block1 .. block3   2.50   bare old blocks along the forest, 0.6 m over the grass: a rough broken top edge, two fork slots at the foot, drips, lichen, some moss
    long1 .. long3     4.00   the same casting in the longer length some photographs gave (3.7 to 4.1 m); where two could be held together closely it was 2.4 to 2.6 m
    mossy1, mossy2     3.00   0.62 m, a thick cap of moss hanging over the face
    painted1, painted2 2.45   white blocks on the right before the pit straight, 0.64 m, the face leaning back, joints open at the top
    jersey1 .. jersey3 2.45   the white jersey blocks: a 15 cm foot, a hollow curve, a top 18 cm wide, 0.96 m high, 0.62 m deep. 1 whole paint, 2 a little worn, 3 mostly bare
    jerseygrey1, 2     2.45   the same block never painted, its foot sunk in the grass (0.83 m show), its lower half dark with damp: on the right from m 1510 to 1640 for certain
    pitwall            5.00   the smooth grey pit wall, 0.9 m (its panels are really 4 m: panel1 and panel2 have that rhythm)
    panel1, panel2     4.00   the same smooth panels under the catch fence on the left after the start, a post at every joint
    tallpanel          4.00   two panels of 2 m, 1.2 m high, rust run down from the top edge
    whitewall          5.00   the thick white wall at the end of the pit straight, 0.9 m, its paint off in chips
    oldwall            5.00   the low old wall under the rusty fence, 0.8 m
    beltwall1, 2       5.00   concrete faced with a sheet of conveyor belt held by two rows of washers: 1 black, 2 brown-red
    belttyres1, 2      5.00   a row of eight stacks of tyres, 1.1 m high and 0.7 m deep, belt drawn along most of it
    tyrestack1 .. 3           one free stack, 0.62 m across; tyrered1 three tyres painted rusty red; tyreblock1 2.4 m of bound tyres, two rows deep

Every kind has a <name>far (the red belt beltredfar, the red tyres tyreredfar), its colours the mean of the near ones' own faces.
A face is upright strips between lines that stand where something is to be seen (a drip, a slot, a chip), so a hundred triangles do for a block.
Heights are what shows over the grass: no street photograph's own scale is to be trusted (it was off by up to three), so they were read against people, a tyre
and the blocks' own length.
"""
from functools import lru_cache

from bik import *
from bik import shaded as shade
from mathutils.geometry import delaunay_2d_cdt                    # (after bik.py, which brings Blender)

UNDER = -0.05                                                     # (how deep the foot goes: a bay on uneven ground shows no gap)
DARK, LICHEN, OCHRE = 0x4a4741, 0xd3d1c2, 0x9d8a6c
MOSSY, MOSSD = 0x868d44, 0x50562f                                # (the crest in the light, and what hangs in the shade)


# ---------------------------------------------------------------- what every face is made of
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x


def noise(x, y, seed=0):
    """A soft value noise, -1 to 1, one step a unit."""
    def h(i, j):
        q = math.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
        return (q - math.floor(q)) * 2 - 1
    i, j = math.floor(x), math.floor(y); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def inside(p, poly):
    x, y = p; c = False
    for i in range(len(poly)):
        (a, b), (d, e) = poly[i - 1], poly[i]
        if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a: c = not c
    return c


def net(k, part, outline, tint, place, nor, pts=(), lines=(), regions=()):
    """A surface as triangles between the points given: outline [(u, y)...] round it, pts loose points, lines of points kept as edges, regions
    [(polygon, colour or function or None: a hole)...] with hard edges. tint(u, y) the colour of a corner, place(u, y) -> (u, v, y)."""
    V, E = [], []
    def chain(ps, shut):
        o = len(V); V.extend(ps); E.extend((o + i, o + i + 1) for i in range(len(ps) - 1))
        if shut: E.append((o + len(ps) - 1, o))
    chain(outline, True)
    for poly, _ in regions: chain(poly, True)
    for l in lines: chain(l, False)
    V.extend(pts)
    v2, _, fs, *_ = delaunay_2d_cdt([Vector(p) for p in V], E, [], 0, 2e-3, True)
    for f in fs:
        q = [(v2[i][0], v2[i][1]) for i in f]
        c = (sum(p[0] for p in q) / 3, sum(p[1] for p in q) / 3)
        if abs((q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1])) < 2e-5 or not inside(c, outline): continue
        fn = tint
        for poly, col in regions:
            if inside(c, poly): fn = col
        if fn is None: continue
        k._smooth(part, [place(*p) for p in q], [nor(*p) for p in q], [soft(fn(*p) if callable(fn) else fn) for p in q])


def blob(rnd, u, y, r, n=7, flat=1.0, rough=0.35):
    """A ragged round outline."""
    a0 = rnd.random() * 6.28
    return [(u + r * s * math.cos(a), y + r * s * flat * math.sin(a)) for i in range(n) for s, a in [(1 + rough * (rnd.random() * 2 - 1), a0 + 6.2832 * (i + 0.3 * rnd.random()) / n)]]


def disc(k, part, u, v, y, r, col, n=6):
    """A washer flat on a wall, looking at the driver."""
    ring = [(u + r * math.cos(6.2832 * i / n + 0.3), v, y + r * math.sin(6.2832 * i / n + 0.3)) for i in range(n)]
    for i in range(1, n - 1): k.face(part, [ring[0], ring[i], ring[i + 1]], lambda a, b, c: dim(col, 1.08 if c > y else 0.86), FRONT)


# ---------------------------------------------------------------- an upright block or panel
def shaded(k, **q):
    """The shade where shapes meet, and only then what lies flat on a face (a chip, a scrape, lichen): under it a corner would go black."""
    shade(k, **q); k.f += getattr(k, 'flat', []); k.flat = []; return k


def lie(k, part, poly, col, place, n, rim=None):
    """A flat ragged patch on a face: poly [(a, y)...] a fan round its first point; col a hex or a function (a, y), rim the same for its outline."""
    low = lambda c, y: tuple(q * (0.80 + 0.20 * clamp(y / 0.25)) for q in soft(c)); k.flat = getattr(k, 'flat', [])          # (the shade that stands low on every face)
    for i in range(1, len(poly) - 1):
        q = [poly[0], poly[i], poly[i + 1]]; m = len(k.f)
        k._smooth(part, [place(*p) for p in q], [n] * 3, [low((lambda c: c(*p) if callable(c) else c)(rim if rim is not None and j else col), place(*p)[2]) for j, p in enumerate(q)])
        if len(k.f) > m: k.flat.append(k.f.pop())


def ragged(r, u, y, w, h, n=7, rough=0.45):
    """The outline of a ragged patch w wide and h high, a middle point first, closed: 7 corners make 7 triangles."""
    q = blob(r, 0, 0, 0.5, n, 1.0, rough); q = [(u + a * w, y + b * h) for a, b in q]; return [(u, y)] + q + q[:1]


def chipped(r, n, size, h, y0, y1):
    """Where paint is chipped off, [(a, y, how wide)...]: in handfuls, most of them low, under the top edge and by the joints, where a wall is hit; many small, a few big."""
    out = []
    while len(out) < n:
        g = r.random(); a, y = h * (2 * r.random() - 1), y0 + (y1 - y0) * (0.1 + 0.8 * r.random())
        if g < 0.35: y = y0 + 0.02 + 0.12 * r.random()
        elif g < 0.55: y = y1 - 0.03 * r.random()
        elif g < 0.75: a = h * (1 if r.random() < 0.5 else -1)
        for _ in range(min(n - len(out), 2 + int(4 * r.random()))):
            w = size * (0.3 + 1.2 * r.random() ** 3); q, p = a + 0.16 * r.gauss(0, 1), y + 0.05 * r.gauss(0, 1); out.append((clamp(q, -h + w * 0.6, h - w * 0.6), clamp(p, y0 + 0.3 * w, y1 - 0.45 * w), w))
    return out


def chip4(r, a, y, w):
    """A chip's outline: four uneven corners, wider than high."""
    b = w * (0.35 + 0.35 * r.random()); q = lambda: 0.35 * (r.random() - 0.5); return [(a + w * (sx * 0.5 + q() * 0.6), y + b * (sy * 0.5 + q())) for sx, sy in ((-1, -0.2), (-0.1, -1), (1, 0.1), (0.2, 1))]


def strips(k, part, lines, foot, tint, place, n):
    """A flat face as strips between upright lines [(a, [heights from the foot up])...]: each strip has the colours of its own two sides, so the weather
    stands upright on it as it does on a wall, and nothing on it looks bent. foot(i): where strip i begins (over a slot higher). tint(i, a, y)."""
    for i in range(len(lines) - 1):
        (a0, A), (a1, B) = lines[i], lines[i + 1]; f = foot(i)
        A, B = [f] + [y for y in A if y > f + 0.03], [f] + [y for y in B if y > f + 0.03]; j = q = 0
        while j < len(A) - 1 or q < len(B) - 1:
            if q == len(B) - 1 or (j < len(A) - 1 and A[j + 1] - A[-1] <= B[q + 1] - B[-1]): t = [(a0, A[j]), (a1, B[q]), (a0, A[j + 1])]; j += 1
            else: t = [(a0, A[j]), (a1, B[q]), (a1, B[q + 1])]; q += 1
            k._smooth(part, [place(*p) for p in t], [n] * 3, [soft(tint(i, *p)) for p in t])


def block(L, H, T, seed, base, lean=0.04, gap=0.014, part='concrete', foot=(DARK, 0.3, 0.55), edge=0.35, uneven=0.010, chips=1, chip=0.04, drips=3, drip=DARK, dripw=0.09, dript=0.6,
          slots=(), more=2, wear=0.05, bands=0.10, spots=(), peel=(), scrapes=(), scuffs=(), flecks=None, tongues=None, chamfer=0.022, corners=0.0, topcol=None, tip=0.0, back=True, under=UNDER,
          joint=0x35332f, extra=None, k=None, u=0.0, grey=0.0):
    """One block of concrete L long over its joint, H high, T thick at the foot, its flat face leaning back by `lean`.
    foot (colour, how high, how much) the damp and earth at its foot; drips dark runs from the top edge, each sharp on one side; edge how dark the top's edge is;
    chips pieces broken out of that edge; slots (u, width, height) for a lift's forks; more: upright lines more, for the weather's own bands (`bands`: how far the
    strips between them stand apart); flat on the face: spots soft patches (u, y, r, colour, how much), peel hard-edged ones (u, y, width, height, colour),
    scrapes pale marks a car left (u, y, length, height), scuffs strokes of its rubber (u0, u1, y, how dark), flecks (how many, colour, size) chips the
    size of a hand and less; tongues (how many, colour, the longest) of rust hanging from under the top edge;
    corners how far the joints open at the top; tip: how much higher its right end is."""
    r = random.Random(seed); k = k or Kit(seed=seed); O = u; e = L / 2 - gap; h = e - chamfer; Y = lambda a: H + tip * a / L
    F = lambda y: lean * clamp(y / H); place = lambda a, y: (O + a, F(y), y); flat = lambda a, y: (O + a, F(y) - 0.004, y); n = tuple(Vector((0, -H, lean)).normalized())
    # its upright lines: the slots' sides, the drips (a sharp side and a soft one), the chips, and some between
    at = {-h: 0.0, h: 0.0}; run = {}
    for su, sw, sh in slots: at[su - sw / 2] = at[su + sw / 2] = -uneven * r.random()
    def free(q, d): return min(abs(q - a) for a in at) > d
    for i in range(drips):
        q = -h + 2 * h * (i + 0.15 + 0.7 * r.random()) / max(1, drips); near = min(at, key=lambda a: abs(a - q))
        if abs(near - q) < 0.09 and abs(near) < h - 1e-6: q = near
        s = 1 if r.random() < 0.5 else -1; w = dripw * (0.7 + 0.9 * r.random())
        if abs(q + s * w) > h - 0.03: s = -s
        at.setdefault(q, -uneven * r.random()); run[q] = (s, min(H * 0.93, H * dript * (0.45 + 0.9 * r.random())), 0.35 + 0.45 * r.random())
        if free(q + s * w, 0.05): at[q + s * w] = -uneven * r.random()
    for i in range(chips):
        q = -h + 2 * h * (i + 0.2 + 0.6 * r.random()) / chips; q = min(at, key=lambda a: abs(a - q) + (9 if abs(a) > h - 1e-6 or a in run else 0)) if not free(q, 0.12) else q
        if abs(q) < h - 0.05: at[q] = -chip * (0.6 + 0.6 * r.random())
    for i in range(more):
        q = max((-h + 2 * h * r.random() for _ in range(12)), key=lambda q: min(abs(q - a) for a in at)); at[q] = -uneven * r.random()
    if corners: at[-h] = at[h] = -corners; at[-h + 0.10 + 0.05 * r.random()] = 0.0; at[h - 0.08 - 0.06 * r.random()] = 0.0
    us = sorted(at); fc, fh, fk = foot; tone = [1 + bands * (r.random() * 2 - 1) for _ in us]
    def plain(a, y):
        c = dim(base, 1 + wear * noise(a * 1.1 + 5, y * 1.6, seed) + 0.6 * wear * noise(a * 4.1, y * 1.3, seed + 3))
        if grey: c = mixed(c, dim(c, 0.72), grey * clamp(0.5 + noise(a * 0.9, y * 0.7, seed + 21)))
        c = mixed(c, dim(c, 0.55), edge * clamp(1 - (Y(a) - y) / 0.05)); return mixed(c, fc, fk * clamp(1 - y / fh) ** 0.9 * (1 + 0.3 * noise(a * 2.3, 1, seed + 9)))
    def tint(i, a, y):
        c = dim(plain(a, y), tone[i])
        for q, (s, l, d) in run.items():
            if abs(a - q) < 1e-6 and us[i + (s < 0)] == q: c = mixed(c, drip, d * clamp((y - (H - l)) / l) ** 0.6)
        return c
    lines = []
    for a in us:
        t = Y(a) + at[a]; m = [min(H * 0.6, fh) * (0.75 + 0.6 * r.random()) if fk else H * (0.3 + 0.3 * r.random())]
        if a in run: m.append(H - run[a][1])
        elif edge and r.random() < 0.75: m.append(t - 0.05 - 0.16 * r.random())
        m.sort(); m = [y for j, y in enumerate(m) if y < t - 0.04 and (not j or y - m[j - 1] > 0.05)]; lines.append((a, m + [t]))
    def low(i):
        m = (us[i] + us[i + 1]) / 2
        for su, sw, sh in slots:
            if abs(m - su) < sw / 2: return sh
        return under
    strips(k, part, lines, low, tint, place, n)
    for su, sw, sh in slots: k.face(part, [(O + su - sw / 2 - 0.05, 0.035, under), (O + su + sw / 2 + 0.05, 0.035, under), (O + su + sw / 2 + 0.05, 0.035, sh + 0.05), (O + su - sw / 2 - 0.05, 0.035, sh + 0.05)], 0x3d3a35, FRONT)
    # what lies on the face
    for su, sy, sr, sc, sk in spots: lie(k, part, ragged(r, su, sy, sr * 2, sr * 1.7, 7, 0.5), mixed(plain(su, sy), sc, sk), flat, n, rim=plain)
    for su, sy, w, t, sc in peel: lie(k, part, ragged(r, su, sy, w, t, 7, 0.55)[1:-1], lambda a, y, c=sc: mixed(dim(c, 1 + 0.12 * noise(a * 7, y * 7, seed + 4)), DARK, 0.4 * clamp(1 - y / 0.15)), flat, n)
    for su, sy, sl, sh in scrapes: lie(k, part, [(su - sl / 2, sy), (su - sl * 0.3, sy - sh * 0.7), (su + sl * 0.35, sy - sh * 0.4), (su + sl / 2, sy + sh * 0.4), (su - sl * 0.1, sy + sh * 0.3)], mixed(base, 0xe6e3da, 0.4), flat, n)
    for a0, a1, sy, sk in scuffs: q = 0.006 + 0.010 * r.random(); lie(k, part, [(a0, sy), (a0 + 0.4 * (a1 - a0), sy - q), (a1, sy + 0.02 * (r.random() - 0.3)), (a0 + 0.55 * (a1 - a0), sy + 0.6 * q)], mixed(base, 0x3a3a3e, sk), flat, n)
    if tongues:
        m = tongues[0]; x = [-h + 2 * h * (i + 0.5 * r.random()) / m for i in range(m)]
        for i, a in enumerate(x):                               # (thick ones and thin ones, short and long, and none for a hand's width now and then)
            if noise(a * 1.7, 4, seed) < -0.45: continue
            w = 0.022 + 0.06 * r.random() ** 1.5; l = tongues[2] * (0.25 + 0.75 * r.random()) * clamp(0.75 + 0.6 * noise(a * 1.3, 9, seed)); t = Y(a) - 0.02 - 0.05 * r.random(); c = mixed(plain(a, t), tongues[1], 0.45 + 0.4 * r.random())
            if a + w > h: continue
            lie(k, part, [(a, t), (a + w, t - 0.012 * r.random()), (a + w * (0.3 + 0.4 * r.random()), t - l)], lambda u, y, c=c, t=t, l=l: c if y > t - 0.5 * l else mixed(c, plain(u, y), 0.8), lambda u, y, i=i: (O + u, F(y) - 0.004 - 0.002 * (i % 3), y), n)
    if flecks:
        for a, y, w in chipped(r, flecks[0], flecks[2], h, 0.03, H - corners):
            if any(abs(a - su) < (sw + w) / 2 and y < sh + w * 0.4 for su, sw, sh in slots): continue
            lie(k, part, chip4(r, a, y, w), dim(flecks[1], 0.85 + 0.35 * r.random()), flat, n)
    # its two upright edges, broken off, the block's ends, and the dark of the joint
    for s in (-1, 1):
        y1 = Y(s * h) + at[s * h]; side = lambda a, v, y: dim(plain(s * h, clamp(y, 0, H)), 0.86)
        k.face(part, [(O + s * h, F(under), under), (O + s * h, F(y1), y1), (O + s * e, F(y1) + chamfer, y1 - 0.004), (O + s * e, chamfer, under)], side, (s * 0.7, -0.7, 0))
        k.face(part, [(O + s * e, chamfer, under), (O + s * e, F(y1) + chamfer, y1 - 0.004), (O + s * e, T - lean * 0.6, H - 0.01), (O + s * e, T, under)], lambda a, v, y: dim(base, 0.42 if v < 0.12 else 0.62 if y < 0.1 else 0.8), (s, 0, 0))
    if gap > 0.002 and joint is not None: k.face(part, [(O + e, 0.07, under), (O + L / 2 + gap, 0.07, under), (O + L / 2 + gap, 0.07 + lean, H * 0.985), (O + e, 0.07 + lean, H * 0.985)], joint, FRONT)
    # the top: from the broken edge back to one straight line
    tc = topcol or mixed(base, DARK, 0.22); tb = T - lean * 0.6; back2 = [(-h, tb), (0.1 * L, tb), (h, tb)]; ed = [(a, lean) for a in us if abs(at[a]) > 0.004 or abs(a) > h - 1e-6 or r.random() < 0.4]; j = q = 0
    tt = lambda a, v: mixed(dim(tc, 1 + 0.16 * noise(a * 3, v * 5, seed + 6)), base, 0.5 if v < lean + 0.01 else 0); zt = lambda a, v: Y(a) + (at[a] if v < lean + 0.01 else 0)
    while j < len(ed) - 1 or q < 2:
        if q == 2 or (j < len(ed) - 1 and ed[j + 1][0] < back2[q + 1][0] - 0.3): t = [ed[j], ed[j + 1], back2[q]]; j += 1
        else: t = [ed[j], back2[q + 1], back2[q]]; q += 1
        k.face(part, [(O + a, v, zt(a, v)) for a, v in t], lambda a, v, y: tt(a - O, v), UP)
    if back: k.face(part, [(O - e, T, under), (O + e, T, under), (O + e, tb, H), (O - e, tb, H)], lambda a, v, y: dim(base, 0.62 if y < 0.1 else 0.84), BACK)
    if extra: extra(k, r, F, Y)
    return k


def mean(kits, y0, y1, keep=lambda f: f.n[2] < -0.3):
    """The mean colour (light) of the faces that look at the driver between two heights, weighed by their size."""
    s, a = [0.0] * 3, 0.0
    for k in kits:
        for f in k.f:
            if not keep(f): continue
            y = sum(p[1] for p in f.p) / len(f.p)
            if not y0 <= y <= y1: continue
            p = [Vector(q) for q in f.p]; w = sum((p[i] - p[0]).cross(p[i + 1] - p[0]).length / 2 for i in range(1, len(p) - 1))
            for i in range(3): s[i] += w * sum(c[i] for c in f.c) / len(f.c)
            a += w
    return tuple(q / a for q in s) if a else (0.3, 0.3, 0.3)


def far(kits, L, prof, T, gap=0.02, part='concrete', joint=True, ends=False, back=True, near=9.0):
    """A bay from afar: its profile [(v, y)...] from the foot up, straight along, its colours the near ones' means between those heights (of what stands
    before v = near: not of the dark board behind a belt)."""
    k = Kit(); e = L / 2 - (gap if joint else 0); H = prof[-1][1]; ys = [y for _, y in prof]
    col = []
    for i, y in enumerate(ys):
        a, b = (ys[i - 1] if i else y - 0.01), (ys[i + 1] if i + 1 < len(ys) else y + 0.02); col.append(mean(kits, a + 0.35 * (y - a) if i else -1, y + 0.65 * (b - y), lambda f: f.n[2] < -0.3 and min(p[2] for p in f.p) < near))
    top = mean(kits, H - 0.12, H + 0.2, lambda f: f.n[1] > 0.6)
    def quad(pts, cs, out): k.face(part, pts, 0, out); k.f[-1].c = None; f = k.f[-1]; f.c = [cs[min(range(4), key=lambda i: sum((a - b) ** 2 for a, b in zip((pts[i][0], pts[i][2], pts[i][1]), p)))] for p in f.p]
    for i in range(len(prof) - 1):
        (v0, y0), (v1, y1) = prof[i], prof[i + 1]
        quad([(-e, v0, y0), (e, v0, y0), (e, v1, y1), (-e, v1, y1)], [col[i], col[i], col[i + 1], col[i + 1]], (0, -1, 0.01))
    v1 = prof[-1][0]; quad([(-e, v1, H), (e, v1, H), (e, T, H), (-e, T, H)], [top] * 4, UP)
    if back: d = tuple(q * 0.7 for q in col[-1]); quad([(-e, T, ys[0]), (e, T, ys[0]), (e, T, H), (-e, T, H)], [d] * 4, BACK)
    if joint: k.face(part, [(e - 0.02, prof[0][0] + 0.012, ys[0]), (L / 2 + gap + 0.02, prof[0][0] + 0.012, ys[0]), (L / 2 + gap + 0.02, v1 + 0.012, H - 0.005), (e - 0.02, v1 + 0.012, H - 0.005)], 0x4b4843, FRONT)          # (right behind the face: deeper, one looked past it into the open)
    if ends:
        for s in (-1, 1): quad([(s * e, prof[0][0], ys[0]), (s * e, T, ys[0]), (s * e, T, H), (s * e, v1, H)], [tuple(q * 0.8 for q in col[1])] * 4, (s, 0, 0))
    return k


def lit(k, r, g=None, b=None):
    """A far form as light as the near ones are where they change places, measured in the lab from eight sides (their shapes catch the light otherwise)."""
    g = g or r; b = b or r
    for f in k.f: f.c = [(c[0] * r, c[1] * g, c[2] * b) for c in f.c]
    return k


# ---------------------------------------------------------------- moss
def fringe(k, us, Y, lean, H, seed, hang, deep, ends=False, part='concrete', gaps=0.0):
    """Moss along a top edge between the upright lines `us`: a strip of it on the top, lit, and what hangs over the edge in ragged tongues, long and short in
    turn, near black. ends: it thins out to nothing at both. gaps: how often it is bare. deep 0: no strip on the top."""
    r = random.Random(seed); n = len(us) - 1; rows = []
    for i, a in enumerate(us):
        b = 0.0 if ends and i in (0, n) else 0.2 if r.random() < gaps else 1.0
        t = 0.008 + b * hang * (0.7 + 1.3 * r.random() if i % 2 else 0.15 + 0.5 * r.random()); hc = 0.003 + b * (0.006 + 0.012 * r.random())
        rows.append(((a, lean + 0.02 + deep * (0.35 + 0.9 * r.random()) * b, Y(a) + 0.004), (a, lean - 0.004 - 0.008 * b, Y(a) + hc), (a, lean * (1 - t / H) - 0.006, Y(a) - t)))
    for i in range(n):
        g = 0.88 + 0.24 * r.random(); w = r.random(); up = (soft(dim(mixed(MOSSD, MOSSY, 0.5 + 0.3 * w), g)), soft(dim(mixed(MOSSY, 0x8a8c40, 0.5 * w), g))); lo = (soft(dim(mixed(MOSSD, MOSSY, 0.38), g)), soft(dim(MOSSD, g)))
        for j, (c0, c1), n0, n1 in ((0, up, (0, 0.2, 1), (0, -0.4, 0.9)), (1, lo, (0, -0.7, 0.6), (0, -0.98, 0.0)))[0 if deep else 1:]:
            q = [rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]]
            for t in ((0, 1, 2), (0, 2, 3)): k._smooth(part, [q[x] for x in t], [n0 if x < 2 else n1 for x in t], [c0 if x < 2 else c1 for x in t])


def cap(k, L, H, lean, seed, m=11, hang=0.10, deep=0.2, gap=0.016):
    """The moss along the whole of a wall's top."""
    r = random.Random(seed); e = L / 2 - gap; fringe(k, [-e + 2 * e * (i + (0.7 * (r.random() - 0.5) if 0 < i < m else 0)) / m for i in range(m + 1)], lambda a: H, lean, H, seed, hang, deep, gaps=0.2)


def mat(k, r, F, a, y, w, h, n=8, out=0.022):
    """A flat ragged mat of moss at a wall's foot or on its face, w wide and h high: dark, darkest at its edges, a little out from the face in its middle."""
    q = ragged(r, a, y, w, h, n, 0.36)[1:-1]; P = [((u, F(b) - 0.004, max(b, UNDER)), (0.4 * (u - a) / w, -1, 0.4 * (b - y) / h)) for u, b in q]; mid = ((a + 0.1 * w * (r.random() - 0.5), F(y) - out, y + 0.12 * h), (0, -0.9, 0.45)); c = soft(mixed(MOSSD, MOSSY, 0.4))
    for i in range(n): p = (mid, P[i], P[(i + 1) % n]); k._smooth('concrete', [x[0] for x in p], [x[1] for x in p], [c, soft(MOSSD), soft(MOSSD)])


def clumps(where):
    """Moss on a block: where [(u, height, its width, its height)...] mats on the face, (u, None, half its length) a thin fringe over the top edge."""
    def f(k, r, F, Y):
        for a, y, q, *h in where:
            if y is None: fringe(k, [a - q + 2 * q * (i + (0.6 * (r.random() - 0.5) if 0 < i < 6 else 0)) / 6 for i in range(7)], Y, F(Y(a)), Y(a), int(r.random() * 999), 0.045, 0, True)
            else: mat(k, r, F, a, y, q, h[0])
    return f


FORK = lambda d, w=0.26, h=0.06: ((-d, w, h), (d, w, h))


# ---------------------------------------------------------------- the forest's blocks
# (they are set down in any order, so no two may differ more in colour than neighbours do there)
WOODC = (0x928f84, 0x8d8a80, 0x88877e)
@lru_cache(None)
def block1(): return shaded(block(2.5, 0.62, 0.42, 11, WOODC[0], lean=0.03, foot=(DARK, 0.2, 0.5), drips=2, more=2, slots=FORK(0.62), spots=((-0.15, 0.37, 0.14, LICHEN, 0.30),), extra=clumps(((0.80, None, 0.38),)), tip=0.012), ground=UNDER)
@lru_cache(None)
def block2(): return shaded(block(2.5, 0.60, 0.42, 23, WOODC[1], lean=0.03, foot=(DARK, 0.2, 0.5), drips=2, more=2, slots=FORK(0.64), scrapes=((0.35, 0.36, 0.42, 0.022),), extra=clumps(((-0.7, None, 0.42),)), tip=-0.012), ground=UNDER)
@lru_cache(None)
def block3(): return shaded(block(2.5, 0.63, 0.42, 37, WOODC[2], lean=0.03, drips=2, more=1, slots=FORK(0.62), extra=clumps(((0.2, None, 0.45), (-0.95, 0.05, 0.40, 0.15))), foot=(0x44453a, 0.24, 0.55)), ground=UNDER)
def blockfar(): return lit(far([block1(), block2(), block3()], 2.5, [(0, UNDER), (0.009, 0.18), (0.03, 0.615)], 0.40), 1.03)


@lru_cache(None)
def long1(): return shaded(block(4.0, 0.62, 0.42, 41, WOODC[0], lean=0.03, foot=(DARK, 0.2, 0.5), drips=4, more=3, chips=2, slots=FORK(0.95, 0.28), tip=0.014, spots=((-1.45, 0.40, 0.15, LICHEN, 0.32), (0.45, 0.30, 0.17, LICHEN, 0.22)),
                                 extra=clumps(((1.35, None, 0.55), (-0.5, None, 0.4)))), ground=UNDER)
@lru_cache(None)
def long2(): return shaded(block(4.0, 0.60, 0.42, 53, WOODC[1], lean=0.03, foot=(DARK, 0.2, 0.5), drips=4, more=3, chips=2, slots=FORK(0.98, 0.28), tip=-0.012, scrapes=((0.7, 0.42, 0.55, 0.024), (0.95, 0.36, 0.4, 0.018), (0.5, 0.27, 0.45, 0.02)),
                                 spots=((-1.4, 0.32, 0.16, LICHEN, 0.28),), extra=clumps(((-1.0, None, 0.7), (1.55, 0.04, 0.46, 0.15)))), ground=UNDER)
@lru_cache(None)
def long3(): return shaded(block(4.0, 0.63, 0.42, 67, WOODC[2], lean=0.03, drips=4, more=3, chips=2, slots=FORK(0.95, 0.28), foot=(0x44453a, 0.24, 0.55), spots=((-0.5, 0.35, 0.15, LICHEN, 0.28),),
                                 extra=clumps(((0.55, None, 0.6), (-1.6, 0.05, 0.50, 0.16)))), ground=UNDER)
def longfar(): return lit(far([long1(), long2(), long3()], 4.0, [(0, UNDER), (0.009, 0.18), (0.03, 0.615)], 0.40), 1.06)
@lru_cache(None)
def limewall():
    """The same long block under a thin old wash of lime: the first of the wall outside the long right's exit."""
    return shaded(block(4.0, 0.62, 0.42, 59, 0xcfd2cb, lean=0.03, foot=(0x6d6b60, 0.16, 0.5), drips=3, drip=0x8d8b80, more=3, chips=1, slots=FORK(0.95, 0.28), tip=0.01, spots=((-1.2, 0.36, 0.2, WOODC[0], 0.35), (0.6, 0.26, 0.17, WOODC[1], 0.3))), ground=UNDER)
def limewallfar(): return lit(far([limewall()], 4.0, [(0, UNDER), (0.009, 0.18), (0.03, 0.615)], 0.40), 1.06)


# ---------------------------------------------------------------- under moss
def moss_wall(seed, H, base, m, hang, low):
    def ex(k, r, F, Y):
        cap(k, 3.0, H, 0.035, seed + 1, m, hang)
        for q in low: mat(k, r, F, *q)
    return shaded(block(3.0, H, 0.42, seed, base, lean=0.035, gap=0.016, drips=3, dript=0.6, dripw=0.12, chips=0, more=2, slots=FORK(0.72, 0.24, 0.05), foot=(0x4c4e3d, 0.24, 0.6), edge=0.35, drip=0x55564a, extra=ex, topcol=0x565a35), ground=UNDER)
@lru_cache(None)
def mossy1(): return moss_wall(71, 0.62, 0x929086, 14, 0.032, ((-1.05, 0.04, 0.46, 0.13),))
@lru_cache(None)
def mossy2(): return moss_wall(83, 0.63, 0x8d8b82, 14, 0.036, ((0.95, 0.04, 0.48, 0.14),))
def mossyfar():
    ks = [mossy1(), mossy2()]; green = lambda f: f.c[0][1] > f.c[0][0] * 1.08 and f.p[0][1] > 0.32 and f.n[2] < -0.7
    k = far(ks, 3.0, [(0, UNDER), (0.016, 0.28), (0.03, 0.53)], 0.38, gap=0.016, back=False); m, t = mean(ks, 0.32, 0.75, green), mean(ks, 0.55, 0.75, lambda f: f.n[1] > 0.5)
    k.f = [f for f in k.f if f.n[1] < 0.6]                          # (its cap of moss: a strip of its own, and the top)
    k.face('concrete', [(-1.5, 0.012, 0.53), (1.5, 0.012, 0.53), (1.5, 0.018, 0.665), (-1.5, 0.018, 0.665)], 0, FRONT); k.f[-1].c = [tuple(q * 1.1 for q in m)] * 4
    k.face('concrete', [(-1.5, 0.018, 0.665), (1.5, 0.018, 0.665), (1.5, 0.38, 0.63), (-1.5, 0.38, 0.63)], 0, UP); k.f[-1].c = [t] * 4
    k.face('concrete', [(-1.5, 0.42, UNDER), (1.5, 0.42, UNDER), (1.5, 0.38, 0.63), (-1.5, 0.38, 0.63)], 0x77756c, BACK); return lit(k, 1.12)


# ---------------------------------------------------------------- white paint
GREYP = 0x9c9890
@lru_cache(None)
def painted1(): return shaded(block(2.45, 0.64, 0.42, 91, 0xf8f8f5, lean=0.075, gap=0.02, drips=1, dripw=0.06, drip=0xb5b1a5, dript=0.5, edge=0.12, chips=1, chip=0.035, corners=0.055, foot=(0x7a7364, 0.13, 0.7), wear=0.02, bands=0.02, more=1,
                                    slots=((-0.72, 0.13, 0.10), (0.62, 0.14, 0.10)), chamfer=0.03, topcol=0xc3c0b6, flecks=(9, GREYP, 0.045)), ground=UNDER)
@lru_cache(None)
def painted2(): return shaded(block(2.45, 0.63, 0.42, 97, 0xf4f4f0, lean=0.08, gap=0.02, drips=1, dripw=0.06, drip=0xb5b1a5, dript=0.5, edge=0.12, chips=1, chip=0.045, corners=0.07, foot=(0x716b5b, 0.15, 0.75), wear=0.025, bands=0.025, more=1,
                                    slots=((-0.68, 0.14, 0.10), (0.66, 0.13, 0.10)), chamfer=0.03, topcol=0xb9b5aa, tip=0.02, flecks=(11, GREYP, 0.05), peel=((0.98, 0.09, 0.18, 0.10, 0xb9b5ab),)), ground=UNDER)
def paintedfar(): return lit(far([painted1(), painted2()], 2.45, [(0, UNDER), (0.02, 0.17), (0.075, 0.635)], 0.39, gap=0.028), 0.97)


JP = [(0.0, UNDER), (0.0, 0.14), (0.03, 0.16), (0.12, 0.235), (0.19, 0.42), (0.215, 0.90), (0.232, 0.945), (0.27, 0.96)]      # (half a jersey block's outline, from the driver's foot to its top)
JN = [(-1, 0), (-1, 0.05), (-0.66, 0.75), (-0.80, 0.6), (-0.975, 0.22), (-0.99, 0.10), (-0.7, 0.7), (0, 1)]
JW = 0.62


def jersey(seed, base, peel, rows, gap=0.014, dirt=0.6, streaks=4, spots=(), flecks=(18, 0.05), sink=0.0, damp=None, run=0xaaa69b, lip=0.0):
    """sink: how deep it stands in the grass; damp (colour, how high, how much) what darkens its lower half, ragged; run the colour of its streaks; lip how light its top edge is."""
    L = 2.45; r = random.Random(seed); k = Kit(seed=seed); e = L / 2 - gap
    ts = [0.0]
    for (a, b), (c, d) in zip(JP, JP[1:]): ts.append(ts[-1] + math.hypot(c - a, d - b))
    def at(q, t):
        for i in range(len(ts) - 1):
            if t <= ts[i + 1] + 1e-6 or i == len(ts) - 2:
                f = clamp((t - ts[i]) / (ts[i + 1] - ts[i])); return tuple(q[i][j] + (q[i + 1][j] - q[i][j]) * f for j in (0, 1))
    st = [(-e + 2 * e * (i + 0.2 + 0.6 * r.random()) / max(1, streaks), 0.3 + 0.4 * r.random()) for i in range(streaks)]
    def tint(a, t):
        y = at(JP, t)[1]; c = dim(base, 1 + 0.03 * noise(a * 1.3, t * 2, seed) + 0.025 * noise(a * 5, t * 3, seed + 1))
        for q, l in st:
            w = clamp(1 - abs(a - q) / 0.05) * clamp((y - 0.95 + l) / l); c = mixed(c, run, (0.3 if damp is None else 0.55) * w)
        for su, sy, sr, sc, sk in spots: c = mixed(c, sc, sk * clamp(1.2 * (1 - math.hypot(a - su, t - sy) / sr)))
        if damp: y -= sink; c = mixed(c, damp[0], damp[2] * clamp((damp[1] * (1 + 0.35 * noise(a * 2.1, 2, seed + 7)) - y) / 0.22)); c = mixed(c, 0xa09c91, lip * clamp((y + sink - 0.88) / 0.06)); return dim(mixed(c, 0x4a4a3e, 0.6 * clamp(1 - y / 0.10)), 0.84 if abs(a) > e - 0.03 else 1)
        c = mixed(c, 0x8b8578, dirt * clamp((0.17 - y) / 0.05) * (0.85 + 0.3 * noise(a * 2.6, 3, seed)))
        c = mixed(c, 0x7d776a, 0.4 * dirt * clamp(1 - abs(y - 0.19) / 0.07)); c = mixed(c, 0x56524a, 0.75 * dirt * clamp(1 - y / 0.07))
        return dim(c, 0.86) if abs(a) > e - 0.03 else c
    bare = lambda a, t: mixed(dim(0x9c968b, 1 + 0.13 * noise(a * 6, t * 6, seed + 5)), 0x5a5446, 0.6 * clamp(1 - at(JP, t)[1] / 0.12))
    reg = [([(clamp(a, -e, e), clamp(t, 0, ts[-1])) for a, t in p], bare) for p in peel]
    lines = [[(-e, t), (e, t)] for t in ts[1:-1]] + [[(q, ts[-2]), (q, ts[4] + 0.05)] for q, l in st if l > 0.42]
    pts = [(q + s, ts[5] - 0.1) for q, l in st for s in (-0.05, 0.05)] + [(-e + 2 * e * (i + 0.3 + 0.4 * r.random()) / rows, t) for t in (0.62,) for i in range(rows)] + [(su, sy) for su, sy, *_ in spots]
    net(k, 'concrete', [(-e, 0), (e, 0), (e, ts[-1]), (-e, ts[-1])], tint, lambda a, t: (a, *at(JP, t)), lambda a, t: (0, *at(JN, t)), pts, lines, reg)
    # the back: the same outline in five steps, the top between them
    B = [(0.35, 0.96), (0.41, 0.90), (0.42, 0.50), (0.515, 0.22), (JW, 0.14), (JW, UNDER)]
    bc = lambda a, v, y: mixed(dim(base, 0.9), 0x7d7465, 0.5 * dirt * clamp(1 - y / 0.25))
    k.face('concrete', [(-e, 0.27, 0.96), (e, 0.27, 0.96), (e, 0.35, 0.96), (-e, 0.35, 0.96)], dim(mixed(base, 0x8d8272, 0.25), 0.95), UP)
    for (v0, y0), (v1, y1) in zip(B, B[1:]): k.face('concrete', [(-e, v0, y0), (e, v0, y0), (e, v1, y1), (-e, v1, y1)], bc, (0, y0 - y1 + 0.01, v1 - v0 + 0.01))
    out = [(v, y) for v, y in (JP[0], JP[1], JP[3], JP[4], JP[6])] + [B[0], B[1], B[3], B[4], B[5]]
    for s in (-1, 1):
        for a, b, c, d in ((0, 1, 8, 9), (1, 2, 7, 8), (2, 3, 6, 7), (3, 4, 5, 6)): k.face('concrete', [(s * e, *out[i]) for i in (a, b, c, d)], lambda a, v, y: dim(mixed(base, 0x9a9283, 0.55), 0.8 if y > 0.2 else 0.62), (s, 0, 0))
    k.face('concrete', [(e, 0.16, UNDER), (L / 2 + gap, 0.16, UNDER), (L / 2 + gap, 0.27, 0.94), (e, 0.27, 0.94)], 0x47443d, FRONT)
    def on(a, t): i = next((i for i in range(len(ts) - 1) if t <= ts[i + 1]), len(ts) - 2); q = Vector((0, *at(JN, t))).normalized(); v, y = at(JP, t); return (a, v + 0.005 * q[1], y + 0.005 * q[2])
    for a, t, w in chipped(r, flecks[0], flecks[1], e, ts[2] + 0.02, ts[6]): lie(k, 'concrete', chip4(r, a, t, w), dim(GREYP, 0.9 + 0.35 * r.random()), on, tuple(Vector((0, *at(JN, t))).normalized()))
    if sink:
        for f in k.f + getattr(k, 'flat', []): f.p = [(x, max(y - sink, UNDER - 0.08), z) for x, y, z in f.p]
    return shaded(k, ground=UNDER)


@lru_cache(None)
def jersey1(): return jersey(103, 0xf8f8f5, [], 4, streaks=0, dirt=0.45, flecks=(7, 0.045))
@lru_cache(None)
def jersey2(): return jersey(105, 0xf4f4f0, [[(0.85, 0.17), (1.0, 0.24), (1.1, 0.22), (1.15, 0.32), (1.21, 0.34), (1.21, 0.17)], [(-0.62, 0.17), (-0.55, 0.23), (-0.42, 0.21), (-0.33, 0.28), (-0.2, 0.17)]], 4, dirt=0.5, streaks=1, flecks=(12, 0.055))
@lru_cache(None)
def jersey3():
    """The one by the green gate, whose paint is mostly gone."""
    return jersey(107, 0xe9e8e3, [[(-1.2, 0.17), (-0.18, 0.17), (0.0, 0.21), (-0.07, 0.30), (-0.2, 0.36), (-0.17, 0.46), (-0.33, 0.52), (-0.4, 0.63), (-0.52, 0.68), (-0.56, 0.80), (-0.66, 0.86), (-0.75, 0.74), (-1.02, 0.64), (-1.2, 0.5)],
                                  [(0.2, 0.17), (1.22, 0.17), (1.22, 0.5), (1.12, 0.6), (1.12, 0.74), (1.0, 0.84), (0.97, 0.98), (0.84, 1.03), (0.74, 0.95), (0.63, 0.9), (0.57, 0.77), (0.45, 0.69), (0.42, 0.55), (0.3, 0.42), (0.3, 0.3)]], 4, dirt=0.75, streaks=3)
def jerseyfar(): return lit(far([jersey1(), jersey2()], 2.45, [(0, UNDER), (0.0, 0.15), (0.17, 0.35), (0.22, 0.95)], 0.42, gap=0.022), 0.955)
GREYJ = dict(sink=0.13, streaks=5, run=0x55534f, flecks=(0, 0.05), lip=0.45)
@lru_cache(None)
def jerseygrey1(): return jersey(109, 0x8b877e, [], 5, damp=(0x5f5e5b, 0.36, 0.75), **GREYJ)
@lru_cache(None)
def jerseygrey2(): return jersey(127, 0x89857c, [], 5, damp=(0x5d5c58, 0.40, 0.75), spots=((-0.5, 0.75, 0.2, LICHEN, 0.3),), **GREYJ)
def jerseygreyfar(): return lit(far([jerseygrey1(), jerseygrey2()], 2.45, [(0.03, UNDER), (0.12, 0.105), (0.19, 0.29), (0.23, 0.825)], 0.42, gap=0.022), 0.94)


@lru_cache(None)
def whitewall():
    return shaded(block(5.0, 0.90, 0.40, 113, 0xf8f8f5, lean=0.045, gap=0.006, drips=1, dripw=0.05, drip=0xd2cfc6, dript=0.4, edge=0.08, chips=0, corners=0.0, foot=(0x7d776a, 0.10, 0.6), wear=0.02, bands=0.025, more=3, chamfer=0.035,
                        topcol=0xc0bcb0, flecks=(12, 0xa5a19a, 0.045)), ground=UNDER)
def whitewallfar(): return lit(far([whitewall()], 5.0, [(0, UNDER), (0.008, 0.16), (0.045, 0.895)], 0.38), 0.95)


# ---------------------------------------------------------------- the smooth panels of the pits and of the left side
def panel(L, H, seed, base, **q):
    return block(L, H, 0.20, seed, base, **{**dict(lean=0.0, gap=0.010, chips=0, uneven=0.0, chamfer=0.016, drips=3, dripw=0.10, drip=0x8d8a83, dript=0.5, edge=0.12, foot=(0x6f6b62, 0.16, 0.45), wear=0.03, bands=0.03, more=3,
                                                  slots=FORK(L / 4, 0.2, 0.035), topcol=0xc3c0b8), **q})
def rubber(seed, u0, u1, y0, y1, n, k):
    """Where tyres have scraped along: many fine level strokes in one long patch."""
    r = random.Random(seed); return tuple((a, min(a + (u1 - u0) * (0.25 + 0.5 * r.random()), u1), y0 + (y1 - y0) * (i + 0.6 * r.random()) / n, k * (0.45 + 0.6 * r.random())) for i in range(n) for a in [u0 + (u1 - u0) * 0.65 * r.random()])
@lru_cache(None)
def pitwall(): return shaded(panel(5.0, 0.90, 127, 0xbebfba, scuffs=rubber(5, -0.6, 1.9, 0.30, 0.62, 5, 0.3)), ground=UNDER)
def pitwallfar(): return far([pitwall()], 5.0, [(0, UNDER), (0, 0.18), (0, 0.90)], 0.20, gap=0.014)
@lru_cache(None)
def panel1(): return shaded(panel(4.0, 0.92, 131, 0xbebeb8, scuffs=((0.9, 1.5, 0.42, 0.3), (-1.2, -0.5, 0.55, 0.25))), ground=UNDER)
@lru_cache(None)
def panel2(): return shaded(panel(4.0, 0.92, 137, 0xb7b7b1, drips=4, scuffs=rubber(9, -1.6, 0.9, 0.26, 0.66, 12, 0.6), foot=(0x5c5a4d, 0.2, 0.5)), ground=UNDER)
def panelfar(): return lit(far([panel1(), panel2()], 4.0, [(0, UNDER), (0, 0.2), (0, 0.92)], 0.20, gap=0.014), 0.965)


@lru_cache(None)
def tallpanel():
    """Two panels of 2 m, cream white, the reinforcement's rust run down from under the top edge in many thin tongues, more on one than on the other."""
    k = Kit(seed=139)
    for u, seed, n, l in ((-1.0, 141, 26, 0.62), (1.0, 149, 20, 0.45)):
        block(2.0, 1.2, 0.18, seed, 0xcfcabd, lean=0.0, gap=0.008, chips=0, uneven=0.0, chamfer=0.014, drips=4, drip=0x8d6b5c, dripw=0.24, dript=0.75, edge=0.3, wear=0.03, bands=0.04, foot=(0x6a6356, 0.15, 0.5), more=1,
              slots=FORK(0.5, 0.28, 0.07), topcol=0x9a8a78, tongues=(n, 0x5e3a30, l), k=k, u=u, scuffs=rubber(seed, -0.7, 0.7, 0.28, 0.5, 4, 0.45))
    return shaded(k, ground=UNDER)
def tallpanelfar(): return lit(far([tallpanel()], 4.0, [(0, UNDER), (0, 0.2), (0, 0.72), (0, 1.2)], 0.18, gap=0.01), 0.98)


@lru_cache(None)
def oldwall():
    return shaded(block(5.0, 0.80, 0.30, 151, 0x8e8b81, lean=0.02, gap=0.012, drips=5, dripw=0.12, dript=0.7, edge=0.4, chips=2, chip=0.045, foot=(0x4c4b3d, 0.28, 0.6), more=3, slots=((-1.6, 0.10, 0.13), (1.55, 0.10, 0.12)),
                        bands=0.07, spots=((-0.9, 0.5, 0.2, LICHEN, 0.14), (1.0, 0.4, 0.24, LICHEN, 0.12)), flecks=(14, 0x55514a, 0.05), extra=clumps(((-1.9, None, 0.5), (0.4, None, 0.4)))), ground=UNDER)
def oldwallfar(): return far([oldwall()], 5.0, [(0, UNDER), (0.005, 0.22), (0.02, 0.79)], 0.28)
@lru_cache(None)
def palewall():
    """The same old wall beside the start's black blocks, cream white, with whiter rests of its paint."""
    return shaded(block(5.0, 0.80, 0.30, 157, 0xd9d6cb, lean=0.02, gap=0.012, drips=3, dripw=0.10, drip=0x9a968a, dript=0.6, edge=0.25, chips=2, chip=0.045, foot=(0x6f6c5c, 0.2, 0.6), more=3, slots=((-1.6, 0.10, 0.09), (1.55, 0.10, 0.08)),
                        bands=0.05, spots=((-0.9, 0.5, 0.2, LICHEN, 0.2),), peel=((-1.3, 0.48, 0.9, 0.36, 0xf3f2ec), (0.5, 0.42, 1.3, 0.42, 0xf5f4ee), (1.9, 0.5, 0.6, 0.3, 0xf1f0ea)), flecks=(12, 0x8a867c, 0.05)), ground=UNDER)
def palewallfar(): return far([palewall()], 5.0, [(0, UNDER), (0.005, 0.22), (0.02, 0.79)], 0.28)


# ---------------------------------------------------------------- conveyor belt
def sheet(k, u0, u1, H, seed, base, off, nu=10, ys=(UNDER, 0.12, 0.36, 0.60, 0.84, 1.0), wave=0.018, foot=0.05, streak=True, shape=None, dust=0x7a756c, sag=0.02):
    """A sheet of belt hung along a wall: off(u) how far before v = 0 it stands. Slightly waved, its foot curling out in places, dusty."""
    r = random.Random(seed); H0 = H; us = [u0 + (u1 - u0) * i / nu for i in range(nu + 1)]; ph = r.random() * 6
    def V(u, y):
        t = y / H0; b = clamp(1 - t * 2.2); return -off(u, y) - wave * math.sin(u * 2.3 + ph) * math.sin(3.1 * t + 0.6) - foot * b * (0.35 + 0.65 * clamp(noise(u * 0.9, 2, seed) + 0.4))
    top = {u: H0 + sag * (noise(u * 0.8, 7, seed) - 0.3) for u in us}
    Yy = lambda u, f: UNDER if f <= 0 else f * top[u]
    def nrm(u, y): d = 0.05; a = (V(u + d, y) - V(u - d, y)) / (2 * d); b = (V(u, y + d) - V(u, y - d)) / (2 * d); q = Vector((a, -1, b)).normalized(); return tuple(q)
    def tint(u, y):
        c = dim(base, 1 + 0.13 * noise(u * 1.2, y * 2.6, seed) + 0.16 * noise(u * 0.5, y * 9, seed + 2)); c = mixed(c, dust, 0.50 * clamp(1 - y / 0.22) + 0.22 * clamp((y - H0 + 0.12) / 0.12) + 0.34 * clamp(noise(u * 0.6, y * 7, seed + 8)))
        return c
    for i in range(nu):
        for j in range(len(ys) - 1):
            q = [(us[i], Yy(us[i], ys[j])), (us[i + 1], Yy(us[i + 1], ys[j])), (us[i + 1], Yy(us[i + 1], ys[j + 1])), (us[i], Yy(us[i], ys[j + 1]))]
            if (i + j) % 2: q = q[1:] + q[:1]
            for t in ((0, 1, 2), (0, 2, 3)): k._smooth('paint', [(q[x][0], V(*q[x]), q[x][1]) for x in t], [nrm(*q[x]) for x in t], [soft(tint(*q[x])) for x in t])
    # (its thickness: along the top and at its two ends)
    for i in range(nu): a, b = us[i], us[i + 1]; k.face('paint', [(a, V(a, top[a]), top[a]), (b, V(b, top[b]), top[b]), (b, V(b, top[b]) + 0.022, top[b]), (a, V(a, top[a]) + 0.022, top[a])], mixed(base, dust, 0.35), UP)
    return V, top


def belt(seed, base, core, breaks):
    k = Kit(seed=seed); H, L = 0.98, 5.0; r = random.Random(seed)
    # the wall behind: a strip of it over the belt, its top, its back
    cc = lambda u, v, y: dim(core, 1 + 0.12 * noise(u * 1.7, v * 6 + y, seed)); us = [-2.5, -0.9, 0.8, 2.5]
    for a, b in zip(us, us[1:]):
        k.face('concrete', [(a, 0.03, 0.80), (b, 0.03, 0.80), (b, 0.045, H), (a, 0.045, H)], cc, FRONT); k.face('concrete', [(a, 0.045, H), (b, 0.045, H), (b, 0.24, H), (a, 0.24, H)], lambda u, v, y: dim(mixed(core, MOSS2, 0.35 * clamp(noise(u * 2, v * 3, seed + 1) + 0.4)), 0.95), UP)
    k.face('concrete', [(-2.5, 0.46, UNDER), (2.5, 0.46, UNDER), (2.5, 0.24, H), (-2.5, 0.24, H)], dim(core, 0.8), BACK)
    for s in (-1, 1): k.face('concrete', [(s * 2.5, 0.02, UNDER), (s * 2.5, 0.46, UNDER), (s * 2.5, 0.24, H), (s * 2.5, 0.045, H)], dim(core, 0.75), (s, 0, 0))
    bolts = []
    for i, (u0, u1, h, c) in enumerate(breaks):
        V, top = sheet(k, u0, u1, h, seed + i, c, lambda u, y: 0.0, nu=max(2, round((u1 - u0) / 0.56)))
        n = max(2, round((u1 - u0) / 1.12))
        for j in range(n):
            u = u0 + 0.13 + (u1 - u0 - 0.26) * j / (n - 1)
            for y in (h - 0.10 + 0.015 * (r.random() - 0.5), 0.40 + 0.05 * (r.random() - 0.5)):
                a = u + 0.05 * (r.random() - 0.5); bolts.append((a, V(a, y) - 0.014, y))
    k.face('paint', [(-2.5, 0.028, UNDER), (2.5, 0.028, UNDER), (2.5, 0.028, 0.82), (-2.5, 0.028, 0.82)], 0x26252a, FRONT)
    shaded(k, ground=UNDER, strength=0.55)
    for q in bolts: disc(k, 'paint', *q, 0.036, 0xa3a6a9)            # (after the shade: they would throw theirs on whole triangles)
    return k


BLACK, MAROON, CORE = 0x47474b, 0x5e4c49, 0xb4b1a6
@lru_cache(None)
def beltwall1(): return belt(163, BLACK, CORE, ((-2.49, 2.488, 0.90, BLACK),))
@lru_cache(None)
def beltwall2(): return belt(173, MAROON, CORE, ((-2.485, 2.49, 0.88, MAROON),))
def beltfar(k):
    f = far([k], 5.0, [(-0.03, UNDER), (-0.01, 0.2), (0, 0.885)], 0.03, gap=0.012, part='paint', back=False, near=0.02)
    top = mean([k], 0.9, 1.2, lambda q: q.n[1] > 0.9 and q.part == 'concrete'); f.face('paint', [(-2.5, 0.04, 0.88), (2.5, 0.04, 0.88), (2.5, 0.2, 0.98), (-2.5, 0.2, 0.98)], 0, UP); f.f[-1].c = [top] * 4
    f.face('paint', [(-2.5, 0.46, UNDER), (2.5, 0.46, UNDER), (2.5, 0.2, 0.98), (-2.5, 0.2, 0.98)], dim(CORE, 0.7), BACK); return f
def beltwallfar(): return beltfar(beltwall1())
def beltredfar(): return beltfar(beltwall2())


# ---------------------------------------------------------------- tyres
TYRE, DUST = 0x47484e, 0x77736b


def tyre(k, u, v, y, r, h, seed, n=10, arc=None, col=TYRE, dust=DUST, top=False, tilt=(0, 0), wear=0.12, rim=0.56, tread=True):
    """A tyre lying flat: its tread and the shoulder over it (what looks down is never seen), and on the topmost its side wall and the dark in it.
    arc: (from, to) in quarters of the circle's n steps, for a stack only its front of which is seen."""
    a0 = random.Random(seed).random() * 6.28 if arc is None else arc[0]; m = n if arc is None else round(n * (arc[1] - arc[0]) / 6.2832); st = 6.2832 / n
    z = lambda a, q: y + math.cos(a) * tilt[0] * q + math.sin(a) * tilt[1] * q
    rings = [(0.985, 0.10, (0.98, -0.2)), (1.0, 0.70, (0.93, 0.37)), (0.86, 1.0, (0.35, 0.94))]
    c = [col, mixed(col, dust, 0.22), mixed(col, dust, 0.62)]
    if not tread: rings, c = rings[1:], c[1:]
    if top: rings.append((rim, 0.93, (-0.25, 0.97))); c.append(mixed(col, 0x1c1c20, 0.35))
    P = lambda i, q, t: (u + r * q * math.cos(a0 + i * st), v + r * q * math.sin(a0 + i * st), z(a0 + i * st, r * q) + h * t)
    N = lambda i, q: (q[0] * math.cos(a0 + i * st), q[0] * math.sin(a0 + i * st), q[1])
    C = lambda i, j: soft(dim(c[j], 1 + wear * noise(((i % n) if arc is None else i) * 0.9, j * 2.1, seed)))
    for i in range(m):
        for j in range(len(rings) - 1):
            (q0, t0, n0), (q1, t1, n1) = rings[j], rings[j + 1]
            k._smooth('paint', [P(i, q0, t0), P(i + 1, q0, t0), P(i + 1, q1, t1), P(i, q1, t1)], [N(i, n0), N(i + 1, n0), N(i + 1, n1), N(i, n1)], [C(i, j), C(i + 1, j), C(i + 1, j + 1), C(i, j + 1)])
    if top:                                                     # (the dark in the middle, right under the rim: lower, one looked out through the stack's far side)
        g = 7; b = lambda i: a0 + 6.2832 * i / g; q = r * (rim + 0.09); ring = [(u + q * math.cos(b(i)), v + q * math.sin(b(i)), z(b(i), q) + h * 0.925) for i in range(g)]
        for i in range(1, g - 1): k.face('paint', [ring[0], ring[i], ring[i + 1]], 0x202024, UP)


def core(k, u, v, y0, y1, r, n=8, a0=0.0, a1=6.2832):
    """The dark between a stack's tyres."""
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        k.face('paint', [(u + r * math.cos(a), v + r * math.sin(a), y0), (u + r * math.cos(b), v + r * math.sin(b), y0), (u + r * math.cos(b), v + r * math.sin(b), y1), (u + r * math.cos(a), v + r * math.sin(a), y1)], 0x1d1d21, (math.cos((a + b) / 2), math.sin((a + b) / 2), 0))


def stack(k, u, v, seed, high, r=0.31, h=0.205, slew=0.022, n=10, arc=None, cols=(TYRE,), core_n=8, lean=0.0, dust=DUST):
    q = random.Random(seed); y = -0.012; lu = lv = 0.0
    core(k, u, v, 0, h * high - 0.12, r * 0.73, core_n, *((0, 6.2832) if arc is None else arc))
    for i in range(high):
        hh = h * (0.94 + 0.12 * q.random()); lu += slew * (q.random() * 2 - 1); lv += slew * (q.random() * 2 - 1); lu, lv = clamp(lu * 0.85, -0.045, 0.045), clamp(lv * 0.85, -0.045, 0.045)
        tyre(k, u + lu, v + lv, y, r * (0.965 + 0.07 * q.random()), hh, seed * 7 + i, n, arc, cols[int(q.random() * len(cols))], top=i == high - 1, tilt=((q.random() - 0.5) * lean, (q.random() - 0.5) * lean), dust=dust); y += hh
    return y


BLACKS = (TYRE, 0x3f4046, 0x505056, 0x48484a)
@lru_cache(None)
def tyrestack1(): k = Kit(seed=181); stack(k, 0, 0, 5, 5, cols=BLACKS); return shaded(k, ground=0, strength=0.5, reach=0.5)
@lru_cache(None)
def tyrestack2(): k = Kit(seed=191); stack(k, 0, 0, 12, 5, slew=0.05, cols=BLACKS, lean=0.05, h=0.21); return shaded(k, ground=0, strength=0.5, reach=0.5)
@lru_cache(None)
def tyrestack3(): k = Kit(seed=193); stack(k, 0, 0, 21, 4, slew=0.045, cols=BLACKS, lean=0.07, h=0.215, r=0.325); return shaded(k, ground=0, strength=0.5, reach=0.5)
REDT = 0x68453e
@lru_cache(None)
def tyrered1(): k = Kit(seed=197); stack(k, 0, 0, 31, 3, slew=0.04, cols=(REDT, 0x5e413b, 0x724b43), lean=0.05, dust=0x7c6f66, h=0.21); return shaded(k, ground=0, strength=0.5, reach=0.5)
def stackfar(kits, H, high, r=0.33, n=3):
    """A stack from afar: three sides of it to the road, and each tyre still told from the next by the dark under it."""
    k = Kit(); side = mean(kits, 0, H, lambda f: abs(f.n[1]) < 0.8); top = mean(kits, H - 0.12, H + 0.1, lambda f: f.n[1] > 0.8); A = [math.pi * (0.83 + 1.34 * i / n) for i in range(n + 1)]; h = (H - 0.03) / high
    P = lambda a, y: (r * math.cos(a), r * math.sin(a), y); N = lambda a: (math.cos(a), math.sin(a), 0.35); lo, hi = tuple(q * 0.5 for q in side), tuple(q * 1.5 for q in side)
    for j in range(high):
        for a, b in zip(A, A[1:]): k._smooth('paint', [P(a, h * j), P(b, h * j), P(b, h * (j + 1)), P(a, h * (j + 1))], [N(a), N(b), N(b), N(a)], [lo, lo, hi, hi])
    for i in range(1, n): k.face('paint', [P(A[q], H - 0.03) for q in (0, i, i + 1)], 0, UP); k.f[-1].c = [top] * 3
    return k
def tyrestackfar(): return lit(stackfar([tyrestack1(), tyrestack2(), tyrestack3()], 1.02, 5), 1.18, 1.14, 1.12)
def tyreredfar(): return lit(stackfar([tyrered1()], 0.63, 3), 1.13, 0.90, 0.81)


ARC = (math.pi * 0.92, math.pi * 2.08)                            # (the half of a stack that looks at the road, and a little round)
def tyres_row(seed, sheets, bare, L=5.0, n=8, cut=1):
    """Eight stacks shoulder to shoulder; before most of them a sheet of belt, bulging where a stack stands.
    cut: its long dark faces in so many pieces, where the wall gives and they have to bend with it (src/world/riga/bikgive.js)."""
    k = Kit(seed=seed); r = random.Random(seed); p = L / n; bolts = []
    for i in range(n):
        u = -L / 2 + p * (i + 0.5); hid = i not in bare
        if hid:                                                 # (behind the belt only its top tyre is made)
            y = 0.81 + 0.02 * r.random(); tyre(k, u + 0.03 * (r.random() - 0.5), 0.33, y, 0.31, 0.21, seed + i, 8, None, BLACKS[i % 4], top=True, tread=False)
        else: stack(k, u, 0.33, seed + i, 5, arc=ARC, n=10, cols=BLACKS, core_n=4, slew=0.02)
    for j, (u0, u1, h, c) in enumerate(sheets):
        V, top = sheet(k, u0, u1, h, seed + j, c, lambda u, y: 0.05 - 0.05 * abs(math.cos(math.pi * (u + L / 2) / p)), nu=round((u1 - u0) / (p / 2)), ys=(UNDER, 0.18, 0.62, 1.0), wave=0.012, foot=0.06, sag=0.06)
        m = max(2, round((u1 - u0) / 1.25))
        for q in range(m):
            u = u0 + 0.12 + (u1 - u0 - 0.24) * q / (m - 1); y = h - 0.13 + 0.03 * r.random(); bolts.append((u, V(u, y) - 0.014, y))
    for a, b in [(-L / 2 + L * i / cut, -L / 2 + L * (i + 1) / cut) for i in range(cut)]:
        k.face('paint', [(a, 0.12, 0.84), (b, 0.12, 0.84), (b, 0.62, 0.84), (a, 0.62, 0.84)], 0x1a1a1e, UP)         # (the dark between the stacks, from above)
        k.face('paint', [(a, 0.62, UNDER), (b, 0.62, UNDER), (b, 0.62, 0.92), (a, 0.62, 0.92)], 0x3c3c41, BACK)
        k.face('paint', [(a, 0.30, 0.0), (b, 0.30, 0.0), (b, 0.30, 0.86), (a, 0.30, 0.86)], 0x1d1d21, FRONT)
    shaded(k, ground=0, strength=0.5, reach=0.6)
    for q in bolts: disc(k, 'paint', *q, 0.032, 0x9b9c9f, 5)
    return k
@lru_cache(None)
def belttyres1(): return tyres_row(211, ((-2.49, 1.89, 1.06, BLACK),), (7,), cut=8)
@lru_cache(None)
def belttyres2(): return tyres_row(223, ((-2.49, -0.61, 1.08, 0x45454a), (-0.02, 2.49, 1.03, 0x515056)), (3,), cut=8)
@lru_cache(None)
def beltlong(): return tyres_row(229, ((-2.5, 2.5, 1.05, 0x4b4b50),), ())          # (one sheet from end to end: no stack to be seen)
def beltlongfar():
    k = far([beltlong()], 5.0, [(-0.03, UNDER), (0.0, 0.25), (0.02, 1.03)], 0.62, part='paint', joint=False, near=0.25); return lit(k, 1.12, 1.15, 1.20)
def belttyresfar():
    ks = [belttyres1(), belttyres2()]
    k = far(ks, 5.0, [(-0.03, UNDER), (0.0, 0.25), (0.02, 1.03)], 0.62, part='paint', joint=False, near=0.25); return lit(k, 1.12, 1.15, 1.20)


@lru_cache(None)
def tyreblock1():
    """Two rows of four stacks bound together, belt drawn round their back and sides and over a part of the front, where an old road is closed."""
    k = Kit(seed=227); r = random.Random(227)
    for i in range(4):
        u = -0.9 + 0.6 * i
        if i < 3: stack(k, u, 0.32, 227 + i, 5, r=0.30, arc=ARC, n=9, cols=BLACKS, core_n=4, slew=0.02)
        else: tyre(k, u, 0.32, 0.83, 0.30, 0.2, 239, 8, None, BLACKS[1], top=True, tread=False)
        tyre(k, u + 0.03 * (r.random() - 0.5), 0.93, 0.82 + 0.03 * r.random(), 0.30, 0.2, 240 + i, 8, None, BLACKS[i % 4], top=True, tread=False)
    k.face('paint', [(-1.2, 0.2, 0.84), (1.2, 0.2, 0.84), (1.2, 1.24, 0.84), (-1.2, 1.24, 0.84)], 0x1a1a1e, UP)            # (the dark between the stacks, from above)
    dirt = lambda u, v, y: mixed(BLACK, DUST, 0.45 * clamp(1 - y / 0.3) + 0.25 * clamp((y - 0.8) / 0.15))
    V, top = sheet(k, 0.52, 1.21, 0.99, 229, BLACK, lambda u, y: 0.02 - 0.03 * abs(math.cos(math.pi * (u - 0.9) / 0.6)), nu=4, ys=(UNDER, 0.3, 1.0), wave=0.012, foot=0.03, sag=0.05)
    for y in (0.30, 0.86): disc(k, 'paint', 0.62, V(0.62, y) - 0.014, y, 0.03, 0xa9aaac, 5)
    k.face('paint', [(-1.2, 1.24, UNDER), (1.21, 1.24, UNDER), (1.21, 1.24, 0.95), (-1.2, 1.24, 0.95)], dirt, BACK); k.face('paint', [(-1.17, 0.32, 0), (1.17, 0.32, 0), (1.17, 0.32, 0.86), (-1.17, 0.32, 0.86)], 0x1d1d21, FRONT)
    for s, a in ((-1, 0.36), (1, 0.0)):
        for y0, y1 in ((UNDER, 0.3), (0.3, 0.96)): k.face('paint', [(s * 1.212, a, y0), (s * 1.212, 1.24, y0), (s * 1.212, 1.24, y1), (s * 1.212, a, y1)], dirt, (s, 0, 0))
    return shaded(k, ground=0, strength=0.5, reach=0.6)
def tyreblockfar():
    k = far([tyreblock1()], 2.4, [(0.02, UNDER), (0.02, 1.0)], 1.2, part='paint', joint=False, ends=True, near=0.25)
    for f in k.f: f.c = [tuple(q * 1.66 for q in c) for c in f.c]      # (as the far stack: no shoulders to catch the sky)
    return k


if __name__ == '__main__':
    bake('walls', {f.__name__: f for f in (block1, block2, block3, blockfar, long1, long2, long3, longfar, mossy1, mossy2, mossyfar, painted1, painted2, paintedfar, jersey1, jersey2, jersey3, jerseyfar, jerseygrey1, jerseygrey2, jerseygreyfar, pitwall, pitwallfar,
         panel1, panel2, panelfar, tallpanel, tallpanelfar, whitewall, whitewallfar, oldwall, oldwallfar, palewall, palewallfar, limewall, limewallfar, beltlong, beltlongfar, beltwall1, beltwall2, beltwallfar, beltredfar, belttyres1, belttyres2, belttyresfar,
         tyrestack1, tyrestack2, tyrestack3, tyrestackfar, tyrered1, tyreredfar, tyreblock1, tyreblockfar)})
