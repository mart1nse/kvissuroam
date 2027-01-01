"""What stands between Biķernieki's start straight and the speedway's oval (Martin, 1 Jan 2027: "detail everythign in between with high quality in blender"), after his
slanted photograph of the place: the thin green fence with its red creeper, the white blocks at the road's mouth, the hut on legs, the yard's boxes, the slim white poles,
worn kerb stones, grit and weeds.

    /path/to/python-with-bpy tools/riga/between/blender/things.py [names]       # with names: only those are made, nothing written

-> public/data/riga/bake/between.bin; where each stands: tools/riga/between/plan.py. Kit and worn surfaces are the circuit's own (bik.py, dress.py, rxbank.py).
u runs along a thing's front (+u the looker's left), v away from who looks at it, its foot y = 0. The photograph is looked at only; nobody, no real firm's name."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', '..', 'speedway', 'blender')]
from oval_kit import *                                            # noqa: E402,F401,F403
from dress import *                                               # noqa: E402,F401,F403
from rxbank import tussock                                        # noqa: E402
from graffiti import leaf, GREENS, REDS, TURNING               # noqa: E402
from more import noise                                            # noqa: E402

PGREEN, PGREEN2 = 0x6f9078, 0x587862
PALE, GREYB, INKY = 0xe4e3dd, 0xa9b0b6, 0x4a4f58
DONE = lambda k, reach=.7, strength=.55, rays=18: shaded(k, reach, strength, 0.0, rays)


def rodz(k, a, b, r, col, n=5): k.tube('paint', [a, b], r, col, n)


# ---------------------------------------------------------------- the thin green fence, a bay of 2.5 m
FL, FH = 2.5, 1.63


def gbase(k, near=True):
    e = FL / 2; c = lambda u, v, y: mixed(0x7d7a66, PGREEN, min(1, max(0, y / .35)))
    k.box('paint', -e - .03, -e + .03, -.02, .04, -.3, FH + .06, c, skip='b')
    if near:
        k.box('paint', -e - .036, -e + .036, -.026, .046, FH + .06, FH + .085, INKY, skip='b')
        for y in (.3, .95, 1.5): k.box('paint', -e - .045, -e + .045, -.036, -.02, y - .02, y + .02, GALV, skip='s')
        for y in (.18, .62, 1.06, 1.5):                              # (the panel's folds, which stiffen it)
            k.face('paint', [(-e, -.022, y - .03), (e, -.022, y - .03), (e, -.045, y), (-e, -.045, y)], PGREEN2, FRONT); k.face('paint', [(-e, -.045, y), (e, -.045, y), (e, -.022, y + .03), (-e, -.022, y + .03)], dim(PGREEN, 1.08), (0, -.7, .7))
    k.face('mesh', [(-e, -.022, .05), (e, -.022, .05), (e, -.022, FH), (-e, -.022, FH)], lambda u, v, y: mixed(0x87856f, PGREEN, min(1, y / .5)), FRONT, uv=[(-e * .05 / .06, .05), (e * .05 / .06, .05), (e * .05 / .06, FH), (-e * .05 / .06, FH)])


def gfence():
    k = Kit(seed=1); gbase(k); DONE(k, .4, .4, 12); return wear(k, 'gfence')
def gfencefar(): k = Kit(); gbase(k, False); return k


def grown(seed, full, cols, rare, share, n):
    """A bay with creeper: `full` how high it hides the net at u (0 to 1 of the bay); a loose mat behind, hands of leaflets over it on both sides, whips above the top."""
    k = Kit(seed=seed); gbase(k); wear(k, 'gfence'); r = k.rnd; e = FL / 2; m = 12; U = [-e + FL * j / m for j in range(m + 1)]; base = mixed(cols[0], 0x6a5a48, .45)
    top = [max(.02, full((u + e) / FL) * (FH + .1) * (.95 if j % 2 else .74) - .05) for j, u in enumerate(U)]; top[-1] = top[0]
    shade = lambda u, v, y: dim(mixed(base, r.choice(cols), .5 * r.random()), .30 + .24 * r.random() + .14 * min(1, y / FH))
    for s, v in ((-1, -.07), (1, .05)):
        for a, b in zip(range(m), range(1, m + 1)):
            if max(top[a], top[b]) < .12: continue
            k.face('paint', [(U[a], v, 0), (U[b], v, 0), (U[b], v + s * .04, top[b] * .55), (U[a], v + s * .04, top[a] * .55)], shade, (0, s, 0)); k.face('paint', [(U[a], v + s * .04, top[a] * .55), (U[b], v + s * .04, top[b] * .55), (U[b], -.01, top[b]), (U[a], -.01, top[a])], shade, (0, s, .4))
    for j in range(n):
        q = (j * .618 + .13 * r.random()) % 1; h = full(q) * (FH + .1); s = -1 if r.random() < .6 else 1; y = h * (1 - r.random() ** 1.5 * .95) + .04; u = -e + FL * q
        if h < .1: continue
        P = (u, -.01 + s * (.085 + .06 * r.random()), y); size = r.uniform(.13, .19); col = dim(r.choice(rare if r.random() < share else cols), r.uniform(.84, 1.14)); tu = r.uniform(-.6, .6); ro = (math.pi if s > 0 else 0) + r.uniform(-.4, .4)
        for w in (-1, 0, 1): leaf(k, P, size * (1 if w == 0 else .84), tu + w * r.uniform(.75, 1), r.uniform(.15, .6), dim(col, r.uniform(.94, 1.06)), ro + w * .15)
    for _ in range(6):                                              # whips that found nothing more to hold
        q = r.random(); h = full(q) * (FH + .1)
        if h < .9: continue
        u = -e + FL * q; d = r.uniform(-.25, .25); t = h + r.uniform(.15, .4); k.tube('paint', [(u, -.02, h - .1), (u + d * .5, -.05, t - .06), (u + d, -.14, t)], .006, 0x8b6a55, 3)
        for z in (.35, .7, 1): leaf(k, (u + d * z, -.05 - .09 * z, h + (t - h) * z), .09, r.uniform(-.8, .8), .5, r.choice(cols), r.uniform(-1, 1))
    return shaded(k, .3, .4, 0.0, 12)


AUT = (0xa8503f, 0xb9643f, 0x94443e, 0xc98047, 0xb5573c, 0xd19a52); OLIVE = (0x8a8f55, 0xa3a05c, 0x77834e)
full1 = lambda q: .80 + .17 * math.sin(q * 2 * math.pi * 2 + 1) + .05 * math.sin(q * 2 * math.pi * 5)
full2 = lambda q: max(.0, .52 + .46 * math.sin(q * 2 * math.pi + 2.2) + .07 * math.sin(q * 2 * math.pi * 4))
full3 = lambda q: max(.0, .36 + .3 * math.sin(q * 2 * math.pi * 1 + .4) + .1 * math.sin(q * 2 * math.pi * 3))
def gcreep1(): return grown(31, full1, AUT, OLIVE, .18, 400)
def gcreep2(): return grown(32, full2, AUT, OLIVE, .30, 290)
def gcreep3(): return grown(33, full3, OLIVE, AUT, .40, 200)


def grownfar(full, cols, seed):
    k = Kit(seed=seed); gbase(k, False); r = k.rnd; e = FL / 2; m = 8; U = [-e + FL * j / m for j in range(m + 1)]; T = [full((u + e) / FL) * (FH + .18) + (.07 if j % 2 else -.05) for j, u in enumerate(U)]; T[-1] = T[0]; c = [dim(r.choice(cols), r.uniform(.85, 1.1)) for _ in U]; c[-1] = c[0]
    col = lambda u, v, y: dim(c[min(m, max(0, round((u + e) / FL * m)))], .62 + .4 * min(1, y / 1.2))
    for v, o in ((-.1, FRONT), (.08, BACK)):
        for j in range(m): k.face('paint', [(U[j], v, 0), (U[j + 1], v, 0), (U[j + 1], v * .5, max(.02, T[j + 1])), (U[j], v * .5, max(.02, T[j]))], col, o)
    return k
def gcreep1far(): return grownfar(full1, AUT, 1)
def gcreep2far(): return grownfar(full2, AUT, 2)
def gcreep3far(): return grownfar(full3, OLIVE, 3)


def gcloth(near=True):
    """The long faded cloth on the fence, red gone orange, its lower edge torn free and blown in."""
    k = Kit(seed=5); gbase(k, near)
    if near: wear(k, 'gfence')
    e = FL / 2; nu, nv = (18, 7) if near else (4, 1); r = k.rnd; W = 2 * math.pi / FL
    def P(i, j):
        u = -e + FL * i / nu; t = j / nv; y = FH - .05 - t * 1.22 - (.03 * math.sin(u * W * 3) + .05 * max(0, math.sin(u * W * 2 + 1)) * t if near else 0); return (u, -.078 - (.035 * math.sin(u * W * 4 + t * 2) * t + .05 * t * t * (1 + math.sin(u * W * 1 + 2)) if near else 0), y)
    col = lambda u, v, y: dim(mixed(0xc06a4c, 0xd59a70, .5 + .5 * math.sin(u * W * 2 + y * 3)), .8 + .2 * min(1, y / 1.2))
    for i in range(nu):
        for j in range(nv): k.face('sheet', [P(i, j + 1), P(i + 1, j + 1), P(i + 1, j), P(i, j)], col, FRONT)
    if near:
        for i in range(0, 9): u = -e + FL * (i + .5) / 9; k.box('paint', u - .008, u + .008, -.088, -.02, FH - .09, FH - .05, PALE, skip='s')
    return k
def gclothfar(): return gcloth(False)


def gend():
    k = Kit(); c = lambda u, v, y: mixed(0x7d7a66, PGREEN, min(1, max(0, y / .35))); k.box('paint', -.03, .03, -.02, .04, -.3, FH + .06, c, skip='b'); k.box('paint', -.036, .036, -.026, .046, FH + .06, FH + .085, INKY, skip='b'); return wear(DONE(k), 'gend')


# ---------------------------------------------------------------- the white blocks at the road's mouth
def block(seed, L, H):
    """A cast block, its edges chamfered and knocked off, white paint worn through at the foot and the corners, a lifting eye in its top."""
    k = Kit(seed=seed); r = k.rnd; h, D, c = L / 2, .62, .05; col = lambda u, v, y: mixed(mixed(0x938d80, 0xe7e6e0, min(1, max(0, (y - .04) / .22 + .5 * noise(u * 3, v * 3 + y * 2, seed)))), 0xa7a195, .35 * max(0, noise(u * 1.7 + 3, y * 2.1, seed + 4)))
    n = 8; us = [-h + L * i / n for i in range(n + 1)]; ys = (0, .1, .3, H - c)
    for v, o in ((0, FRONT), (D, BACK)):
        for a, b in zip(us, us[1:]):
            for p, q in zip(ys, ys[1:]): k.face('concrete', [(a, v, p), (b, v, p), (b, v, q), (a, v, q)], col, o)
            w = c if v == 0 else -c; k.face('concrete', [(a, v, H - c), (b, v, H - c), (b, v + w, H), (a, v + w, H)], col, (0, o[1], 1))
    for s in (-1, 1):
        for p, q in zip(ys, ys[1:]): k.face('concrete', [(s * h, 0, p), (s * h, D, p), (s * h, D, q), (s * h, 0, q)], col, (s, 0, 0))
        k.face('concrete', [(s * h, 0, H - c), (s * h, D, H - c), (s * (h - c), D - c, H), (s * (h - c), c, H)], col, (s, 0, 1))
    for a, b in zip(us, us[1:]): k.face('concrete', [(max(a, -h + c), c, H), (min(b, h - c), c, H), (min(b, h - c), D - c, H), (max(a, -h + c), D - c, H)], lambda u, v, y: dim(col(u, v, y), 1.04), UP)
    for s in (-1, 1): k.tube('paint', [(s * L * .25 - .05, D / 2, H - .02), (s * L * .25 - .04, D / 2, H + .06), (s * L * .25 + .04, D / 2, H + .06), (s * L * .25 + .05, D / 2, H - .02)], .011, RUST, 4)
    for i in range(7): u = r.uniform(-h + .1, h - .3); y = r.uniform(.15, H - .2); l = r.uniform(.1, .45); k.face('paint', [(u, -.003, y), (u + l, -.003, y + r.uniform(-.03, .03)), (u + l, -.003, y + .02), (u, -.003, y + .03)], 0x8d8a86, FRONT)
    return wear(DONE(k, .5, .5), 'block')
def mblock1(): return block(11, 2.4, .86)
def mblock2(): return block(12, 1.5, .86)


# ---------------------------------------------------------------- corrugated boxes
def ribs(k, a, b, v, y0, y1, col, out, axis='u', pitch=.28, deep=.035):
    """A trapezoid sheet from a to b along u (or along v, axis 'v') in the plane v (or u)."""
    n = max(1, round((b - a) / pitch)); w = (b - a) / n; o = out[1] if axis == 'u' else out[0]; X = (lambda s, d, y: (s, v - o * d, y)) if axis == 'u' else (lambda s, d, y: (v - o * d, s, y))
    for i in range(n):
        q = [(a + w * (i + t), d) for t, d in ((0, 0), (.3, 0), (.45, deep), (.85, deep), (1, 0))]
        for (s0, d0), (s1, d1) in zip(q, q[1:]): k.face('paint', [X(s0, d0, y0), X(s1, d1, y0), X(s1, d1, y1), X(s0, d0, y1)], col, out)


def box20(c, seed, near=True, doors=True):
    k = Kit(seed=seed); h, D, H = 3.03, 2.44, 2.59; r = k.rnd; col = lambda u, v, y: dim(c, .80 + .2 * min(1, y / .7)); fr = dim(c, .9)
    for s in (-1, 1):
        for v in (.05, D - .25): k.box('concrete', s * 2.6 - .12, s * 2.6 + .12, v, v + .2, -.15, .1, CONC2, skip='b')
    if not near: k.box('paint', -h, h, 0, D, .1, H + .1, col, skip='b'); return DONE(k, .6, .4, 8)
    Y0, Y1 = .1, H + .1
    for u in (-h, h - .1):
        for v in (0, D - .1): k.box('paint', u, u + .1, v, v + .1, Y0, Y1, fr, skip='b')
    for v in (0, D - .08): k.box('paint', -h + .1, h - .1, v, v + .08, Y0, Y0 + .15, fr, skip=''); k.box('paint', -h + .1, h - .1, v, v + .08, Y1 - .09, Y1, fr, skip='')
    for u in (-h, h - .08): k.box('paint', u, u + .08, .1, D - .1, Y0, Y0 + .15, fr, skip=''); k.box('paint', u, u + .08, .1, D - .1, Y1 - .09, Y1, fr, skip='')
    ribs(k, -h + .1, h - .1, .025, Y0 + .15, Y1 - .09, col, FRONT); ribs(k, -h + .1, h - .1, D - .025, Y0 + .15, Y1 - .09, col, BACK); ribs(k, .1, D - .1, h - .025, Y0 + .15, Y1 - .09, col, (1, 0, 0), 'v')
    k.face('paint', [(-h + .05, .05, Y1 - .03), (h - .05, .05, Y1 - .03), (h - .05, D - .05, Y1 - .03), (-h + .05, D - .05, Y1 - .03)], dim(c, .9), UP)
    k.face('paint', [(-h + .03, .1, Y0 + .15), (-h + .03, D - .1, Y0 + .15), (-h + .03, D - .1, Y1 - .09), (-h + .03, .1, Y1 - .09)], dim(c, .96), (-1, 0, 0))
    for v in (.32, .95, 1.42, 2.08): rodz(k, (-h - .01, v, Y0 + .08), (-h - .01, v, Y1 - .04), .017, GALV); k.box('paint', -h - .05, -h + .02, v - .03, v + .15, 1.12, 1.17, GALV, skip='e')
    k.box('paint', -h + .02, -h + .034, D / 2 - .008, D / 2 + .008, Y0 + .15, Y1 - .09, INKY, skip='e')
    for _ in range(14): u = r.uniform(-2.8, 2.7); y = r.uniform(1.2, 2.5); l = r.uniform(.2, .9); k.face('paint', [(u, .022, y), (u + .03, .022, y), (u + .022, .022, y - l), (u + .005, .022, y - l)], mixed(c, RUST, .55), FRONT)
    return wear(DONE(k, .7, .5), 'container')
def ybox1(): return box20(0xe3e2dc, 1)
def ybox1far(): return box20(0xe3e2dc, 1, False)
def ybox2(): return box20(0x93a3ad, 2)
def ybox2far(): return box20(0x93a3ad, 2, False)


# ---------------------------------------------------------------- the hut on legs by the oval's fence
def deckhut(near=True):
    """Judges' hut: a pale ribbed box on steel legs, a flat grey roof a good way out over it, a band of window to the track, steps up at its side."""
    k = Kit(seed=8); W, D, F, H = 1.7, 2.3, 1.15, 2.3; c = 0xdedcd3; col = lambda u, v, y: dim(c, .86 + .14 * min(1, (y - F) / .6)); Y1 = F + H
    for u in (-W + .1, W - .1):
        for v in (.1, D - .1): k.box('concrete', u - .16, u + .16, v - .16, v + .16, -.2, .07, CONC2, skip='b'); k.box('paint', u - .05, u + .05, v - .05, v + .05, .07, F, STEEL, skip='bt')
    k.box('paint', -W, W, 0, D, F - .14, F, 0x7e868d, skip='')
    if not near:
        k.box('paint', -W, W, 0, D, F, Y1, col, skip='b'); k.box('paint', -W - .45, W + .45, -.5, D + .35, Y1, Y1 + .16, 0x9da2a6, skip=''); k.face('paint', [(-W + .2, -.01, F + .95), (W - .2, -.01, F + .95), (W - .2, -.01, F + 1.75), (-W + .2, -.01, F + 1.75)], 0x4f5b68, FRONT)
        k.face('paint', [(-W - 1.9, .7, 0), (-W - 1.9, 1.5, 0), (-W, 1.5, F), (-W, .7, F)], STEEL, (-1, 0, 1)); return DONE(k, .6, .4, 8)
    for s in (-1, 1): rodz(k, (s * (W - .1), .1, .15), (s * (W - .1), D - .1, F - .18), .018, GALV); rodz(k, (-(W - .1) * s, D - .1, .15), ((W - .1) * s, D - .1, F - .18), .018, GALV)
    WY0, WY1 = F + .95, F + 1.75
    ribs(k, -W + .06, W - .06, .0, F, WY0 - .05, col, FRONT, pitch=.2, deep=.022); ribs(k, -W + .06, W - .06, .0, WY1 + .05, Y1, col, FRONT, pitch=.2, deep=.022)
    ribs(k, -W + .06, W - .06, D, F, Y1, col, BACK, pitch=.2, deep=.022); ribs(k, .06, D - .06, W, F, Y1, col, (1, 0, 0), 'v', .2, .022)
    ribs(k, .06, .6, -W, F, Y1, col, (-1, 0, 0), 'v', .2, .022); ribs(k, 1.62, D - .06, -W, F, Y1, col, (-1, 0, 0), 'v', .2, .022); ribs(k, .6, 1.62, -W, F + 2.06, Y1, col, (-1, 0, 0), 'v', .2, .022)
    for u in (-W, W - .06):
        for v in (0, D - .06): k.box('paint', u - .006, u + .066, v - .006, v + .066, F, Y1, GREYB, skip='bt')
    # the window: a deep frame, three panes, two of them slid one behind the other
    k.box('paint', -W + .06, W - .06, -.04, .03, WY0 - .05, WY0, PALE, skip=''); k.box('paint', -W + .06, W - .06, -.04, .03, WY1, WY1 + .05, PALE, skip='')
    for i in range(4): u = -W + .06 + (2 * W - .18) * i / 3; k.box('paint', u, u + .06, -.04, .03, WY0, WY1, PALE, skip='bt')
    for i in range(3): a = -W + .12 + (2 * W - .18) * i / 3; b = a + (2 * W - .18) / 3 - .06; z = .04 + .03 * (i == 1); k.face('paint', [(a, z, WY0), (b, z, WY0), (b, z, WY1), (a, z, WY1)], lambda u, v, y: mixed(0x3e4955, 0x7c909f, (y - WY0) / .8), FRONT)
    # the door and the steps
    k.box('paint', -W - .02, -W + .03, .62, .68, F, F + 2.05, PALE, skip='b'); k.box('paint', -W - .02, -W + .03, 1.54, 1.6, F, F + 2.05, PALE, skip='b'); k.box('paint', -W - .02, -W + .03, .62, 1.6, F + 2, F + 2.06, PALE, skip='')
    k.face('paint', [(-W + .01, .68, F), (-W + .01, 1.54, F), (-W + .01, 1.54, F + 2), (-W + .01, .68, F + 2)], 0xbfc4c6, (-1, 0, 0)); k.box('paint', -W - .06, -W + .01, 1.42, 1.47, F + .95, F + 1.08, INKY, skip='e')
    k.box('paint', -W - .85, -W, .6, 1.62, F - .05, F, STEEL, skip='e'); n = 5
    for i in range(n): u = -W - .85 - .26 * i; y = F - .05 - (F - .05) * (i + 1) / (n + 1); k.box('paint', u - .28, u, .66, 1.56, y - .035, y, 0x9aa1a7, skip='')
    for v in (.63, 1.59):
        k.bar('paint', (-W - .85, v, F - .06), (-W - 2.2, v, .0), .04, .16, STEEL); rodz(k, (-W - .85, v, F - .05), (-W - .85, v, F + .95), .02, GALV); rodz(k, (-W - 2.15, v, 0), (-W - 2.15, v, .95), .02, GALV); rodz(k, (-W - .02, v, F + .95), (-W - .85, v, F + .95), .02, GALV); rodz(k, (-W - .85, v, F + .95), (-W - 2.15, v, .95), .02, GALV); rodz(k, (-W - .85, v, F + .45), (-W - 2.15, v, .45), .014, GALV)
    # the roof: a tray with a folded edge, a gutter pipe down one corner, an aerial
    k.box('paint', -W - .45, W + .45, -.5, D + .35, Y1 + .03, Y1 + .17, 0x9da2a6, skip='t'); k.face('paint', [(-W - .43, -.48, Y1 + .13), (W + .43, -.48, Y1 + .13), (W + .43, D + .33, Y1 + .13), (-W - .43, D + .33, Y1 + .13)], 0x7f8488, UP)
    for v in (.3, 1.1, 1.9): k.box('paint', -W - .4, W + .4, v, v + .06, Y1, Y1 + .03, OLDWOOD, skip='t')
    k.tube('paint', [(W + .3, D + .28, Y1 + .04), (W + .06, D + .06, Y1 - .25), (W + .06, D + .06, .2), (W + .2, D + .15, .08)], .035, GREYB, 6); rodz(k, (W - .2, D - .1, Y1 + .1), (W - .2, D - .1, Y1 + 1.5), .012, GALV, 4)
    for y in (.9, 1.15, 1.4): rodz(k, (W - .45, D - .1, Y1 + y), (W + .05, D - .1, Y1 + y), .006, GALV, 3)
    k.box('paint', -.95, -.45, -.16, -.01, Y1 - .42, Y1 - .12, INKY, skip='s')        # (a lamp under the eave)
    return wear(DONE(k, .9, .6), 'deckhut')
