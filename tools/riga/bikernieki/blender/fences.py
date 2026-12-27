"""Biķernieki's fences, steel rails, gates, markers and poles (Martin, 24 Dec 2026: "go frame by frame to add all the details in
blender, as much as you can see"):

    /path/to/python-with-bpy tools/riga/bikernieki/blender/fences.py [names]      ->  public/data/riga/bake/bikfences.bin

As street photographs and the two recordings show them (looked at only), v = 0 the line of the fence, -v the track:
  pipefence, pipefenceb, pipefenceend     the wood's rusty pipe fence behind the concrete blocks; pipefencefar
  catch, catchpost; trapfence, trapfence6, trappost     the start straight's fence with its top bent in, the silver one by the gravel traps; ...far
  chainlink     dark posts and light netting on the grass bank; chainlinkfar
  rail2, rail2foot, rail3, railend, railendb, whiterail, whiterailshort     steel rails; ...far
  tubegate, meshgate, yellowgate, greengate     gates
  redmark, cone, conedown, stake, neonstake, netsign, redsign, whitebox     small things
  netpost, woodpole, lamppole, cable     poles
The posts of catch, trapfence stand at the bay's left end (u = -L/2), where the wall's blocks meet; those of the others in its middle.
A chain-link net is the game's sheet of wires (part `twine`, src/world/tln/bake.js) laid cornerwise; level cables are the part `mesh`
with its upright wires left out: two triangles each, a pixel wide at least and gone by 70 m, where thin bars would blink.
"""
from bik import *

R2 = math.sqrt(2)
RUSTP, RUSTD, RUSTL = 0x604840, 0x4f403b, 0x72564c                  # (the pipe posts: old red primer, its dark, where it has worn)
PIPE, PIPE2 = 0x625249, 0x776557                                    # the pipe on top, browner
NETR, NETG = 0x83766d, 0xaab4ba                                     # netting: rusted, and still grey
BROWN, BROWN2 = 0x544840, 0x67574c                                  # the gate's and the bank fence's dark paint
OLIVE, OLIVE2 = 0xb6be9c, 0x7f866a                                  # the rails: dull zinc gone green and cream; its folds
ZINC, ZINC2, IRON = 0xa6b4bf, 0x84929c, 0x6a5144                     # posts and cables: zinc, cooler in this light; the rails' rusty posts
WHITER, LIT = 0xe0e5db, 0xffefcc                                    # (white paint gone green; a lamp's lit glass)
GOLD, GOLD2 = 0xe0a640, 0xb98438
HOT, NEON = 0xe0564a, 0xc9e04a


# ---------------------------------------------------------------- tools
def rod(k, part, path, r, col, n=6, caps=''):
    """A round pipe along points (u, v, y), r and col a figure or one a point; caps: 'a', 'z' the ends that are closed."""
    P = [Vector(p) for p in path]; m = len(P)
    r = r if isinstance(r, (list, tuple)) else [r] * m; col = col if isinstance(col, (list, tuple)) else [col] * m
    rings = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized()
        ref = Vector((1, 0, 0)) if abs(d[2]) > 0.8 else Vector((0, 0, 1))
        s = (ref - d * ref.dot(d)).normalized(); t = s.cross(d)
        rings.append([(p + (s * math.cos(q) + t * math.sin(q)) * r[i], s * math.cos(q) + t * math.sin(q)) for q in (2 * math.pi * (j + 0.5) / n for j in range(n))])
    c = [soft(x) for x in col]
    for i in range(m - 1):
        for j in range(n):
            a, b, e, f = rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j]
            k._smooth(part, [x[0] for x in (a, b, e, f)], [x[1] for x in (a, b, e, f)], [c[i], c[i], c[i + 1], c[i + 1]])
    for w, ring, d, q in (('a', rings[0], P[0] - P[1], col[0]), ('z', rings[-1], P[-1] - P[-2], col[-1])):
        if w not in caps: continue
        for j in range(1, n - 1): k.face(part, [tuple(ring[0][0]), tuple(ring[j][0]), tuple(ring[j + 1][0])], q, tuple(d))


