"""The walls of Biķernieki's rallycross track, bay by bay (Martin, 27 Dec 2026: "go frame by frame in the videos and build everythign with high
detail in blender"), read off his three recordings and street photographs of 2024 to 2026:

    /path/to/python-with-bpy tools/riga/bikernieki/blender/rxwalls.py [names]        -> public/data/riga/bake/bikrxwalls.bin

    rxpink .. rxnight    5.0   a row of eight stacks of tyres with a printed cloth drawn along its face (rx/banners.py has the eight)
    rxblocks             2.5   the low concrete blocks between the main lane and the other one, white to the road, tyres lying along their top
    rxbluewall           4.0   smooth concrete panels, 0.95 m, a printed cloth over most of the face
    rxboard1, 2          5.0   two cloths one over the other on a frame of tubes, 2.3 m: outside the turn into the wood
    rxscreen             4.0   dark mesh on tall posts, 3 m: along the jump, so nobody walks there
    rxwater1, 2          2.0   barriers of white and of red plastic filled with water
    rxbank               5.0   big tyres off trucks, two high and set in the bank, grass and weeds on top of them
    rxrail               3.0   three steel beams one over the other, a printed cloth tied over them

A bay lies as walls.py's do: u along it, its driver's face at v = 0, its foot 5 cm in the ground. <name>far is the plain form."""
from walls import *
from walls import BLACKS, tyres_row
from fences import cables, net, rail3, rail3far, rod
sys.path.insert(0, os.path.join(HERE, '..', 'rx'))
from banners import CELLS, H as PH, W as PW
import parts
parts.GRAIN['rxprint'] = parts.GRAIN['rxprintlit'] = 1.0                                    # (its places in the picture are 0 to 1)

CLOTHS = ('pink', 'yellow', 'blue', 'violet', 'white', 'teal', 'coral', 'night')


def uvs(name, q, r):
    """Where a place on a cloth lies in the picture: q from its left end as one reads it, r from its foot."""
    x0, y0, x1, y1 = CELLS[name]; return ((x0 + 1 + q * (x1 - x0 - 2)) / PW, 1 - (y1 - 1 - r * (y1 - y0 - 2)) / PH)


def cloth(k, name, u0, u1, V, Y0, Y1, nu=10, ny=3, tone=None):
    """A printed cloth from u0 to u1, V(u, t) where its face is and Y0(u), Y1(u) its foot and hem: read from +u to -u, as a driver sees it."""
    us = [u0 + (u1 - u0) * i / nu for i in range(nu + 1)]; P = lambda u, t: (u, V(u, t), Y0(u) + (Y1(u) - Y0(u)) * t)
    def nrm(u, t):
        d = 0.04; a, b, c, e = P(u - d, t), P(u + d, t), P(u, max(0, t - 0.06)), P(u, min(1, t + 0.06)); n = Vector(b).__sub__(Vector(a)).cross(Vector(e) - Vector(c)).normalized()
        return tuple(n if n[1] < 0 else -n)
    for i in range(nu):
        for j in range(ny):
            q = [(us[i], j / ny), (us[i + 1], j / ny), (us[i + 1], (j + 1) / ny), (us[i], (j + 1) / ny)]
            n = nrm((us[i] + us[i + 1]) / 2, (j + 0.5) / ny); g = tone(*q[0]) if tone else 0.86 + 0.16 * clamp(-n[1] + 0.35 * n[2] + 0.12 * n[0])
            g = round(255 * min(1, g)); k.face('rxprint', [P(*x) for x in q], (g << 16) | (g << 8) | g, (0, -1, 0), uv=[uvs(name, (u1 - u) / (u1 - u0), t) for u, t in q])


def hems(k, u0, u1, V, Y1, n=5):
    for i in range(n):
        u = u0 + 0.1 + (u1 - u0 - 0.2) * i / (n - 1); y = Y1(u) - 0.05; disc(k, 'paint', u, V(u, 0.95) - 0.012, y, 0.024, 0xb6b5b4, 5)


