"""The inside of the rallycross track's bends (Martin, 29 Dec 2026, of a picture of the hairpin in the wood: "reblender these inside elements, tyres,
greenery, and the thing ontop of which the tyre is", and that evening: "a bit omre realism if at all possible. give blender a run for its money. the tires,
the grass ontop of it, make it look real and the transition over to the field"): lorry tyres dug into a bank of earth, what grows on it, how it runs out
into the field; a bundle of tyres in white film with two on top. rxwalls.py bakes the bank, rxthings.py the bundle; how the bank gives when a car
leans on it is src/world/riga/bikgive.js.

Everything but the film lies in one picture (rxturf.py: tread, side walls, turf, tufts, each modelled and rendered), so a bay is one drawing. The part is
`rxturf`; its uv are places in that picture (across it they may run on, it comes round), its corners' colours only darken and tint it.

    rxbank1, 2      5.0   the tyres and the bank over them, to v = 1.05: what moves under a car
    rxbankfar             both from afar
    rxbankback      5.0   the bank from there down into the field, 3 m on and thinning: the game lays each corner on the ground as it is there
    rxbankend, far        either end, rounded off; rxbankendback what thins out round it, laid on the ground too"""
from walls import *
from rxturf import ROWS, SIZE, CELL, uv, cell
import parts
from PIL import Image

parts.GRAIN['rxturf'] = 1.0
MUD, STRAW = 0x8c7c62, 0xa79f69
L, PITCH, SEAM = 5.0, 1.0, 1.05
TAU = 2 * math.pi


def put(k, pts, nors, tint, uvs, lit=False):
    """One face of the picture: pts (u, v, y), what each corner is tinted by (three figures of light, or one)."""
    n = len(k.f); c = [(t,) * 3 if isinstance(t, (int, float)) else tuple(t) for t in tint]; k._smooth('rxturf', list(pts), list(nors), c)
    if len(k.f) == n: return
    f = k.f[-1]; f.lit = lit; q = pts[0]; f.uv = list(uvs) if f.p[0] == (q[0], q[2] - k.y0, q[1]) else list(uvs)[::-1]


# ---------------------------------------------------------------- a tyre
def lorry(k, u, v, y, r, h, seed, arc=(math.pi, TAU), n=54, top=False, tilt=(0.0, 0.0), dust=0.35, bead=0.56, light=0.42, sides=2):
    """One that lies flat. arc: from, to (the track lies at 1.5 pi); n: how many steps the whole round has, two a block of its shoulder; sides: how far in its side wall goes; top: all of that, and the hole."""
    R = random.Random(seed); a0, a1 = arc; st = TAU / n; m = round((a1 - a0) / st); turn = R.randrange(9) / 9; over = R.random() < 0.5; light *= 0.88 + 0.28 * R.random()
    warm = (1.0, 0.985, 0.955); wide = 3 * n / 54
    z = lambda a, q: y + (math.cos(a) * tilt[0] + math.sin(a) * tilt[1]) * q * r
    P = lambda a, q, t: (u + r * q * math.cos(a), v + r * q * math.sin(a), z(a, q) + h * t)
    N = lambda a, o, w: (o * math.cos(a), o * math.sin(a), w)
    def tone(a, t):                                              # (mud at its foot, and in clouds over it)
        d = clamp(dust * (0.9 * clamp(1 - t * 2.2) + 0.55 * clamp(noise(a * 2.3, t * 2, seed + 5) + 0.15))); g = light * (1 + 0.16 * noise(a * 1.7, t * 2, seed)); return tuple(g * w * (1 - d) + 0.80 * q * d for w, q in zip(warm, (1.0, 0.93, 0.82)))
    S = lambda a: turn - a / TAU * wide
    def band(i, q0, t0, q1, t1, n0, n1, row, r0, r1, e0=0.0, e1=0.0):
        a, b = a0 + st * i, a0 + st * (i + 1); cut = lambda j, e, odd: e if (round(a0 / st) + j) % 2 == odd else 0.0           # (the shoulder's grooves bite into its outline)
        o = [(a, q0 - cut(i, e0, 1 - over), t0, n0, r0), (b, q0 - cut(i + 1, e0, 1 - over), t0, n0, r0), (b, q1 - cut(i + 1, e1, over), t1, n1, r1), (a, q1 - cut(i, e1, over), t1, n1, r1)]
        put(k, [P(x, q, t) for x, q, t, *_ in o], [N(x, *w) for x, _, _, w, _ in o], [tone(x, t) for x, _, t, *_ in o], [uv(row, S(x), t_) for x, *_, t_ in o])
    lo, hi = (0.0, 1.0) if over else (1.0, 0.0)
    for i in range(m):
        band(i, 0.985, 0.0, 1.0, 0.45, (1, -0.25), (1, 0.02), 'tread', lo, 0.5, 0.022, 0.0); band(i, 1.0, 0.45, 0.985, 0.93, (1, 0.02), (0.95, 0.3), 'tread', 0.5, hi, 0.0, 0.022)
        band(i, 0.985, 0.93, 0.90, 1.0, (0.8, 0.6), (0.3, 0.95), 'side', 0.0, 0.42, 0.022, 0.0)
        if sides > 1 or top: band(i, 0.90, 1.0, 0.70, 0.985, (0.3, 0.95), (-0.12, 0.99), 'side', 0.42, 0.86)
        if top:
            band(i, 0.70, 0.985, bead, 0.90, (-0.12, 0.99), (-0.5, 0.86), 'side', 0.86, 1.0)
            a, b = a0 + st * i, a0 + st * (i + 1); put(k, [P(a, bead, 0.9), P(b, bead, 0.9), P(b, bead + 0.03, 0.45), P(a, bead + 0.03, 0.45)], [N(a, -1, 0)] * 4, [0.22, 0.22, 0.05, 0.05], [uv('side', S(x), t) for x, t in ((a, 0.86), (b, 0.86), (b, 0.6), (a, 0.6))])
    if top: k.face('paint', [P(TAU * i / 12, bead + 0.03, 0.45) for i in range(12)], 0x1b1b1f, UP)


