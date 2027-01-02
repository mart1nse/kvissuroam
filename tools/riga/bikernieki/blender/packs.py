"""The walls of tyres round the corner that Biķernieki's circuit, rallycross and drift course share (../corner.py, ../drift/plan.py), as the recordings of
2026 and the film of 2023 show them: packs of tyres bound tight in old conveyor belt, their tops open, white cloth along the face that looks to the road.
Baked with the drift course's own things by drift.py; every word on a cloth is made up (rx/banners.py).

    dmpacka, b   2.5  four by three tyres, 1.9 m deep and 1 m high, the cloth in two halves of one print
    dmpack1      1.3  one row, where the wall goes round behind itself
    dmneara, b   2.5  two rows with a sheet of light cloth hung between, 2.2 m deep
    dmlow        2.0  two tyres high, one white strap round it
    dmthina to d 2.5  a thin white wall, a red and white foot, print on it
    dmprinta, b  2.5  the rallycross's own cloth, the blue of its walls, hung before whatever wall stands there
    rxnear       2.5  the rallycross's straight wall at the apex of its first S: smooth black sheets, two rows of tyres half a tyre apart, a row of pale concrete behind, 1.5 m deep
    rxnearend    2.7  its end at the apex: no concrete, three rows of tyres in tight belt, a white sheet with a red foot bent round the corner the cars cut
    dmblock, dmblock2, dmend   the thick block at the road's narrowest place, the small one before that, the near wall's end
    rxblack      2.5  the smooth black wall at the rallycross's first corner, a big pale sign of our own in the middle of each bay
    dmmarquee    a white hall of cloth, 12 by 12 m, by the access road

A bay lies as walls.py's do, v = 0 its face, looking to -v. <name>far is the plain form."""
from rxthings import *
from rxthings import cloth, done, dress, hems, pipe, skin, slab, tint, tubes, disc
from rxwalls import uvs
from walls import tyre, stack, BLACKS, UNDER, soft, mixed, dim, noise, clamp, shaded, Kit, FRONT, BACK, UP, lru_cache

BELT, DUSTY = 0x2c2d31, 0x8a8478


def girdle(k, u0, u1, v0, v1, H, seed, pitch=0.62, r=0.17, out=0.014, near=True, ys=None, base=BELT):
    """Belt drawn round a pack: its long sides press out a little where each tyre stands, its corners are round; dusty at the foot and along the rim."""
    c, e, hu, hv = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2; r = min(r, hu * 0.9, hv * 0.9); P = []
    def side(a, b, n, nor):                                     # (from a to b along one side, n pieces)
        for i in range(n):
            t = i / n; u, v = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; s = u if nor[0] == 0 else v; q = out * (abs(math.cos(math.pi * (s - (u0 if nor[0] == 0 else v0)) / pitch)) - 1); P.append((u + nor[0] * q, v + nor[1] * q, *nor))
    def corner(x, y, a0, n):
        for i in range(n): a = a0 + math.pi / 2 * i / n; P.append((x + r * math.cos(a), y + r * math.sin(a), math.cos(a), math.sin(a)))
    nl, ns, nc = (max(2, round(2 * hu * 2 / pitch)), max(1, round(hv * 2 / pitch)), 3) if near else (1, 1, 1)
    side((c - hu + r, e - hv), (c + hu - r, e - hv), nl, (0, -1)); corner(c + hu - r, e - hv + r, -math.pi / 2, nc); side((c + hu, e - hv + r), (c + hu, e + hv - r), ns, (1, 0)); corner(c + hu - r, e + hv - r, 0, nc)
    side((c + hu - r, e + hv), (c - hu + r, e + hv), nl, (0, 1)); corner(c - hu + r, e + hv - r, math.pi / 2, nc); side((c - hu, e + hv - r), (c - hu, e - hv + r), ns, (-1, 0)); corner(c - hu + r, e - hv + r, math.pi, nc)
    ys = ys or ((UNDER, 0.14, H * 0.5, H - 0.1, H) if near else (UNDER, H)); n = len(P); d = [0.0]
    for i in range(n): a, b = P[i], P[(i + 1) % n]; d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    top = lambda i: H + (0.014 * noise(d[i] * 0.9, 5, seed) if near else 0)
    def col(i, j):
        y = ys[j]; c_ = dim(base, 1 + 0.16 * noise(d[i] * 1.3, y * 2.4, seed) + 0.14 * noise(d[i] * 0.4, y * 8, seed + 3)); return soft(mixed(c_, DUSTY, 0.46 * clamp(1 - y / 0.24) + 0.24 * clamp((y - H + 0.14) / 0.14) + 0.18 * clamp(noise(d[i] * 0.7, y * 5, seed + 9))))
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        for j in range(len(ys) - 1):
            lean = lambda y: 0.018 * (y / H) ** 2; Q = lambda p, y, t: (p[0] - p[2] * lean(y), p[1] - p[3] * lean(y), t); ya, yb = ys[j], ys[j + 1]; ta = top(i) if j == len(ys) - 2 else yb; tb = top((i + 1) % n if i + 1 < n else 0) if j == len(ys) - 2 else yb
            k._smooth('paint', [Q(a, ya, ya), Q(b, ya, ya), Q(b, yb, tb), Q(a, yb, ta)], [(a[2], a[3], 0), (b[2], b[3], 0), (b[2], b[3], 0), (a[2], a[3], 0)], [col(i, j), col(i + 1, j), col(i + 1, j + 1), col(i, j + 1)])
        if near: q = 0.02; k.face('paint', [(a[0], a[1], top(i)), (b[0], b[1], top((i + 1) % n if i + 1 < n else 0)), (b[0] - b[2] * (0.018 + q), b[1] - b[3] * (0.018 + q), top(0) - 0.004), (a[0] - a[2] * (0.018 + q), a[1] - a[3] * (0.018 + q), top(0) - 0.004)], mixed(base, DUSTY, 0.4), UP)
    return P, d