def deckhutfar(): return deckhut(False)


# ---------------------------------------------------------------- small things
def ycab(near=True):
    """Two tall switch cabinets on one dark plinth, a cable pipe up the back of them."""
    k = Kit(seed=3); k.box('concrete', -1.0, 1.0, -.06, .62, -.2, .1, 0x77757a, skip='b'); k.box('paint', -.95, .95, 0, .55, .1, .34, 0x55595f, skip='b')
    for u, w, h in ((-.48, .46, 1.72), (.48, .46, 1.72)):
        k.box('paint', u - w, u + w, -.01, .56, .34, h, lambda a, v, y: dim(0xe2e1da, .86 + .14 * min(1, (y - .3) / .5)), skip='b'); k.box('paint', u - w - .04, u + w + .04, -.06, .6, h, h + .07, 0xecece6, skip='' if near else 'b')
        if near:
            k.box('paint', u - .006, u + .006, -.015, -.009, .38, h - .04, 0x85898d, skip='sb'); k.box('paint', u + .05, u + .085, -.045, -.01, .95, 1.12, INKY, skip='s')
            for i in range(5): y = .46 + i * .045; k.face('paint', [(u - w + .08, -.013, y), (u - .06, -.013, y), (u - .06, -.03, y + .03), (u - w + .08, -.03, y + .03)], 0x9a9d9f, FRONT)
            k.face('paint', [(u + .16, -.013, 1.3), (u + .34, -.013, 1.3), (u + .25, -.013, 1.46)], YELLOW, FRONT)
            for y in (.5, 1.5): k.box('paint', u - w - .012, u - w, .0, .03, y, y + .1, 0x8a8d90, skip='e')
    k.tube('paint', [(.8, .62, 0), (.8, .62, 1.9), (.8, .5, 2.05)], .03, GREYB, 5); DONE(k, .5, .55)
    return wear(k, 'cabinets') if near else k