def printed(name, seed):
    def make():
        k = Kit(seed=seed); r = random.Random(seed); L, n = 5.0, 8; p = L / n
        for i in range(n):                                       # (behind the cloth only the top tyres are seen, and one more lies crooked on some)
            u = -L / 2 + p * (i + 0.5); y = 0.80 + 0.03 * r.random(); tyre(k, u + 0.04 * (r.random() - 0.5), 0.34, y, 0.31, 0.215, seed + i, 9, None, BLACKS[i % 4], top=True, tilt=((r.random() - 0.5) * 0.06,) * 2)
            if r.random() < 0.2: tyre(k, u + 0.06, 0.38, y + 0.205, 0.30, 0.2, seed + 40 + i, 9, None, BLACKS[(i + 1) % 4], top=True, tilt=(0.05, -0.03))
        k.face('paint', [(-L / 2, 0.1, 0.80), (L / 2, 0.1, 0.80), (L / 2, 0.64, 0.80), (-L / 2, 0.64, 0.80)], 0x1a1a1e, UP)
        for y0, y1 in ((UNDER, 0.4), (0.4, 0.92)): k.face('paint', [(-L / 2, 0.64, y0), (L / 2, 0.64, y0), (L / 2, 0.64, y1), (-L / 2, 0.64, y1)], 0x3c3c41, BACK)
        for i in range(n):                                       # (the stacks' own backs, round, before that dark)
            u = -L / 2 + p * (i + 0.5)
            for a, b in ((0.18, 0.5), (0.5, 0.82)):
                q = [(u + 0.3 * math.cos(math.pi * t), 0.36 + 0.3 * math.sin(math.pi * t)) for t in (a, b)]
                k.face('paint', [(*q[0], UNDER), (*q[1], UNDER), (*q[1], 0.86), (*q[0], 0.86)], BLACKS[i % 4], (math.cos(math.pi * (a + b) / 2), math.sin(math.pi * (a + b) / 2), 0))
        ph = r.random() * 6
        V = lambda u, t: -0.035 + 0.05 * abs(math.cos(math.pi * (u + L / 2) / p)) * (0.5 + 0.5 * t) + 0.014 * math.sin(u * 2.1 + ph) * math.sin(3 * t) - 0.03 * clamp(1 - t * 3)
        Y0 = lambda u: 0.05 + 0.03 * math.sin(u * 1.3 + ph); Y1 = lambda u: 0.97 - 0.025 * abs(math.sin(math.pi * u / 1.25)) + 0.01 * math.sin(u * 3 + ph)
        shaded(k, ground=0, strength=0.5, reach=0.6)
        k.face('paint', [(-L / 2, 0.03, UNDER), (L / 2, 0.03, UNDER), (L / 2, 0.03, 0.93), (-L / 2, 0.03, 0.93)], 0x26262b, FRONT)
        cloth(k, name, -L / 2 + 0.03, L / 2 - 0.03, V, Y0, Y1, nu=16)
        k.face('rxprint', [(-L / 2 + 0.03, -0.02, 0.955), (L / 2 - 0.03, -0.02, 0.955), (L / 2 - 0.03, 0.06, 0.965), (-L / 2 + 0.03, 0.06, 0.965)], 0xd8d8d8, UP, uv=[uvs(name, 0.02, 0.97)] * 4)
        hems(k, -L / 2, L / 2, V, Y1)
        return k
    make.__name__ = 'rx' + name; return make


def printedfar(name):
    def make():
        k = Kit(); L = 5.0; cloth(k, name, -L / 2 + 0.03, L / 2 - 0.03, lambda u, t: -0.02 + 0.03 * t, lambda u: 0.03, lambda u: 0.96, nu=1, ny=1, tone=lambda *q: 0.94)
        k.face('paint', [(-L / 2, 0.0, 0.94), (L / 2, 0.0, 0.94), (L / 2, 0.62, 0.99), (-L / 2, 0.62, 0.99)], 0x4c4c52, UP); k.face('paint', [(-L / 2, 0.64, UNDER), (L / 2, 0.64, UNDER), (L / 2, 0.64, 0.98), (-L / 2, 0.64, 0.98)], 0x3f3f45, BACK)
        return k
    make.__name__ = f'rx{name}far'; return make