# ---------------------------------------------------------------- what grows, as sheets
_box = {}
def used(i):
    """What of a clump's cell has anything in it: from, to, how far down it begins (0 to 1)."""
    if not _box:
        a = Image.open(os.path.join(ROOT, 'public/data/riga/bake/rxturf.webp')).getchannel('A').crop((0, 0, 1024, 2048)).point(lambda q: 255 * (q > 90))
        for j in range(8): x, y = (j % 4) * CELL, ROWS[f'clump{j // 4}'][0]; b = a.crop((x, y, x + CELL, y + CELL)).getbbox(); _box[j] = (max(0, b[0] - 2) / CELL, min(CELL, b[2] + 2) / CELL, max(0, b[1] - 2) / CELL)
    return _box[i]


def sheet(k, i, u, v, y, r, size=1.0, yaw=0.0, lean=0.0, tint=0.95, foot=0.62, up=0.93):
    """One sheet of clump i, its foot at (u, v, y); yaw 0 faces the track; lean: how far its top goes over, m a metre."""
    a, b, t = used(i); W_ = SIZE[i] * size; c, s = math.cos(yaw), math.sin(yaw); H_ = W_ * (1 - t); x0, x1 = (a - 0.5) * W_, (b - 0.5) * W_; mir = r.random() < 0.5
    if mir: x0, x1 = -x1, -x0; a, b = b, a
    q = [(x0, 0), (x1, 0), (x1, H_), (x0, H_)]; d = 0.012 * size
    put(k, [(u + x * c - lean * h * s, v + x * s + lean * h * c, y + h - d) for x, h in q], [(-0.3 * s * 0, -0.25, up)] * 4, [tint * foot, tint * foot, tint, tint], [cell(i, 1 - g, w) for g, w in ((a, 1), (b, 1), (b, t), (a, t))], True)


def tussock(k, u, v, y, r, size=1.0, kinds=(0, 1, 2), tint=0.95, foot=0.62, two=True):
    a = r.random() * 3.14; i = kinds[r.randrange(len(kinds))]; g = tint * (0.85 + 0.25 * r.random())
    for j in range(2 if two else 1): sheet(k, i, u, v, y, r, size, (a if two else 0.5 * (r.random() - 0.5)) + 1.45 * j, 0.12 * (r.random() - 0.5), g, foot)


