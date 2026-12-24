"""Biķernieki's grandstands (Martin, 24 Dec 2026: "go frame by frame to add all the details in blender, as much as you can see"), every one of them
the same Soviet kit of concrete: a slab 1.85 m deep to walk along, steps of 0.45 m behind it, a frame of raking beams each 6 m, and over most a
roof of corrugated sheet that falls backwards. Heights, lengths and the steps are the state's laser flight (11 points a square metre), the rest
is read off street photographs. No picture, no firm's name (the place's own name on the big stand's fascia, and LATVIJA, as they are there).

    /path/to/python-with-bpy tools/riga/bikernieki/blender/stands.py [names]        -> public/data/riga/bake/bikstands.bin

A stand's front edge is v = 0 and y = 0 the ground before it. A thing on the left of the lap has +u AGAINST the driving (the viewer's left).

    cov4, cov4r    24.0 m   the low covered stands by the first bends, four bays of 6 m. r: the ones with red posts        cov1   6.0 m   one bay of the same
    cova, covar     1.5 m   the stair between two lengths of them     covl, covr   the open gable at the +u end and at the -u end, no length
    steps           1.5 m   from the ground up to the walk, beside such an end
    open2          12.4 m   bleachers without a back                      open4, open3   24 and 18 m of them with the back of corrugated sheet
    grey           36.3 m   the big grey stand: 6 m open, 30 m roofed     red4         24.2 m   the stand after it, red and white seats
    main1..main3   24, 30, 30 m   the main stand, 84 m from main1's +u end to main3's -u end, its white zigzag running through all three
    speed4, speed2 24, 12 m   the speedway's stands beyond the field      booth, booth4, store   the boxes at the covered stands' feet
"""
from bik import *

N, S, UPW, DN = FRONT, BACK, UP, DOWN
E_, W_ = (1, 0, 0), (-1, 0, 0)
STONE, STONE2, STONE3 = 0xbdbab0, 0xa6a39a, 0x88857c               # (old concrete in the sun, in its joints, where water runs)
PLANKS = (0xe6e2d8, 0xdad5ca, 0xccc6ba, 0xece9e0, 0xbdb7ab)
PINKS = (0xb8796c, 0xb0705f, 0xb89080)
SHEET, SHEETD, SHEETU = 0xc9cecc, 0x6f7774, 0x7f867f               # (galvanised fascia; the back wall's; the roof from below)
SEAT, SEAT2, SEATW = 0x8c2136, 0x97303a, 0xe9e7e2
SLAB, RISE = 1.85, 0.452


def rnd(seed): return random.Random(seed)


def q(k, part, pts, col, out): k.face(part, pts, col, out)


def level(k, part, u0, u1, v, y0, y1, c0, c1, out=N):
    """An upright sheet along u, c0 at its foot and c1 at its top."""
    q(k, part, [(u0, v, y0), (u1, v, y0), (u1, v, y1), (u0, v, y1)], lambda a, b, y: c0 if y < (y0 + y1) / 2 else c1, out)


def flat(k, part, u0, u1, v0, v1, y, c0, c1=None, out=UPW):
    c1 = c0 if c1 is None else c1
    q(k, part, [(u0, v0, y), (u1, v0, y), (u1, v1, y), (u0, v1, y)], lambda a, v, y: c0 if v < (v0 + v1) / 2 else c1, out)


def pipe(k, a, b, r, col, part='paint', n=4): k.tube(part, [a, b], r, col, n)


def bounce(k, n=1):
    """The last n faces look down on sunlit ground: they take the light of a face that looks away from the track, not the black one gets underneath."""
    for f in k.f[-n:]: f.smooth = [(0, -.3, .95)] * len(f.p)


def bits(u0, u1, lo, hi, r):
    """u0 to u1 cut in lengths between lo and hi."""
    out = [u0]
    while out[-1] < u1 - lo * 1.4: out.append(min(u1, out[-1] + r.uniform(lo, hi)))
    if len(out) == 1: out.append(u1)
    out[-1] = u1
    return list(zip(out, out[1:]))


# ---------------------------------------------------------------- the concrete
class Tier:
    """n steps behind the slab, hs the slab's height; step k's front edge at v(k), its tread at y(k)."""
    def __init__(self, hs, n, pitch, first=0.53): self.hs, self.n, self.pitch, self.first = hs, n, pitch, first
    def v(self, k): return SLAB + self.pitch * k
    def y(self, k): return self.hs + self.first + RISE * k if k >= 0 else self.hs + 0.08
    def under(self, v): return self.hs - .06 + (v - SLAB) * RISE / self.pitch                              # (the line the steps' lower corners lie on)
    @property
    def back(self): return self.v(self.n)
    @property
    def top(self): return self.y(self.n - 1)


LOW, OPEN = Tier(1.5, 6, 0.79), Tier(1.5, 6, 0.79)


def concrete(k, t, u0, u1, seed, bay=6.0, gaps=(), boards=False):
    """The slab and the steps from u0 to u1. gaps: [(u0, u1, first step there)...] where the lower steps are left out (a gateway). boards: the steps
    carry boards that reach out over them and keep the top of each riser in the shade (what draws a stand as pale lines on dark from the track)."""
    r = rnd(seed)
    def spans(row):
        s = [(u0, u1)]
        for a, b, first in gaps:
            if row < first: s = [x for (p, w) in s for x in ((p, min(w, a)), (max(p, b), w)) if x[1] - x[0] > 0.02]
        return s
    n = max(1, round((u1 - u0) / bay)); cut = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    for a, b in zip(cut, cut[1:]):                                 # the slab: a thick edge with moss along its top and drips down it, its top, its soffit
        for p, w in bits(a, b, 0.8, 2.2, r):
            m = r.random(); hi = mixed(STONE, MOSS2, 0.45) if m < .3 else dim(STONE, r.uniform(.86, 1.05)); lo_ = dim(STONE3 if m < .55 else STONE2, r.uniform(.85, 1.05))
            level(k, 'concrete', p, w, 0, t.hs - 0.24, t.hs, lo_, hi)
        c = dim(STONE, r.uniform(.94, 1.04))
        flat(k, 'concrete', a, b, 0, 1.1, t.hs, mixed(c, MOSS, .12), c); flat(k, 'concrete', a, b, 1.1, SLAB, t.hs + .08, c, dim(c, .8)); level(k, 'concrete', a, b, 1.1, t.hs, t.hs + .08, STONE3, STONE2)
        flat(k, 'concrete', a, b, 0, SLAB, t.hs - .24, STONE2, STONE3, DN); bounce(k)
        if t.n > 6: level(k, 'concrete', a, b, .09, t.hs - .52, t.hs - .24, dim(STONE3, .95), dim(STONE2, .9)); flat(k, 'concrete', a, b, .09, .4, t.hs - .52, STONE3, None, DN); bounce(k)
        q(k, 'concrete', [(a, SLAB, t.hs - .06), (b, SLAB, t.hs - .06), (b, t.back, t.under(t.back)), (a, t.back, t.under(t.back))], dim(STONE3, .8), (0, -.4, -1))
    for row in range(t.n):
        v, y, below = t.v(row), t.y(row), t.y(row - 1)
        for a, b in spans(row):
            m = max(1, round((b - a) / bay)); cc = [a + (b - a) * i / m for i in range(m + 1)]
            for p, w in zip(cc, cc[1:]):
                base = dim(STONE, r.uniform(.92, 1.05))            # (each length of step was cast by itself)
                for g, h in bits(p, w, 1.1, 2.9, r):
                    s = r.random(); c0, c1 = dim(STONE3, r.uniform(.8, 1.0)), dim(base, r.uniform(.8, .9)) if s < .22 else dim(base, r.uniform(.94, 1.04))
                    if boards: level(k, 'concrete', g, h, v, below, y - .2, dim(c0, 1.0), dim(c1, .92)); level(k, 'concrete', g, h, v, y - .2, y, dim(c1, .78), dim(c1, .5))
                    else: level(k, 'concrete', g, h, v, below, y, c0, c1)
                flat(k, 'concrete', p, w, v, t.v(row + 1), y, dim(base, 1.04), dim(base, .78))


def side(k, t, u, out, first=0):
    """The end of the steps: L after L on the raking beam, with the daylight's little triangles under them."""
    for row in range(first, t.n):
        v, y = t.v(row), t.y(row)
        q(k, 'concrete', [(u, v, t.y(row - 1) - .1), (u, v + .1, t.y(row - 1) - .1), (u, v + .1, y), (u, v, y)], STONE2, out)
        q(k, 'concrete', [(u, v + .1, y - .1), (u, v + t.pitch, y - .1), (u, v + t.pitch, y), (u, v + .1, y)], STONE, out)
    if first: return
    q(k, 'concrete', [(u, 0, t.hs - .24), (u, SLAB, t.hs - .24), (u, SLAB, t.hs + .04), (u, 0, t.hs)], STONE2, out)
    for i in range(7):                                              # (it is a hollow floor slab: a row of round holes in its end)
        v, y = .2 + i * .24, t.hs - .125; q(k, 'concrete', [(u + out[0] * .004, v + .072 * math.cos(a), y + .072 * math.sin(a)) for a in (.52, 1.57, 2.62, 3.67, 4.71, 5.76)], 0x4a4743, out)