def pack(k, u0, u1, v0, v1, H, nu, nv, seed, near=True, bolts=True, r=0.17):
    """nu by nv stacks inside a girdle: only the topmost tyres are made, and the dark between them."""
    round_ = r; r = random.Random(seed); g = 0.03; pu, pv = (u1 - u0 - 2 * g) / nu, (v1 - v0 - 2 * g) / nv; R = min(pu, pv) / 2 * 0.995
    if not near:
        girdle(k, u0, u1, v0, v1, H, seed, near=False, r=round_); k.face('paint', [(u0 + 0.03, v0 + 0.03, H), (u1 - 0.03, v0 + 0.03, H), (u1 - 0.03, v1 - 0.03, H), (u0 + 0.03, v1 - 0.03, H)], 0x46464a, UP); return
    girdle(k, u0, u1, v0, v1, H, seed, pitch=pu, r=round_)
    k.face('paint', [(u0 + 0.05, v0 + 0.05, H - 0.16), (u1 - 0.05, v0 + 0.05, H - 0.16), (u1 - 0.05, v1 - 0.05, H - 0.16), (u0 + 0.05, v1 - 0.05, H - 0.16)], 0x1a1a1e, UP)
    for i in range(nu):
        for j in range(nv):
            low = 0.05 * r.random() if r.random() < 0.3 else 0.0
            tyre(k, u0 + g + pu * (i + 0.5) + 0.012 * (r.random() - 0.5), v0 + g + pv * (j + 0.5) + 0.012 * (r.random() - 0.5), H - 0.185 - low, R, 0.2, seed * 11 + i * 7 + j, 9, None, BLACKS[int(r.random() * 4)], top=True, tread=False, tilt=((r.random() - 0.5) * 0.05, (r.random() - 0.5) * 0.05))
    if bolts:                                                   # (where the belt's two ends overlap, on its back)
        u = u0 + (u1 - u0) * (0.3 + 0.4 * r.random())
        for y in (0.25, 0.5, 0.75): disc(k, 'paint', u, v0 - 0.006, H * y, 0.028, 0x9b9c9f, 5)