def fringe(k, at, us, high, s0, tint=0.92, foot=0.6, lean=0.0):
    """The long row of grass along a line at(u) -> (u, v, y)."""
    for a, b in zip(us, us[1:]):
        p, q = at(a), at(b); put(k, [p, q, (q[0], q[1] + lean, q[2] + high), (p[0], p[1] + lean, p[2] + high)], [(0, -0.3, 0.92)] * 4, [tint * foot, tint * foot, tint, tint], [uv('fringe', s0 - a / 2.5, 1), uv('fringe', s0 - b / 2.5, 1), uv('fringe', s0 - b / 2.5, 0), uv('fringe', s0 - a / 2.5, 0)], True)


# ---------------------------------------------------------------- the bank
def crest(u, v):
    """The earth's height over the ground: over the tyres' shoulder, a rounded hump, a long easy way down into the field. The same at both ends of a bay."""
    t = TAU * u / L; w = lambda f, p: math.sin(f * t + p); q = clamp((v - 0.3) * 2.5)
    up = 0.565 + 0.24 * (1 - math.exp(-max(0.0, v - 0.2) / 0.28)); down = clamp((v - 0.75) / 2.0); down = down * down * (3 - 2 * down)
    return (up + (0.040 * w(2, 0.6) + 0.035 * w(3, v * 2.2) + 0.022 * w(5, v * 5) + 0.012 * w(9, v * 9)) * q) * (1 - down) - 0.05 * clamp((v - 2.5) / 0.4)
def lip(u): t = TAU * u / L; return 0.235 + 0.035 * math.sin(3 * t + 1) + 0.030 * math.sin(5 * t) + 0.020 * math.sin(11 * t + 2)              # (where the turf begins on the upper tyres)
def nrm(u, v): d = 0.05; return tuple(Vector((-(crest(u + d, v) - crest(u - d, v)) / (2 * d), -(crest(u, v + d) - crest(u, v - d)) / (2 * d), 1)).normalized())
def turf(u, v):
    """How the turf is tinted there: darker in its hollows, browner by the tyres, the field's own from 2 m on."""
    t = TAU * u / L; g = noise(2 * math.cos(t) + 7, 2 * math.sin(t) + v * 2.2, 351); d = 0.95 + 0.10 * g; e = clamp(1 - (v - 0.2) / 0.35) * 0.45; return (d, d * (1 - 0.10 * e), d * (1 - 0.18 * e))
def ground(k, us, vs, front=None):
    """The turf over the bank, its picture going to and fro down the slope: a fold every third row."""
    V = lambda i, u: front(u) if front and i == 0 else vs[i]
    for a, b in zip(us, us[1:]):
        for i in range(len(vs) - 1):
            q = [(a, V(i, a), i), (b, V(i, b), i), (b, V(i + 1, b), i + 1), (a, V(i + 1, a), i + 1)]; T = lambda j: 0.02 + 0.96 * abs(((j / 3 + 1) % 2) - 1)
            put(k, [(u, v, crest(u, v)) for u, v, _ in q], [nrm(u, v) for u, v, _ in q], [turf(u, v) for u, v, _ in q], [uv('sward', -u / 2.5, T(j)) for u, v, j in q])
ROW = (0.24, 0.40, 0.68, SEAM, 1.42, 1.82, 2.25, 2.80)
def span(n): return [-L / 2 + L * i / n for i in range(n + 1)]