def slab(k, part, a, b, w, d, ca, cb, side=(1, 0, 0), skip=''):
    """A flat-sided post from a to b: w wide along `side`, d deep across it, its colour going from ca to cb. skip: f (its face to the
    track), r (its back), z (its top)."""
    A, B = Vector(a), Vector(b); D = (B - A).normalized(); S = Vector(side); S = (S - D * S.dot(D)).normalized(); T = S.cross(D)
    if T[1] > 0: T = -T
    for o, q, w1, w2, key in ((T, S, d / 2, w / 2, 'f'), (-T, S, d / 2, w / 2, 'r'), (S, T, w / 2, d / 2, 'e'), (-S, T, w / 2, d / 2, 'w')):
        if key in skip: continue
        p = [A + o * w1 - q * w2, A + o * w1 + q * w2, B + o * w1 + q * w2, B + o * w1 - q * w2]
        half = (A + B) / 2
        k.face(part, [tuple(x) for x in p], lambda u, v, y: ca if (Vector((u, v, y)) - half).dot(D) < 0 else cb, tuple(o))
    if 'z' not in skip:
        k.face(part, [tuple(B + S * (w / 2 * i) + T * (d / 2 * j)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], cb, tuple(D))


def dia(u, y, w, h):
    """Where a point lies in the sheet of wires turned cornerwise: diamonds w wide and h high from corner to corner."""
    a, b = u * 0.1 / w, y * 0.1 / h
    return a + b, a - b


def net(k, us, ys, at, col, w, h, shift=0.0):
    """A chain-link net over the bay: at(u, y) -> (u, v, y) where that point of it hangs."""
    c = col if callable(col) else (lambda u, v, y: col)
    for i in range(len(us) - 1):
        for j in range(len(ys) - 1):
            q = [(us[i], ys[j]), (us[i + 1], ys[j]), (us[i + 1], ys[j + 1]), (us[i], ys[j + 1])]
            k.face('twine', [at(*p) for p in q], c, FRONT, uv=[dia(p[0] + shift, p[1], w, h) for p in q])


def cables(k, us, ys, first, pitch, at, col, thick=1.0):
    """Level wires every `pitch` metres from the height `first` up, as one sheet (its wires 9 mm at a pitch of 0.2 m: so many times that)."""
    s = 0.2 / pitch
    for i in range(len(us) - 1):
        for j in range(len(ys) - 1):
            q = [(us[i], ys[j]), (us[i + 1], ys[j]), (us[i + 1], ys[j + 1]), (us[i], ys[j + 1])]
            k.face('mesh', [at(*p) for p in q], col, FRONT, uv=[(0.025, (p[1] - first) * s) for p in q])


def quad(k, part, u, v, y, w, h, col, out=FRONT):
    k.face(part, [(u - w / 2, v, y - h / 2), (u + w / 2, v, y - h / 2), (u + w / 2, v, y + h / 2), (u - w / 2, v, y + h / 2)], col, out)


def shut(k, reach=0.6, strength=0.6): return k.shade(reach=reach, rays=24, strength=strength, ground=None)


# ---------------------------------------------------------------- the wood's pipe fence
PL, PH = 2.5, 1.65                                                  # (a bay; the pipe over the fence's own foot: it runs 0.9 to 1.05 m over the blocks' top, five places measured, and they show 0.6 m)
PW = PL / 19                                                        # the diamonds: 19 of them a bay, 13 cm from corner to corner


def lit(k, r, g=0, b=0):
    """A far form's colours times so much: what the near one's folds and shade come to from afar (measured side by side in the lab)."""
    for f in k.f: f.c = [(c[0] * r, c[1] * (g or r), c[2] * (b or r)) for c in f.c]
    return k


def rustnet(u, v, y): return mixed(mixed(RUSTD, NETR, min(1, 0.35 + y / 0.9)), NETG, 0.36 + 0.16 * math.sin(u * 2.51))


def pipefence():
    k = Kit()
    rod(k, 'paint', [(0.02, 0.05, -0.5), (0.013, 0.03, 0.35), (0.0, 0.0, PH - 0.02)], 0.05, [dim(RUSTD, 0.8), RUSTP, RUSTL], n=6)
    rod(k, 'paint', [(0.0, 0.0, PH - 0.1), (0.0, 0.0, PH - 0.02)], 0.056, [RUSTD, PIPE], n=6)                      # the socket the pipe is welded on
    rod(k, 'paint', [(-PL / 2, 0, PH), (-0.6, 0.004, PH - 0.008), (0, 0, PH + 0.002), (0.66, -0.004, PH - 0.011), (PL / 2, 0, PH)], 0.031, [PIPE, PIPE2, PIPE, RUSTD, PIPE], n=5)
    shut(k)
    b = lambda u, y: (u, 0.052 + 0.05 * math.sin(math.pi * min(1, y / PH)) * math.cos(u * math.pi / PL * 2 + 2.2) ** 2 * (abs(abs(u) - PL / 2) > 1e-6), y)
    net(k, [-PL / 2, -0.62, 0, 0.62, PL / 2], [0.02, 0.85, PH + 0.075], b, rustnet, PW, PW)
    return k


def pipefencefar():
    k = Kit()
    for v, out in ((-0.027, FRONT), (0.027, BACK)):
        k.face('paint', [(-PL / 2, v, PH - 0.03), (PL / 2, v, PH - 0.03), (PL / 2, v, PH + 0.03), (-PL / 2, v, PH + 0.03)], PIPE, out)
        k.face('paint', [(-0.05, v, -0.4), (0.05, v, -0.4), (0.05, v, PH), (-0.05, v, PH)], lambda u, w, y: RUSTD if y < 1 else RUSTP, out)
    net(k, [-PL / 2, PL / 2], [0.02, PH + 0.075], lambda u, y: (u, 0.045, y), rustnet, PW, PW)
    return lit(k, 0.89, 0.85, 0.82)


def pipefenceb():
    """The same bay leant on by a tree or a car: its post a hand out of the upright, the pipe bent down beside it, the net hanging slack."""
    k = Kit(); tu, tv, ty = 0.035, -0.075, PH - 0.05
    rod(k, 'paint', [(-0.03, 0.1, -0.5), (-0.02, 0.075, 0.3), (0.0, 0.0, 1.2), (tu, tv, ty)], 0.05, [dim(RUSTD, 0.8), RUSTD, RUSTP, RUSTL], n=6)
    rod(k, 'paint', [(-PL / 2, 0, PH), (-0.62, -0.035, PH - 0.02), (tu, tv, ty), (0.46, -0.08, PH - 0.085), (0.86, -0.04, PH - 0.04), (PL / 2, 0, PH)], 0.031, [PIPE, PIPE2, RUSTD, RUSTL, PIPE2, PIPE], n=5)
    shut(k)
    top = {-PL / 2: (0, 0.075), -0.62: (-0.03, 0.05), tu: (tv, 0.02), 0.46: (-0.085, -0.03), 0.86: (-0.05, 0.015), PL / 2: (0, 0.075)}
    def at(u, y):
        (v, o), f = top[u], y / (PH + 0.075)
        return u, 0.052 + v * f - 0.07 * math.sin(math.pi * f) * (abs(u) < 1), 0.02 + (PH + o - 0.02) * f
    net(k, list(top), [0.0, 0.8, PH + 0.075], at, rustnet, PW, PW)
    return k


def pipefenceend():
    """Where the fence stops at a gap: a thicker post and its strut, down along the fence (+u)."""
    k = Kit()
    rod(k, 'paint', [(0, 0.02, -0.5), (0, 0.01, 0.4), (0, 0, PH + 0.06)], 0.06, [dim(RUSTD, 0.8), RUSTP, RUSTL], n=8, caps='z')
    rod(k, 'paint', [(0.03, 0.03, PH - 0.35), (0.80, 0.05, 0.60), (1.18, 0.06, -0.15)], 0.026, [RUSTL, RUSTP, dim(RUSTD, 0.85)], n=5)
    rod(k, 'paint', [(0, 0, PH - 0.42), (0, 0, PH - 0.3)], 0.068, PIPE, n=8)
    return shut(k)


# ---------------------------------------------------------------- the catch fences on the walls
CL, CW = 4.0, 0.86                                                  # (a bay is a block of the wall; the wall's top over the ground)


def bentpost(k, u, bend, arm, rise, lugs, w=0.11, d=0.075, slots=0, foot=0.0):
    """A folded zinc post in the joint of two blocks, its web set back between two flanges, its top bent in over the track."""
    t = lambda a, b, y: mixed(a, b, min(1, max(0, (y - CW) / 1.2)))
    face = lambda u0, v, y: t(dim(ZINC, 0.84), dim(ZINC, 1.05), y)
    web = lambda u0, v, y: t(dim(ZINC2, 0.72), dim(ZINC2, 0.86), y)
    f = 0.028
    for a, b, v, c in ((-w / 2, -w / 2 + f, -d / 2, face), (w / 2 - f, w / 2, -d / 2, face), (-w / 2 + f, w / 2 - f, -d / 2 + 0.03, web)):
        k.face('paint', [(u + a, v, foot), (u + b, v, foot), (u + b, v, bend), (u + a, v, bend)], c, FRONT)
    k.face('paint', [(u - w / 2, d / 2, foot), (u + w / 2, d / 2, foot), (u + w / 2, d / 2, bend), (u - w / 2, d / 2, bend)], face, BACK)
    for s in (-1, 1): k.face('paint', [(u + s * w / 2, -d / 2, foot), (u + s * w / 2, d / 2, foot), (u + s * w / 2, d / 2, bend), (u + s * w / 2, -d / 2, bend)], face, (s, 0, 0))
    slab(k, 'paint', (u, 0.0, bend - 0.045), (u, -arm, bend + rise), 0.075, 0.055, dim(ZINC, 0.92), ZINC)
    for i in range(slots): quad(k, 'paint', u, -d / 2 + 0.024, CW + 0.16 + i * (bend - CW - 0.25) / max(1, slots - 1), 0.022, 0.06, 0x5a6068)
    for y in lugs: k.face('paint', [(u + w / 2, -d / 2 - 0.004, y - 0.025), (u + w / 2 + 0.035, -d / 2 - 0.004, y - 0.015), (u + w / 2 + 0.035, -d / 2 - 0.004, y + 0.02), (u + w / 2, -d / 2 - 0.004, y + 0.03)], dim(ZINC2, 0.8), FRONT)


def catch():
    k = Kit(); L, bend, arm, rise = CL, 2.95, 0.42, 0.33; e = L / 2
    ys = [CW + 0.3 + 0.3 * i for i in range(6)]
    bentpost(k, -e, bend, arm, rise, ys)
    rod(k, 'paint', [(-e, -0.05, bend), (e, -0.05, bend)], 0.017, [dim(ZINC, 1.08)] * 2, n=5)                      # a firm tube at the bend
    rod(k, 'paint', [(-e, -0.05, CW + 0.05), (e, -0.05, CW + 0.05)], 0.02, [dim(ZINC, 0.86)] * 2, n=4)             # and one on the wall's top
    sag = lambda u: 0.085 * (1 - (u / e) ** 2)
    us = [-e, -e / 2, 0, e / 2, e]
    rod(k, 'paint', [(u, -arm, bend + rise - 0.01 - sag(u)) for u in us], 0.008, dim(ZINC2, 0.95), n=3)            # the slack cable along the arms' tips
    shut(k)
    wn, hn = L / 50, 0.15
    net(k, [-e, e], [CW + 0.04, bend], lambda u, y: (u, -0.044, y), NETG, wn, hn)
    net(k, us, [bend, bend + 0.53], lambda u, y: (u, -0.05, bend) if y <= bend else (u, -arm, bend + rise - 0.01 - sag(u)), NETG, wn, hn)
    cables(k, [-e, e], [CW + 0.06, bend - 0.04], ys[0], 0.3, lambda u, y: (u, -0.05, y), dim(ZINC, 1.02))
    return k


def catchpost():
    """The post that ends a run of it, with its strut back along the fence (+u)."""
    k = Kit(); bentpost(k, 0, 2.95, 0.42, 0.33, [])
    slab(k, 'paint', (0.04, 0.05, 2.35), (1.25, 0.06, CW - 0.05), 0.05, 0.05, ZINC, dim(ZINC, 0.85), side=(0, 1, 0))
    return shut(k)


def bentfar(L, bend, arm, rise, pitch, first, wn=0, hn=0):
    k = Kit(); e = L / 2
    k.face('paint', [(-e - 0.055, -0.03, 0.0), (-e + 0.055, -0.03, 0.0), (-e + 0.055, -0.03, bend), (-e - 0.055, -0.03, bend)], lambda u, v, y: dim(ZINC, 0.8 if y < 1 else 0.98), FRONT)
    k.face('paint', [(-e - 0.055, 0.03, 0.0), (-e + 0.055, 0.03, 0.0), (-e + 0.055, 0.03, bend), (-e - 0.055, 0.03, bend)], lambda u, v, y: dim(ZINC, 0.8 if y < 1 else 0.98), BACK)
    k.face('paint', [(-e - 0.035, 0, bend - 0.03), (-e + 0.035, 0, bend - 0.03), (-e + 0.035, -arm, bend + rise), (-e - 0.035, -arm, bend + rise)], ZINC, (0, -1, -1))
    k.face('paint', [(-e, -0.05, bend - 0.02), (e, -0.05, bend - 0.02), (e, -0.05, bend + 0.02), (-e, -0.05, bend + 0.02)], dim(ZINC, 1.05), FRONT)
    if wn: net(k, [-e, e], [CW + 0.04, bend], lambda u, y: (u, -0.044, y), NETG, wn, hn)
    if wn: net(k, [-e, e], [bend, bend + 0.53], lambda u, y: (u, -0.05, bend) if y <= bend else (u, -arm, bend + rise - 0.05), NETG, wn, hn)
    cables(k, [-e, e], [CW + 0.06, bend - 0.04], first, pitch, lambda u, y: (u, -0.05, y), dim(ZINC, 1.02))
    return k


def catchfar(): return bentfar(CL, 2.95, 0.42, 0.33, 0.3, CW + 0.3, CL / 50, 0.15)


def trap(L):
    """The gravel traps' fence: thinner posts with rows of holes, a short arm with one slack wire, eleven thin level wires. (Its netting is
    seen as diamonds from near by, as a grey-green veil with a clear top edge from afar.)"""
    k = Kit(); bend, arm, rise = 2.9, 0.26, 0.24; e = L / 2
    bentpost(k, -e, bend, arm, rise, [], w=0.115, d=0.07, slots=8)
    rod(k, 'paint', [(-e, -0.045, bend - 0.01), (e, -0.045, bend - 0.01)], 0.017, [dim(ZINC, 1.15)] * 2, n=5)
    rod(k, 'paint', [(-e, -0.05, CW + 0.17), (e, -0.05, CW + 0.17)], 0.03, [dim(ZINC, 1.12)] * 2, n=6)
    k.face('paint', [(-e, -0.07, CW + 0.004), (e, -0.07, CW + 0.004), (e, -0.04, CW + 0.05), (-e, -0.04, CW + 0.05)], 0x55585c, (0, -1, 1))           # the dark strip on the wall's top
    us = [-e, -e / 2, 0, e / 2, e]; sag = lambda u, s: s * (1 - (u / e) ** 2)
    rod(k, 'paint', [(u, -arm, bend + rise - 0.01 - sag(u, 0.1)) for u in us], 0.006, dim(ZINC2, 0.95), n=3)
    shut(k)
    cables(k, us, [CW + 0.1, bend - 0.03], CW + 0.25, 0.17, lambda u, y: (u, -0.045, y - (sag(u, 0.028) if CW + 0.12 < y < bend - 0.05 else 0)), dim(ZINC, 1.06))
    net(k, [-e, e], [CW + 0.06, bend], lambda u, y: (u, -0.03, y), NETG, 0.1, 0.12); return k


def trapfence(): return trap(4.0)
def trapfence6(): return trap(6.0)
def hazed(k, e):
    net(k, [-e, e], [CW + 0.06, 2.9], lambda u, y: (u, -0.03, y), NETG, 0.1, 0.12); return k
def trapfencefar(): return hazed(lit(bentfar(4.0, 2.9, 0.26, 0.24, 0.17, CW + 0.25), 0.84), 2.0)
def trapfence6far(): return hazed(lit(bentfar(6.0, 2.9, 0.26, 0.24, 0.17, CW + 0.25), 0.83), 3.0)


# ---------------------------------------------------------------- straight-topped fences on a wall
def catchflat():
    """Six pale posts straight to the top, a tube along it, level wires and no net: over the tyres outside the bend at m 930."""
    k = Kit(); e = CL / 2; H = 3.2; c = dim(ZINC, 1.18)
    k.box('paint', -e - 0.05, -e + 0.05, -0.035, 0.035, 0.0, H, lambda u, v, y: dim(c, 0.86 if y < 1.0 else 1.0), skip='b')
    rod(k, 'paint', [(-e, -0.05, H - 0.05), (e, -0.05, H - 0.05)], 0.03, [c] * 2, n=5); shut(k)
    cables(k, [-e, e], [CW + 0.06, H - 0.1], CW + 0.3, 0.3, lambda u, y: (u, -0.05, y), dim(ZINC, 1.12), 1.5)
    return k
def _straightfar(net_):
    k = Kit(); e = CL / 2; H = 3.2; c = dim(ZINC, 1.1)
    for v, o in ((-0.035, FRONT), (0.035, BACK)): k.face('paint', [(-e - 0.05, v, 0.0), (-e + 0.05, v, 0.0), (-e + 0.05, v, H), (-e - 0.05, v, H)], lambda u, w, y: dim(c, 0.84 if y < 1 else 1.0), o)
    k.face('paint', [(-e, -0.05, H - 0.08), (e, -0.05, H - 0.08), (e, -0.05, H - 0.02), (-e, -0.05, H - 0.02)], c, FRONT)
    if net_: net(k, [-e, e], [CW + 0.04, H - 0.05], lambda u, y: (u, -0.044, y), NETG, CL / 50, 0.15)
    else: cables(k, [-e, e], [CW + 0.06, H - 0.1], CW + 0.3, 0.3, lambda u, y: (u, -0.05, y), dim(ZINC, 1.12), 1.5)
    return k
def catchflatfar(): return _straightfar(False)


def trapflat():
    """Thin straight posts, a level top and plain netting on the painted wall before the pits' side road."""
    k = Kit(); e = CL / 2; H = 3.2
    k.box('paint', -e - 0.035, -e + 0.035, -0.03, 0.03, 0.0, H, lambda u, v, y: dim(ZINC, 0.84 if y < 1.0 else 1.0), skip='b')
    rod(k, 'paint', [(-e, -0.045, H - 0.04), (e, -0.045, H - 0.04)], 0.022, [ZINC] * 2, n=5); shut(k)
    net(k, [-e, 0, e], [CW + 0.04, 2.0, H - 0.05], lambda u, y: (u, -0.044 + (0.03 if u == 0 and y == 2.0 else 0), y), NETG, CL / 50, 0.15)
    return k
def trapflatfar(): return lit(_straightfar(True), 0.95)


def trappost():
    k = Kit(); bentpost(k, 0, 2.9, 0.26, 0.24, [], w=0.1, d=0.06, slots=8); return shut(k)


# ---------------------------------------------------------------- the netting on the bank by the car park
def chainlink():
    k = Kit(); L, H = 3.0, 1.75; e = L / 2; w = L / 36
    rod(k, 'paint', [(-0.05, 0.03, -0.45), (-0.04, 0.02, 0.25), (0.015, 0, H + 0.03)], 0.036, [dim(BROWN, 0.8), BROWN, BROWN2], n=6, caps='z')
    rod(k, 'paint', [(-e, 0, H - 0.03), (0.0, -0.03, H - 0.035), (e, 0, H - 0.03)], 0.019, [BROWN, BROWN2, BROWN], n=5)
    shut(k)
    net(k, [-e, -e / 2, 0, e / 2, e], [0.0, 0.85, H], lambda u, y: (u, 0.03 + (0.05 * math.sin(u * 2.4 + 1) * (0 < y < H) if abs(u) < e - 0.01 else 0), y), lambda u, v, y: mixed(0x9a958a, NETG, min(1, y)), w, w)
    return k


def chainlinkfar():
    k = Kit(); L, H = 3.0, 1.75; e = L / 2; w = L / 36
    for v, out in ((-0.03, FRONT), (0.03, BACK)): k.face('paint', [(-0.075, v, -0.4), (-0.005, v, -0.4), (0.05, v, H + 0.03), (-0.02, v, H + 0.03)], BROWN, out)
    k.face('paint', [(-e, -0.02, H - 0.05), (e, -0.02, H - 0.05), (e, -0.02, H - 0.01), (-e, -0.02, H - 0.01)], BROWN, FRONT)
    net(k, [-e, e], [0.0, H], lambda u, y: (u, 0.03, y), NETG, w, w)
    return k


# ---------------------------------------------------------------- steel rails
W = [(0.05, -0.155), (0.0, -0.112), (0.0, -0.07), (0.08, 0.0), (0.0, 0.07), (0.0, 0.112), (0.05, 0.155)]      # a W-beam's sheet: (back from its face, up)
WD = [0.80, 0.95, 1.0, 0.70, 1.02, 1.04, 0.9]                       # and how light each fold of it is


def _wn(sec):
    n = []
    for i in range(len(sec)):
        a, b = sec[max(i - 1, 0)], sec[min(i + 1, len(sec) - 1)]; dv, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dv, dy) or 1
        n.append((0, -dy / l, dv / l))
    return n