# ---------------------------------------------------------------- concrete
@lru_cache(None)
def rxblocks():
    k = block(2.5, 0.60, 0.44, 301, 0xe9e7e0, lean=0.03, gap=0.016, foot=(0x8f8571, 0.24, 0.55), drips=3, dripw=0.06, drip=0xaaa392, chips=2, chip=0.05, slots=FORK(0.62), scuffs=rubber(17, -1.1, 0.9, 0.22, 0.46, 6, 0.45))
    r = random.Random(301)
    for i in range(4):
        u = -0.94 + 0.625 * i; tyre(k, u, 0.25 + 0.03 * r.random(), 0.595, 0.305, 0.205, 301 + i, 10, None, BLACKS[i % 4], top=True, tilt=((r.random() - 0.5) * 0.05, 0.02))
    return shaded(k, ground=UNDER)
def rxblocksfar():
    k = Kit(); k.box('concrete', -1.24, 1.24, 0, 0.44, UNDER, 0.6, 0xd8d4ca, skip='bew'); k.box('paint', -1.24, 1.24, 0.0, 0.52, 0.6, 0.79, 0x45454b, skip='bew'); return k


def rxbluewall():
    k = shaded(panel(4.0, 0.95, 311, 0xc0beb7, drips=4, scuffs=rubber(19, -1.7, 1.4, 0.10, 0.24, 5, 0.5)), ground=UNDER); r = 0.9
    V = lambda u, t: -0.03 - 0.012 * math.sin(u * 3.1) * math.sin(3 * t); Y1 = lambda u: 0.90 - 0.02 * abs(math.sin(math.pi * u / 1.2))
    cloth(k, 'blue', -1.95, 1.95, V, lambda u: 0.22, Y1, nu=9, ny=2); hems(k, -1.95, 1.95, V, Y1, 4); return k
def rxbluewallfar():
    k = panelfar(); cloth(k, 'blue', -1.95, 1.95, lambda u, t: -0.03, lambda u: 0.22, lambda u: 0.89, nu=1, ny=1, tone=lambda *q: 0.94); return k


# ---------------------------------------------------------------- boards, mesh, plastic
def board(a, b, seed):
    k = Kit(seed=seed); L = 5.0; e = L / 2; T = 0xb4b9be
    for u in (-e, -e / 3, e / 3): rod(k, 'paint', [(u, 0.06, -0.1), (u, 0.06, 2.34)], 0.024, [T] * 2, n=6, caps='z'); rod(k, 'paint', [(u, 0.06, 1.7), (u, 1.05, 0.0)], 0.02, [T] * 2, n=5)
    for y in (0.16, 1.2, 2.26): rod(k, 'paint', [(-e, 0.09, y), (e, 0.09, y)], 0.021, [T] * 2, n=5)
    for u in (-e, -e / 3, e / 3): k.box('concrete', u - 0.18, u + 0.18, 0.88, 1.22, -0.05, 0.16, 0xa7a49b)
    shaded(k, strength=0.4)
    for n, y0, y1 in ((a, 0.2, 1.16), (b, 1.24, 2.22)):
        V = lambda u, t, y0=y0: 0.02 - 0.035 * math.sin(math.pi * t) * (0.6 + 0.4 * math.sin(u * 1.9 + y0 * 5)); cloth(k, n, -e + 0.04, e - 0.04, V, lambda u: y0, lambda u: y1 - 0.02 * abs(math.sin(math.pi * u / 0.9)), nu=12)
        for q0, q1, w in ((-e + 0.04, e - 0.04, 0.035),): k.face('paint', [(q0, w, y0), (q1, w, y0), (q1, w, y1), (q0, w, y1)], 0x97959c, BACK)      # (its unprinted back)
    return k