def bank(seed):
    k = Kit(seed=seed); r = random.Random(seed); n = round(L / PITCH); j = lambda a: a * (r.random() - 0.5)
    for i in range(n):                                           # two courses, the upper set back and turned, no two alike
        u = -L / 2 + PITCH * (i + 0.5)
        lorry(k, u + j(0.05), 0.505 + j(0.03), -0.06, 0.5, 0.345, seed + i, arc=(math.pi * 1.037, math.pi * 1.963), dust=0.60, light=0.62, sides=1, tilt=(j(0.03), j(0.03)))
        lorry(k, u + j(0.10), 0.60 + j(0.06), 0.285 + j(0.012), 0.485, 0.315, seed + 40 + 3 * i, tilt=(j(0.05), 0.02 + j(0.05)), dust=0.40, light=0.66)
    for i in range(n): u = -L / 2 + PITCH * i; k.face('rxturf', [(u, 0.42, UNDER), (u + PITCH, 0.42, UNDER), (u + PITCH, 0.46, 0.50), (u, 0.46, 0.50)], 0x1c1a18, FRONT, uv=[uv('sward', a, 0.5) for a in (0, 0.1, 0.1, 0)])      # the dark between two stacks
    for i in range(n + 1):                                       # earth that has run down between them, half a heap at either end of the bay
        c = -L / 2 + PITCH * i; q = random.Random(77 + i % n); hi, wd = 0.34 + 0.2 * q.random(), 0.26 + 0.05 * q.random(); us = [c + wd * x for x in (-1, -0.5, 0, 0.5, 1) if -L / 2 - 1e-6 <= c + wd * x <= L / 2 + 1e-6]
        H_ = lambda u, t: (u, 0.42 - 0.30 * t - 0.05 * (1 - abs(u - c) / wd), (hi * (1 - t) ** 0.8) * (1 - 0.45 * ((u - c) / wd) ** 2) - 0.03)
        for a, b in zip(us, us[1:]):
            for t0, t1 in ((0, 0.45), (0.45, 1)): p = [H_(a, t0), H_(b, t0), H_(b, t1), H_(a, t1)]; put(k, p, [((x[0] - c) * 1.5, -0.7, 0.6) for x in p], [(0.92, 0.80, 0.70)] * 4, [uv('sward', 0.13 * i - x[0] / 2.5, 0.62 + 0.3 * t) for x, t in zip(p, (t0, t0, t1, t1))])
    ground(k, span(20), ROW[:4], lip); shaded(k, ground=UNDER, strength=0.72, reach=0.45)
    # ---- what grows: along the lip, hanging over the tyres, behind them; seed heads and flowers here and there; weeds out of the foot
    fringe(k, lambda u: (u, lip(u) + 0.02, crest(u, lip(u)) - 0.035), span(20), 0.22, seed * 0.37, foot=0.75, tint=0.92); fringe(k, lambda u: (u, 0.50 + 0.07 * math.sin(TAU * u / L * 3), crest(u, 0.5) - 0.05), span(10), 0.30, seed * 0.61);
    for i in range(8):
        u = -L / 2 + 0.28 + (L - 0.56) * (i + r.random()) / 8; f = 0.5 + 0.6 * r.random(); a, b, t = used(4); w = SIZE[4] * f; h = w * (1 - t); y1 = crest(u, lip(u)) + 0.40 * h; v1 = lip(u) + 0.02; q = [(u + (a - 0.5) * w, v1 - 0.16, y1 - h), (u + (b - 0.5) * w, v1 - 0.16, y1 - h), (u + (b - 0.5) * w, v1 + 0.03, y1), (u + (a - 0.5) * w, v1 + 0.03, y1)]
        put(k, q, [(0, -0.45, 0.85)] * 4, [0.80, 0.80, 0.92, 0.92], [cell(4, 1 - s, t_) for s, t_ in ((a, 1), (b, 1), (b, t), (a, t))], True)
    for i in range(30): u = -L / 2 + 0.2 + (L - 0.4) * (i + r.random()) / 30; v = 0.30 + 0.72 * r.random(); tussock(k, u, v, crest(u, v), r, 0.6 + 0.45 * r.random(), (0, 1, 2, 0, 1, 7), 0.95, 0.8)
    for i in range(5): u = -L / 2 + 0.3 + (L - 0.6) * r.random(); v = 0.32 + 0.6 * r.random(); tussock(k, u, v, crest(u, v), r, 0.85 + 0.2 * r.random(), (3,))
    for i in range(6): u = -L / 2 + 0.3 + (L - 0.6) * r.random(); v = 0.32 + 0.5 * r.random(); tussock(k, u, v, crest(u, v), r, 0.7 + 0.25 * r.random(), (5, 6))
    for i in range(1, n): u = -L / 2 + PITCH * i + j(0.12); tussock(k, u, 0.13 + 0.05 * r.random(), -0.02, r, 0.55 + 0.3 * r.random(), (0, 1, 5, 7), 0.85)
    for i in range(5): u = -L / 2 + 0.3 + (L - 0.6) * r.random(); a = ((u + L / 2) % 1) - 0.5; tussock(k, u, 0.505 - math.sqrt(max(0, 0.25 - a * a)) - 0.02, -0.03, r, 0.32 + 0.15 * r.random(), (0, 1, 7), 0.85, two=False)
    return k