def ycabfar(): return ycab(False)


def ylamp(near=True):
    """A thin post of 6.2 m, a small flat head on a short arm."""
    k = Kit(); n = 7 if near else 3
    k.box('concrete', -.2, .2, -.2, .2, -.2, .05, CONC2, skip='b'); k.lathe('paint', 0, 0, [(.07, .04), (.066, 1.1), (.05, 1.2), (.035, 6.2)], GALV, n, cap=True); k.tube('paint', [(0, 0, 6.0), (0, -.35, 6.3), (0, -.9, 6.38)], .022, GALV, 5 if near else 3)
    k.box('paint', -.1, .1, -1.4, -.85, 6.34, 6.43, 0xc9ccce, skip=''); 
    if near: k.face('paint', [(-.08, -1.37, 6.337), (.08, -1.37, 6.337), (.08, -.92, 6.337), (-.08, -.92, 6.337)], 0xfff1d8, DOWN); k.box('paint', -.045, .045, -.078, -.06, .5, .85, 0x8b9195, skip='s')
    DONE(k, .4, .4, 10); return wear(k, 'lamp') if near else k
def ylampfar(): return ylamp(False)


def slimpole(near=True):
    """A slim white flag pole, 7 m, its rope and a small ball at the top; nothing flies on it."""
    k = Kit(); k.box('concrete', -.18, .18, -.18, .18, -.2, .04, CONC2, skip='b'); k.lathe('paint', 0, 0, [(.045, .03), (.045, 1.2), (.036, 1.25), (.026, 7.0)], 0xeeeeea, 7 if near else 3, cap=True)
    if near: k.lathe('paint', 0, 0, [(.01, 6.98), (.05, 7.03), (.05, 7.08), (.01, 7.13)], 0xd9c27a, 6); k.tube('paint', [(.05, -.02, 1.1), (.075, -.03, 3.6), (.045, -.02, 6.95)], .005, 0xcfd2d2, 3); k.box('paint', .03, .07, -.03, .01, 1.05, 1.2, GALV, skip=''); DONE(k, .4, .4, 10); return wear(k, 'flagpole')
    return k