def frame(k, t, u, foot=-0.5, w=0.42, tall=False, ends='we', seed=0):
    """One of the frames under it: a pier with a haunch out to the slab's edge, the raking beam, the rear pillar."""
    r = rnd(seed); c = dim(STONE2, r.uniform(.9, 1.06)); d = dim(c, .8); a, b = u - w / 2, u + w / 2; h = t.hs - .24
    def solid(poly, faces):
        for e, o in ((a, W_), (b, E_)):
            if ('w' if o is W_ else 'e') in ends: q(k, 'concrete', [(e, *p) for p in poly], lambda _, v, y: c if y > .6 else d, o)
        for i in faces:
            p, z = poly[i], poly[(i + 1) % len(poly)]; dv, dy = z[0] - p[0], z[1] - p[1]
            q(k, 'concrete', [(a, *p), (b, *p), (b, *z), (a, *z)], lambda _, v, y: c if y > .6 else d, (0, dy, -dv))
            if k.f[-1].n[1] < -.3: bounce(k)
    solid([(1.35, foot), (1.85, foot), (1.85, h - .75), (1.35, h - .75)], [3])                              # (faces seen from the track and from under it)
    solid([(1.35, h - .75), (1.85, h - .75), (2.35, h), (.3, h), (.3, h - .22)], [4, 3][:1])
    e = t.back - .1; g = lambda v: t.under(v) + .05
    solid([(1.85, h - .75), (e, g(e) - .5), (e, g(e)), (1.85, g(1.85))], [0])
    P = [(e - .5, 0)] if not tall else [(5.6, 0), (e - .5, 0)]
    for v, _ in P:
        solid([(v, foot), (v + .4, foot), (v + .4, g(v) - .35), (v, g(v) - .35)], [3])


# ---------------------------------------------------------------- where one sits
def planks(k, t, u0, u1, seed, rows=None, pink=0.0, missing=.05, part='wood'):
    """Two weathered boards on brackets along every step's edge."""
    r = rnd(seed)
    for row in rows if rows is not None else range(t.n):
        v, y = t.v(row), t.y(row); n = max(1, round((u1 - u0) / 3)); L = (u1 - u0) / n; pinkish = r.random() < pink
        for i in range(n):
            a, b = u0 + i * L + .015, u0 + (i + 1) * L - .015
            for j, w in enumerate((v - .07, v + .1)):
                if r.random() < missing: continue
                c = dim(r.choice(PINKS if pinkish and r.random() < .8 else PLANKS), r.uniform(.92, 1.06)); d = dim(c, .84)
                q(k, part, [(a, w, y + .055), (b, w, y + .055), (b, w, y + .125), (a, w, y + .125)], c, N)
                q(k, part, [(a, w, y + .125), (b, w, y + .125), (b, w + .13, y + .125), (a, w + .13, y + .125)], lambda u, _, __: c if u < a + .1 else d, UPW)
                if not j: q(k, part, [(a, w, y + .055), (b, w, y + .055), (b, w + .13, y + .055), (a, w + .13, y + .055)], dim(c, .6), DN)
            for w in (a + L * .2, a + L * .75):                      # the bracket: a dark little wedge on the step's face
                c = r.choice((0x5b4a43, 0x4b4745, 0x6e5348))
                q(k, 'paint', [(w - .03, v - .055, y + .055), (w + .03, v - .055, y + .055), (w + .03, v - .005, y - .13), (w - .03, v - .005, y - .13)], c, N)
                for g, o in ((w - .03, W_), (w + .03, E_)): q(k, 'paint', [(g, v - .055, y + .055), (g, v, y + .055), (g, v - .005, y - .13)], dim(c, .8), o)


def seats(k, t, u0, u1, seed, white, first=0, last=None, off=0.0):
    """Plastic shells, one each half metre: a back with round shoulders and a lip. white(u, row) says which are."""
    r = rnd(seed); n = round((u1 - u0) / .5); L = (u1 - u0) / n
    for row in range(first, last if last is not None else t.n):
        v, y = t.v(row), t.y(row)
        for i in range(n):
            u = u0 + (i + .5) * L; w = white(u + off, row); c = dim(SEATW, r.uniform(.95, 1.02)) if w else dim(SEAT2 if r.random() < .1 else SEAT, r.uniform(.93, 1.08))
            d, e = dim(c, .8), dim(c, 1.06); H = L * .46; f = lambda _, __, h, y=y: d if h < y + .2 else e
            q(k, 'paint', [(u - H, v + .3, y + .1), (u + H, v + .3, y + .1), (u + H, v + .35, y + .36), (u + H * .55, v + .37, y + .48), (u - H * .55, v + .37, y + .48), (u - H, v + .35, y + .36)], f, N)
            q(k, 'paint', [(u - H, v - .06, y), (u + H, v - .06, y), (u + H, v + .06, y + .13), (u - H, v + .06, y + .13)], d, N)


# ---------------------------------------------------------------- steel and sheet
def ribbed(k, u0, u1, v, y0, y1, n, col, cut=6.0, deep=.035, seed=1, part='paint', dirt=.1, back=False, groove=.66, g=.24):
    """A sheet whose waves lie level: n broad flats between y0 and y1 with a dark groove under each, a joint every `cut` metres, rain's dirt."""
    r = rnd(seed); m = max(1, round((u1 - u0) / cut)); h = (y1 - y0) / n; s = 1 if back else -1
    for i in range(m):
        a, b = u0 + (u1 - u0) * i / m, u0 + (u1 - u0) * (i + 1) / m; c = dim(col, r.uniform(.95, 1.04))
        for j in range(n):
            y = y0 + j * h; e, f = (dim(c, r.uniform(1 - dirt, 1.03)) for _ in (0, 1))
            q(k, part, [(a, v, y), (b, v, y), (b, v + s * deep, y + h * g), (a, v + s * deep, y + h * g)], dim(e, groove), (0, s, -.5))
            q(k, part, [(a, v + s * deep, y + h * g), (b, v + s * deep, y + h * g), (b, v, y + h), (a, v, y + h)], lambda u, _, __: e if u < (a + b) / 2 else f, (0, s, .5))


def sheet(k, u0, u1, v0, y0, v1, y1, pitch, under, over, seed, deep=.05):
    """The roof: waves that run down the slope, seen from below and, as teeth, along its front edge; the same from above."""
    r = rnd(seed); n = max(1, round((u1 - u0) / pitch)); p = (u1 - u0) / n; c = o = None
    for i in range(n):
        a = u0 + i * p
        if i % 5 == 0: c, o = dim(under, r.uniform(.93, 1.05)), dim(over, r.uniform(.95, 1.04))
        for (g, dg), (h, dh), s, z in (((a, 0), (a + p * .5, deep), 1, .9), ((a + p * .5, deep), (a + p, 0), -1, 1.0)):
            q(k, 'paint', [(g, v0, y0 + dg), (h, v0, y0 + dh), (h, v1, y1 + dh), (g, v1, y1 + dg)], lambda _, v, __: dim(c, z * (1.12 if v < (v0 + v1) / 2 else .78)), (s * .16, 0, -1)); bounce(k)
            q(k, 'paint', [(g, v0, y0 + dg + .012), (h, v0, y0 + dh + .012), (h, v1, y1 + dh + .012), (g, v1, y1 + dg + .012)], dim(o, .9 if s > 0 else 1.0), (-s * .3, 0, 1))


def post(k, u, v, y0, y1, w, d, col, low=None, split=None, part='paint'):
    """A steel post, its foot another colour up to `split`."""
    for a, b, c in ((y0, split, low), (split, y1, col)) if split else ((y0, y1, col),):
        level(k, part, u - w / 2, u + w / 2, v - d / 2, a, b, dim(c, .9), c); level(k, part, u - w / 2, u + w / 2, v + d / 2, a, b, dim(c, .7), dim(c, .75), S)
        for x, o in ((u - w / 2, W_), (u + w / 2, E_)): q(k, part, [(x, v - d / 2, a), (x, v + d / 2, a), (x, v + d / 2, b), (x, v - d / 2, b)], dim(c, .82), o)


def lattice(k, u, v, y0, y1, col, w=.34, seed=0):
    """Two channels tied by plates: the big stands' posts."""
    r = rnd(seed)
    for s in (-1, 1): post(k, u + s * (w / 2 - .045), v, y0, y1, .09, .16, dim(col, r.uniform(.92, 1.05)))
    n = max(3, round((y1 - y0) / .85))
    for i in range(n):
        y = y0 + .25 + (y1 - y0 - .4) * i / (n - 1); level(k, 'paint', u - w / 2 + .09, u + w / 2 - .09, v - .07, y, y + .16, dim(col, .85), col)