def rxbank1(): return bank(351)
def rxbank2(): return bank(517)


def rxbankback():
    """From the hump's back down into the field: the turf, its ragged end over the field's own grass, tufts thinning out for another two metres. Heights are over the ground."""
    k = Kit(seed=5); r = random.Random(5); ground(k, span(12), ROW[3:]); us = span(15); E = lambda u: 2.36 + 0.17 * math.sin(TAU * u / L * 2 + 1) + 0.10 * math.sin(TAU * u / L * 5); W_ = lambda u: 1.35 + 0.40 * math.sin(TAU * u / L * 3 + 2)
    for a, b in zip(us, us[1:]):
        for t0, t1 in ((0, 0.5), (0.5, 1)): p = [(u, E(u) + W_(u) * t, max(0.0, crest(u, E(u) + W_(u) * t)) + 0.035) for u, t in ((a, t0), (b, t0), (b, t1), (a, t1))]; put(k, p, [(0, 0.05, 1)] * 4, [(0.95 - 0.16 * t, 0.97, 0.95 - 0.12 * t) for t in (t0, t0, t1, t1)], [uv('edge', 0.3 - q[0] / 2.5, t) for q, t in zip(p, (t0, t0, t1, t1))])
    for i in range(62):
        q = r.random(); v = 1.15 + 3.7 * q ** 1.25; u = -L / 2 + L * r.random(); size = (0.5 + 0.5 * r.random()) * (1 - 0.35 * clamp((v - 2.5) / 2.3)); tussock(k, u, v, max(0.0, crest(u, v)) - 0.02, r, size, (0, 1, 2, 1, 7, 3 if i % 5 == 0 else 0, 6 if i % 7 == 0 else 1), 0.95, 0.9, two=v < 3.2)
    return k


def rxbankfar():
    k = Kit(); n = round(L / PITCH)
    for i in range(n):                                           # (a tyre is three sides and a top from afar)
        u = -L / 2 + PITCH * (i + 0.5)
        for y0, y1, v, g in ((UNDER, 0.285, 0.0, 0.56), (0.285, 0.60, 0.11, 0.62)):
            q = [(u - 0.49, v + 0.36), (u - 0.27, v + 0.07), (u + 0.27, v + 0.07), (u + 0.49, v + 0.36)]
            for m, ((a, va), (b, vb)) in enumerate(zip(q, q[1:])): f = 0.6 if m != 1 else 1.0; put(k, [(a, va, y0), (b, vb, y0), (b, vb, y1), (a, va, y1)], [((a + b) / 2 - u, -0.5, 0.1)] * 4, [g * 0.9 * f, g * 0.9 * f, g * f, g * f], [uv('tread', -s, t) for s, t in ((m / 4, 1), ((m + 1) / 4, 1), ((m + 1) / 4, 0), (m / 4, 0))])
            put(k, [(a, w, y1) for a, w in q], [(0, -0.2, 1)] * 4, [g] * 4, [uv('side', -s, t) for s, t in ((0, 0.4), (0.3, 0.1), (0.6, 0.1), (0.9, 0.4))])
    k.face('rxturf', [(-L / 2, 0.36, UNDER), (L / 2, 0.36, UNDER), (L / 2, 0.36, 0.6), (-L / 2, 0.36, 0.6)], 0x1c1a18, FRONT, uv=[uv('sward', a, 0.5) for a in (0, 0.1, 0.1, 0)])
    ground(k, span(5), (0.20, 0.40, 0.68, SEAM)); us = span(5); low = lambda u, v: crest(u, v) - 0.05 * (v > SEAM + 0.1) - 0.10 * clamp(v - 1.6)
    for a, b in zip(us, us[1:]):
        for v0, v1, t0, t1 in ((SEAM, 1.6, 0.98, 0.5), (1.6, 2.6, 0.5, 0.02)): p = [(a, v0), (b, v0), (b, v1), (a, v1)]; put(k, [(*q, low(*q)) for q in p], [nrm(*q) for q in p], [turf(*q) for q in p], [uv('sward', -q[0] / 2.5, t) for q, t in zip(p, (t0, t0, t1, t1))])
    fringe(k, lambda u: (u, 0.24, crest(u, 0.24) - 0.05), us, 0.22, 0.3, foot=0.75); fringe(k, lambda u: (u, 0.62, crest(u, 0.62) - 0.05), us, 0.28, 0.8)
    return k