def faced(k, name, u0, u1, q0, q1, H, seed, y0=0.13, near=True, off=0.0):
    """Cloth along the face, q0 to q1 of a print's width, its hem laid over the belt's rim, as it shows from behind."""
    ph = seed * 1.3; U = lambda u: q0 + (q1 - q0) * (u1 - u) / (u1 - u0)
    if not near:
        k.face('rxprint', [(u0, -0.02 - off, y0), (u1, -0.02 - off, y0), (u1, -0.02 - off, H + 0.01), (u0, -0.02 - off, H + 0.01)], 0xe8e8e8, FRONT, uv=[uvs(name, U(u0), 0), uvs(name, U(u1), 0), uvs(name, U(u1), 1), uvs(name, U(u0), 1)])
        k.face('rxprint', [(u0, -0.02, H + 0.01), (u1, -0.02, H + 0.01), (u1, 0.07, H + 0.012), (u0, 0.07, H + 0.012)], 0xd8d8d8, UP, uv=[uvs(name, 0.02, 0.97)] * 4); return
    n = max(4, round((u1 - u0) * 4)); us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]; V = lambda u, t: -0.03 - off - 0.016 * math.sin(u * 3.1 + ph) * math.sin(3 * t) - 0.012 * math.sin(u * 7.3 + ph) * (1 - t) - 0.02 * clamp(1 - t * 4)
    Y0 = lambda u: y0 + 0.018 * math.sin(u * 2.3 + ph); Y1 = lambda u: H + 0.012 - 0.016 * abs(math.sin(math.pi * (u - u0) / 0.83)); P = lambda u, t: (u, V(u, t), Y0(u) + (Y1(u) - Y0(u)) * t)
    for i in range(n):
        for j in range(3):
            a, b, s, t = us[i], us[i + 1], j / 3, (j + 1) / 3; g = round(255 * min(1, 0.9 + 0.07 * math.sin(a * 3.1 + ph + 1.2) - (0.07 if j == 0 else 0)))
            k.face('rxprint', [P(a, s), P(b, s), P(b, t), P(a, t)], g << 16 | g << 8 | g, (0, -1, 0), uv=[uvs(name, U(a), s), uvs(name, U(b), s), uvs(name, U(b), t), uvs(name, U(a), t)])
        a, b = us[i], us[i + 1]; k.face('rxprint', [(a, V(a, 1), Y1(a)), (b, V(b, 1), Y1(b)), (b, 0.075, H + 0.022), (a, 0.075, H + 0.022)], 0xdedede, UP, uv=[uvs(name, 0.02, 0.97)] * 4)
    for i in range(3): u = u0 + 0.12 + (u1 - u0 - 0.24) * i / 2; disc(k, 'paint', u, V(u, 0.95) - 0.01, Y1(u) - 0.05, 0.022, 0xb6b5b4, 5)


def bay(make, reach=0.6, strength=0.5):
    """A unit and its plain form."""
    @lru_cache(None)
    def near(): k = Kit(seed=7); make(k, True); return dress(shaded(k, ground=0, reach=reach, strength=strength))
    def far(): k = Kit(); make(k, False); return k
    return near, far


def _pack(q0, q1, seed):
    def make(k, near): pack(k, -1.245, 1.245, 0.0, 1.9, 1.0, 4, 3, seed, near); faced(k, 'white', -1.25, 1.25, q0, q1, 1.0, seed, near=near)
    return make
def _one(k, near): pack(k, -0.645, 0.645, 0.0, 0.66, 1.0, 2, 1, 61, near)
def _near(q0, q1, seed):
    def make(k, near):
        pack(k, -1.245, 1.245, 0.0, 0.67, 0.88, 4, 1, seed, near); pack(k, -1.245, 1.245, 1.5, 2.17, 0.88, 4, 1, seed + 5, near); n = 6 if near else 1                # (the cloth between hangs from rim to rim)
        for i in range(n):
            for j in range(4 if near else 1):
                m = 4 if near else 1; S = lambda a, b: (-1.25 + 2.5 * a, 0.6 + 0.97 * b, 0.9 - (0.13 + 0.03 * math.sin(a * 9 + seed)) * math.sin(math.pi * b) * (1 if near else 0)); k.face('paint', [S(i / n, j / m), S((i + 1) / n, j / m), S((i + 1) / n, (j + 1) / m), S(i / n, (j + 1) / m)], mixed(0xd9d6cc, 0x9a958a, 0.25 * math.sin(math.pi * (j + 0.5) / m) + 0.1 * noise(i * 0.7, j, seed)), UP)
        faced(k, 'white', -1.25, 1.25, q0, q1, 0.88, seed, near=near)
    return make
def _low(k, near):
    pack(k, -0.995, 0.995, 0.0, 0.66, 0.42, 3, 1, 83, near, bolts=False)
    if near: girdle(k, -1.0, 1.0, -0.006, 0.666, 0.27, 84, pitch=0.64, ys=(0.2, 0.27), base=0xe4e1d8)