def beam(k, stations, tint):
    """One beam: stations [(u, v, y, how deep, how high)...] from its left end on, or with a sixth, a list of how far each fold's end reaches; tint(u, fold) -> hex."""
    S = []
    for s in stations:
        u, v, y, dp, hi = s[:5]; e = s[5] if len(s) > 5 else [0] * 7
        S.append(([(u + e[i], v + a * dp + (1 - dp) * 0.03, y + b * hi) for i, (a, b) in enumerate(W)], _wn([(a * dp, b * hi) for a, b in W]), [soft(tint(u, i)) for i in range(7)]))
    for (p, n, c), (q, m, d) in zip(S, S[1:]):
        for i in range(6): k._smooth('paint', [p[i], q[i], q[i + 1], p[i + 1]], [n[i], m[i], m[i + 1], n[i + 1]], [c[i], d[i], d[i + 1], c[i + 1]])


def back(k, u0, u1, y, v=0.086, col=0x767a68):
    k.face('paint', [(u0, v, y - 0.15), (u1, v, y - 0.15), (u1, v, y + 0.15), (u0, v, y + 0.15)], lambda u, w, h: col if h > y else dim(col, 0.82), BACK)


def zinc(seed, rust=0.25):
    """The rails' tint: zinc gone dull and greenish, streaks from the folds, rust near a joint."""
    def f(u, i):
        s = math.sin(u * 5.3 + i * 1.9 + seed) * math.sin(u * 1.7 - seed)
        c = mixed(OLIVE, OLIVE2 if i in (0, 3) else ZINC, 0.7 if i in (0, 3) else 0.32 + 0.18 * s)
        c = mixed(c, RUST, rust * max(0, s) * (1.3 if i in (0, 3) else 0.5))
        return dim(c, WD[i] * (1 + 0.05 * s))
    return f