class Roof:
    """tip: the front edge (v, y); back the same; the fascia's foot."""
    def __init__(self, t, tall):
        self.v0, self.v1 = (6.45, 12.32) if tall else (1.15, 7.13)
        self.y0, self.y1 = (t.hs + 9.72, t.hs + 8.0) if tall else (t.hs + 6.45, t.hs + 5.15)
        self.f = self.y0 - 1.22; self.post = self.v0 + 1.05; self.rear = self.v1 - .25
    def at(self, v): return self.y0 + (self.y1 - self.y0) * (v - self.v0) / (self.v1 - self.v0)


def roof(k, R, u0, u1, posts, seed, under=SHEETU, over=0xa7b1b5, face=SHEET, steel=0x5a5e60, wall=SHEETD, pitch=.33, foot=None, ribs=8, wallfoot=None, banner=False, purlins=4):
    r = rnd(seed)
    sheet(k, u0, u1, R.v0, R.y0, R.v1, R.y1, pitch, under, over, seed)
    if not banner: ribbed(k, u0, u1, R.v0 + .1, R.f, R.y0 - .02, ribs, face, 6, .04, seed + 1, groove=.86, g=.15)
    level(k, 'paint', u0, u1, R.v0 + .14, R.f, R.y0 - .05, dim(face, .45), dim(face, .5), S)                # (its back, seen from the seats)
    ribbed(k, u0, u1, R.rear, wallfoot, R.y1 - .09, max(5, round((R.y1 - .09 - wallfoot) / .24)), wall, 6, .04, seed + 2, dirt=.18)
    level(k, 'paint', u0, u1, R.rear + .06, wallfoot, R.y1 - .09, dim(over, .8), dim(over, .9), S)
    k.box('paint', u0, u1, R.v1 - .02, R.v1 + .12, R.y1 - .14, R.y1 - .02, dim(GALV, .9), skip='we')         # the gutter along the back
    for i in range(purlins):
        v = R.v0 + .35 + (R.v1 - R.v0 - .8) * i / (purlins - 1); y = R.at(v) - .03
        level(k, 'paint', u0, u1, v - .035, y - .1, y, dim(steel, .9), steel); flat(k, 'paint', u0, u1, v - .035, v + .035, y - .1, dim(steel, .7), None, DN); bounce(k)
    for u in posts: rafter(k, R, u, steel, [s for s in (-1, 1) if u0 - .1 < u + .9 * s < u1 + .1])


def rafter(k, R, u, steel, knees=(-1, 1)):
    a, b = (u, R.v0 + .16, R.at(R.v0 + .16) - .2), (u, R.rear, R.at(R.rear) - .2); k.bar('paint', a, b, .11, .17, steel)
    pipe(k, (u, R.post, R.at(R.post) - .95), (u, R.v0 + .2, R.f + .05), .035, steel)
    for s in knees: pipe(k, (u, R.post, R.at(R.post) - 1.0), (u + .9 * s, R.post, R.at(R.post) - .16), .03, dim(steel, .95), n=3)
    k.bar('paint', (u, R.v0 + .2, R.f), (u, R.v0 + .2, R.y0 - .15), .07, .07, dim(steel, .9))
    k.bar('paint', (u, R.rear - .1, R.at(R.rear) - .2), (u, R.rear - .1, R.y1 - 2.1), .13, .13, dim(steel, .8))


def tube(k, u, v, y): k.box('paint', u - .3, u + .3, v - .09, v + .09, y - .13, y, 0xe6e6e0, skip='t')        # (a flat white lamp under the sheet)


def lamp(k, u, v, y, col=0xf0f0ea):
    k.box('paint', u - .13, u + .13, v - .12, v + .1, y - .28, y, col, skip='')


def wire(k, u0, u1, v, y, col, sag=.09, bay=6.0):
    n = max(1, round((u1 - u0) / bay)); P = []
    for i in range(n):
        for j in range(3): a = (i + j / 3) / n; P.append((u0 + (u1 - u0) * a, v, y - sag * math.sin(math.pi * j / 3)))
    k.tube('paint', P + [(u1, v, y)], .022, col, 3)


def rails(k, u0, u1, v, y, col, hs=(.5, 1.0), each=3.0, r=.024):
    for h in hs: pipe(k, (u0, v, y + h), (u1, v, y + h), r, col)
    n = max(1, round((u1 - u0) / each))
    for i in range(n + 1): u = u0 + (u1 - u0) * i / n; pipe(k, (u, v, y), (u, v, y + max(hs)), r * 1.15, dim(col, .9), n=3)


def climb(k, t, u, col, lo=0, hi=None, r=.024, hs=(.55, .98)):
    """A pair of pipes that climb with the steps, on uprights."""
    hi = t.n - 1 if hi is None else hi; a, b = (t.v(lo), t.y(lo)), (t.v(hi), t.y(hi))
    for h in hs: pipe(k, (u, a[0], a[1] + h), (u, b[0], b[1] + h), r, col)
    n = max(2, round((hi - lo) / 3) + 1)
    for i in range(n): f = i / (n - 1); pipe(k, (u, a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), (u, a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f + max(hs)), r * 1.1, dim(col, .9), n=3)


def stair(k, t, u0, u1, seed, lo=0, hi=None):
    """Half steps between the steps: where one walks up."""
    r = rnd(seed)
    for row in range(lo, t.n if hi is None else hi):
        v, y, b = t.v(row) - .3, t.y(row) - RISE / 2, t.y(row - 1); c = dim(STONE, r.uniform(.98, 1.12))
        level(k, 'concrete', u0, u1, v, b, y, dim(c, .72), dim(c, .9)); flat(k, 'concrete', u0, u1, v, v + .3, y, c)
        for u, o in ((u0, W_), (u1, E_)): q(k, 'concrete', [(u, v, b), (u, v + .3, b), (u, v + .3, y), (u, v, y)], dim(c, .7), o)


# ---------------------------------------------------------------- the low covered stands
CR = Roof(LOW, False)
RAIL = 0x8d9093


def covered(u0, u1, seed, red=False, aisle=False):
    """Bays of 6 m between u0 and u1, each with the post at its +u end; aisle: no benches but a stair up the steps, a pipe on both sides."""
    k = Kit(seed=seed); t, R, r = LOW, CR, rnd(seed); n = max(1, round((u1 - u0) / 6)); posts = [u1 - 6 * i for i in range(n)]
    concrete(k, t, u0, u1, seed, boards=not aisle); col, low = (0xa05a4e, 0x5d5854) if red else (0xa2a6a8, 0x8b8f90)
    if aisle:
        stair(k, t, u0 + .12, u1 - .12, seed)
        for u in (u0 + .06, u1 - .06): climb(k, t, u, RAIL)
    else:
        planks(k, t, u0, u1, seed + 3, pink=.65 if red else 0, missing=.07); rails(k, u0 + .05, u1 - .05, .1, t.hs, RAIL, hs=(.52, 1.0), each=3)
        for i in range(n):                                          # twin uprights with a rail among the front rows, one bay in two
            if (i + seed) % 2: continue
            u = u0 + 6 * i + 3.6; v = t.v(0) + .5; y = t.y(0)
            for d in (0, .75): pipe(k, (u + d, v, y), (u + d, v, y + .95), .024, RAIL)
            pipe(k, (u, v, y + .95), (u + .75, v, y + .95), .024, RAIL)
    roof(k, R, u0, u1, posts, seed, wallfoot=t.top + .1, steel=0x7d4a40 if red else 0x6f7476, under=0xb0a598 if red else 0x9fa59c, pitch=.25)
    for p in posts:
        v = R.post; y = t.y(0); post(k, p, v, y, R.at(v) - .28, .15, .15, col, low, 3.4 if red else 2.9); frame(k, t, p, seed=int(p * 7) + seed)
        if not aisle and r.random() < .55: tube(k, p - 3, R.post + .3, R.at(R.post + .3) - .1)
    wire(k, u0, u1, R.v0 + .32, R.f - .06, 0x9c3f3a if red or seed % 2 else 0xb5a98c)
    level(k, 'concrete', u0, u1, t.back + .02, t.top, t.top + .3, STONE2, STONE)                             # the low back of concrete under the sheet
    return shaded(k, reach=1.4, strength=.6)


def coveredfar(u0, u1, red=False, aisle=False):
    k = Kit(); t, R = LOW, CR; L = u1 - u0; m = (u0 + u1) / 2
    slabfar(k, t, u0, u1, None if aisle else lambda row: ((.0, .07, 0x5f5850), (.07, .5, mixed(PLANKS[row % 3], PINKS[row % 3], .55) if red and row % 3 != 1 else PLANKS[row % 3])))
    rooffar(k, R, u0, u1, t.top, SHEET, dim(SHEETD, .95), 0xa87c70 if red else 0x9fa59c)
    n = max(1, round(L / 6)); col = 0x8c5a50 if red else 0x9a9ea0
    for i in range(n):
        u = u1 - .1 - i * 6; level(k, 'paint', u - .09, u + .09, R.post, t.y(0), R.at(R.post), dim(col, .8), col); pierfar(k, t, u)
    return shaded(k, reach=1.4, strength=.5, rays=20)