def slimpolefar(): return slimpole(False)


def cube(seed, s, c):
    k = Kit(seed=seed); k.box('paint', -s, s, 0, s * 1.1, .08, s * 1.7, lambda u, v, y: dim(c, .84 + .16 * min(1, y / .4)), skip='b'); k.box('paint', -s - .03, s + .03, -.03, s * 1.1 + .03, s * 1.7, s * 1.7 + .05, dim(c, 1.04), skip='')
    for u in (-s + .05, s - .15): k.box('wood', u, u + .1, 0, s * 1.1, 0, .08, OLDWOOD, skip='b')
    k.box('paint', -s + .1, s - .1, -.012, 0, .2, s * 1.7 - .12, dim(c, .95), skip='sb'); k.box('paint', -.06, .06, -.03, -.01, s, s + .04, INKY, skip='s'); return wear(DONE(k, .5, .5), 'cube')
def ycube1(): return cube(1, .62, PALE)
def ycube2(): return cube(2, .5, 0xc9d3d8)


def bagheap():
    """Old sandbags thrown down beside four worn tyres."""
    k = Kit(seed=6); r = k.rnd; from_ = ((-.5, .2, 0), (.02, .1, 0), (.45, .35, 0), (-.25, .62, 0), (.3, .8, 0), (-.25, .32, .15), (.25, .42, .15), (.0, .7, .16), (.03, .45, .3))
    for u, v, y in from_: bagof(k, u, v, y, r.uniform(.5, .6), r.uniform(.3, .36), .17, r.uniform(-.7, .7) + (1.5 if r.random() < .3 else 0), dim(0xbcb097, r.uniform(.85, 1.08)))
    for u, v, y, R in ((1.1, .35, 0, .33), (1.12, .38, .2, .32), (1.75, .2, 0, .34), (-1.15, .55, 0, .33)):
        k.lathe('paint', u, v, [(R * .6, y + .02), (R * .97, y + .01), (R, y + .06), (R, y + .14), (R * .97, y + .195), (R * .6, y + .18), (R * .55, y + .1)], 0x34353a, 14, cap=False)
    return wear(DONE(k, .4, .6), 'tyreheap')