def bolt(k, u, y, v=0.0, col=0x7a5a48, s=0.032): quad(k, 'paint', u, v - 0.007, y, s, s, col)


RL, RY = 4.0, (0.895, 0.565)                                        # (a bay; the two beams' middles: the top at 1.05 m)


def rail(up, foot):
    k = Kit(); e = RL / 2
    for j, y in enumerate(RY):
        y += up; t = zinc(1.3 + j * 2.1)
        beam(k, [(-e, 0, y, 1, 1), *([(-0.3, 0.004, y - 0.01, 1, 1)] if foot else [(-0.75, 0.006, y - 0.012, 1, 1), (0.5, -0.004, y + 0.006, 1, 1)]), (1.72, 0, y, 1, 1)], t)
        beam(k, [(1.64, -0.013, y + 0.002, 1.02, 1.015), (e, -0.013, y, 1.02, 1.015)], lambda u, i, t=t: dim(t(u, i), 0.86 if u < 1.7 else 1.04))      # the next beam laid over it
        back(k, -e, e, y)
        for u, h in ((1.74, 0.09), (1.74, -0.09), (1.9, 0.09), (1.9, -0.09)): bolt(k, u, y + h, -0.013)
        for u in (-1, 1): bolt(k, u, y, 0.076, 0x4c423c, 0.045)
    for u in (-1, 1):                                                # posts behind it, rusty, their heads still zinc
        top = RY[0] + up + 0.08
        c = lambda a, v, y: 0x8a8d88 if y > 0.6 else IRON
        g = 0.0 if foot else -0.3
        for q, out in (([(u - 0.05, 0.1, g), (u + 0.05, 0.1, g), (u + 0.05, 0.1, RY[1] + up - 0.1), (u - 0.05, 0.1, RY[1] + up - 0.1)], FRONT),
                       ([(u - 0.05, 0.2, g), (u + 0.05, 0.2, g), (u + 0.05, 0.2, top), (u - 0.05, 0.2, top)], BACK),
                       ([(u - 0.05, 0.08, g), (u - 0.05, 0.2, g), (u - 0.05, 0.2, top), (u - 0.05, 0.08, top)], (-1, 0, 0)),
                       ([(u + 0.05, 0.08, g), (u + 0.05, 0.2, g), (u + 0.05, 0.2, top), (u + 0.05, 0.08, top)], (1, 0, 0)),
                       ([(u - 0.05, 0.08, top), (u + 0.05, 0.08, top), (u + 0.05, 0.2, top), (u - 0.05, 0.2, top)], UP)):
            if foot and out == FRONT: continue
            k.face('paint', q, c, out)
    if foot:                                                         # the low blocks behind and under them, in the lower beam's shade: moss, joints
        us = [-e + 0.012, -1.1, 0.15, 1.2, e - 0.012]; prof = [(0.03, 0.0), (0.035, 0.31), (0.05, 0.41), (0.26, 0.41)]
        def c(u, v, y):
            m = 0.5 + 0.5 * math.sin(u * 3.1 + 0.7) * math.sin(u * 1.3 + 2)
            return dim(mixed(CONC2, MOSS2 if y < 0.1 else MOSS, (0.62 if y < 0.1 else 0.3 if y < 0.35 else 0.5) * (0.5 + m)), 0.62 if y < 0.1 else 0.76)
        for a, b in zip(us, us[1:]):
            for i in range(3):
                (v0, y0), (v1, y1) = prof[i], prof[i + 1]; k.face('concrete', [(a, v0, y0), (b, v0, y0), (b, v1, y1), (a, v1, y1)], c, (0, -1, 0.6 * i))
        k.face('concrete', [(-e, 0.26, 0), (e, 0.26, 0), (e, 0.26, 0.41), (-e, 0.26, 0.41)], c, BACK)
        for s in (-1, 1): k.face('concrete', [(s * us[-1], v, y) for v, y in ((0.03, 0), (0.26, 0), (0.26, 0.41), (0.05, 0.41))], dim(CONC2, 0.5), (s, 0, 0))
    return shut(k, 0.5, 0.55)


def rail2(): return rail(0.0, False)
def rail2foot(): return rail(0.0, True)


def flat(k, u0, u1, y, bright, dark):
    """A beam from afar: its two ridges light, the fold between them dark."""
    for a, b, ca, cb in ((-0.155, 0.0, dim(bright, 0.8), dark), (0.0, 0.155, dark, bright)):
        k.face('paint', [(u0, 0.0 if a else 0.05, y + a), (u1, 0.0 if a else 0.05, y + a), (u1, 0.05 if not b else 0.0, y + b), (u0, 0.05 if not b else 0.0, y + b)], lambda u, v, h: ca if h < y + (a + b) / 2 else cb, FRONT)


def railfar(up, foot):
    k = Kit(); e = RL / 2
    for y in RY: flat(k, -e, e, y + up, dim(mixed(OLIVE, ZINC, 0.35), 0.97), dim(OLIVE2, 0.8))
    k.face('paint', [(-e, 0.1, RY[1] + up - 0.15), (e, 0.1, RY[1] + up - 0.15), (e, 0.1, RY[0] + up + 0.15), (-e, 0.1, RY[0] + up + 0.15)], 0x767a68, BACK)
    if foot:
        c = lambda u, v, y: dim(mixed(CONC2, MOSS2, 0.5), 0.62) if y < 0.1 else dim(mixed(CONC2, MOSS, 0.35), 0.72)
        k.face('concrete', [(-e, 0.03, 0), (e, 0.03, 0), (e, 0.035, 0.41), (-e, 0.035, 0.41)], c, FRONT)
    else:
        for u in (-1, 1): k.face('paint', [(u - 0.05, 0.1, -0.2), (u + 0.05, 0.1, -0.2), (u + 0.05, 0.1, 0.42), (u - 0.05, 0.1, 0.42)], IRON, FRONT)
    return k