def slabfar(k, t, u0, u1, stripes=None, cols=None):
    level(k, 'concrete', u0, u1, 0, t.hs - .24, t.hs, STONE3, STONE2); flat(k, 'concrete', u0, u1, 0, SLAB, t.hs, STONE); flat(k, 'concrete', u0, u1, 0, SLAB, t.hs - .24, STONE3, None, DN)
    q(k, 'concrete', [(u0, SLAB, t.hs - .24), (u1, SLAB, t.hs - .24), (u1, t.back, t.top - .3), (u0, t.back, t.top - .3)], dim(STONE3, .7), (0, -.4, -1))
    for row in range(t.n):
        v, y, b = t.v(row), t.y(row), t.y(row - 1)
        level(k, 'concrete', u0, u1, v, b, y, dim(STONE3, .95), dim(STONE2, .82 if stripes else 1)); flat(k, 'concrete', u0, u1, v, t.v(row + 1), y, STONE2)
        if stripes: level(k, 'paint', u0, u1, v - .06, y - .02, y + .1, dim(stripes(row)[1][2], .8), stripes(row)[1][2]); flat(k, 'paint', u0, u1, v - .06, v + .22, y + .1, stripes(row)[1][2])


def rooffar(k, R, u0, u1, wallfoot, face, wall, under, over=0xa7b1b5, ends=''):
    q(k, 'paint', [(u0, R.v0, R.y0), (u1, R.v0, R.y0), (u1, R.v1, R.y1), (u0, R.v1, R.y1)], lambda _, v, __: under if v < (R.v0 + R.v1) / 2 else dim(under, .72), DN); bounce(k)
    q(k, 'paint', [(u0, R.v0, R.y0 + .05), (u1, R.v0, R.y0 + .05), (u1, R.v1, R.y1 + .05), (u0, R.v1, R.y1 + .05)], over, UPW)
    if face is not None:
        for i in range(4): y = R.f + (R.y0 - R.f) * i / 4; h = (R.y0 - R.f) / 4; level(k, 'paint', u0, u1, R.v0 + .06, y, y + h, dim(face, .78), dim(face, .97))
    level(k, 'paint', u0, u1, R.v0 + .1, R.f, R.y0, dim(face or SHEET, .5), None or dim(face or SHEET, .5), S)
    level(k, 'paint', u0, u1, R.rear, wallfoot, R.y1, dim(wall, .8), wall); level(k, 'paint', u0, u1, R.rear + .05, wallfoot, R.y1, dim(over, .85), over, S)


def pierfar(k, t, u, tall=False):
    c = STONE2; h = t.hs - .24
    level(k, 'concrete', u - .21, u + .21, 1.35, -.5, h - .6, dim(c, .75), c); q(k, 'concrete', [(u - .21, 1.35, h - .75), (u + .21, 1.35, h - .75), (u + .21, .3, h - .1), (u - .21, .3, h - .1)], c, (0, -1, -1))
    for e, o in ((u - .21, W_), (u + .21, E_)): q(k, 'concrete', [(e, 1.35, -.5), (e, 1.85, -.5), (e, 1.85, h), (e, .3, h)], dim(c, .85), o)
    for v in ((5.6, t.back - .75) if tall else (t.back - .75,)): level(k, 'concrete', u - .21, u + .21, v, -.5, t.hs + (t.top - t.hs) * (v - 1.85) / (t.back - 1.85) - .5, dim(c, .7), dim(c, .85))


def gable(s, seed, far=False):
    """A covered stand's open end at u = 0, the outside on the side s: the frame, the steps' end, two pipes that climb it, the last of the roof."""
    k = Kit(seed=seed); t, R = LOW, CR; o = E_ if s > 0 else W_; steel = 0xaab0b2; u = .07 * s
    side(k, t, 0.0, o)
    if far:
        k.bar('paint', (u, R.v0 + .1, R.y0 - .12), (u, R.rear, R.y1 - .12), .1, .18, steel)
        for v, a in ((R.v0 + .15, R.f), (R.post, t.y(0)), (R.rear, t.top - .8)): k.bar('paint', (u, v, a), (u, v, R.at(v) - .1), .12, .12, dim(steel, .9))
        k.bar('paint', (u, R.v0 + .15, R.f), (u, R.post, R.f), .08, .08, steel)
        if s < 0: pierfar(k, t, 0)
        return shaded(k, reach=1.2, strength=.5, rays=20)
    a, b = (0, .16) if s > 0 else (-.16, 0)
    sheet(k, a, b, R.v0, R.y0, R.v1, R.y1, .16, SHEETU, 0xa7b1b5, seed)
    ribbed(k, a, b, R.v0 + .1, R.f, R.y0 - .02, 8, SHEET, 6, .04, seed, groove=.86, g=.15)
    q(k, 'paint', [(b if s > 0 else a, R.v0 + .06, R.f), (b if s > 0 else a, R.v0 + .16, R.f), (b if s > 0 else a, R.v0 + .16, R.y0), (b if s > 0 else a, R.v0 + .06, R.y0)], dim(SHEET, .7), o)
    k.bar('paint', (u, R.v0 + .16, R.at(R.v0 + .16) - .12), (u, R.rear + .1, R.at(R.rear + .1) - .12), .1, .16, steel)
    k.bar('paint', (u, R.v0 + .2, R.f + .04), (u, R.v0 + .2, R.y0 - .15), .1, .1, steel); k.bar('paint', (u, R.v0 + .2, R.f + .06), (u, R.post, R.f + .02), .09, .09, steel)
    if s < 0: post(k, 0, R.post, t.y(0), R.at(R.post) - .2, .15, .15, 0xa2a6a8, 0x8b8f90, 2.9); frame(k, t, 0, seed=seed)                 # (at the +u end the first bay has brought them)
    post(k, 0, R.rear, t.top - .9, R.y1 - .2, .16, .16, dim(steel, .9))
    for w, h in ((.09, .55), (.09, .98)): pipe(k, (w * s, t.v(0) - .5, t.y(0) + h - .3), (w * s, t.v(5) + .3, t.y(5) + h + .1), .026, RAIL)
    for i in range(4): v = t.v(0) + i * 1.32; pipe(k, (.09 * s, v, t.y(0) + (v - t.v(0)) * RISE / .79 - .1), (.09 * s, v, t.y(0) + (v - t.v(0)) * RISE / .79 + 1.0), .026, dim(RAIL, .9))
    return shaded(k, reach=1.2, strength=.6)


def steps(far=False):
    """Six steps from the ground up to the slab, cheeks of concrete, a pipe on both sides: beside a stand's end, its top at v 1.85."""
    k = Kit(seed=14); h = LOW.hs; b = .6
    for i in range(1 if far else 6):
        n = 1 if far else 6; y = h * (i + 1) / n; v = .1 if far else i * .3 + .1; c = dim(STONE, .92 + .03 * (i % 3))
        if far: q(k, 'concrete', [(-b, .1, 0), (b, .1, 0), (b, SLAB, h), (-b, SLAB, h)], STONE2, (0, -1, 1)); break
        level(k, 'concrete', -b, b, v, y - h / n, y, dim(c, .7), dim(c, .9)); flat(k, 'concrete', -b, b, v, v + (.3 if i < 5 else .25), y, c)
    for s, o in ((-1, W_), (1, E_)):
        x = (b + .14) * s; P = [(.1, -.4), (SLAB, -.4), (SLAB, h + .06), (1.6, h + .06), (.1, .34)]
        q(k, 'concrete', [(x, *p) for p in P], STONE2, o)
        q(k, 'concrete', [(b * s, .1, -.4), (x, .1, -.4), (x, .1, .34), (b * s, .1, .34)], STONE, N); q(k, 'concrete', [(b * s, .1, .34), (x, .1, .34), (x, 1.6, h + .06), (b * s, 1.6, h + .06)], STONE, (0, -1, 1))
        if far: continue
        w = (b + .07) * s
        for g in (.5, .95): pipe(k, (w, .15, .34 + g), (w, 1.75, h + g), .025, RAIL)
        for v, y in ((.15, .3), (1.75, h)): pipe(k, (w, v, y), (w, v, y + .98), .027, RAIL)
    q(k, 'concrete', [(-b - .14, SLAB, -.4), (b + .14, SLAB, -.4), (b + .14, SLAB, h), (-b - .14, SLAB, h)], STONE3, S)
    return shaded(k, reach=1.0, strength=.6)