def rxboard1(): return board('white', 'pink', 321)
def rxboard2(): return board('coral', 'violet', 331)
def boardfar(a, b):
    k = Kit(); e = 2.5
    for n, y0, y1 in ((a, 0.2, 1.16), (b, 1.24, 2.22)): cloth(k, n, -e + 0.04, e - 0.04, lambda u, t: 0.0, lambda u: y0, lambda u: y1, nu=1, ny=1, tone=lambda *q: 0.93); k.face('paint', [(-e, 0.04, y0), (e, 0.04, y0), (e, 0.04, y1), (-e, 0.04, y1)], 0x97959c, BACK)
    for u in (-e, 0): k.box('paint', u - 0.03, u + 0.03, 0.03, 0.08, 0, 2.3, 0x9a9fa5, skip='btew')
    return k
def rxboard1far(): return boardfar('white', 'pink')
def rxboard2far(): return boardfar('coral', 'violet')


def rxscreen():
    k = Kit(); e = 2.0; H = 3.0; P = 0x6b706c
    for u in (-e, 0): k.box('paint', u - 0.04, u + 0.04, 0.0, 0.08, -0.1, H + 0.05, P); rod(k, 'paint', [(u, 0.08, 2.1), (u, 1.25, 0.0)], 0.025, [P] * 2, n=5)
    for y in (0.12, 1.55, H - 0.02): rod(k, 'paint', [(-e, 0.03, y), (e, 0.03, y)], 0.018, [P] * 2, n=5)
    shaded(k, strength=0.4); n = 8; r = random.Random(5)
    for i in range(n):                                           # (woven cloth, dark green grey, hung loose: lighter where it bellies out)
        a, b = -e + 2 * e * i / n, -e + 2 * e * (i + 1) / n; w = lambda u, y: -0.02 - 0.06 * math.sin(math.pi * clamp((y - 0.1) / 1.45)) * abs(math.sin(math.pi * (u + e) / 2)) if y < 1.55 else -0.02 - 0.05 * math.sin(math.pi * clamp((y - 1.55) / 1.45)) * abs(math.sin(math.pi * (u + e) / 2))
        ys = (0.08, 0.8, 1.55, 2.3, H)
        for y0, y1 in zip(ys, ys[1:]):
            c = lambda u, v, y: mixed(0x4d5650, 0x6b7669, clamp(0.35 + 6 * -v + 0.2 * noise(u, y * 2, 3)) if y > 0.5 else 0.1)
            for o in (FRONT, BACK): k.face('paint', [(a, w(a, y0) + (0.012 if o is BACK else 0), y0), (b, w(b, y0) + (0.012 if o is BACK else 0), y0), (b, w(b, y1) + (0.012 if o is BACK else 0), y1), (a, w(a, y1) + (0.012 if o is BACK else 0), y1)], c, o)
    return k
def rxscreenfar():
    k = Kit()
    for v, o in ((0, FRONT), (0.03, BACK)): k.face('paint', [(-2, v, 0.08), (2, v, 0.08), (2, v, 3.0), (-2, v, 3.0)], lambda u, w, y: 0x4f5852 if y < 1 else 0x5d6860, o)
    for u in (-2, 0): k.box('paint', u - 0.04, u + 0.04, -0.03, 0.06, 0, 3.05, 0x6b706c, skip='btew')
    return k