def rail2far(): return lit(railfar(0.0, False), 1.19, 1.23, 1.2)
def rail2footfar(): return lit(railfar(0.0, True), 1.19, 1.23, 1.2)


def rail3():
    """Three beams one over the other, 3 m: a closing piece across an opening, its cut ends open, square holes left in them."""
    k = Kit(); e = 1.5; end = [0.0, 0.012, 0.02, 0.0, 0.02, 0.012, 0.0]
    for j, y in enumerate((0.845, 0.52, 0.195)):
        t = zinc(4.1 + j * 1.7, 0.45); o = (0.02, -0.015, 0.01)[j]
        beam(k, [(-e + o, 0, y, 1, 1, [-x for x in end]), (0.1, 0.004, y - 0.006, 1, 1), (e + o, 0, y, 1, 1, end)], t); back(k, -e + 0.02, e - 0.02, y)
        for s in (-1, 1):
            for h in (0.092, -0.092): bolt(k, s * (e - 0.16) + o, y + h, 0.001, 0x5d4033, 0.036)
    for u in (-0.95, 0.95): slab(k, 'paint', (u, 0.14, -0.25), (u, 0.14, 0.93), 0.09, 0.1, IRON, 0x8a8d88)
    return shut(k, 0.5, 0.55)


def whited(k):
    for f in k.f:                                                    # (painted white all over: its folds stay, its rust goes)
        f.c = [tuple(0.10 + 0.9 * min(1.0, (0.30 * c[0] + 0.59 * c[1] + 0.11 * c[2]) * 3.4) * w for w in (0.80, 0.83, 0.78)) for c in f.c]
    return k
def rail3w(): return whited(rail3())
def rail3wfar(): return whited(rail3far())
def rail3far():
    k = Kit(); e = 1.5
    for y in (0.845, 0.52, 0.195): flat(k, -e, e, y, dim(mixed(OLIVE, ZINC, 0.3), 0.95), dim(OLIVE2, 0.8))
    k.face('paint', [(-e, 0.09, 0.04), (e, 0.09, 0.04), (e, 0.09, 1.0), (-e, 0.09, 1.0)], 0x767a68, BACK)
    lit(k, 1.36, 1.35, 1.44)
    for u in (-0.95, 0.95): k.face('paint', [(u - 0.045, 0.1, -0.2), (u + 0.045, 0.1, -0.2), (u + 0.045, 0.1, 0.1), (u - 0.045, 0.1, 0.1)], IRON, FRONT)
    return k


def fishtail(s):
    """Both beams' ends: the folds run out flat, spread like a tail and curl away from the track. s: which way along u."""
    k = Kit()
    for j, y in enumerate(RY):
        t = zinc(2.0 + j, 0.5)
        st = [(0, 0, y, 1, 1), (0.22, 0.0, y, 0.8, 0.98), (0.42, 0.012, y, 0.35, 0.9), (0.6, 0.05, y, 0.04, 0.98, [0, 0.03, 0.055, 0.07, 0.055, 0.03, 0]), (0.68, 0.11, y, 0.0, 0.9, [0, 0.03, 0.055, 0.07, 0.055, 0.03, 0])]
        beam(k, [(s * a, *q[:4], [s * x for x in (q[4] if len(q) > 4 else [0] * 7)]) for a, *q in st], t)
        k.face('paint', [(0, 0.087, y - 0.15), (s * 0.42, 0.06, y - 0.14), (s * 0.42, 0.06, y + 0.14), (0, 0.087, y + 0.15)], 0x767a68, BACK)
        k.face('paint', [(s * 0.42, 0.06, y - 0.14), (s * 0.7, 0.14, y - 0.12), (s * 0.7, 0.14, y + 0.12), (s * 0.42, 0.06, y + 0.14)], 0x767a68, BACK)
        for h in (0.09, -0.09): bolt(k, s * 0.1, y + h)
    slab(k, 'paint', (s * 0.12, 0.15, -0.3), (s * 0.12, 0.15, RY[0] + 0.08), 0.1, 0.1, IRON, 0x8a8d88)
    return shut(k, 0.4, 0.5)


def railend(): return fishtail(1)
def railendb(): return fishtail(-1)


def whitepiece(L):
    """White-painted rail in a gap of the block walls: two beams apart, a flat iron over each end, short thick pipes for feet."""
    k = Kit(); e = L / 2
    def t(seed):
        def f(u, i):
            s = math.sin(u * 4.1 + i * 2.2 + seed) * math.sin(u * 1.1 + seed)
            c = mixed(WHITER, 0xbcc0a8, 0.6 if i in (0, 3) else 0.18 + 0.15 * s)
            return dim(mixed(c, RUST, 0.22 * max(0, s) * (1.5 if i in (0, 3) else 0.4)), 0.5 + 0.5 * WD[i])
        return f
    for j, y in enumerate((0.785, 0.375)):
        n = 3 if L > 4 else 2
        beam(k, [(-e + (L * i / n), 0.004 * math.sin(i * 2.0 + j), y + (0.008 * math.sin(i * 1.6 + j) if 0 < i < n else 0), 1, 1) for i in range(n + 1)], t(0.6 + j * 2.4)); back(k, -e, e, y, col=0xa7ab99)
    for s, lean in ((-1, 0.02), (1, -0.025)):
        slab(k, 'paint', (s * (e - 0.05) + lean, 0.0, 0.13), (s * (e - 0.05) - lean, -0.002, 0.965), 0.09, 0.05, 0xb9bda9, WHITER)
        for y in (0.785, 0.375): bolt(k, s * (e - 0.05), y, -0.026, 0x9a7a64)
        rod(k, 'paint', [(s * (e - 0.4), 0.11, -0.25), (s * (e - 0.4), 0.11, 0.62)], 0.05, [mixed(CONC2, MOSS2, 0.4), 0xc4c0b0], n=6)
    return shut(k, 0.5, 0.5)


def lower(k, d):
    """The same thing standing d lower: these pieces close a gap between two blocks and end level with the blocks' tops."""
    for f in k.f: f.p = [(p[0], p[1] - d, p[2]) for p in f.p]
    return k


LOW = 0.22                                                          # (the long one stands between the flat blocks, 0.62 m, the short one between the jersey ones, 0.83 m)
def whiterail(): return lower(whitepiece(5.0), LOW)
def whiterailshort(): return lower(whitepiece(2.7), 0.12)


def whiterailfar():
    k = Kit()
    for y in (0.785, 0.375): flat(k, -2.5, 2.5, y, dim(WHITER, 0.96), 0xa9ad97)
    k.face('paint', [(-2.5, 0.09, 0.22), (2.5, 0.09, 0.22), (2.5, 0.09, 0.94), (-2.5, 0.09, 0.94)], 0xa7ab99, BACK)
    for s in (-1, 1):                                                # (its flat irons over the ends and its pipe feet: without them it hung in the air)
        k.face('paint', [(s * 2.45 - 0.045, -0.02, 0.13), (s * 2.45 + 0.045, -0.02, 0.13), (s * 2.45 + 0.045, -0.02, 0.965), (s * 2.45 - 0.045, -0.02, 0.965)], dim(WHITER, 0.97), FRONT)
        for v, out in ((0.07, FRONT), (0.15, BACK)): k.face('paint', [(s * 2.1 - 0.05, v, -0.2), (s * 2.1 + 0.05, v, -0.2), (s * 2.1 + 0.05, v, 0.24), (s * 2.1 - 0.05, v, 0.24)], 0xb0ab9b, out)
    return lower(k, LOW)