def leanboard():
    """A white board put up against the fence, two laths across its back, water stains down it."""
    k = Kit(seed=2); W, H, T = .95, 1.35, .24; X = lambda u, y, d=0: (u, .30 - T - .0 + T * y / H * 1.0 - d, y + .02); c = lambda u, v, y: mixed(0xe6e4dd, 0xa79d8c, .55 * max(0, noise(u * 2, y * 1.4, 3)) + .3 * max(0, 1 - y / .25))
    n = 6
    for i in range(n):
        for j in range(4):
            a, b, p, q = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n, H * j / 4, H * (j + 1) / 4
            k.face('paint', [X(a, p), X(b, p), X(b, q), X(a, q)], c, FRONT); k.face('paint', [X(a, p, -.02), X(b, p, -.02), X(b, q, -.02), X(a, q, -.02)], dim(0xcfcabd, .85), BACK)
    for s in (-1, 1): k.face('paint', [X(s * W, 0), X(s * W, 0, -.02), X(s * W, H, -.02), X(s * W, H)], 0x9b9488, (s, 0, 0))
    k.face('paint', [X(-W, H), X(W, H), X(W, H, -.02), X(-W, H, -.02)], 0xd8d4ca, UP); return wear(DONE(k, .5, .5), 'whiteboard')