def _thin(name, q0, q1, seed):
    def make(k, near):
        k.box('paint', -1.25, 1.25, 0.03, 0.16, UNDER, 0.9, 0xd9d6cd, skip='b'); n = 5 if near else 1
        for i in range(5): a = -1.25 + 0.5 * i; k.box('paint', a, a + 0.5, 0.0, 0.19, UNDER, 0.11, 0xb8392f if i % 2 == 0 else 0xe4e1d8, skip='b')
        faced(k, name, -1.24, 1.24, q0, q1, 0.9, seed, near=near, off=-0.03)
    return make
def _print(name, q0, q1, seed):
    def make(k, near): faced(k, name, -1.25, 1.25, q0, q1, 0.95, seed, near=near, off=0.045)
    return make
def board(k, u0, u1, v0, v1, y0, y1, col=0xe6e3da): k.box('paint', u0, u1, v0, v1, y0, y1, col, skip='')
def _block(k, near):
    pack(k, -3.13, 0.0, 0.0, 2.48, 1.0, 5, 4, 131, near); pack(k, 0.02, 3.13, 0.0, 2.48, 1.0, 5, 4, 137, near)
    faced(k, 'white', -3.1, -0.02, 0.5, 1.0, 1.0, 5, near=near); faced(k, 'white', 0.02, 3.1, 0.0, 0.5, 1.0, 6, near=near)
    for s in (-1, 1): a, b = sorted((s * 3.14, s * 3.18)); board(k, a, b, -0.05, 1.5, 0.05, 1.06); board(k, a if s < 0 else b - 0.5, a + 0.5 if s < 0 else b, -0.06, -0.035, 0.05, 1.06)
def _block2(k, near): pack(k, -1.29, 1.29, 0.0, 1.28, 1.0, 4, 2, 149, near)
class Turned:
    """A kit whose faces land elsewhere: (u, v) goes to `to`, a turn on the level, so that what is made for a wall's face hangs on its back or round its end."""
    def __init__(self, k, to): self.k, self.to = k, to
    def face(self, part, pts, col, out, **q): o = self.to(0.0, 0.0); a = self.to(out[0], out[1]); self.k.face(part, [(*self.to(u, v), y) for u, v, y in pts], col, (a[0] - o[0], a[1] - o[1], out[2]), **q)
BARE = (0.905, 0.99)                                                # (where the white print has no word on it: a plain sheet, dusty at its foot)
def sheets(k, near, h, back):
    n = 5 if near else 1                                        # (smooth sheets on a frame, a hair's joint between two, road dust at the foot)
    for i in range(n):
        a, b = -1.25 + 2.5 * i / n, -1.25 + 2.5 * (i + 1) / n
        for y0, y1, q in ((UNDER, 0.12, 0.3), (0.12, 0.34, 0.12), (0.34, h, 0.0)) if near else ((UNDER, h, 0.05),): k.face('paint', [(a, 0.0, y0), (b, 0.0, y0), (b, 0.0, y1), (a, 0.0, y1)], mixed(0x2c2c33, DUSTY, q * (1 + 0.3 * noise(i * 0.9, y0 * 3, 5))), FRONT)
    k.box('paint', -1.25, 1.25, 0.0, back, UNDER, h, 0x303037, skip='bf')
    if near: k.box('paint', -1.25, -1.242, -0.006, 0.0, 0.03, h, 0x131316, skip='b')