# ---------------------------------------------------------------- its ends
C = 0.98
CE = 0.90                                                        # (its middle, behind the bank's face)
def rxbankend(near=True):
    """For either of its two: the hump rounded off, turf all over it."""
    k = Kit(seed=8); r = random.Random(8); n, m = (18, 5) if near else (9, 2); ry = lambda q: 0.76 * (1 - q ** 3.2) ** 0.9 - 0.12 * q * q
    at = lambda a, q: (1.12 * q * math.cos(a), CE + (0.90 if math.sin(a) < 0 else 1.48) * q * math.sin(a)); T = lambda v: 0.02 + 0.96 * abs(((v / 1.25 + 1) % 2) - 1)
    pt = lambda i, j: (*at(TAU * i / n, j / m), ry(j / m))
    def up(p): return tuple(Vector((p[0] * 0.9, (p[1] - CE) * 0.9, 0.75)).normalized())
    for i in range(n):
        for j in range(m): q = [pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)]; q = q if j else [q[0], q[2], q[3]]; put(k, q, [up(p) for p in q], [turf(p[0], max(0.6, p[1])) for p in q], [uv('sward', -p[0] / 2.5, T(p[1])) for p in q])
    if near:
        shaded(k, ground=UNDER, strength=0.4, reach=0.5)
        for i in range(34): a, q = TAU * r.random(), 0.1 + 0.85 * math.sqrt(r.random()); u, v = at(a, q); tussock(k, u, v, ry(q), r, 0.55 + 0.5 * r.random(), (0, 1, 2, 0, 1, 7, 3 if i % 6 == 0 else 1, 5 if i % 6 == 3 else 0))
    else:
        for y in (0.0, 1.57): c, s = math.cos(y), math.sin(y); put(k, [(-0.9 * c, CE - 0.9 * s, 0.25), (0.9 * c, CE + 0.9 * s, 0.25), (0.9 * c, CE + 0.9 * s, 0.98), (-0.9 * c, CE - 0.9 * s, 0.98)], [(0, -0.2, 0.9)] * 4, [0.5, 0.5, 0.85, 0.85], [uv('fringe', a, t) for a, t in ((0, 1), (0.72, 1), (0.72, 0), (0, 0))], True)
    return k
def rxbankendfar(): return rxbankend(False)
def rxbankendback():
    """Round its foot, heights over the ground: the turf's ragged end, tufts; nothing towards the track."""
    k = Kit(seed=9); r = random.Random(9); n = 14; W_ = lambda a: (0.9 if math.sin(a) < 0 else 1.48)
    at = lambda a, d: ((1.12 * 0.82 + d) * math.cos(a), CE + (W_(a) * 0.82 + d) * math.sin(a)); A = [-0.75 + (math.pi + 1.5) * i / n for i in range(n + 1)]
    for a, b in zip(A, A[1:]):
        for t0, t1 in ((0, 0.4), (0.4, 1)): p = [(*at(x, (1.05 + 0.30 * math.sin(4 * x + 1)) * t), 0.13 * (1 - t) ** 3 + 0.03) for x, t in ((a, t0), (b, t0), (b, t1), (a, t1))]; put(k, p, [(0, 0, 1)] * 4, [0.95] * 4, [uv('edge', 0.62 * x, t) for x, t in ((a, t0), (b, t0), (b, t1), (a, t1))])
    for i in range(30): a = A[0] + 0.1 + (A[-1] - A[0] - 0.2) * r.random(); u, v = at(a, 0.05 + 1.5 * r.random() ** 1.4); tussock(k, u, v, 0.0, r, 0.45 + 0.4 * r.random(), (0, 1, 2, 7), 0.95, 0.9, two=False)
    return k