def lid():
    """A concrete ring let into the ground, an iron lid on it, a ring of grit washed up round its foot."""
    k = Kit(seed=4); k.lathe('concrete', 0, 0, [(.78, -.1), (.76, .10), (.72, .13), (.46, .135)], CONC, 20, cap=False); k.lathe('paint', 0, 0, [(.46, .13), (.45, .15), (.30, .15), (.29, .142), (.1, .142), (.09, .15), (0.001, .15)], 0x6a605a, 20, cap=False)
    for i in range(8): a = i * math.pi / 4; k.bar('paint', (.12 * math.cos(a), .12 * math.sin(a), .15), (.43 * math.cos(a), .43 * math.sin(a), .15), .03, .014, 0x77695f)
    return wear(DONE(k, .4, .5), 'lid')


def whitepost():
    k = Kit(); k.box('paint', -.05, .05, -.05, .05, -.2, 1.15, lambda u, v, y: mixed(0xa89f90, 0xf0efea, min(1, max(0, y / .3))), skip='b'); k.box('paint', -.052, .052, -.052, .052, .78, .95, RED, skip='bt'); return wear(DONE(k), 'post')


def portaloo(near=True):
    k = Kit(seed=9); c = 0x86b2d0; W, D, H = .56, 1.14, 2.1; col = lambda u, v, y: dim(c, .84 + .16 * min(1, y / .5)); k.box('wood', -W - .03, W + .03, -.03, D + .03, 0, .1, 0x6d7075, skip='b')
    if not near: k.box('paint', -W, W, 0, D, .1, H, col, skip='b'); k.box('paint', -W - .03, W + .03, -.03, D + .03, H, H + .22, 0xe7ebec, skip='b'); return DONE(k, .5, .4, 8)
    for s in (-1, 1): ribs(k, .05, D - .05, s * W, .1, H, col, (s, 0, 0), 'v', .18, .02)
    ribs(k, -W + .05, W - .05, D, .1, H, col, BACK, pitch=.18, deep=.02); k.box('paint', -W, W, 0, .05, .1, H, dim(c, .92), skip='bn')
    for u in (-W, W - .05): k.box('paint', u - .004, u + .054, D - .05, D + .004, .1, H, dim(c, .9), skip='bt')
    k.box('paint', -.38, .42, -.025, 0, .16, 1.98, 0xe3e7e8, skip='sb'); ribs(k, -.3, .34, -.027, .3, .95, 0xd2d8da, FRONT, pitch=.16, deep=-.012); k.box('paint', -.3, -.18, -.055, -.025, 1.05, 1.2, INKY, skip='s'); k.box('paint', -.27, -.21, -.06, -.055, 1.13, 1.18, 0x6aa66a, skip='s')
    for i in range(5): k.box('paint', -.25, .3, -.032, -.025, 1.72 + i * .04, 1.735 + i * .04, 0x8d979c, skip='s')
    n = 6                                                            # a vaulted white roof
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n; p, q = [(-(W + .05) * math.cos(t), H + .02 + .24 * math.sin(t) ** .7) for t in (a, b)]; k.face('paint', [(p[0], -.05, p[1]), (q[0], -.05, q[1]), (q[0], D + .05, q[1]), (p[0], D + .05, p[1])], 0xe9eded, (-math.cos((a + b) / 2), 0, math.sin((a + b) / 2)))
        for v, o in ((-.05, FRONT), (D + .05, BACK)): k.face('paint', [(0, v, H + .02), (p[0], v, p[1]), (q[0], v, q[1])], 0xdde2e2, o)
    k.tube('paint', [(W - .12, D - .12, H), (W - .12, D - .12, H + .55)], .04, 0xdde2e2, 6); return wear(DONE(k, .5, .5), 'portaloo')