def water(col, seed):
    k = Kit(seed=seed); L = 2.0; e = L / 2 - 0.012; foot = 0x8d8371; half_ = [(0.0, UNDER), (0.0, 0.17), (0.05, 0.21), (0.145, 0.52), (0.165, 0.80), (0.185, 0.835)]; D = 0.5
    tint = lambda u, v, y: mixed(dim(col, 0.93 + 0.09 * noise(u * 2, y * 5, seed)), foot, 0.6 * clamp(1 - y / 0.28) + 0.14 * clamp(noise(u * 1.4, y * 9, seed + 4)))
    for s in (0, 1):
        V = lambda v: v if not s else D - v
        for (v0, y0), (v1, y1) in zip(half_, half_[1:]):
            n = (0, -(y1 - y0) * (1 - 2 * s), v1 - v0 + 1e-3)
            for a, b in ((-e, -0.34), (-0.34, 0.34), (0.34, e)): k.face('paint', [(a, V(v0), y0), (b, V(v0), y0), (b, V(v1), y1), (a, V(v1), y1)], tint, n)
    k.face('paint', [(-e, 0.185, 0.835), (e, 0.185, 0.835), (e, 0.315, 0.835), (-e, 0.315, 0.835)], tint, UP)
    for s in (-1, 1): k.face('paint', [(s * e, v, y) for v, y in ((0, UNDER), (0, 0.17), (0.145, 0.52), (0.185, 0.835))] , tint, (s, 0, 0)); k.face('paint', [(s * e, v, y) for v, y in ((0, UNDER), (0.185, 0.835), (0.315, 0.835), (0.5, UNDER))], tint, (s, 0, 0)); k.face('paint', [(s * e, v, y) for v, y in ((0.5, UNDER), (0.5, 0.17), (0.355, 0.52), (0.315, 0.835))], tint, (s, 0, 0))
    for u in (-0.5, 0.5):                                        # the two pressed-in panels, the forklift's slots and the filling caps
        for a, b, y0, y1, c, o in ((-0.24, 0.24, 0.27, 0.62, 0.80, 0.004), (-0.17, 0.17, 0.02, 0.12, 0.35, 0.004)):
            v = lambda y: (0.05 + (y - 0.21) * 0.306 if y > 0.2 else 0.0) - o; k.face('paint', [(u + a, v(y0), y0), (u + b, v(y0), y0), (u + b, v(y1), y1), (u + a, v(y1), y1)], lambda q, w, y: dim(tint(q, w, y), c), FRONT)
        k.lathe('paint', u, 0.25, [(0.045, 0.835), (0.045, 0.86), (0.03, 0.865)], dim(col, 0.7), 7)
    return shaded(k, ground=UNDER, strength=0.55)
def rxwater1(): return water(0xefeeea, 341)
def rxwater2(): return water(0xc7574f, 343)
def waterfar(col):
    k = Kit(); prof = [(0.0, UNDER), (0.02, 0.19), (0.145, 0.52), (0.185, 0.835)]
    for s in (0, 1):
        V = lambda v: v if not s else 0.5 - v
        for (v0, y0), (v1, y1) in zip(prof, prof[1:]): k.face('paint', [(-0.98, V(v0), y0), (0.98, V(v0), y0), (0.98, V(v1), y1), (-0.98, V(v1), y1)], lambda u, v, y: mixed(col, 0x8d8371, 0.4 if y < 0.1 else 0.06), (0, -1 + 2 * s, 0.3))
    k.face('paint', [(-0.98, 0.185, 0.835), (0.98, 0.185, 0.835), (0.98, 0.315, 0.835), (-0.98, 0.315, 0.835)], col, UP); return k
def rxwater1far(): return waterfar(0xe4e2dc)
def rxwater2far(): return waterfar(0xbd5750)


# ---------------------------------------------------------------- the bank of big tyres, the rail with a cloth
def tuft(k, u, v, y, r, n=7):
    """Grass that leans every way out of one place: blades of three points, pale at the tip."""
    for i in range(n):
        a = r.random() * 6.283; l = 0.14 + 0.24 * r.random(); w = 0.02 + 0.015 * r.random(); o = (math.cos(a), math.sin(a)); q = 0.35 + 0.4 * r.random(); g = r.random()
        c = mixed(0x6f8a4a, 0xa9a765, g * 0.8); base = (u + o[0] * 0.03, v + o[1] * 0.03)
        pts = [(base[0] - o[1] * w, base[1] + o[0] * w, y - 0.03), (base[0] + o[1] * w, base[1] - o[0] * w, y - 0.03), (base[0] + o[0] * l * q, base[1] + o[1] * l * q, y + l)]
        for f in ((-o[1], o[0], 0.4), (o[1], -o[0], 0.4)): k.face('paint', pts, lambda uu, vv, yy: dim(c, 0.72) if yy < y else mixed(c, 0xd8cf8c, 0.35), f)