# ---------------------------------------------------------------- the bundle in white film
FILM = 0xe6e4df
def rxwrap(near=True):
    """Five car tyres a stack, four stacks, wound round with white film: it lies tight over each tyre, sinks in between them, creases slantwise; torn low
    down, where a black tyre looks out; earth thrown up its foot; two loose tyres on top."""
    k = Kit(seed=9); r = random.Random(9); C = 0.66; H = 1.02; n, ys = (36, 21) if near else (12, 1)
    def rad(a, y):                                               # four round stacks under a skin, five tyres high
        lobe = 0.585 + 0.06 * math.cos(4 * (a - 0.785)); tyre_ = 0.5 + 0.5 * math.cos(6.2832 * (y / (H / 5) - 0.5)); pull = 0.012 * math.sin(3 * a + y * 21) + 0.008 * math.sin(7 * a - y * 34)
        return lobe * (1 + (0.050 * tyre_ - 0.03 + pull if near else 0))
    P = lambda i, j: (lambda a, y: (rad(a, y) * math.cos(a), C + rad(a, y) * math.sin(a), y - 0.05 * (j == 0)))(6.2832 * i / n, H * j / ys)
    def nrm(i, j): a = Vector(P(i + 0.5, j)) - Vector(P(i - 0.5, j)); b = Vector(P(i, min(ys, j + 0.5))) - Vector(P(i, max(0, j - 0.5))); q = a.cross(b).normalized(); return tuple(q)
    def tone(i, j):
        a, y = 6.2832 * i / n, H * j / ys; gap = 0.5 - 0.5 * math.cos(6.2832 * (y / (H / 5) - 0.5)); s = 0.97 - (0.17 * gap if near else 0.05) + 0.06 * noise(3 * math.cos(a) + y * 6, 3 * math.sin(a) + 4, 5)
        crease = clamp(math.sin(5 * a + y * 26) * 2 - 1.3) if near else 0; c = dim(mixed(FILM, 0x77767a, 0.22 * gap if near else 0.06), s + 0.05 * crease)     # (the black shows through where it is pulled thin)
        return mixed(c, MUD, clamp(0.85 * (1 - y / (0.20 + 0.10 * noise(2 * math.cos(a), 2 * math.sin(a), 3)))) * 0.75)
    hole = lambda i, j: near and any((((i - a + n / 2) % n) - n / 2) ** 2 / w + (j - b) ** 2 / h_ < 1 for a, b, w, h_ in ((24, 6.5, 5.5, 6.0), (30, 14, 1.6, 2.2)))
    for i in range(n):
        for j in range(ys):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if hole(i + 0.5, j + 0.5): continue
            k._smooth('paint', [P(*x) for x in q], [nrm(*x) for x in q], [soft(tone(*x)) for x in q])
    rim = [P(i, ys) for i in range(n)]
    ins = lambda f, y: [(p[0] * f, C + (p[1] - C) * f, y + 0.015 * math.sin(i * 1.7)) for i, p in enumerate(rim)]
    a, b = ins(0.93, H + 0.025), ins(0.55, H - 0.01) if near else None
    for i in range(n):
        j = (i + 1) % n; k.face('paint', [rim[i], rim[j], a[j], a[i]], dim(FILM, 0.98), (rim[i][0], rim[i][1] - C, 0.7))
        if near: k.face('paint', [a[i], a[j], b[j], b[i]], dim(FILM, 0.90 + 0.07 * math.sin(i * 2.3)), UP)
    k.face('paint', b or a, dim(FILM, 0.86), UP)
    if near:
        for s, (u, v) in enumerate(((0.262, C - 0.262), (-0.262, C - 0.262))):                     # the tyres that look out of the tears
            for y in range(5): lorry(k, u, v, 0.204 * y, 0.235, 0.20, 60 + s * 5 + y, arc=(math.pi * 1.0, math.pi * 2.0), n=36, dust=0.6, sides=1)
        shaded(k, reach=0.35, strength=0.4)
        lorry(k, -0.25, 0.50, H + 0.015, 0.315, 0.205, 71, arc=(0, TAU), n=36, top=True, tilt=(0.02, 0.03), dust=0.3)
        lorry(k, 0.29, 0.86, H + 0.015, 0.300, 0.195, 74, arc=(0, TAU), n=36, top=True, tilt=(-0.05, 0.02), dust=0.25)
        for i in range(7): t = 3.5 + 2.6 * r.random() if i % 2 else 6.283 * r.random(); tussock(k, 0.66 * math.cos(t), C + 0.66 * math.sin(t), 0.0, r, 0.45 + 0.25 * r.random())
    else:
        for u, v, q in ((-0.25, 0.50, 0.31), (0.29, 0.86, 0.30)): tyre(k, u, v, H, q, 0.2, 3, 8, None, 0x47464a, top=True, tread=True)
    return k