# ---------------------------------------------------------------- gates
def leaf(k, u0, u1, y0, y1, r, col, braces, v=0.0, turn=0.0, hinge=0, rail_at=None, mesh=None, cols=1, eye=0.09):
    """A gate's leaf of pipes: braces 'x', '/', '\\\\' or ''. turn: opened so many degrees about its edge u0 (hinge 0) or u1 (hinge 1), away from the track."""
    h = u1 if hinge else u0; c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)) * (-1 if hinge else 1)
    P = lambda u, y, o=0.0: (h + (u - h) * c - o * s, v + (u - h) * s + o * c, y)
    ends = [[P(u0, y0), P(u0, y1)], [P(u1, y0), P(u1, y1)], [P(u0, y0), P(u1, y0)], [P(u0, y1), P(u1, y1)]]
    if 'x' in braces or '/' in braces: ends.append([P(u0, y0), P(u1, y1)])
    if 'x' in braces or '\\' in braces: ends.append([P(u0, y1, 0.02), P(u1, y0, 0.02)])
    if rail_at: ends.append([P(u0, rail_at), P(u1, rail_at)])
    for i, q in enumerate(ends): rod(k, 'paint', q, r if i < 4 else r * 0.8, [dim(col, 0.88), dim(col, 1.06)] if i % 2 else [dim(col, 1.0), dim(col, 0.92)], n=5)
    if mesh: k.later = getattr(k, 'later', []) + [lambda: net(k, [u0 + (u1 - u0) * i / cols for i in range(cols + 1)], [y0, y1], lambda u, y: P(u, y, 0.02), mesh, eye, eye)]
    return P


def hung(k, *a):
    shut(k, *a)
    for f in getattr(k, 'later', []): f()
    return k


def tubegate():
    """The side road's gate, shut: two leaves of dark brown pipe, 6.3 m between its posts, a fixed panel beside it."""
    k = Kit()
    for u in (-3.27, -3.42, 3.12, 3.27, 5.35): rod(k, 'paint', [(u, 0.01, -0.3), (u, 0, 0.12), (u, 0, 1.6)], 0.055, [dim(BROWN, 0.8), BROWN, BROWN2], n=7, caps='z')
    leaf(k, -3.16, -1.08, 0.09, 1.52, 0.03, BROWN, '/', hinge=0); leaf(k, -0.98, 3.02, 0.09, 1.52, 0.03, BROWN, 'x', hinge=1)
    leaf(k, 3.36, 5.27, 0.09, 1.52, 0.026, BROWN, '', mesh=0x9a958a, cols=1)
    for u in (-3.21, 3.07):
        for y in (0.3, 1.3): rod(k, 'paint', [(u - 0.06, 0, y), (u + 0.06, 0, y)], 0.02, BROWN2, n=4)
    k.box('paint', -1.1, -0.96, -0.045, -0.03, 0.8, 0.92, 0x8f8a80, skip='s')                                       # its lock's plate, the bolt into the ground
    rod(k, 'paint', [(-1.03, -0.05, 0.02), (-1.03, -0.05, 0.75)], 0.012, 0x9a8f84, n=4)
    rod(k, 'paint', [(-1.12, -0.03, 0.74), (-1.05, -0.07, 0.66), (-0.97, -0.03, 0.75)], 0.012, ZINC, n=3)
    return hung(k)


def veil(u, v, y): return mixed(0x7f9186, 0x8f9c8f, 0.5 + 0.5 * math.sin(u * 3.1 + y * 2.0))


def meshgate():
    """A double gate of the rusty fence, 4 m, one leaf a hand open: doubled thick posts, collars for hinges, a chain."""
    k = Kit(); H = 2.0
    for s in (-1, 1):
        rod(k, 'paint', [(s * 2.24, 0.02, -0.5), (s * 2.24, 0, 0.3), (s * 2.24, 0, H + 0.1)], 0.052, [0x6e746c, 0x868d84, 0x8f968c], n=7, caps='z')
        rod(k, 'paint', [(s * 2.09, 0.0, -0.3), (s * 2.09, 0, 0.3), (s * 2.09, 0, H + 0.02)], 0.045, [0x6a7068, 0x7d837a, 0x868d84], n=7, caps='z')
        for y in (0.35, 1.62): rod(k, 'paint', [(s * 2.09, 0, y), (s * 2.09, 0, y + 0.09)], 0.056, PIPE, n=7)
    A = leaf(k, -2.02, -0.03, 0.1, H - 0.06, 0.024, RUSTP, '/', hinge=0, rail_at=1.02, mesh=veil, eye=0.045)
    leaf(k, 0.03, 2.02, 0.07, H - 0.09, 0.024, RUSTP, '\\', hinge=1, turn=9, rail_at=1.0, mesh=veil, eye=0.045)
    a = A(-0.03, 1.05); rod(k, 'paint', [a, (0.02, 0.02, 0.86), (0.05, 0.2, 0.84), (0.07, 0.3, 1.0)], 0.011, dim(ZINC, 0.85), n=3)
    k.box('paint', -0.01, 0.055, -0.0, 0.035, 0.76, 0.85, 0xa8904f)
    return hung(k)


def yellowgate():
    """A door's frame of square steel, orange yellow, in the fence behind the belt wall: 1 m by 2, its leaf of netting."""
    k = Kit(); w, H = 1.0, 2.08; g = lambda y: GOLD2 if y < 0.3 else GOLD
    for s in (-1, 1): slab(k, 'paint', (s * w / 2, 0, -0.1), (s * w / 2, 0, H), 0.07, 0.07, GOLD2, GOLD)
    slab(k, 'paint', (-w / 2 - 0.035, 0, H - 0.035), (w / 2 + 0.035, 0, H - 0.035), 0.07, 0.07, GOLD, GOLD, side=(0, 0, 1), skip='')
    for a, b in (((-0.43, 0.06), (-0.43, H - 0.09)), ((0.43, 0.06), (0.43, H - 0.09)), ((-0.43, 0.08), (0.43, 0.08)), ((-0.43, 1.02), (0.43, 1.02)), ((-0.43, H - 0.11), (0.43, H - 0.11))):
        up = a[0] == b[0]; slab(k, 'paint', (a[0], -0.005, a[1]), (b[0], -0.005, b[1]), 0.04, 0.03, dim(GOLD, 0.92 if up else 1.0), GOLD, side=(1, 0, 0) if up else (0, 0, 1), skip='z')
    for y in (0.35, 1.7): rod(k, 'paint', [(-0.465, -0.03, y), (-0.465, -0.03, y + 0.11)], 0.016, GOLD2, n=5)
    k.box('paint', 0.36, 0.45, -0.045, -0.015, 0.95, 1.12, 0x6d6f72, skip='s'); rod(k, 'paint', [(0.4, -0.045, 1.05), (0.4, -0.09, 1.05), (0.31, -0.09, 1.05)], 0.011, 0x9da2a6, n=4)
    shut(k); net(k, [-0.43, 0.43], [0.08, H - 0.11], lambda u, y: (u, 0.012, y), NETG, 0.07, 0.07)
    return k


def greengate():
    """The green gate on castors in the start's inner fence: a leaf 4 m wide with crossed pipes and netting."""
    k = Kit(); c = 0x5f8a62
    for u in (-2.12, 2.12): rod(k, 'paint', [(u, 0, -0.3), (u, 0, 0.2), (u, 0, 2.05)], 0.045, [dim(c, 0.7), dim(c, 0.9), c], n=7, caps='z')
    leaf(k, -2.02, 0, 0.17, 1.92, 0.024, c, 'x', mesh=0xa9b3a4); leaf(k, 0, 2.02, 0.17, 1.92, 0.024, dim(c, 0.96), 'x', mesh=0xa9b3a4)
    for u in (-0.05, 1.85):
        slab(k, 'paint', (u, 0, 0.1), (u, 0, 0.17), 0.05, 0.04, 0x707a70, c, skip='z')
        for s in (-1, 1): k.face('paint', [(u + 0.075 * math.cos(q * math.pi / 3), s * 0.018, 0.075 + 0.075 * math.sin(q * math.pi / 3)) for q in range(6)][:4], RUBBER, (0, s, 0)); k.face('paint', [(u + 0.075 * math.cos(q * math.pi / 3), s * 0.018, 0.075 + 0.075 * math.sin(q * math.pi / 3)) for q in (3, 4, 5, 0)], RUBBER, (0, s, 0))
        for q in range(3): a, b = q * math.pi / 3, (q + 1) * math.pi / 3; k.face('paint', [(u + 0.075 * math.cos(x), v, 0.075 + 0.075 * math.sin(x)) for x, v in ((a, -0.018), (b, -0.018), (b, 0.018), (a, 0.018))], dim(RUBBER, 1.2), (math.cos((a + b) / 2), 0, math.sin((a + b) / 2)))
    return hung(k)