# ---------------------------------------------------------------- the bleachers under the sky
def bleachers(u0, u1, seed, wall, missing):
    """Most of the boards are gone from these: bare steps, a grey plank here and there. missing: the share of them."""
    k = Kit(seed=seed); t, r = OPEN, rnd(seed); n = round((u1 - u0) / 6)
    concrete(k, t, u0, u1, seed, boards=True); planks(k, t, u0 + .05, u1 - .05, seed + 1, missing=missing); side(k, t, u0, W_); side(k, t, u1, E_)
    for i in range(n + 1): frame(k, t, u0 + .21 + (u1 - u0 - .42) * i / n, seed=seed + i)
    if not wall:
        k.box('concrete', u0, u1, t.back - .12, t.back, t.top, t.top + .28, STONE)
        climb(k, t, u0 + .09, 0x6b5850, hs=(.98,)); pipe(k, (u0 + .09, t.back - .06, t.top), (u0 + .09, t.back - .06, t.top + 1.5), .035, 0x6b5850)      # (what is left of its rail)
        return shaded(k, reach=1.2, strength=.62)
    y0, y1 = t.top + .12, t.top + 2.24; v = t.back - .1
    level(k, 'concrete', u0, u1, v + .02, t.top, y0 + .1, STONE3, STONE2)
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; c = dim(0xa9aeae, r.uniform(.9, 1.05))
        ribbed(k, a + .06, b - .06, v, y0, y1, 11, c, 3, .035, seed + 7 * i, dirt=.14, groove=.8, g=.17)
        level(k, 'paint', a, b, v + .05, y0, y1, dim(c, .7), dim(c, .8), S)
        k.bar('paint', (a + .02, v - .06, t.top), (a + .02, v - .06, y1 + .1), .08, .09, 0x7d6156); k.bar('paint', (b - .02, v - .06, t.top), (b - .02, v - .06, y1 + .1), .08, .09, 0x725a51)
        for _ in range(3):                                          # (scoured and half washed-off paint: long pale streaks on some of the flats)
            w = r.uniform(.7, 2.4); p = r.uniform(a + .2, b - .2 - w); h = (y1 - y0) / 11; z = y0 + h * (r.randrange(2, 10) + .3)
            q(k, 'paint', [(p, v - .042, z), (p + w, v - .042, z), (p + w * .85, v - .037, z + h * .62), (p + w * .1, v - .037, z + h * .62)], mixed(c, r.choice((0xe8e6e0, 0x9fb9c4, 0xb8c6bd)), .42), N)
    k.bar('paint', (u0, v - .02, y1 + .02), (u1, v - .02, y1 + .02), .08, .05, 0x725a51)
    return shaded(k, reach=1.2, strength=.62)


def bleachersfar(u0, u1, wall):
    k = Kit(); t = OPEN; n = round((u1 - u0) / 6); slabfar(k, t, u0, u1, lambda row: (0, (0, 0, mixed(STONE, PLANKS[row % 4], .4))))
    for i in range(n + 1): pierfar(k, t, u0 + .21 + (u1 - u0 - .42) * i / n)
    for u, o in ((u0, W_), (u1, E_)): q(k, 'concrete', [(u, 0, t.hs), (u, SLAB, t.hs - .24), (u, t.back, t.top - .5), (u, t.back, t.top), (u, SLAB, t.y(0))], STONE2, o)
    if wall:
        v = t.back - .12; y0, h = t.top, 2.34 / 5
        for i in range(5): level(k, 'paint', u0, u1, v, y0 + i * h, y0 + i * h + h, 0x8b9090, 0xa9aeae)
        level(k, 'paint', u0, u1, v + .05, y0, y0 + 2.3, 0x767a7c, 0x80868a, S)
        for i in range(n + 1): u = u0 + .06 + (u1 - u0 - .12) * i / n; level(k, 'paint', u - .07, u + .07, v - .06, y0, y0 + 2.45, 0x725a51, 0x7d6156)
    return shaded(k, reach=1.2, strength=.5, rays=20)


# ---------------------------------------------------------------- the big stands
def tall(hs): t = Tier(hs, 13, .765, .47); return t, Roof(t, True)


def sidewall(k, t, R, u, o, steel, cheek=True):
    """The big stand's open end: the steps' end, a pillar behind, two pipes that climb."""
    side(k, t, u, o); s = o[0]
    climb(k, t, u - .06 * s, steel, 0, 12)
    q(k, 'concrete', [(u, t.back - .1, t.top - .6), (u, t.back + .05, t.top - .6), (u, t.back + .05, R.y1 - .2), (u, t.back - .1, R.y1 - .2)], STONE2, o)


def grey():
    """The big grey stand, s 3556 to 3604: plank rows under a silver fascia on lattice posts of faded red; its first 6 m have no roof, only a back
    of sheet half way up. (There were 12 of them in the laser flight of 2016; the photographs, later, have the way to the car park where the first six were.)"""
    k = Kit(seed=31); t, R = tall(1.6); r = rnd(31); u0, u1, um = -18.15, 18.15, 12.0; steel = 0x7a6056; low = Tier(1.6, 6, .765, .47)
    concrete(k, t, u0, um, 31, boards=True); concrete(k, low, um, u1, 32, boards=True); side(k, t, u0, W_); side(k, low, u1, E_); side(k, t, um, E_, 6)
    planks(k, t, u0 + .1, um - .1, 33, missing=.08); planks(k, low, um + .1, u1 - .1, 34, missing=.3)
    posts = [u0 + .15 + 6 * i for i in range(5)] + [um - .1]
    roof(k, R, u0, um, posts, 35, under=0xc4bcae, face=0xcfd3d2, steel=steel, wall=0x8b8f8c, wallfoot=t.top + .1, over=0xaab6ba)
    for i, p in enumerate(posts): lattice(k, p, R.post, t.y(7), R.at(R.post) - .25, 0x85685d, seed=i); frame(k, t, p, tall=True, seed=40 + i)
    frame(k, low, u1 - .2, seed=68)
    for a, b in ((um + .1, u1),):                                    # the sheet wall of the open part, rusty posts, a wedge of iron at its end
        ribbed(k, a, b, low.back - .06, low.top + .1, low.top + 2.35, 11, 0xc6cac8, 3, .035, int(a), dirt=.08, groove=.8, g=.17); level(k, 'paint', a, b, low.back, low.top, low.top + 2.35, 0x7f8486, 0x8b9092, S)
    for u in (um + .05, u1 - .05): k.bar('paint', (u, low.back - .13, low.top), (u, low.back - .13, low.top + 2.5), .11, .1, steel)
    rails(k, u0 + .1, u1 - .1, .1, t.hs, 0x84705f, hs=(.45, .72, 1.0), each=2.65)                             # pipes along the walk, rusty red
    rails(k, u0 + .1, um - 5.8, t.v(6) + .62, t.y(6), 0x7d6a60, hs=(.8,), each=3)                             # and one half way up
    for i in range(24): u = um - .4 - i * .22; k.bar('paint', (u, t.v(9) + .4, t.y(9)), (u, t.v(9) + .4, t.y(9) + 1.25), .035, .035, 0x6c554c)
    for y in (.15, 1.2): pipe(k, (um - .4, t.v(9) + .4, t.y(9) + y), (um - 5.6, t.v(9) + .4, t.y(9) + y), .03, 0x6c554c)
    pipe(k, (um - 5.6, t.v(9) + .4, t.y(9) + 1.2), (um - 7.2, t.v(3), t.y(3) + .1), .04, 0x755d52); pipe(k, (um - .1, t.v(8), t.y(8) + 1.2), (um - .1, t.v(2), t.y(2) + .9), .035, 0x755d52)
    climb(k, t, u0 + .08, 0x826e64); wire(k, u0, um, R.v0 + .3, R.f - .05, 0x4a4a4a, .2)
    for i in (1, 3): lamp(k, posts[i], R.v0 + 1.6, R.at(R.v0 + 1.6) - .25, 0xd9d9d2)
    return shaded(k, reach=1.5, strength=.6)


def greyfar():
    k = Kit(); t, R = tall(1.6); u0, u1, um = -18.15, 18.15, 12.0; low = Tier(1.6, 6, .765, .47)
    slabfar(k, t, u0, um, lambda row: (0, (0, 0, PLANKS[row % 4]))); slabfar(k, low, um, u1, lambda row: (0, (0, 0, PLANKS[row % 3])))
    rooffar(k, R, u0, um, t.top, 0xcfd3d2, 0x8b8f8c, 0xc4bcae)
    for i in range(6): u = u0 + .15 + i * 5.97; level(k, 'paint', u - .15, u + .15, R.post, t.y(7), R.at(R.post), 0x725a50, 0x85685d); pierfar(k, t, u, True)
    pierfar(k, low, u1 - .2)
    for i in range(5): h = 2.35 / 5; level(k, 'paint', um + .1, u1, low.back - .06, low.top + i * h, low.top + i * h + h, 0x94999a, 0xc3c7c5)
    level(k, 'paint', um, u1, low.back, low.top, low.top + 2.35, 0x7f8486, 0x8b9092, S)
    for u, o, a in ((u0, W_, t), (um, E_, t), (u1, E_, low)): q(k, 'concrete', [(u, 0, a.hs), (u, SLAB, a.hs - .24), (u, a.back, a.top - .5), (u, a.back, a.top), (u, SLAB, a.y(0))], STONE2, o)
    for h in (.6, 1.0): level(k, 'paint', u0, u1, .1, t.hs + h, t.hs + h + .05, 0x84705f, 0x84705f)
    return shaded(k, reach=1.5, strength=.5, rays=20)