def _sign(k, near, v=-0.012, y=0.52, r=0.33, col=0xf4f2ee):
    """A round sign as shapes, so it is sharp from any distance: a ring, RX across it, a low sun's bars over and under that."""
    turn = lambda p: sum(a * d - c * b for (a, b), (c, d) in zip(p, p[1:] + p[:1]))
    f = lambda pts: k.face('paint', [(a, v, y + 1.2 * b) for a, b in (lambda p: p if turn(p) > 0 else p[::-1])([(-1.2 * a, b) for a, b in pts])], col, FRONT)          # (read from +u to -u)
    n = 28 if near else 14
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; f([(r * math.cos(a), r * math.sin(a)), (r * math.cos(b), r * math.sin(b)), ((r - 0.045) * math.cos(b), (r - 0.045) * math.sin(b)), ((r - 0.045) * math.cos(a), (r - 0.045) * math.sin(a))])
    for h, t in ((0.145, 0.032), (0.198, 0.024), (0.242, 0.016)):
        for s in (-1, 1): w = math.sqrt((r - 0.075) ** 2 - h ** 2); f([(-w, s * h - t / 2), (w, s * h - t / 2), (w, s * h + t / 2), (-w, s * h + t / 2)])
    L = lambda pts: f([(a + 0.16 * b, b) for a, b in pts]); H = 0.105                                         # (the letters lean a little)
    L([(-0.235, -H), (-0.175, -H), (-0.175, H), (-0.235, H)]); L([(-0.175, H - 0.05), (-0.06, H - 0.05), (-0.085, H), (-0.175, H)]); L([(-0.175, -0.03), (-0.085, -0.03), (-0.06, 0.02), (-0.175, 0.02)]); L([(-0.06, 0.02), (-0.03, 0.03), (-0.03, H - 0.015), (-0.06, H - 0.05)])
    L([(-0.06, H - 0.05), (-0.03, H - 0.015), (-0.055, H), (-0.085, H)]); L([(-0.135, -0.03), (-0.075, -0.03), (-0.02, -H), (-0.085, -H)])
    L([(0.0, -H), (0.07, -H), (0.235, H), (0.165, H)]); L([(0.0, H), (0.07, H), (0.235, -H), (0.165, -H)])
def _black(k, near):
    sheets(k, near, 1.0, 0.16)
    _sign(k, near)
def _straight(k, near):
    H = 0.95; sheets(k, near, H - 0.02, 0.03); k.box('concrete', -1.243, 1.243, 1.17, 1.5, UNDER, H + 0.02, 0xb7b4ab, skip='b')
    k.face('paint', [(-1.25, 0.03, 0), (-1.25, 1.17, 0), (-1.25, 1.17, H - 0.05), (-1.25, 0.03, H - 0.05)], 0x232327, (-1, 0, 0))               # (its open end)
    k.face('paint', [(-1.25, 0.03, H - (0.16 if near else 0.01)), (1.25, 0.03, H - (0.16 if near else 0.01)), (1.25, 1.17, H - (0.16 if near else 0.01)), (-1.25, 1.17, H - (0.16 if near else 0.01))], 0x1a1a1e if near else 0x46464a, UP)
    if not near: return
    r = random.Random(71)
    for row in range(2):
        for i in range(4):
            low = 0.05 * r.random() if r.random() < 0.3 else 0.0; u = -1.25 + 0.625 * (i + (0.5 if row == 0 else 0.0))
            tyre(k, u + 0.012 * (r.random() - 0.5), 0.345 + 0.54 * row, H - 0.185 - low, 0.308, 0.2, 710 + row * 7 + i, 9, None, BLACKS[int(r.random() * 4)], top=True, tread=False, tilt=((r.random() - 0.5) * 0.05, (r.random() - 0.5) * 0.05))
def _edging(k, near, u, v, r, along, back):
    """The white sheet bent round the corner the cars cut (at u, v; round by r): so far along the face, so far across the end, under the tyres' rim; a red foot, a thin dark blue hem on the face."""
    P = [(u - r - along, v, 0, -1), (u - r - along + 0.045, v, 0, -1), (u - r - along / 2, v, 0, -1)]; n = 7 if near else 3
    P += [(u - r + r * math.sin(a), v + r - r * math.cos(a), math.sin(a), -math.cos(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))] + [(u, v + r + back * 0.5, 1, 0), (u, v + r + back, 1, 0)]
    crease = lambda i, y: 0.006 * math.sin(i * 2.1 + y * 7) if near and 1 < i < len(P) - 1 else 0.0
    Q = lambda i, y, off=0.022: (P[i][0] + P[i][2] * (off + crease(i, y)), P[i][1] + P[i][3] * (off + crease(i, y)), y)
    ys = (UNDER, 0.075, 0.19, 0.44, 0.7, 0.915) if near else (UNDER, 0.19, 0.915)
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; N = [(a[2], a[3], 0), (b[2], b[3], 0), (b[2], b[3], 0), (a[2], a[3], 0)]
        for y0, y1 in zip(ys, ys[1:]):
            red = y1 <= 0.19; col = lambda q, y: soft(mixed(0x1c2450 if i == 0 else 0xb8392f if red else 0xe9e7e0, DUSTY, clamp(0.34 * (1 - y / 0.3) + 0.1 * noise(q * 0.8, y * 4, 31)) if near else 0.05))
            k._smooth('paint', [Q(i, y0), Q(i + 1, y0), Q(i + 1, y1), Q(i, y1)], N, [col(i, y0), col(i + 1, y0), col(i + 1, y1), col(i, y1)])
        if near: k.face('paint', [Q(i, 0.915), Q(i + 1, 0.915), Q(i + 1, 0.915, -0.02), Q(i, 0.915, -0.02)], 0xdad8d1, UP)       # (its upper edge)
    if near:
        for i, o in ((0, (-1, 0, 0)), (len(P) - 1, (0, 1, 0))): k.face('paint', [Q(i, UNDER), Q(i, 0.915), Q(i, 0.915, -0.02), Q(i, UNDER, -0.02)], 0x8f8d88, o)