# ---------------------------------------------------------------- small things
def redmark():
    """A low red marker of soft plastic with a white band, wider than high, across the mouth of a closed road."""
    k = Kit(); L, w, h = 0.21, 0.1, 0.15
    S = [(-1.0, 0.0, 0.02), (-0.9, 0.6, 0.08), (-0.12, 0.93, h), (0.12, 0.93, h), (0.9, 0.6, 0.08), (1.0, 0.0, 0.02)]
    def ring(x, f, y): return [(x * L, -w, 0), (x * L, -w * (1 - 0.72 * y / h), y), (x * L, w * (1 - 0.72 * y / h), y), (x * L, w, 0)]
    R = [ring(*s) for s in S]
    for i in range(5):
        c = WHITE if i == 2 else HOT
        for a, b, out in ((0, 1, (0, -1, 0.3)), (1, 2, (0, 0, 1)), (3, 2, (0, 1, 0.3))):
            k.face('paint', [R[i][a], R[i + 1][a], R[i + 1][b], R[i][b]], lambda u, v, y: dim(c, 0.72 if y < 0.02 else 1.0), out)
    for r, s in ((R[0], -1), (R[-1], 1)): k.face('paint', r, dim(HOT, 0.8), (s, 0, 0))
    k.box('paint', -0.23, 0.23, -0.115, 0.115, 0.0, 0.014, dim(HOT, 0.62))
    return shaded(k, reach=0.3)


def _cone(k, turn=None):
    C = lambda y: WHITE if 0.17 < y < 0.27 else HOT
    n = 8; prof = [(0.105, 0.03), (0.076, 0.165), (0.0755, 0.17), (0.056, 0.265), (0.055, 0.27), (0.03, 0.385), (0.0, 0.39)]
    t, w = math.atan2(0.11, 0.385), -0.4                             # (fallen: it rests on its foot's edge and its tip, a little askew)
    def way(u, v, y):
        if turn is None: return u, v, y
        a = u * math.sin(t) + y * math.cos(t); return a * math.cos(w) - v * math.sin(w), a * math.sin(w) + v * math.cos(w), u * math.cos(t) - y * math.sin(t)
    def lay(p):
        if turn is None: return p
        a, b, c = way(p[0], p[1], p[2] - 0.16); return a, b, c + 0.14 * math.cos(t) - 0.16 * math.sin(t)
    for i in range(len(prof) - 1):
        (r0, y0), (r1, y1) = prof[i], prof[i + 1]
        if y1 - y0 < 0.002 and r1 > 0.001: continue
        c = C((y0 + y1) / 2)
        for q in range(n):
            a, b = 2 * math.pi * q / n, 2 * math.pi * (q + 1) / n; m = (a + b) / 2
            pts = [(r0 * math.cos(a), r0 * math.sin(a), y0), (r0 * math.cos(b), r0 * math.sin(b), y0), (r1 * math.cos(b), r1 * math.sin(b), y1), (r1 * math.cos(a), r1 * math.sin(a), y1)]
            out = way(math.cos(m), math.sin(m), 0.2)
            k.face('paint', [lay(p) for p in (pts if r1 > 0.001 else pts[:3])], lambda u, v, y, c=c: dim(c, 0.9 if turn is None and y < 0.06 else 1), out)
    if turn is None: k.box('paint', -0.14, 0.14, -0.14, 0.14, 0.0, 0.03, dim(HOT, 0.72))
    else:
        sq = ((-0.14, -0.14), (0.14, -0.14), (0.14, 0.14), (-0.14, 0.14))
        for y, up, c in ((0.0, -1, 0.42), (0.03, 1, 0.74)): k.face('paint', [lay((a, b, y)) for a, b in sq], dim(HOT, c), way(0, 0, up))
        for q in range(4):
            a, b = sq[q], sq[(q + 1) % 4]; o = (a[0] + b[0], a[1] + b[1], 0)
            if way(*o)[2] > -0.5 * abs(o[0] + o[1]): k.face('paint', [lay((*a, 0.0)), lay((*b, 0.0)), lay((*b, 0.03)), lay((*a, 0.03))], dim(HOT, 0.66), way(*o))
    return shaded(k, reach=0.3)


def cone(): return _cone(Kit())
def conedown(): return _cone(Kit(), 1)


def stake():
    """A thin dark stick in the grass, a hand of old tape at its top."""
    k = Kit(); rod(k, 'paint', [(0, 0, -0.2), (0.01, 0.0, 0.3), (0.045, 0.01, 0.92)], 0.014, [0x5d4d40, 0x75604e, 0x8a7562], n=4, caps='z')
    rod(k, 'paint', [(0.034, 0.008, 0.76), (0.042, 0.009, 0.86)], 0.019, [WHITE, dim(WHITE, 0.94)], n=4); return k


def neonstake():
    """The fluorescent stake behind the white blocks of the finish straight."""
    k = Kit(); rod(k, 'paint', [(0, 0, -0.2), (0, 0, 0.8), (0.015, 0.0, 1.85)], 0.02, [dim(NEON, 0.7), NEON, NEON], n=5, caps='z'); return k


def netsign():
    """A sheet in a plastic sleeve tied to the net: grey lines for its text, nothing to be read. y = 0 its middle."""
    k = Kit(); w, h = 0.21, 0.297
    P = lambda u, y: (u, -0.012 - 0.02 * math.cos(u / w * 2.4) + 0.02, y)
    for a, b in ((-w / 2, 0), (0, w / 2)):
        for out, d in ((FRONT, 0), (BACK, 0.003)): k.face('paint', [(P(u, y)[0], P(u, y)[1] + d, y + 0.02 * u) for u, y in ((a, -h / 2), (b, -h / 2), (b, h / 2), (a, h / 2))], 0xe4e2da if a < 0 else 0xeeece6, out)
    for i, (y, e) in enumerate(((0.1, 0.05), (0.05, 0.08), (0.02, 0.075), (-0.01, 0.08), (-0.04, 0.06))): k.face('paint', [(-0.08, -0.02, y - (0.012 if i == 0 else 0.005)), (e, -0.02, y - (0.012 if i == 0 else 0.005)), (e, -0.02, y + (0.012 if i == 0 else 0.005)), (-0.08, -0.02, y + (0.012 if i == 0 else 0.005))], 0x8d9095 if i else 0x9c4a44, FRONT)
    return k


def redsign():
    """A small red plate with a white bar on a post of the fence. y = 0 its middle."""
    k = Kit(); w, h = 0.25, 0.3
    k.box('paint', -w / 2, w / 2, -0.055, -0.045, -h / 2, h / 2, RED, skip=''); quad(k, 'paint', 0, -0.058, 0.02, 0.17, 0.05, WHITE)
    for y in (-0.12, 0.12): quad(k, 'paint', 0, -0.057, y, 0.02, 0.02, ZINC)
    return k


def whitebox():
    """The white box on three legs on the roof of the graffiti shelter: a light or a camera of the race control."""
    k = Kit()
    for a in (0.3, 2.4, 4.5): rod(k, 'paint', [(0.42 * math.cos(a), 0.42 * math.sin(a), 0), (0.03 * math.cos(a), 0.03 * math.sin(a), 0.46)], 0.016, [0x9a9fa3, ZINC], n=4)
    rod(k, 'paint', [(0, 0, 0.44), (0, 0, 1.0)], 0.028, [ZINC, 0xd5d6d3], n=6)
    k.box('paint', -0.34, 0.34, -0.2, 0.16, 0.95, 1.38, lambda u, v, y: 0xd2d2cb if y < 1.1 else WHITEW, skip='')
    k.box('paint', -0.38, 0.38, -0.27, 0.19, 1.38, 1.405, dim(WHITEW, 0.95), skip='')
    quad(k, 'paint', -0.1, -0.203, 1.17, 0.3, 0.26, 0x5e666d); quad(k, 'paint', 0.2, -0.203, 1.17, 0.14, 0.26, 0x9aa1a5)
    rod(k, 'paint', [(0.12, 0.05, 1.4), (0.12, 0.05, 1.62)], 0.02, [ZINC, WHITEW], n=5); k.box('paint', 0.05, 0.19, -0.06, 0.12, 1.6, 1.7, WHITEW, skip='')
    return shut(k)