def belt(s, row):
    """The white seats' zigzag, as in a Latvian belt, seat by seat (read off 2248710005883798 drawn out flat): stripes of three white and three red
    seats that lean one seat a row, down to the right as far as a valley, then down to the left as far as a peak, and again after 32 seats. s is the
    seat's number from the +u end of a stripe that leans right, rows 2 to 10 of 13 carry it."""
    k = 10 - row; s += 32
    if not 0 <= k <= 8: return False
    while s + k >= 30: s -= 32
    return (s - k if s - k <= 5 else s + k) % 6 < 3


# the letters of the fascia: strokes of a square bold face, (x0, y0, x1, y1) in a box one high, 0.2 thick; slanted ones by four points
B = .2
GLYPH = {'B': (.72, [(0, 0, B, 1), (B, .82, .64, 1), (B, .42, .6, .58), (B, 0, .64, .18), (.54, .1, .72, .46), (.54, .54, .7, .9)]), 'I': (B, [(0, 0, B, 1)]),
         'K': (.74, [(0, 0, B, 1), ((B, .4), (.5, 1), (.74, 1), (B, .62)), ((.3, .56), (.42, .7), (.74, 0), (.5, 0))]),
         'E': (.64, [(0, 0, B, 1), (B, .82, .64, 1), (B, .42, .56, .58), (B, 0, .64, .18)]), 'R': (.72, [(0, 0, B, 1), (B, .82, .66, 1), (B, .36, .6, .54), (.52, .45, .72, .92), ((.34, .36), (.56, .36), (.74, 0), (.5, 0))]),
         'N': (.74, [(0, 0, B, 1), (.54, 0, .74, 1), ((B, 1), (.54, .28), (.54, 0), (B, .72))]), 'U': (.72, [(0, .08, B, 1), (.08, 0, .64, .18), (.52, .08, .72, 1)]), 'T': (.7, [(.25, 0, .45, 1), (0, .82, .25, 1), (.45, .82, .7, 1)]),
         'A': (.76, [((0, 0), (.21, 0), (.47, 1), (.29, 1)), ((.55, 0), (.76, 0), (.47, 1), (.29, 1)), (.2, .24, .56, .4)]), 'S': (.68, [(0, .82, .68, 1), (0, .5, B, .82), (0, .41, .68, .59), (.48, .18, .68, .45), (0, 0, .68, .18)]),
         'L': (.58, [(0, 0, B, 1), (B, 0, .58, .18)]), 'V': (.74, [((0, 1), (.21, 1), (.46, 0), (.28, 0)), ((.53, 1), (.74, 1), (.46, 0), (.28, 0))]), 'J': (.5, [(.3, .08, .5, 1), (0, 0, .44, .18)])}
GLYPH['\u0136'] = (.74, GLYPH['K'][1] + [(.28, -.3, .42, -.1)])            # (K with its comma below, as the place is written)


def word(k, text, u, v, y, h, col, gap=.17, lean=.13, wide=1.3):
    """text from u towards -u (a viewer's right), h high, on the sheet at v. Returns where it ends."""
    x = 0.0
    for c in text:
        if c == ' ': x += .45; continue
        w, strokes = GLYPH[c]
        for s in strokes:
            p = s if isinstance(s[0], tuple) else ((s[0], s[1]), (s[2], s[1]), (s[2], s[3]), (s[0], s[3]))
            q(k, 'paint', [(u - ((x + a) * wide + lean * b) * h, v, y + b * h) for a, b in p], col, N)
        x += w + gap
    return u - x * h * wide