def rxbank():
    k = Kit(seed=351); r = random.Random(351); L = 5.0; n = 5; p = L / n
    for i in range(n):
        u = -L / 2 + p * (i + 0.5)
        for j, (v, y) in enumerate(((0.5, -0.04), (0.60, 0.29))):
            tyre(k, u + (0.06 * (r.random() - 0.5)), v, y, 0.505, 0.33, 351 + i * 2 + j, 14, (math.pi * 0.95, math.pi * 2.05), BLACKS[(i + j) % 4], dust=0x9b8d74, wear=0.16)
        core(k, u, 0.55, 0, 0.6, 0.36, 5, math.pi, 2 * math.pi)
    m = 12; soil = lambda u, v, y: mixed(0x7d8f4e, 0x9a8a62, clamp(0.45 + 0.6 * noise(u * 1.1, v * 2.4, 351)))
    H = lambda u, v: 0.56 + 0.20 * clamp((v - 0.2) / 0.5) + 0.07 * noise(u * 1.3, v * 2, 9) * clamp((v - 0.3) * 3)
    vs = (0.2, 0.5, 0.95, 1.5, 2.1)
    for i in range(m):
        a, b = -L / 2 + L * i / m, -L / 2 + L * (i + 1) / m
        for v0, v1 in zip(vs, vs[1:]):
            h = lambda u, v: H(-L / 2 if abs(u) > L / 2 - 1e-6 else u, v) * (1 if v < 1.6 else 0.0) - (0.08 if v > 1.6 else 0)
            pts = [(a, v0, h(a, v0)), (b, v0, h(b, v0)), (b, v1, h(b, v1)), (a, v1, h(a, v1))]; k._smooth('paint', pts, [(0, -0.25 if v0 < 0.6 else 0.5 if v0 > 1.2 else 0.0, 0.95)] * 4, [soft(soil(*q)) for q in pts])
    shaded(k, ground=UNDER, strength=0.5, reach=0.6)
    for i in range(26): u = -L / 2 + L * r.random(); v = 0.24 + 1.0 * r.random() ** 1.4; tuft(k, u, v, H(u, v), r)
    return k
def rxbankfar():
    k = Kit(); L = 5.0
    for y0, y1, v in ((UNDER, 0.27, 0.0), (0.30, 0.60, 0.10)): k.face('paint', [(-L / 2, v, y0), (L / 2, v, y0), (L / 2, v + 0.03, y1), (-L / 2, v + 0.03, y1)], lambda u, w, y: 0x55514b if y < 0.1 else 0x4a4a4e, FRONT)
    k.face('paint', [(-L / 2, 0.1, 0.6), (L / 2, 0.1, 0.6), (L / 2, 0.9, 0.80), (-L / 2, 0.9, 0.80)], 0x87905a, UP); k.face('paint', [(-L / 2, 0.9, 0.80), (L / 2, 0.9, 0.80), (L / 2, 2.1, -0.05), (-L / 2, 2.1, -0.05)], 0x7f8d52, (0, 0.6, 0.8)); return k


def rxrail():
    k = rail3(); V = lambda u, t: -0.055 - 0.016 * math.cos(6.283 * 1.5 * (t - 0.17)) - 0.01 * math.sin(u * 3.4 + 1); Y0 = lambda u: 0.06 + 0.02 * math.sin(u * 2.2); Y1 = lambda u: 0.98 - 0.03 * abs(math.sin(math.pi * u / 1.0))
    cloth(k, 'violet', -1.47, 1.47, V, Y0, Y1, nu=9, ny=4); hems(k, -1.47, 1.47, V, Y1, 4); return k
def rxrailfar():
    k = rail3far(); cloth(k, 'violet', -1.47, 1.47, lambda u, t: -0.07, lambda u: 0.07, lambda u: 0.96, nu=1, ny=1, tone=lambda *q: 0.94); return k


if __name__ == '__main__':
    made = [f(n, 401 + 7 * i) if f is printed else f(n) for i, n in enumerate(CLOTHS) for f in (printed, printedfar)]
    bake('rxwalls', {f.__name__: f for f in (*made, rxblocks, rxblocksfar, rxbluewall, rxbluewallfar, rxboard1, rxboard1far, rxboard2, rxboard2far, rxscreen, rxscreenfar, rxwater1, rxwater1far, rxwater2, rxwater2far, rxbank, rxbankfar, rxrail, rxrailfar)})