# ---------------------------------------------------------------- poles
def netpost():
    """The old concrete pole in the pines, square and tapering, leaning along the track; a flood lamp on its head and a crown of
    dead wires under it. (The photographs show concrete, not timber.)"""
    k = Kit(); H, lean = 8.4, 0.62
    at = lambda y: (lean * y / H, 0.05 * y / H, y); wid = lambda y: 0.25 - 0.1 * y / H
    ys = [-0.4, 0.5, 2.6, 5.4, H]
    for a, b in zip(ys, ys[1:]):
        A, B = Vector(at(a)), Vector(at(b)); ra, rb = wid(a) / 2, wid(b) / 2; ch = 0.7
        def ring(c, r): return [(c[0] + r * x, c[1] + r * z, c[2]) for x, z in ((-ch, -1), (ch, -1), (1, -ch), (1, ch), (ch, 1), (-ch, 1), (-1, ch), (-1, -ch))]
        p, q = ring(A, ra), ring(B, rb)
        for i in range(8):
            j = (i + 1) % 8; m = ((p[i][0] + p[j][0]) / 2 - A[0], (p[i][1] + p[j][1]) / 2 - A[1], 0)
            k.face('concrete', [p[i], p[j], q[j], q[i]], lambda u, v, y: dim(mixed(0xa3a6a0, MOSS, 0.45 if y < 0.6 else 0.2 if v > 0 else 0.05), 0.82 if y < 0.6 else 1.03 if y > 6 else 0.94), m)
    t = at(H); k.face('concrete', [(t[0] + x * 0.07, t[1] + z * 0.07, H) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], CONC, UP)
    c = at(6.35)
    ring = [(c[0] + 0.15 * math.cos(q * math.pi / 3), c[1] + 0.15 * math.sin(q * math.pi / 3), 6.35 + 0.02 * math.sin(q * 2.1)) for q in range(7)]
    rod(k, 'paint', ring, 0.016, 0x8d8a82, n=3)
    for q in range(11):
        a = q * 2 * math.pi / 11 + 0.2; l = 0.75 + 0.2 * math.sin(q * 2.7); d = 0.1 + 0.16 * abs(math.sin(q * 1.9))
        rod(k, 'paint', [(c[0] + 0.14 * math.cos(a), c[1] + 0.14 * math.sin(a), 6.36), (c[0] + l * 0.6 * math.cos(a), c[1] + l * 0.6 * math.sin(a), 6.33 - d * 0.3), (c[0] + l * math.cos(a), c[1] + l * math.sin(a), 6.33 - d)], 0.007, 0x8a7566, n=3)
    b = at(5.95); slab(k, 'paint', (b[0] - 0.42, -0.06, 5.95), (b[0] + 0.3, -0.06, 6.0), 0.05, 0.05, IRON, IRON, side=(0, 0, 1))                      # a stub of its old cross arm
    slab(k, 'paint', (t[0] - 0.02, -0.02, H - 0.12), (t[0] - 0.36, -0.12, H - 0.06), 0.05, 0.03, 0x8f979e, 0x8f979e, side=(0, 0, 1))
    L = Vector((t[0] - 0.45, -0.17, H - 0.1)); X, Y, Z = Vector((0.82, -0.25, -0.12)).normalized(), Vector((0.1, 0.55, -0.83)), None
    Y = (Y - X * Y.dot(X)).normalized(); Z = X.cross(Y)                                                                  # (the lamp: a flat dark box looking down at the track)
    if Z[2] > 0: Z = -Z
    q = lambda a, b, o: tuple(L + X * a * 0.19 + Y * b * 0.14 + Z * o)
    k.face('paint', [q(-1, -1, 0.05), q(1, -1, 0.05), q(1, 1, 0.05), q(-1, 1, 0.05)], 0x51555b, tuple(Z)); k.face('lamp', [q(-0.8, -0.78, 0.056), q(0.8, -0.78, 0.056), q(0.8, 0.78, 0.056), q(-0.8, 0.78, 0.056)], LIT, tuple(Z))
    k.face('paint', [q(-1, -1, -0.03), q(1, -1, -0.03), q(1, 1, -0.03), q(-1, 1, -0.03)], 0x5a5e64, tuple(-Z))
    for a, b, o in ((((-1, -1), (1, -1)), 0, -Y), (((-1, 1), (1, 1)), 0, Y), (((-1, -1), (-1, 1)), 0, -X), (((1, -1), (1, 1)), 0, X)): k.face('paint', [q(*a[0], -0.03), q(*a[1], -0.03), q(*a[1], 0.05), q(*a[0], 0.05)], 0x4c5056, tuple(o))
    rod(k, 'paint', [tuple(L), (t[0] - 0.24, -0.1, H - 0.38), (t[0] - 0.09, -0.08, H - 0.5)], 0.008, 0x4a4a4c, n=3)
    return shut(k)


def woodpole():
    """A grey timber pole on a concrete stub, 6.5 m, an iron hook with its insulator near the top, facing the track."""
    k = Kit(); H = 6.5
    rod(k, 'wood', [(0, 0, -0.05), (0.02, 0, 2.2), (0.06, 0.01, H)], [0.115, 0.105, 0.085], [dim(OLDWOOD, 0.8), OLDWOOD, dim(OLDWOOD, 1.08)], n=8, caps='z')
    for f in k.f:                                                    # (its grain stands up the pole, not round it)
        h = math.hypot(f.n[0], f.n[2])
        if h > 0.5: f.uv = [(p[1], (p[0] * f.n[2] - p[2] * f.n[0]) / h) for p in f.p]
    slab(k, 'concrete', (-0.19, 0.02, -0.4), (-0.17, 0.02, 1.35), 0.15, 0.17, mixed(CONC2, MOSS2, 0.4), CONC2)
    for y in (0.55, 1.1): rod(k, 'paint', [(-0.08, 0.01, y), (-0.08, 0.01, y + 0.045)], 0.19, RUST2, n=8)
    for s in (-1, 1):
        rod(k, 'paint', [(0.06 + s * 0.07, 0, H - 0.32), (0.06 + s * 0.2, -0.02, H - 0.34), (0.06 + s * 0.2, -0.02, H - 0.2)], 0.011, RUST2, n=4)
        k.lathe('paint', 0.06 + s * 0.2, -0.02, [(0.018, H - 0.24), (0.042, H - 0.22), (0.036, H - 0.15), (0.02, H - 0.12)], 0xe2e0d6, n=6)
    return shut(k)


def lamppole():
    """The wood's street lamps: a slim zinc pole, one arm towards the track, a flat head. Its light looks down at (0, -1.5)."""
    k = Kit(); H = 9.0
    rod(k, 'paint', [(0, 0, -0.1), (0, 0, 1.4), (0, 0, 1.42), (0, 0, H - 0.5)], [0.085, 0.08, 0.06, 0.042], [dim(ZINC, 0.8), dim(ZINC, 0.95), ZINC, dim(ZINC, 1.04)], n=8)
    rod(k, 'paint', [(0, 0, H - 0.5), (0, -0.08, H - 0.12), (0, -0.4, H + 0.1), (0, -1.05, H + 0.2)], 0.034, dim(ZINC, 1.02), n=6)
    k.box('paint', -0.13, 0.13, -1.62, -0.98, H + 0.17, H + 0.25, dim(ZINC, 0.92), skip=''); k.face('lamp', [(-0.1, -1.56, H + 0.166), (0.1, -1.56, H + 0.166), (0.1, -1.14, H + 0.166), (-0.1, -1.14, H + 0.166)], LIT, DOWN)
    k.box('paint', -0.05, 0.05, -0.092, -0.07, 0.7, 1.05, dim(ZINC, 0.7), skip='s')
    return shut(k)


def cable():
    """A slack black cable, 7 m, its ends at y = 0: stretched along u to the gap between two poles."""
    k = Kit(); n = 8; rod(k, 'paint', [(-3.5 + 7 * i / n, 0, -0.36 * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)], 0.011, 0x55565a, n=3); return k


if __name__ == '__main__':
    bake('fences', {f.__name__: f for f in (
        pipefence, pipefencefar, pipefenceb, pipefenceend, catch, catchfar, catchpost, trapfence, trapfencefar, trapfence6, trapfence6far, trappost, catchflat, catchflatfar, trapflat, trapflatfar, chainlink, chainlinkfar,
        rail2, rail2far, rail2foot, rail2footfar, rail3, rail3far, rail3w, rail3wfar, railend, railendb, whiterail, whiterailfar, whiterailshort, tubegate, meshgate, yellowgate, greengate,
        redmark, cone, conedown, stake, neonstake, netsign, redsign, whitebox, netpost, woodpole, lamppole, cable)})