def portaloofar(): return portaloo(False)


def pallets():
    """Five pallets, not quite one on the other."""
    k = Kit(seed=14); r = k.rnd
    for j in range(5):
        y = .145 * j; x, v0 = r.uniform(-.05, .05), r.uniform(-.04, .04); c = dim(r.choice((0xa8977c, 0x978b78, 0xb5a07c)), r.uniform(.9, 1.1))
        for v in (0, .35, .7): k.box('wood', x - .6, x + .6, v0 + v, v0 + v + .1, y, y + .02, dim(c, .8), skip='b'); [k.box('wood', x + u, x + u + .14, v0 + v, v0 + v + .1, y + .02, y + .1, dim(c, .75), skip='tb') for u in (-.6, -.07, .46)]
        for i in range(7): u = x - .6 + i * .184; k.box('wood', u, u + .1, v0, v0 + .8, y + .1, y + .122, dim(c, r.uniform(.88, 1.1)), skip='')
    return wear(DONE(k, .3, .6), 'pallets')


def drum():
    """A wooden cable drum on its side, some black cable left on it."""
    k = Kit(seed=15); k.lathe('wood', 0, 0, [(.02, .0), (.55, .0), (.55, .05), (.2, .05)], OLDWOOD, 16, cap=False); k.lathe('paint', 0, 0, [(.33, .05), (.36, .1), (.34, .16), (.37, .22), (.35, .3), (.36, .38), (.33, .45)], 0x35363b, 14, cap=False); k.lathe('wood', 0, 0, [(.2, .45), (.55, .45), (.55, .5), (.06, .5)], 0xa4937a, 16, cap=False); k.lathe('paint', 0, 0, [(.06, .501), (.001, .46)], INKY, 10, cap=False)
    for i in range(4): a = i * math.pi / 2 + .4; k.lathe('paint', .3 * math.cos(a), .3 * math.sin(a), [(.03, .5), (.03, .515), (.001, .52)], RUST, 6, cap=False)
    return wear(DONE(k, .4, .55), 'drum')