def fascia(k, R, u0, u1, scheme, seed):
    """The printed boards on the big stand's fascia: white and dark lengths that break into each other in a scatter of slanted flakes.
    scheme: [(u from, u to, dark?)...] from +u to -u, with the words [(text, u, dark ink?)...] set by the caller."""
    r = rnd(seed); v = R.v0 + .02; W, D = 0xe6e6e4, 0x4a4e54; y0, y1 = R.f + .04, R.y0 - .02
    for a, b, dark in scheme:
        for g, h in bits(b, a, 2.4, 3.6, r): c = dim(D if dark else W, r.uniform(.95, 1.03)); level(k, 'paint', g, h, v, y0, y1, dim(c, .88), c)
    for (a, b, dark), nxt in zip(scheme, scheme[1:]):
        for j in range(54):                                          # (slanted dashes in five rows, thinner the further in)
            t = (j // 10) / 5.4 + r.uniform(0, .12); side_ = 1 if j % 2 else -1; x = b + side_ * (.05 + 2.7 * t); y = y0 + .05 + (j // 2 % 5) * .215 + (.1 if (j // 10) % 2 else 0); w = .46 * (1 - .75 * t); h = .15 * (1 - .6 * t)
            if y + h + .05 > y1: continue
            q(k, 'paint', [(x, v - .012, y), (x - w, v - .012, y + .05), (x - w - .14, v - .012, y + .05 + h), (x - .14, v - .012, y + h)], (D if nxt[2] else W) if side_ > 0 else (D if dark else W), N)
    level(k, 'paint', u0, u1, v + .01, y0 - .07, y0, 0x4a4d50, 0x55585a); flat(k, 'paint', u0, u1, v, R.v0 + .14, y0 - .07, 0x3c3f42, None, DN)


STEELG = 0x5b6264


def big(u0, u1, hs, seed, white, blocks, gate=None, aisles=(), ends='', scheme=(), words=(), infill=(), grille=None, lift=False, lamps=None):
    """A length of a stand with seats. blocks: [(u0, u1)...] where they stand, whole half metres; gate (a, b): a way in from behind, the 6 m between two
    frames, its own seats over it; aisles: the stairs beside it."""
    k = Kit(seed=seed); t, R = tall(hs); r = rnd(seed); G = 4                                              # (the gateway takes the steps under the fifth)
    concrete(k, t, u0, u1, seed, gaps=[(*gate, G)] if gate else ())
    for a, b in blocks: seats(k, t, a, b, seed + 1, white)
    for a, b in aisles: stair(k, t, a, b, seed + 3)
    if gate:
        A, Z = gate; seats(k, t, A, Z, seed + 2, white, first=G)
        v0, v1, y = SLAB - .2, t.v(G), t.y(G)                       # the passage: concrete cheeks, a dark end, the front of the upper seats as its lintel
        for u, o in ((A, E_), (Z, W_)): q(k, 'concrete', [(u, v0, t.hs - .3), (u, v1, t.hs - .3), (u, v1, y), (u, v0, t.y(0))], lambda _, v, h: STONE2 if v < 3 else dim(STONE3, .6), o)
        level(k, 'concrete', A, Z, v1, y - .45, y, STONE3, STONE); level(k, 'paint', A, Z, v1 + .02, t.hs - .5, y - .45, 0x4c5153, 0x5a6163)
        for h in (.25, .5, .75, 1.0): pipe(k, (A, .9, t.hs + h), (Z, .9, t.hs + h), .026, 0x6c7a76)
        for u in (A, (A + Z) / 2, Z): pipe(k, (u, .9, t.hs), (u, .9, t.hs + 1.02), .03, 0x5f6c68)
        for u in (A, Z):
            for h in (.5, .95): pipe(k, (u, .9, t.hs + h), (u, t.v(G) - .1, t.y(G - 1) + h), .026, 0x6c7a76)
    n = round((u1 - u0) / 6); posts = [u0 + 6 * i for i in range(n + 1)]
    if 'w' not in ends: posts = posts[1:]                             # (the next piece brings the joint's post)
    posts = [min(max(p, u0 + .12 if 'w' in ends else u0), u1 - .12 if 'e' in ends else u1) for p in posts]
    roof(k, R, u0, u1, posts, seed + 5, under=0x8b9496, over=0xa9b6bc, face=0xa9b0b2, steel=STEELG, wall=0x6f7b7b, wallfoot=t.top + .1, banner=bool(scheme), pitch=.36)
    if scheme:
        fascia(k, R, u0, u1, scheme, seed)
        for w in words: word(k, *w)
    for i, p in enumerate(posts):
        lattice(k, p, R.post, t.y(7), R.at(R.post) - .25, 0x767d7e, w=.26, seed=i); frame(k, t, p, tall=True, seed=seed + i)
        if (i + seed) % 2 if lamps is None else any(abs(p - x) < .5 for x in lamps): lamp(k, p, R.post - .25, R.at(R.post) - .75)
        k.box('paint', p - .09, p + .09, R.post - .2, R.post - .09, t.y(7) + 1.3, t.y(7) + 1.52, 0xd9d9d4, skip='s')
    rails(k, u0, u1, .1, t.hs, 0x6a7371, hs=(.55, 1.0), each=3)
    for i in infill:                                                # a wall between two frames: old plaster with a door, or a patch of brick
        a, b = u0 + 6 * i + .25, u0 + 6 * i + 5.75; h = t.hs - .24; d = a + .8 + 2.2 * r.random()
        level(k, 'plaster', a, b, 2.4, -.4, h, 0xa39b8c, 0xc9c3b6); level(k, 'paint', d, d + .95, 2.37, -.4, 1.4, 0x43494b, 0x4f5856)
        if i % 2: level(k, 'paint', d + 1.5, d + 2.4, 2.37, .5, 1.35, 0x3a3e42, 0x474c50)
        else: level(k, 'rust', d + 1.25, min(b - .2, d + 3.0), 2.37, -.4, 1.2, 0x8a5c4a, 0x9c6b56)
        pipe(k, (a + .3, 2.3, -.3), (a + .3, 2.3, h), .05, 0x6d7274)
    if grille is not None:                                          # the barred gate under the slab
        a, b = grille, grille + 3.6; h = t.hs - .3
        for u in (a, (a + b) / 2, b): k.bar('paint', (u, .5, -.4), (u, .5, h), .07, .07, 0x8a5a4c)
        for y in (.12, h - .1): pipe(k, (a, .5, y), (b, .5, y), .035, 0x8a5a4c)
        for x, o in ((a - .12, -1), (b + .12, 1)):                  # (a wedge of concrete on each side of it)
            for g, n in ((x - .1, W_), (x + .1, E_)): q(k, 'concrete', [(g, -.55, -.4), (g, .9, -.4), (g, .9, h), (g, .55, h)], STONE2, n)
            q(k, 'concrete', [(x - .1, -.55, -.4), (x + .1, -.55, -.4), (x + .1, .55, h), (x - .1, .55, h)], STONE, (0, -1, .5))
        for i in range(1, 24): u = a + (b - a) * i / 24; level(k, 'paint', u - .012, u + .012, .5, .1, h - .1, 0x8d7d68, 0xa08e74)
    if 'e' in ends: sidewall(k, t, R, u1, E_, 0x747d7c)
    if 'w' in ends: sidewall(k, t, R, u0, W_, 0x747d7c)
    for s, u in ((1, u1), (-1, u0)):                                # the walk goes on a little past the seats and steps down
        if ('e' if s > 0 else 'w') not in ends: continue
        if lift and s < 0: continue                                # (there the platform cabin of back.py stands, its walk going on to the seats)
        a, b = sorted((u, u + 1.3 * s)); k.box('concrete', a, b, 0, SLAB, t.hs - .24, t.hs, STONE2, skip=''); o = (s, 0, 0)
        for h in (.55, 1.0): pipe(k, (u + 1.25 * s, .1, t.hs + h), (u + 1.25 * s, SLAB, t.hs + h), .024, 0x6a7371); pipe(k, (u, .1, t.hs + h), (u + 1.25 * s, .1, t.hs + h), .024, 0x6a7371)
        k.bar('concrete', (u + 1.1 * s, 1.0, -.4), (u + 1.1 * s, 1.0, t.hs - .24), .3, .3, STONE2)
    return shaded(k, reach=1.4, strength=.6)


def bigfar(u0, u1, hs, white, blocks, gate=None, aisles=(), ends='', scheme=(), words=(), red=SEAT, pale=SEATW, blue=None, infill=(), lift=False):
    k = Kit(); t, R = tall(hs); slabfar(k, t, u0, u1)
    for i in infill: level(k, 'paint', u0 + 6 * i + .25, u0 + 6 * i + 5.75, 2.4, -.4, t.hs - .24, 0x8f897d, 0xb3ada1)
    for row in range(t.n):                                          # each row a band, cut where its colour changes
        v, y = t.v(row), t.y(row); n = round((u1 - u0) / .5); run = None
        for i in range(n + 1):
            u = u0 + (i + .5) * .5
            if not (any(a < u < b for a, b in blocks) or (gate and gate[0] < u < gate[1] and row >= 4)): c = None
            else: c = 2 if white(u, row) else 1
            if i == n: c = -1
            if run and run[0] != c:
                if run[0]:
                    cc = (blue(row) if blue else (pale if run[0] == 2 else red)); q(k, 'paint', [(run[1], v + .02, y + .04), (u - .25, v + .02, y + .04), (u - .25, v + .34, y + .47), (run[1], v + .34, y + .47)], lambda _, w, __, cc=cc: dim(cc, .8 if w < v + .1 else 1.0), N)
                run = (c, u - .25)
            elif not run: run = (c, u - .25)
    if gate: q(k, 'paint', [(gate[0], SLAB - .08, t.hs + .1), (gate[1], SLAB - .08, t.hs + .1), (gate[1], t.v(3) - .04, t.y(3) + .1), (gate[0], t.v(3) - .04, t.y(3) + .1)], lambda _, v, __: 0x5a6163 if v < 3 else 0x4c5153, N)
    rooffar(k, R, u0, u1, t.top, None if scheme else 0xa9b0b2, 0x6f7b7b, 0x8b9496)
    for a, b, dark in scheme: level(k, 'paint', b, a, R.v0 + .04, R.f, R.y0, dim(0x4a4e54 if dark else 0xe6e6e4, .9), 0x4a4e54 if dark else 0xe6e6e4)
    for text, u, v, y, h, col in words:                             # a word far off is a grey bar with gaps
        x = u
        for part in text.split(' '): w = sum(GLYPH[c][0] + .17 for c in part) * h * 1.3; level(k, 'paint', x - w + .1, x, v, y + .02, y + h * .98, mixed(col, 0x8c8c90, .45), mixed(col, 0x8c8c90, .45)); x -= w + .45 * h * 1.3
    n = round((u1 - u0) / 6)
    for i in range(n + 1):
        u = min(max(u0 + 6 * i, u0 + .12), u1 - .12)
        if i or 'w' in ends: level(k, 'paint', u - .11, u + .11, R.post, t.y(7), R.at(R.post), 0x666d6e, 0x767d7e); pierfar(k, t, u, True)
    for u, o, e in ((u0, W_, 'w'), (u1, E_, 'e')):
        if e in ends: q(k, 'concrete', [(u, 0, t.hs), (u, SLAB, t.hs - .24), (u, t.back, t.top - .5), (u, t.back, t.top), (u, SLAB, t.y(0))], STONE2, o)
    return shaded(k, reach=1.4, strength=.5, rays=20)


# the main stand from its +u end (U = 0, where the lap comes from) to its -u end (U = 84): U = MAIN - u for each piece
HSM, INK, WINE = 2.0, 0x34343c, 0x97394c
SEATS = [(.5, 16.5, -2), (18, 24, 30), (25, 47, 42), (48, 54, 21), (55, 83.5, -3)]                         # the seats, U from and to, and each block's first in the belt
GATES, AISLES = [(18, 24), (48, 54)], [(16.65, 17.85), (24.05, 24.95), (47.05, 47.95), (54.05, 54.95)]     # the ways in, and the stairs outside them


def belted(U, row):
    for a, b, s in SEATS:
        if a <= U < b: n = s + int((U - a) / .5); return belt(n + 2 if a == 48 and n + 10 - row >= 30 else n, row)     # (over the second way in the peak is two seats narrower)
    return False


BOARDS = [(0, 10.2, True), (10.2, 33.0, False), (33.0, 50.9, True), (50.9, 74.7, False), (74.7, 84.2, True)]    # white and dark lengths of the fascia
WORDS = [('BI\u0136ERNIEKU TRASE', 13.8, INK, .57), ('LATVIJA', 25.8, WINE, .4), ('BI\u0136ERNIEKU TRASE', 36.3, 0xe9e9e7, .59), ('LATVIJA', 55.0, WINE, .4), ('BI\u0136ERNIEKU TRASE', 59.8, INK, .58)]


def mainpiece(i, far=False):
    U0, U1 = ((0, 24), (24, 54), (54, 84.1))[i]; m = (U0 + U1) / 2; h = (U1 - U0) / 2; t, R = tall(HSM)
    scheme = [(m - max(a, U0), m - min(b, U1), d) for a, b, d in BOARDS if max(a, U0) < min(b, U1) - .01]
    words = [(w, m - a, R.v0 + (.0 if not far else .02), R.f + (1.22 - z) / 2 + .02, z, c) for w, a, c, z in WORDS if U0 <= a < U1]
    own = lambda L: [(m - b, m - a) for a, b, *_ in L if U0 <= a < U1]
    blocks = own([x for x in SEATS if x[:2] not in GATES]); gate = own(GATES)
    o = dict(gate=gate[0] if gate else None, aisles=own(AISLES), ends=('e', '', 'w')[i], scheme=scheme, words=words)
    o.update(infill=((1, 3), (0, 2, 3), (1, 4))[i], lift=i == 2); w = lambda u, row: belted(m - u, row)
    return bigfar(-h, h, HSM, w, blocks, **o) if far else big(-h, h, HSM, 61 + i, w, blocks, grille=(None, None, -4.2)[i], lamps=[m - U for U in (6, 12, 24, 36, 48, 60, 72)], **o)


RED4 = 0


def red4(far=False):
    w = lambda u, row: belt(int((12 - u) / .5) + RED4, row); o = dict(ends='ew', infill=(1,))
    return bigfar(-12.1, 12.1, 1.75, w, [(-12, 12)], **o) if far else big(-12.1, 12.1, 1.75, 71, w, [(-12, 12)], **o)


def speedway(L, far=False):
    """The speedway's stand, seen across the field only: five rows of blue benches, black and white chequers over them, a pale fascia."""
    k = Kit(seed=81); t, R = tall(1.5); a, b = -L / 2, L / 2; slabfar(k, t, a, b); n = round(L / 6)
    for row in range(t.n):
        v, y = t.v(row), t.y(row)
        if row < 6: q(k, 'paint', [(a, v, y + .02), (b, v, y + .02), (b, v + .36, y + .42), (a, v + .36, y + .42)], lambda _, w, __: 0x4f94c4 if w > v + .1 else 0x3f7fae, N); continue
        m = n * 6; s = L / m
        for i in range(m): c = 0xe4e2dc if (i + row) % 2 else 0x3a3b40; q(k, 'paint', [(a + i * s, v, y + .02), (a + i * s + s, v, y + .02), (a + i * s + s, v + .36, y + .44), (a + i * s, v + .36, y + .44)], lambda _, w, __: c if w > v + .1 else dim(c, .85), N)
    rooffar(k, R, a, b, t.top, 0xc9c6bd, 0x8d8a82, 0xa6a9aa)
    for i in range(n + 1):
        u = min(max(a + 6 * i, a + .12), b - .12); level(k, 'paint', u - .1, u + .1, R.post, t.y(7), R.at(R.post), 0x7b7f80, 0x8a8e90); pierfar(k, t, u, True)
    for u, o in ((a, W_), (b, E_)):
        q(k, 'concrete', [(u, 0, t.hs), (u, SLAB, t.hs - .24), (u, t.back, t.top - .5), (u, t.back, t.top), (u, SLAB, t.y(0))], STONE2, o)
        q(k, 'plaster', [(u, 9, t.y(9)), (u, t.back + .1, t.top), (u, t.back + .1, R.y1 - .1), (u, 9, R.at(9) - .1)], 0xa39c90, o)
    if not far:
        ribbed(k, a, b, R.v0 + .05, R.f, R.y0, 8, 0xc9c6bd, 6, .04, 82); rails(k, a, b, .1, t.hs, 0x8a8e90, hs=(.55, 1.0), each=3)
        for u in (a, b): climb(k, t, u, 0x8a8e90)
    return shaded(k, reach=1.4, strength=.5, rays=20)


# ---------------------------------------------------------------- the boxes at the stands' feet
def booth(col, w, d, h, seed, four=False, far=False, door=True):
    """A box of ribbed sheet on a sill: a ticket window, a store. four: the coral one with a 4 on it."""
    k = Kit(seed=seed); a, b = -w / 2, w / 2
    if far:
        k.box('paint', a, b, 0, d, -.1, h, dim(col, .9)); k.box('paint', a - .09, b + .09, -.1, d + .09, h, h + .08, dim(col, .92), skip='')
        if four: q(k, 'paint', [(.02, -.02, .75), (-.18, -.02, .75), (-.18, -.02, 1.75), (.02, -.02, 1.75)], 0xe6d9d2, N); q(k, 'paint', [(.4, -.02, 1.0), (.02, -.02, 1.0), (.02, -.02, 1.75), (.4, -.02, 1.16)], mixed(col, 0xe6d9d2, .5), N)
        return shaded(k, reach=.8, strength=.35, rays=20)
    k.box('concrete', a - .06, b + .06, -.05, d + .05, -.25, .1, STONE2)
    ribbed(k, a, b, 0, .1, h, max(8, round(h / .2)), col, w / 2, .015, seed, groove=.85)
    n = max(3, round(d / .35))
    for x, o, s in ((a, W_, -1), (b, E_, 1)): q(k, 'paint', [(x, 0, .1), (x, d, .1), (x, d, h), (x, 0, h)], lambda _, v, y: dim(col, .8 if y < 1 else .92), o)
    level(k, 'paint', a, b, d, .1, h, dim(col, .7), dim(col, .8), S)
    k.box('paint', a - .09, b + .09, -.1, d + .09, h, h + .08, dim(col, .9), skip='')
    for x in (a + .04, b - .04): k.box('paint', x - .045, x + .045, -.035, .02, .1, h, dim(col, 1.05), skip='sb')
    if door:
        x = a + w * .28; k.box('paint', x - .42, x + .42, -.045, 0, .12, min(2.02, h - .12), dim(col, .82), skip='s'); k.box('metal', x + .28, x + .33, -.09, -.045, 1.0, 1.14, 0xb8babc, skip='s')
    if four:
        c = 0xf2efe9; z = -.05
        for p in (((-.05, .75), (.15, .75), (.15, 1.75), (-.05, 1.75)), ((.15, 1.0), (.5, 1.0), (.5, 1.16), (.15, 1.16)), ((-.05, 1.0), (-.2, 1.0), (-.2, 1.16), (-.05, 1.16)), ((.15, 1.75), (-.02, 1.75), (.36, 1.16), (.5, 1.16))): q(k, 'paint', [(x - .1, z, y) for x, y in p], c, N)
    r = rnd(seed)
    for i in range(round(w * 4)):                                    # (rain has thrown the ground's dirt up its foot)
        x = a + (i + r.random()) * w / round(w * 4); z = r.uniform(.05, .13); y = r.uniform(.2, .36); g = mixed(col, 0x8a7a66, r.uniform(.2, .34)); q(k, 'paint', [(x - z, -.03, .1), (x + z, -.03, .1), (x + z * .4, -.03, y), (x - z * .5, -.03, y - .03)], g, N)
    return shaded(k, reach=.6, strength=.4)


bake('stands', {
    'cov4': lambda: covered(-12, 12, 2), 'cov4far': lambda: coveredfar(-12, 12), 'cov4r': lambda: covered(-12, 12, 5, red=True), 'cov4rfar': lambda: coveredfar(-12, 12, True),
    'cov1': lambda: covered(-3, 3, 8), 'cov1far': lambda: coveredfar(-3, 3), 'cova': lambda: covered(-.75, .75, 9, aisle=True), 'covafar': lambda: coveredfar(-.75, .75, aisle=True),
    'covar': lambda: covered(-.75, .75, 10, red=True, aisle=True), 'covarfar': lambda: coveredfar(-.75, .75, True, aisle=True),
    'covl': lambda: gable(1, 11), 'covlfar': lambda: gable(1, 11, True), 'covr': lambda: gable(-1, 12), 'covrfar': lambda: gable(-1, 12, True),
    'steps': steps, 'stepsfar': lambda: steps(True),
    'open2': lambda: bleachers(-6.2, 6.2, 21, False, .85), 'open2far': lambda: bleachersfar(-6.2, 6.2, False),
    'open4': lambda: bleachers(-12.4, 12.4, 22, True, .75), 'open4far': lambda: bleachersfar(-12.4, 12.4, True),
    'open3': lambda: bleachers(-9.05, 9.05, 24, True, .55), 'open3far': lambda: bleachersfar(-9.05, 9.05, True),
    'grey': grey, 'greyfar': greyfar, 'red4': red4, 'red4far': lambda: red4(True),
    'main1': lambda: mainpiece(0), 'main1far': lambda: mainpiece(0, True), 'main2': lambda: mainpiece(1), 'main2far': lambda: mainpiece(1, True), 'main3': lambda: mainpiece(2), 'main3far': lambda: mainpiece(2, True),
    'speed4': lambda: speedway(24.2), 'speed4far': lambda: speedway(24.2, True), 'speed2': lambda: speedway(12.2), 'speed2far': lambda: speedway(12.2, True),
    'booth': lambda: booth(0xd3d3cd, 1.35, 1.5, 1.85, 91), 'boothfar': lambda: booth(0xd3d3cd, 1.35, 1.5, 1.85, 91, far=True),
    'booth4': lambda: booth(0xcf8078, 1.35, 1.0, 2.2, 92, four=True, door=False), 'booth4far': lambda: booth(0xcf8078, 1.35, 1.0, 2.2, 92, four=True, far=True),
    'boothred': lambda: booth(0xcf8078, 1.35, 1.0, 2.2, 94, door=False), 'boothredfar': lambda: booth(0xcf8078, 1.35, 1.0, 2.2, 94, far=True, door=False),
    'store': lambda: booth(0xd9d3c2, 4.6, 2.2, 2.3, 93), 'storefar': lambda: booth(0xd9d3c2, 4.6, 2.2, 2.3, 93, far=True),
})