def _apex(k, near):
    pack(k, -1.345, 1.33, 0.0, 1.95, 0.95, 4, 3, 173, near, bolts=False, r=0.3)
    _edging(k, near, 1.33, 0.0, 0.3, 0.52, 0.62)
def _end(k, near):
    pack(k, -1.15, 0.5, 0.0, 0.74, 0.95, 3, 1, 157, near); faced(k, 'white', -1.14, 0.5, *BARE, 0.95, 9, near=near, y0=0.06)
    faced(Turned(k, lambda u, v: (v - 1.15, -u)), 'white', -0.74, 0.0, *BARE, 0.95, 4, near=near, y0=0.06)          # (round onto the side a driver comes along)
    if near: stack(k, 0.83, 0.36, 163, 5, r=0.315, h=0.195, n=10, cols=BLACKS, slew=0.03)
    else: k.box('paint', 0.52, 1.14, 0.05, 0.68, UNDER, 0.95, 0x37383d, skip='b')


def dmmarquee(near=True):
    """A white hall of cloth over an aluminium frame, 12 by 12 m, its open gable to the road: three bays, the long walls with windows of clear sheet."""
    k = Kit(); S, E, R, D = 6.0, 2.7, 4.5, 4.0; ALU, W = 0xd3d5d4, 0xeeece5; white = tint('weave', W); m = 6 if near else 1
    roof = lambda a: (S + 0.06) * (1 - a)
    for b in range(3):
        for s in (-1, 1):
            P = lambda a, t, dy=0.0, b=b, s=s: (s * roof(a), D * (b + t), E + (R - E) * a - (0.07 * math.sin(math.pi * t) * math.sin(math.pi * a) if near else 0) + dy)
            skin(k, P, m, 4 if near else 1, (s * 0.3, 0, 1), lambda a, t, b=b: row('weave', a * 3, 0.05 + 0.9 * t), white)
            if near: skin(k, lambda a, t, P=P: P(a, t, -0.07), 3, 2, (-s * 0.3, 0, -1), lambda a, t: row('weave', a * 3, 0.05 + 0.9 * t), tuple(c * 0.66 for c in white))
            if b == 0: continue                                  # (its first bay is open at the sides too)
            V = lambda a, t, b=b, s=s: (s * (S + 0.03 + (0.02 * math.sin(a * 19 + b) * (1 - t) if near else 0)), D * (b + a), 0.02 + (E - 0.02) * t); skin(k, V, 8 if near else 1, 2 if near else 1, (s, 0, 0), lambda a, t: row('weave', a * 2, 0.05 + 0.9 * t), tuple(c * 0.95 for c in white))
            if near:
                skin(k, lambda a, t, V=V: (V(a, t)[0] - s * 0.03, *V(a, t)[1:]), 2, 1, (-s, 0, 0), lambda a, t: row('weave', a * 2, 0.05 + 0.9 * t), tuple(c * 0.6 for c in white))
                for q in (0.19, 0.5, 0.81):                       # (an arched window: its sheet grey as the sky behind)
                    c, w = D * (b + q), 0.42; ring = [(c - w, 1.0), (c + w, 1.0), *[(c + w * math.cos(math.pi * i / 6), 1.75 + w * math.sin(math.pi * i / 6)) for i in range(7)]]; x = s * (S + 0.058); mid = (x, c, 1.5)
                    for i in range(len(ring)): a_, b_ = ring[i], ring[(i + 1) % len(ring)]; k.face('paint', [mid, (x, *a_), (x, *b_)], 0x8d949c, (s, 0, 0))
    for v, o in ((0.0, -1), (3 * D, 1)):                          # the two gables, the far one shut
        for s in (-1, 1): k.face('paint', [(0, v + o * 0.05, E - 0.02), (s * (S + 0.06), v + o * 0.05, E - 0.02), (0, v + o * 0.05, R)], W, (0, o, 0)); k.face('paint', [(0, v + o * 0.045, E - 0.02), (s * (S + 0.06), v + o * 0.045, E - 0.02), (0, v + o * 0.045, R)], 0xa5a39d, (0, -o, 0))
    skin(k, lambda a, t: (S - 2 * S * a, 3 * D + 0.03, 0.02 + (E - 0.02) * t), 6 if near else 1, 1, (0, 1, 0), lambda a, t: row('weave', a * 6, 0.05 + 0.9 * t), white); k.face('paint', [(-S, 3 * D, 0), (S, 3 * D, 0), (S, 3 * D, E), (-S, 3 * D, E)], 0x8f8d88, (0, -1, 0))
    for i in range(4):
        v = D * i
        for s in (-1, 1):
            if not near: k.box('paint', s * S - 0.05, s * S + 0.05, v - 0.05, v + 0.05, 0, E, ALU, skip='bt'); continue
            slab(k, 'zinc', s * S - 0.05, s * S + 0.05, v - 0.035, v + 0.035, 0.02, E, ALU, skip='b'); k.bar('paint', (s * (S - 0.02), v, E - 0.06), (0, v, R - 0.08), 0.06, 0.1, ALU); k.box('paint', s * S - 0.14, s * S + 0.14, v - 0.12, v + 0.12, 0, 0.025, 0x8b8d90, skip='b')
            if i in (0, 3): pipe(k, [(s * (S + 0.06), v, E - 0.1), (s * (S + 1.0), v + (-0.5 if i == 0 else 0.5), 0.0)], 0.012, 0xd8cfae, 'weave', 4); k.box('paint', s * (S + 1.0) - 0.02, s * (S + 1.0) + 0.02, v + (-0.52 if i == 0 else 0.48), v + (-0.48 if i == 0 else 0.52), 0, 0.14, 0x77706a, skip='b')
        if near: k.bar('paint', (-S, v, E - 0.03), (S, v, E - 0.03), 0.03, 0.05, dim(ALU, 0.9))
    if near:
        for u, v in ((-3.2, 5.0), (0.2, 6.2), (3.1, 4.6)): slab(k, 'plastic', u - 0.9, u + 0.9, v - 0.38, v + 0.38, 0.71, 0.745, 0xe4e1d8, skip=''); [tubes(k, [((u + q, v - 0.3, 0), (u + q, v + 0.3, 0.71)), ((u + q, v + 0.3, 0), (u + q, v - 0.3, 0.71))], 0.013, 0x8b8d90, True) for q in (-0.75, 0.75)]
    return done(k, near, 1.2, 0.5)


UNITS = {'dmmarquee': dmmarquee, 'dmmarqueefar': lambda: dmmarquee(False)}
for name, make in (('dmpacka', _pack(0.5, 1.0, 21)), ('dmpackb', _pack(0.0, 0.5, 34)), ('dmpack1', _one), ('dmneara', _near(0.5, 1.0, 41)), ('dmnearb', _near(0.0, 0.5, 52)), ('dmlow', _low),
                   ('dmthina', _thin('white', 0.5, 1.0, 3)), ('dmthinb', _thin('white', 0.0, 0.5, 4)), ('dmthinc', _thin('coral', 0.5, 1.0, 11)), ('dmthind', _thin('coral', 0.0, 0.5, 12)), ('dmprinta', _print('blue', 0.5, 1.0, 2)), ('dmprintb', _print('blue', 0.0, 0.5, 8)),
                   ('rxnear', _straight), ('rxnearend', _apex), ('rxblack', _black),
                   ('dmblock', _block), ('dmblock2', _block2), ('dmend', _end)):
    UNITS[name], UNITS[name + 'far'] = bay(make)