# ---------------------------------------------------------------- along the tarmac's edge: kerb stones of 1 m, grit, weeds
def stone(seed, sunk=0.0, lean=0.0, gap=.012):
    """Cast kerb, 15 cm wide, 7 up: its upper edge broken here and there, earth in the joint, tilted a little by years of wheels. v 0 the tarmac's side."""
    k = Kit(seed=seed); r = k.rnd; h = .5 - gap / 2; T = .075 - sunk; n = 6; us = [-h + 2 * h * i / n for i in range(n + 1)]; bite = [r.uniform(.004, .014) + (.03 if r.random() < .22 else 0) for _ in us]
    col = lambda u, v, y: dim(mixed(mixed(0xa39f94, 0xbcb8ad, .5 + .5 * noise(u * 5, v * 9 + y * 7, seed)), 0x6f6a5a, max(0, 1 - y / .035) * .6), .92); Y = lambda v: T + lean * (v - .07)
    for i in range(n):
        a, b = us[i], us[i + 1]; p, q = bite[i], bite[i + 1]
        k.face('concrete', [(a, 0, -.06), (b, 0, -.06), (b, .003, Y(0) - q), (a, .003, Y(0) - p)], col, FRONT); k.face('concrete', [(a, .003, Y(0) - p), (b, .003, Y(0) - q), (b, q * 1.2, Y(0)), (a, p * 1.2, Y(0))], lambda u, v, y: dim(col(u, v, y), 1.1), (0, -.7, .7))
        k.face('concrete', [(a, p * 1.2, Y(0)), (b, q * 1.2, Y(0)), (b, .15, Y(.15)), (a, .15, Y(.15))], col, UP)
    k.face('concrete', [(-h, .15, -.06), (h, .15, -.06), (h, .15, Y(.15)), (-h, .15, Y(.15))], col, BACK)
    for s in (-1, 1): k.face('concrete', [(s * h, 0, -.06), (s * h, .15, -.06), (s * h, .15, Y(.15)), (s * h, .004, Y(0) - .01)], dim(0x6b665a, .8), (s, 0, 0))
    return dress(k)
def ekerb1(): return stone(1)
def ekerb2(): return stone(2, .012, .12)
def ekerb3(): return stone(3, .03, -.1)
def ekerb4(): return stone(4, .006, .05, .03)
def ekerbfar(): k = Kit(); k.face('concrete', [(-.5, 0, -.04), (.5, 0, -.04), (.5, 0, .07), (-.5, 0, .07)], dim(0xaaa69b, .9), FRONT); k.face('concrete', [(-.5, 0, .07), (.5, 0, .07), (.5, .15, .07), (-.5, .15, .07)], 0xb3afa4, UP); return k


def grit(seed, n, big, spread):
    """A handful of stones thrown off a gravel bed: each a knocked lump, flat side down."""
    k = Kit(seed=seed); r = k.rnd
    for _ in range(n):
        a, d = r.random() * 6.283, spread * r.random() ** .7; u, v = d * math.cos(a), d * math.sin(a); s = big * (.35 + .65 * r.random() ** 2); c = dim(r.choice((0xb4ada0, 0x9c968c, 0xc3b8a4, 0xa69a88, 0x8b8a8a)), r.uniform(.85, 1.1)); m = 5; t = r.random() * 6.28; st = r.uniform(.7, 1.3)
        R0 = [(u + s * st * r.uniform(.8, 1.1) * math.cos(t + 6.283 * i / m), v + s * r.uniform(.8, 1.1) * math.sin(t + 6.283 * i / m)) for i in range(m)]; top = (u + s * r.uniform(-.2, .2), v + s * r.uniform(-.2, .2), s * r.uniform(.55, .9)); y = s * r.uniform(.25, .45)
        for i in range(m):
            p, q = R0[i], R0[(i + 1) % m]; o = ((p[0] + q[0]) / 2 - u, (p[1] + q[1]) / 2 - v); l = math.hypot(*o) or 1
            k.face('concrete', [(*p, -.01), (*q, -.01), (*q, y)], dim(c, .78), (o[0] / l, o[1] / l, .2)); k.face('concrete', [(*p, -.01), (*q, y), (*p, y)], dim(c, .82), (o[0] / l, o[1] / l, .2)); k.face('concrete', [(*p, y), (*q, y), top], c, (o[0] / l * .6, o[1] / l * .6, 1))
    return dress(k)
def grit1(): return grit(1, 22, .030, .75)
def grit2(): return grit(2, 16, .045, .6)
def grit3(): return grit(3, 9, .07, .5)


def weeds(seed, kinds, n, spread, size):
    k = Kit(seed=seed); r = k.rnd
    for _ in range(n): a, d = r.random() * 6.283, spread * r.random(); tussock(k, d * math.cos(a), d * math.sin(a), 0, r, size * r.uniform(.7, 1.15), kinds, r.uniform(.8, 1.0))
    return k
def weed1(): return weeds(1, (0, 1, 5), 3, .16, .42)
def weed2(): return weeds(2, (6, 7, 5), 3, .2, .40)
def weed3(): return weeds(3, (1, 2, 3), 5, .32, .62)
def weed4(): return weeds(4, (7, 3, 0), 4, .3, .7)


def write_all(makers):
    kits = {}
    for name, fn in makers.items():
        if ONLY and name not in ONLY: continue
        kits[name] = fn(); print(f'{name:14s} {tris(kits[name]):6d} triangles')
    if not ONLY: write('between', kits)


if __name__ == '__main__':
    write_all({f.__name__: f for f in (gfence, gfencefar, gcreep1, gcreep1far, gcreep2, gcreep2far, gcreep3, gcreep3far, gcloth, gclothfar, gend, mblock1, mblock2, ybox1, ybox1far, ybox2, ybox2far, deckhut, deckhutfar, ycab, ycabfar, ylamp, ylampfar,
        slimpole, slimpolefar, ycube1, ycube2, bagheap, leanboard, lid, whitepost, portaloo, portaloofar, pallets, drum, ekerb1, ekerb2, ekerb3, ekerb4, ekerbfar, grit1, grit2, grit3, weed1, weed2, weed3, weed4)})
