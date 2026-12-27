"""What the local heroes have round them, made in Blender (Martin, 26 Dec 2026: "lifter and his equipment ... the disc golf family with their drinks and discs"):
the lifter's rack, bar and plates; the disc golf basket, discs and bag; the garden chair, the glass and the drinks table.

    /path/to/python-with-bpy tools/heroes/blender/gear.py [--samples 48] [--only bar]        (some 10 s; one unit: a file in /tmp to look at)

Shapes, baked shade and the file are tools/tartu/blender/street.py's own (see its head); this one writes public/data/heroes/gear.bin, read by
src/world/blenderkit.js. Here u is across, v forward (the game's -z) and y up. A piece in white takes the game's colour (a disc). No maker's name anywhere.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools/tartu/blender'))
import bpy, numpy as np
import street as S
from street import bar, pipe, poly, shade, strip, turned
S.OUT = os.path.join(ROOT, 'public/data/heroes')

W = 0xffffff
STEEL, STEELD, CHROME, KNURL = 0x342c4a, 0x272038, 0xc6cad2, 0x9da1aa
PINK, RUBBER = 0xd13a8c, 0x1d1d22
AFAR = False                                      # (a unit's plain form, for further off: few sides, no letters, no holes)
def afar(fn):
    def f(k):
        global AFAR; AFAR = True; fn(k); AFAR = False
    return f
def loose(k): k.low, k.floor = -9., [[(-9, -9, -6), (9, -9, -6), (9, 9, -6), (-9, 9, -6)]]        # (what is held or hangs: no ground under it)
_turned, _pipe = turned, pipe
def turned(k, prof, n, *a, look=None, **o):
    """street.py's; look: which way along the axis a flat ring looks, 1 or -1 (by itself: the way the outline goes)"""
    n = max(6, round(n * .34)) if AFAR else n; at = len(k.parts[o.get('to', 'body')]); _turned(k, prof, n, *a, **o)
    if look and look != (1 if prof[-1][1] >= prof[0][1] else -1):
        p = k.parts[o.get('to', 'body')]
        for i in range(at, len(p)): (V, F, O) = p[i][1]; p[i] = ('smooth', (V, F, [tuple(-x for x in q) for q in O]), p[i][2])
def pipe(k, path, r, n, *a, **o): return _pipe(k, path[::max(1, len(path) - 1)] if AFAR and len(path) < 9 else path, r, max(3, n // 3) if AFAR else n, *a, **o)

def letters(k, to, text, h, at, right, up, out, col, turn=None):
    """a word as flat faces: `at` its middle, right and up its own axes (u, v, y); turn: an angle about `out`"""
    if AFAR: return
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.size = h / .72; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 1; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); P = np.array([v.co[:] for v in me.vertices]); r, w = np.array(right, float), np.array(up, float)
    if turn: r, w = r * math.cos(turn) + w * math.sin(turn), w * math.cos(turn) - r * math.sin(turn)
    q = [[tuple(np.array(at) + r * P[i][0] + w * P[i][1]) for i in t.vertices] for t in me.loop_triangles]
    if q: k.parts[to].append(('quads', q, col, tuple(out)))
    bpy.data.objects.remove(o)
def lump(k, to, mid, half, col, e=.45, n=(18, 9), tilt=0., turn=0., puff=None):
    """a cushion: a box blown round (e: 0 a box, 1 a ball), tilted about u, turned about y"""
    f = lambda c, p: math.copysign(abs(c) ** p, c); V, F, O = [], [], []; a, b = math.cos(tilt), math.sin(tilt); ct, st = math.cos(turn), math.sin(turn)
    def at(i, j):
        th, ph = 2 * math.pi * i / n[0], math.pi * (j / n[1] - .5); u, v, y = f(math.cos(ph), e) * f(math.cos(th), e) * half[0], f(math.cos(ph), e) * f(math.sin(th), e) * half[1], f(math.sin(ph), max(e, .55)) * half[2]
        if puff: y *= 1 - puff * ((u / half[0]) ** 4 + (v / half[1]) ** 4) / 2
        v, y = v * a - y * b, v * b + y * a; u, v = u * ct - v * st, u * st + v * ct; return (mid[0] + u, mid[1] + v, mid[2] + y)
    for j in range(n[1] + 1):
        for i in range(n[0]): V.append(at(i, j))
    for j in range(n[1]):
        for i in range(n[0]): q = (j * n[0] + i, j * n[0] + (i + 1) % n[0], (j + 1) * n[0] + (i + 1) % n[0], (j + 1) * n[0] + i); F.append(q); O.append(tuple(np.mean([V[x] for x in q], 0) - np.array(mid)))
    k.parts[to].append(('smooth', S.weld(V, F, O), col))

# ------------------------------------------------------------------ the lifter's gym (src/world/janese.js, squatter.js: its places)
PLATE = {25: (.225, .067, 0xc02c37), 20: (.225, .054, 0x2a52a8), 15: (.225, .045, 0xd8ae2c), 10: (.225, .036, 0x33874c), 5: (.115, .03, 0xdedee2), 2.5: (.095, .022, 0x2b2b30)}
def disc_of(k, kg, u, g, to, cv=0., cy=0., axis='u', n=28, face=True, back=True, text=True, turn=0.):
    """a bumper plate from u outwards (g: which way), its middle at (cv, cy): a rounded rim, the dished web, a raised ring round the steel hub, its weight twice"""
    r, t, col = PLATE[kg]; big = r > .2; s = lambda a: u + g * a; dish = .006 if big else .003; hub = .046 if big else .036; f = shade(col, .93)
    turned(k, [(r - .007, s(.0)), (r, s(.007)), (r, s(t - .007)), (r - .007, s(t))], n, col, cv, cy, to=to, axis=axis, look=g)
    def side(at, d):                                          # d: 1 the outer face, -1 the inner one
        L = dict(to=to, axis=axis, look=g * d); turned(k, [(r - .007, s(at)), (r * .87, s(at)), (r * .85, s(at - d * dish))], n, col, cv, cy, **L); turned(k, [(r * .85, s(at - d * dish)), (hub + .022, s(at - d * dish))], n, f, cv, cy, **L)
        turned(k, [(hub + .022, s(at - d * dish)), (hub + .018, s(at - d * .001)), (hub, s(at - d * .001))], 14, col, cv, cy, **L); turned(k, [(hub, s(at - d * .001)), (hub - .004, s(at + d * .001)), (.0255, s(at + d * .001))], 14, CHROME, cv, cy, **L)
        if text and big:
            o = [0, 0, 0]; i = 'uv'.index(axis); o[i] = g * d; e = s(at - d * (dish - .0012)); rr = (r * .85 + hub + .022) / 2; rgt = -g * d if axis == 'v' else g * d
            for h in (0, 1):
                a = turn + math.pi * h; du, dy = -math.sin(a) * rr, math.cos(a) * rr; at3 = (e, cv + rgt * du, cy + dy) if axis == 'u' else (cv + rgt * du, e, cy + dy); rt = (0, rgt, 0) if axis == 'u' else (rgt, 0, 0)
                letters(k, to, f'{kg} KG', .034, at3, rt, (0, 0, 1), o, 0xf4f2f4 if kg != 15 else 0x2b2838, turn=a)
    if face: side(t, 1)
    if back: side(0, -1)
    return u + g * (t + .003)
def stack(k, kgs, u, g, to, cv=0., cy=0., axis='u', seed=1, last=True, first=True):
    for i, kg in enumerate(kgs):
        big = PLATE[kg][0] > .2; under = i + 1 < len(kgs) and PLATE[kgs[i + 1]][0] >= PLATE[kg][0]; over = i and PLATE[kgs[i - 1]][0] >= PLATE[kg][0]
        u = disc_of(k, kg, u, g, to, cv, cy, axis, face=not under and (last or i + 1 < len(kgs)), back=not over and (first or i > 0), turn=(seed * 1.7 + i * 2.1) % 6.28)
    return u
def bolt(k, to, at, d, col=CHROME, r=.013):
    if AFAR: return
    i = [abs(x) > .5 for x in d].index(True); g = d[i]; q = [at[j] for j in range(3) if j != i]; turned(k, [(r, at[i]), (r, at[i] + g * .007), (r * .55, at[i] + g * .01), (.0001, at[i] + g * .01)], 6, col, *q, to=to, axis='uvy'[i])
def rack(k):
    H, X, Z, w = 2.3, .6, .62, .0375; B = 'rack'
    for a in (-1, 1):
        for b in (-1, 1):
            u, v = a * X, b * Z; bar(k, u - w, u + w, v - w, v + w, .05, H, STEEL, .007, B, along='y')
            k.box(B, u - .075, u + .075, v - .075, v + .075, .02, .032, STEELD)
            for i in (-1, 1): bolt(k, B, (u + i * .058, v + b * .055, .032), (0, 0, 1))
            for i in range(0 if AFAR else 26):                 # the holes, front and back and to the sides, every other one numbered
                y = .35 + i * .065
                for d, e in (((0, b, 0), (u, v + b * (w + .0007), y)), ((a, 0, 0), (u + a * (w + .0007), v, y))):
                    if d[0] and i % 2: continue
                    q = [(e[0] + (0 if d[0] else math.cos(t) * .0105), e[1] + (math.cos(t) * .0105 if d[0] else 0), e[2] + math.sin(t) * .0105) for t in (j * math.pi / 3 for j in range(6))]; poly(k, q, 0x0b0912, d, B)
                if i % 5 == 4 and b == 1: letters(k, B, str(i + 1), .011, (u + .022, v + (w + .0009), y), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0xcfc6de)
            turned(k, [(.04, H - .001), (.04, H + .004), (.0001, H + .005)], 4, 0x0f0d16, u, v, turn=math.pi / 4, to=B)
        # the foot rail, the top rail, a brace between, gussets with their bolts
        bar(k, a * X - .04, a * X + .04, -Z - .15, Z + .15, .02, .08, STEEL, .008, B, along='v'); bar(k, a * X - w, a * X + w, -Z + w, Z - w, H - .078, H - .003, STEEL, .007, B, along='v'); bar(k, a * X - .03, a * X + .03, -Z + w, Z - w, 1.02, 1.08, STEEL, .007, B, along='v')
        for b in (-1, 1):
            for e in (-1, 1): turned(k, [(.035, -.0), (.035, .001)], 4, STEELD, a * X, b * (Z + .15), to=B)
            for y, s in ((.08, 1), (H - .078, -1)):
                for z in (-1, 1): q = [(a * X + z * (w + .001), b * (Z - w), y), (a * X + z * (w + .001), b * (Z - w - .12), y), (a * X + z * (w + .001), b * (Z - w), y + s * .12)]; poly(k, q, STEELD, (z, 0, 0), B); poly(k, [(c[0] - z * .004, *c[1:]) for c in q], STEELD, (-z, 0, 0), B)
                for p, r in ((.03, .085), (.085, .03)): bolt(k, B, (a * X + a * (w + .001), b * (Z - w - p), y + s * r), (a, 0, 0), r=.01)
    for b in (-1, 1):                                          # across: the foot of the back, the two at the top
        if b < 0: bar(k, -X + .04, X - .04, b * Z - .04, b * Z + .04, .02, .08, STEEL, .008, B)
        bar(k, -X + w, X - w, b * Z - w, b * Z + w, H - .078, H - .003, STEEL, .007, B)
        for a in (-1, 1): poly(k, [(a * (X - w), b * (Z + w + .001), H - .078), (a * (X - w - .13), b * (Z + w + .001), H - .078), (a * (X - w), b * (Z + w + .001), H - .21)], STEELD, (0, b, 0), B); poly(k, [(a * (X - w), b * (Z + w - .003), H - .078), (a * (X - w - .13), b * (Z + w - .003), H - .078), (a * (X - w), b * (Z + w - .003), H - .21)], STEELD, (0, -b, 0), B)
    # the pull-up bar over the front: two thicknesses, grips worn bright
    y = H + .045; v = Z
    for a in (-1, 1): bar(k, a * X - .03, a * X + .03, v - .035, v + .035, H - .004, y + .03, STEELD, .008, B, along='y')
    turned(k, [(.0001, -X - .1), (.016, -X - .098), (.016, -.42)], 12, CHROME, v, y, to=B, axis='u'); turned(k, [(.0165, -.42), (.0165, -.12)], 12, KNURL, v, y, to=B, axis='u'); turned(k, [(.016, -.12), (.016, .12)], 12, CHROME, v, y, to=B, axis='u'); turned(k, [(.0165, .12), (.0165, .42)], 12, KNURL, v, y, to=B, axis='u'); turned(k, [(.016, .42), (.016, X + .098), (.0001, X + .1)], 12, CHROME, v, y, to=B, axis='u')
    for a in (-1, 1):
        # the hooks the bar is racked in: a pink steel jaw with a white liner, its pin through the upright
        u = a * X; q = lambda *p: p
        for s0, s1 in ((-.034, -.026), (.026, .034)): strip(k, [(Z + w - .07, 1.36), (Z + w + .005, 1.36), (Z + w + .005, 1.27), (Z + .15, 1.27), (Z + .15, 1.335)], .03, u + s0, u + s1, PINK, B)
        k.box(B, u - .034, u + .034, Z + w, Z + w + .016, 1.25, 1.41, PINK); k.box(B, u - .026, u + .026, Z + w + .01, Z + .15, 1.262, 1.276, PINK); k.box(B, u - .028, u + .028, Z + w + .016, Z + .142, 1.276, 1.288, 0xe8e4ea); k.box(B, u - .028, u + .028, Z + w + .016, Z + w + .024, 1.288, 1.4, 0xe8e4ea); k.box(B, u - .034, u + .034, Z + .142, Z + .156, 1.262, 1.345, PINK)
        turned(k, [(.012, u + a * .034), (.012, u + a * .075), (.019, u + a * .078), (.019, u + a * .1), (.0001, u + a * .102)], 10, PINK, Z, 1.325, to=B, axis='u')
        # the safety beams at the foot of his squat
        u = a * (X - .066); bar(k, u - .025, u + .025, -Z - .15, Z + .15, .6, .66, PINK, .007, B, along='v'); k.box(B, u - .022, u + .022, -Z - .12, Z + .12, .66, .669, 0xe8e4ea)
        for b in (-1, 1):
            for s in (-1, 1): k.box(B, a * X - (w + .012) if s < 0 else a * X + w, a * X - w if s < 0 else a * X + w + .012, b * Z - .04, b * Z + .04, .585, .675, PINK)
            turned(k, [(.011, a * (X + w + .012)), (.011, a * (X + w + .03)), (.018, a * (X + w + .032)), (.018, a * (X + w + .05)), (.0001, a * (X + w + .052))], 10, CHROME, b * Z, .63, to=B, axis='u')
        # the pegs for the plates on the back posts
        for y, kgs in ((.3, (25, 25, 25, 20)), (.85, (20, 15, 15, 10, 10))):
            turned(k, [(.045, a * (X + w)), (.045, a * (X + w + .008))], 14, STEELD, -Z, y, to=B, axis='u'); turned(k, [(.045, a * (X + w + .008)), (.025, a * (X + w + .0081)), (.025, a * (X + .378)), (.022, a * (X + .382)), (.0001, a * (X + .383))], 14, CHROME, -Z, y, to=B, axis='u')
            stack(k, kgs, a * (X + .05), a, 'plates', -Z, y - .0, seed=y * 7 + a)
    # a towel over the brace, a belt on a peg
    u = -X - .001; path = [(-.12, 0.72), (-.118, .9), (-.114, 1.085)]
    for g in (-1, 1): poly(k, [(-X + g * .036, -.02, 1.084), (-X + g * .036, .26, 1.084), (-X + g * (.05), .27, .74 if g < 0 else .8), (-X + g * .05, -.03, .72 if g < 0 else .79)], 0xd9cfe4, (g, 0, 0), 'soft'); poly(k, [(-X + g * .0365 + g * .008, -.024, .86), (-X + g * .0365 + g * .008, .265, .86), (-X + g * .0505, .268, .82), (-X + g * .0505, -.027, .82)], 0xb79bd0, (g, 0, 0), 'soft')
    poly(k, [(-X - .036, -.02, 1.084), (-X + .036, -.02, 1.084), (-X + .036, .26, 1.084), (-X - .036, .26, 1.084)], 0xd9cfe4, (0, 0, 1), 'soft')
def tree(k):
    """the plate tree beside the rack and three plates leaning on its foot (at the rack's own frame)"""
    x, z = 1.55, -.05; B = 'rack'
    for a, b in ((1, 1), (1, -1)): bar(k, x - .33, x + .33, z + b * .23 - .035, z + b * .23 + .035, .02, .08, STEEL, .008, B)
    bar(k, x - .035, x + .035, z - .23, z + .23, .03, .085, STEEL, .008, B, along='v'); bar(k, x - .035, x + .035, z - .035, z + .035, .08, 1.24, STEEL, .008, B, along='y')
    for a in (-1, 1):
        for b in (-1, 1): turned(k, [(.024, .02), (.024, .084)], 4, 0x0f0d16, x + a * .332, z + b * .23, turn=math.pi / 4, to=B)
        poly(k, [(x + a * .035, z, .085), (x + a * .15, z, .085), (x + a * .035, z, .24)], STEELD, (0, 1, 0), B); poly(k, [(x + a * .035, z, .085), (x + a * .15, z, .085), (x + a * .035, z, .24)], STEELD, (0, -1, 0), B)
    turned(k, [(.03, 1.24), (.03, 1.25), (.0001, 1.251)], 4, 0x0f0d16, x, z, turn=math.pi / 4, to=B); pipe(k, [(x, z - .035, 1.17), (x, z - .1, 1.2), (x, z - .1, 1.32), (x, z + .1, 1.32), (x, z + .1, 1.2), (x, z + .035, 1.17)], .012, 8, CHROME, B)
    for y, g, kgs in ((.35, 1, (25, 25, 20)), (.35, -1, (25, 20, 20)), (.85, 1, (15, 10, 10, 5)), (.85, -1, (10, 5, 5, 2.5, 2.5))):
        turned(k, [(.045, z + g * .035), (.045, z + g * .043), (.025, z + g * .0431), (.025, z + g * .3), (.022, z + g * .304), (.0001, z + g * .305)], 14, CHROME, x, y, to=B, axis='v'); stack(k, kgs, z + g * .05, g, 'plates', x, y, axis='v', seed=y * 5 + g)
    for i in range(3): disc_of(k, 20 if i else 25, x + .40 + i * .072, 1, 'plates', .46, .245, turn=.4 + i * 1.3)
def floor(k):
    """rubber tiles with their hooked seams, a pale fleck; a bottle, a bowl of chalk and his shoes' prints of it"""
    x0, x1, z0, z1 = .55 - 1.6, .55 + 1.6, -1.02, 1.02; n = (5, 3); B = 'mat'; tw, td = (x1 - x0) / n[0], (z1 - z0) / n[1]; rnd = np.random.default_rng(4)
    for i in range(n[0]):
        for j in range(n[1]):
            c = shade(RUBBER, 1.05 + .16 * rnd.random()); u, v = x0 + i * tw, z0 + j * td; bar(k, u + .002, u + tw - .002, v + .002, v + td - .002, -.03, .02, c, .004, B)
            for _ in range(0 if AFAR else 22):
                a, b, r = u + .03 + rnd.random() * (tw - .06), v + .03 + rnd.random() * (td - .06), .003 + .004 * rnd.random(); t = rnd.random() * 6; poly(k, [(a + math.cos(t + q) * r, b + math.sin(t + q) * r * .6, .0206) for q in (0, 2.1, 4.2)], (0x5c5570, 0x7a5a78, 0x4c5668)[int(rnd.random() * 3)], (0, 0, 1), B)
    for a in (-1, 1):                                          # where he stands: chalk and scuffs
        for _ in range(7): t, r = rnd.random() * 6.28, .02 + .03 * rnd.random(); u, v = a * .22 + rnd.normal() * .05, .03 + rnd.normal() * .09; poly(k, [(u + math.cos(t + q) * r, v + math.sin(t + q) * r * 1.6, .0209) for q in (0, 1.2, 2.5, 3.7, 5)], shade(0x34323c, .92 + .2 * rnd.random()), (0, 0, 1), B)
    u, v = -.92, .74; turned(k, [(.0001, .021), (.036, .022), (.038, .03), (.038, .15), (.03, .17), (.03, .176)], 16, 0x9fdcd2, u, v, to='soft'); turned(k, [(.033, .176), (.033, .205), (.02, .21), (.012, .235), (.0001, .236)], 14, 0x2b2838, u, v, to='soft'); turned(k, [(.0386, .06), (.0386, .11)], 16, 0xf0ecf4, u, v, to='soft')
    u, v = 1.05, .78; turned(k, [(.09, .021), (.13, .1), (.135, .105), (.125, .105), (.115, .075), (.0001, .07)], 20, 0xd13a8c, u, v, to='soft'); turned(k, [(.117, .08), (.06, .092), (.0001, .096)], 14, 0xf2eff2, u, v, to='soft')
    for i, (a, b, t) in enumerate(((.03, .02, .4), (-.04, -.01, 1.9))): lump(k, 'soft', (u + a, v + b, .108), (.03, .02, .016), 0xfaf8fa, e=.25, n=(8, 6), turn=t)
def barbell(k):
    """the loaded bar, its middle at 0: 365 kg bend it a finger's breadth over his back"""
    loose(k)
    sag = lambda u: -.0 if abs(u) < .2 else -.055 * ((abs(u) - .2) / .9) ** 1.7; L = [i / 8 * .66 for i in range(-8, 9)]
    pipe(k, [(u, 0, sag(u)) for u in L], .0145, 12, CHROME, 'bar')
    for a, b in ((-.6, -.24), (-.06, .06), (.24, .6)):          # where it is rough for the hands, and the two smooth rings in it
        n = 8 if b - a > .2 else 2; pipe(k, [(a + (b - a) * i / n, 0, sag(a + (b - a) * i / n)) for i in range(n + 1)], .0149, 12, KNURL, 'bar')
        if b - a > .2: m = a + (b - a) * .5; pipe(k, [(m - .003, 0, sag(m)), (m + .003, 0, sag(m))], .0152, 12, CHROME, 'bar')
    for g in (-1, 1):
        d = Tilt(k, g, sag); P = 'bar'
        turned(d, [(.0145, .63), (.038, .632), (.04, .638), (.04, .668), (.038, .672), (.025, .673), (.025, 1.10), (.022, 1.104), (.018, 1.105), (.017, 1.098), (.0001, 1.098)], 16, CHROME, 0, 0, to=P, axis='u')
        e = stack(d, [25] * 6 + [20, 15, 5, 2.5], .675, 1, 'plates', seed=2 + g)
        turned(d, [(.026, e), (.04, e + .001), (.042, e + .006), (.042, e + .032), (.036, e + .04), (.026, e + .041)], 18, PINK, 0, 0, to=P, axis='u'); d.box(P, e + .008, e + .03, -.012, .012, .04, .062, shade(PINK, .8))
class Tilt:
    """one end of the bar: what is built along +u, mirrored for the left, hung on the bent bar's end"""
    def __init__(s, k, g, sag): s.k, s.g = k, g; s.y = sag(.66); s.a = math.atan2(sag(.68) - sag(.62), .06); s.parts = {p: _Into(s, p) for p in k.parts}
    def p(s, q): u, v, y = q; d = u - .66; return (s.g * (.66 + d * math.cos(s.a) - y * math.sin(s.a)), v, s.y + d * math.sin(s.a) + y * math.cos(s.a))
    def o(s, q): u, v, y = q; return (s.g * (u * math.cos(s.a) - y * math.sin(s.a)), v, u * math.sin(s.a) + y * math.cos(s.a))
    def box(s, to, u0, u1, v0, v1, y0, y1, col): bar(s, u0, u1, v0, v1, y0, y1, col, .003, to)
class _Into:
    def __init__(s, t, p): s.t, s.q = t, p
    def __len__(s): return len(s.t.k.parts[s.q])
    def __getitem__(s, i): return s.t.k.parts[s.q][i]
    def __setitem__(s, i, it): s.t.k.parts[s.q][i] = it
    def append(s, it):
        t = s.t
        if it[0] == 'smooth': V, F, O = it[1]; it = ('smooth', ([t.p(v) for v in V], F, [t.o(o) for o in O]), it[2])
        else: it = ('quads', [[t.p(v) for v in q] for q in it[1]], it[2], t.o(it[3]))
        t.k.parts[s.q].append(it)

# ------------------------------------------------------------------ the disc golf (src/world/discgolf.js; the tray at .7, the chains hang from 1.36)
YELLOW = 0xe9c53a
def link(k, to, a, b, r, col, side):
    """one link of a chain from a to b, a flat ring of four bars, seen from its broad side"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; s = np.array(side, float); s -= d * s.dot(d); s /= np.linalg.norm(s); q = np.cross(d, s); w = r * 1.9
    for g in (-1, 1): pipe(k, [tuple(a - d * r * .6 + s * g * w * .3), tuple((a + b) / 2 + s * g * w), tuple(b + d * r * .6 + s * g * w * .3)], r * .55, 3, col, to)
def basket(k):
    T = .7; C, B = 0xb9bdc6, 'body'; rnd = np.random.default_rng(2)
    turned(k, [(.21, -.02), (.21, .012), (.2, .02), (.045, .024), (.034, .05), (.03, .08)], 24, C, to=B); turned(k, [(.03, .08), (.03, 1.36)], 14, C, to=B)
    for i in range(3): a = 2.1 * i + .3; bolt(k, B, (math.cos(a) * .15, math.sin(a) * .15, .022), (0, 0, 1), 0x8a8e98)
    ring = lambda r, y, t, col, to=B, n=32: pipe(k, [(math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, y) for i in range(n + 1)], t, 6, col, to)
    ring(.33, T + .17, .0135, C); ring(.315, T + .09, .005, C); ring(.272, T - .03, .009, C); ring(.17, T - .042, .005, C)
    for i in range(24):                                        # the cage: one bent wire from the pole out and up to the rim
        a = 2 * math.pi * i / 24; c, s = math.cos(a), math.sin(a); pipe(k, [(c * r, s * r, y) for r, y in ((.03, T - .055), (.17, T - .043), (.262, T - .032), (.282, T - .015), (.33, T + .17))], .0042, 4, C, B)
    turned(k, [(.045, T - .1), (.045, T - .035), (.032, T - .03)], 14, 0x8a8e98, to=B)
    # the band on top: a lid with its folded edge, a white line round it, the hole's number on both sides
    turned(k, [(.03, 1.352), (.283, 1.352)][::-1], 32, shade(YELLOW, .7), to=B); turned(k, [(.285, 1.345), (.29, 1.35), (.29, 1.447), (.284, 1.456), (.2, 1.462), (.03, 1.466)], 36, YELLOW, to=B); turned(k, [(.2912, 1.392), (.2912, 1.41)], 36, 0xf6f2e8, to=B)
    turned(k, [(.03, 1.46), (.03, 1.5), (.024, 1.507), (.0001, 1.508)], 12, C, to=B)
    for g in (-1, 1): k.box(B, -.075, .075, g * .012 - .002, g * .012 + .002, 1.5, 1.64, 0xf6f2e8); letters(k, B, '7', .09, (0, g * .0148, 1.57), (-g, 0, 0), (0, 0, 1), (0, g, 0), 0x3f3a55)
    for g in (-1, 1): k.box(B, g * .07 - .003, g * .07 + .003, -.012, .012, 1.5, 1.52, C)
    # two rows of chains, link by link, sagging in to the pole
    for i in range(18):
        a = 2 * math.pi * (i + .5 * (i % 2) * .3) / 18; r0, y1 = (.262, T + .1) if i % 2 else (.165, T + .17); c, s = math.cos(a), math.sin(a); n = 3 if AFAR else 12; P = []
        for j in range(n + 1): t = j / n; r = .046 + (r0 - .046) * ((1 - t) ** (1.5 if i % 2 else 1.25)); P.append((c * r, s * r, 1.36 + (y1 - 1.36) * t))
        if AFAR: pipe(k, P, .006, 3, 0xc2c6ce, 'chains'); continue
        for j in range(n): link(k, 'chains', P[j], P[j + 1], .0062, (0xd2d5dc, 0xb4b8c2)[j % 2], (-s, c, 0) if j % 2 else (c, s, .4))
    pipe(k, [(math.cos(2 * math.pi * i / 14) * .046, math.sin(2 * math.pi * i / 14) * .046, T + .1) for i in range(15)], .006, 4, C, 'chains')
def disc(k):
    """a putter: the rim's lip, the domed flight plate, a printed ring and star; its middle at 0"""
    loose(k)
    turned(k, [(.088, -.004), (.09, -.011), (.1035, -.0112), (.1062, -.005), (.1055, .002), (.099, .0068), (.08, .0088), (.045, .0098), (.0001, .0102)], 30, W, to='disc'); turned(k, [(.0001, .006), (.089, .004), (.088, -.004)], 24, shade(W, .82), to='disc', look=1)
    n = 28; I = 0x2f2c40
    for r0, r1, y in ((.069, .0715, .00925),): 
        for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; poly(k, [(math.cos(t) * r, math.sin(t) * r, y + .0009) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))], I, (0, 0, 1), 'print')
    P = [(math.cos(math.pi / 2 + i * math.pi / 5) * r, math.sin(math.pi / 2 + i * math.pi / 5) * r + .012, .0111) for i in range(10) for r in ((.032 if i % 2 == 0 else .0135),)]
    for i in range(10): poly(k, [(0, .012, .0113), P[i], P[(i + 1) % 10]], I, (0, 0, 1), 'print')
    letters(k, 'print', 'PUTT', .012, (0, -.04, .0112), (1, 0, 0), (0, 1, 0), (0, 0, 1), I)
def bag(k):
    """their bag on its feet, open, the spare discs standing in it"""
    B, D = 0x3f6f7c, 0x2c2f3a; bar(k, -.17, .17, -.11, .11, .02, .27, B, .03, 'body', along='y'); bar(k, -.172, .172, -.112, .112, .018, .06, D, .03, 'body', along='y')
    for a in (-1, 1): bar(k, *sorted((a * .168, a * .23)), -.08, .08, .05, .2, shade(B, .85), .02, 'body', along='y'); k.box('body', *sorted((a * .175, a * .232)), -.083, .083, .19, .205, D)
    bar(k, -.12, .12, .108, .15, .05, .2, shade(B, 1.12), .015, 'body', along='y'); k.box('body', -.12, .12, .1505, .1525, .185, .192, 0xe6d9a0)
    pipe(k, [(-.16, -.05, .26), (-.12, -.05, .37), (.12, -.05, .37), (.16, -.05, .26)], .011, 6, D, 'body')
    for i, c in enumerate((0xe08a5a, 0x86c5e8, 0xe6e2da, 0xd986b8, 0x9fd6a0, 0xe5cf6a, 0x8f86d8, 0xe9a7a0)): turned(k, [(.0001, -.13 + i * .034), (.095, -.128 + i * .034), (.106, -.122 + i * .034), (.106, -.112 + i * .034), (.098, -.11 + i * .034), (.0001, -.109 + i * .034)], 20, c, 0, .268, to='body', axis='u')

# ------------------------------------------------------------------ the terrace (src/world/terracemum.js: the seat at .4)
def chair(k):
    B, C, O = 'frame', 0xe9e4d8, 0xb98f62; R = (0x575560, 0x4b4954)
    def weave(u0, u1, v, y0, y1, out, n=None):                 # a panel of flat rattan, over and under
        n = n or max(3, round((y1 - y0) / .034)); m = max(4, round(abs(u1 - u0) / .05)); d = .006
        for i in range(n):
            a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
            for j in range(m):
                p, q = u0 + (u1 - u0) * j / m, u0 + (u1 - u0) * (j + 1) / m; h = d if (i + j) % 2 else 0; e = v + (h if out[0] + out[1] > 0 else -h)
                f = (lambda s, y: (e, s, y)) if out[0] else (lambda s, y: (s, e, y)); poly(k, [f(p, a + .002), f(q, a + .002), f(q, b - .002), f(p, b - .002)], R[(i + j) % 2], out, B)
    bar(k, -.43, .43, -.48, .36, .08, .26, 0x34323b, .02, B, along='y'); weave(-.43, .43, .362, .08, .27, (0, 1, 0)); weave(-.43, .43, -.482, .08, .27, (0, -1, 0))
    for a in (-1, 1):
        bar(k, a * .43 - .05, a * .43 + .05, -.48, .36, .08, .615, 0x34323b, .02, B, along='y'); weave(-.48, .36, a * .482, .08, .615, (a, 0, 0)); weave(-.48, .36, a * .378, .26, .615, (-a, 0, 0)); weave(a * .43 - .05, a * .43 + .05, .363, .27, .615, (0, 1, 0))
        bar(k, a * .43 - .068, a * .43 + .068, -.5, .38, .615, .645, O, .01, B, along='v')
        for v in (-.42, .3): turned(k, [(.02, 0), (.026, .09)], 10, 0x2c2a33, a * .38, v, to=B)
    for i in range(7):                                         # the back, leaning: rows of it between two posts
        y, v = .3 + i * .085, -.405 - i * .0172
        for j in range(16): p = -.39 + j * .78 / 16; q = p + .78 / 16; h = .006 if (i + j) % 2 else 0; poly(k, [(p, v + h + .02, y), (q, v + h + .02, y), (q, v + h, y + .083), (p, v + h, y + .083)], R[(i + j) % 2], (0, 1, .2), B); poly(k, [(p, v - h - .07, y), (q, v - h - .07, y), (q, v - h - .088, y + .083), (p, v - h - .088, y + .083)], R[(i + j) % 2], (0, -1, 0), B)
    for a in (-1, 1): strip(k, [(-.43, .28), (-.56, .9)], .1, a * .4 - .03, a * .4 + .03, 0x3f3d47, B)
    strip(k, [(-.545, .905), (-.548, .925)], .13, -.43, .43, O, B)
    lump(k, 'soft', (0, -.02, .335), (.372, .36, .072), C, e=.32, n=(28, 10), puff=.35); lump(k, 'soft', (0, -.385, .67), (.37, .27, .075), C, e=.34, n=(28, 10), tilt=1.79, puff=.35)
    lump(k, 'soft', (-.18, -.29, .60), (.18, .155, .055), 0xd9a3a0, e=.42, n=(20, 8), tilt=1.9, puff=.5, turn=.15)
def sidetable(k):
    O, D = 0xb98f62, 0x44424c; u, v = 0, 0
    turned(k, [(.16, .0), (.165, .008), (.15, .018), (.03, .024), (.02, .05), (.02, .46), (.06, .485)], 20, D, to='frame')
    turned(k, [(.232, .485), (.24, .492), (.24, .508), (.234, .515)], 28, O, to='frame')
    for i in range(6): a0, a1 = -.232 + i * .0774, -.232 + (i + 1) * .0774 - .003; w = lambda x: math.sqrt(max(0, .234 ** 2 - x * x)); poly(k, [(a0, -w(a0), .515), (a1, -w(a1), .515), (a1, w(a1), .515), (a0, w(a0), .515)], shade(O, (1, .9, 1.06, .95, 1.02, .88)[i]), (0, 0, 1), 'frame')
    a = .4; ca, sa = math.cos(a), math.sin(a); f = lambda x, y, h: (.04 + x * ca - y * sa, -.04 + x * sa + y * ca, h)
    for h0, h1, x, c in ((.516, .519, .0, 0x3f7fa6), (.519, .541, -.004, 0xf0ebe0), (.541, .544, .0, 0x3f7fa6)):       # her book, a ribbon in it
        q = [(-.075, -.105), (.075 + x, -.105 - x), (.075 + x, .105 + x), (-.075, .105 + x)]; poly(k, [f(*p, h1) for p in q], c, (0, 0, 1), 'frame')
        for i in range(4): p, r = q[i], q[(i + 1) % 4]; m = ((p[0] + r[0]) / 2, (p[1] + r[1]) / 2); poly(k, [f(*p, h0), f(*r, h0), f(*r, h1), f(*p, h1)], c, (m[0] * ca - m[1] * sa, m[0] * sa + m[1] * ca, 0), 'frame')
    poly(k, [f(.02, -.104, .53), f(.03, -.104, .53), f(.032, -.15, .518), f(.022, -.15, .518)], 0xe08a9a, (0, -.3, 1), 'frame')
def glass(k):
    """a spritz: origin where the fingers hold the stem. `clear` is drawn see-through"""
    loose(k); S_ = 0xe6ecef; turned(k, [(.0001, -.052), (.036, -.0518), (.035, -.049), (.006, -.046), (.0042, -.03), (.0042, .04), (.007, .05)], 16, S_, to='body')
    turned(k, [(.007, .05), (.03, .06), (.045, .082), (.0505, .115), (.049, .145), (.0435, .172)], 20, W, to='clear'); turned(k, [(.0435, .172), (.0425, .1735), (.0415, .172)], 20, W, to='body')
    turned(k, [(.005, .0525), (.029, .0625), (.0435, .083), (.0488, .115), (.0488, .13)], 20, 0xf07b28, to='body'); turned(k, [(.0488, .13), (.0001, .1302)], 20, 0xf6954a, to='body')
    for u, v, t in ((-.018, .012, .3), (.012, -.018, 1.1), (.004, .02, 2.)): lump(k, 'body', (u, v, .134), (.0125, .0125, .011), 0xfbd9b4, e=.2, n=(8, 6), turn=t, tilt=.3)      # ice
    turned(k, [(.0305, -.0035), (.0305, .0035)], 16, 0xf08a2a, 0, 0, to='own', axis='u')                 # a slice of orange, stood on the rim (moved there below)
    for g in (-1, 1): turned(k, [(.0305, g * .0035), (.027, g * .0036)], 16, 0xf08a2a, 0, 0, to='own', axis='u'); turned(k, [(.027, g * .0036), (.0258, g * .0037)], 16, 0xfdeccd, to='own', axis='u'); turned(k, [(.0258, g * .0037), (.0001, g * .0037)], 8, 0xfbb03c, to='own', axis='u')
    pipe(k, [(.018, .012, .07), (-.03, -.002, .2), (-.034, -.004, .215), (-.055, -.008, .235)], .003, 6, 0x3a3644, 'body')
    own, k.parts['own'] = k.parts['own'], []
    for it in own:
        c, s = math.cos(.35), math.sin(.35); m = lambda p: (.034 + p[0] * c - p[2] * s, .02 + p[1], .162 + p[0] * s + p[2] * c); r = lambda p: (p[0] * c - p[2] * s, p[1], p[0] * s + p[2] * c)
        V, F, O = it[1]; k.parts['body'].append(('smooth', ([m(p) for p in V], F, [r(o) for o in O]), it[2]))
def drinks(k):
    """a small round garden table on the lawn: a jug of lemonade with its slices and mint, the boys' two glasses with straws, their father's bottle, a bowl of strawberries"""
    WD, D = 0xc49a6c, 0x5d5a66; R = .36; H = .62
    turned(k, [(R - .012, H - .03), (R, H - .026), (R, H - .004), (R - .006, H)], 36, shade(WD, .85), to='body')
    for i in range(8): a0, a1 = -R + .006 + i * .0885, -R + .006 + (i + 1) * .0885 - .004; w = lambda x: math.sqrt(max(0, (R - .006) ** 2 - x * x)); poly(k, [(a0, -w(a0), H), ((a0 + a1) / 2, -w((a0 + a1) / 2), H), (a1, -w(a1), H), (a1, w(a1), H), ((a0 + a1) / 2, w((a0 + a1) / 2), H), (a0, w(a0), H)], shade(WD, (1, .92, 1.05, .96, 1.03, .9, 1.0, .94)[i]), (0, 0, 1), 'body')
    for i in range(3): a = 2.0944 * i + .5; c, s = math.cos(a), math.sin(a); pipe(k, [(c * .26, s * .26, H - .03), (c * .1, s * .1, .32), (c * .3, s * .3, 0.)], .0125, 8, D, 'body')
    turned(k, [(.11, .315), (.11, .325)], 16, D, to='body')
    u, v = -.1, .03; turned(k, [(.0001, H + .001), (.055, H + .002), (.062, H + .012), (.066, H + .08), (.058, H + .15), (.052, H + .19), (.058, H + .215)], 20, W, u, v, to='clear')      # the jug
    turned(k, [(.05, H + .006), (.058, H + .014), (.0625, H + .08), (.0565, H + .14)], 20, 0xf0dc7c, u, v, to='body'); turned(k, [(.0565, H + .14), (.0001, H + .141)], 20, 0xf6e9a4, u, v, to='body'); pipe(k, [(u - .057, v, H + .19), (u - .1, v, H + .185), (u - .108, v, H + .12), (u - .066, v, H + .06)], .0065, 6, 0xe8f0f2, 'body')
    for a, b, t in ((.02, .015, .2), (-.02, -.01, .9), (.0, -.028, 1.6)): lump(k, 'body', (u + a, v + b, H + .143), (.022, .022, .004), 0xf4cf3a, e=.95, n=(12, 5), tilt=.25, turn=t)
    for i in range(7): a = i * .9; pipe(k, [(u + .01, v, H + .14), (u + .01 + math.cos(a) * .015, v + math.sin(a) * .015, H + .19)], .0015, 3, 0x5d9b5a, 'body'); lump(k, 'body', (u + .01 + math.cos(a) * .022, v + math.sin(a) * .022, H + .19 + .006 * (i % 3)), (.014, .008, .003), 0x69ab62, e=.9, n=(6, 4), turn=a)
    for u, v, c, st in ((.09, .15, 0xf0dc7c, 0xd8413a), (.05, -.17, 0xe9a0a8, 0x2f8fe6)):
        turned(k, [(.0001, H + .001), (.028, H + .002), (.034, H + .115)], 14, W, u, v, to='clear'); turned(k, [(.027, H + .005), (.0315, H + .085), (.0001, H + .086)], 14, c, u, v, to='body'); pipe(k, [(u + .01, v, H + .02), (u - .022, v, H + .13), (u - .026, v, H + .14), (u - .05, v, H + .152)], .003, 6, st, 'body')
        for i in range(2): lump(k, 'body', (u + .012 - i * .02, v + .008 - i * .012, H + .087), (.01, .01, .009), 0xfdf6ea, e=.2, n=(8, 6), turn=i)
    u, v = .22, .02; turned(k, [(.0001, H + .001), (.03, H + .002), (.0315, H + .008), (.0315, H + .12), (.026, H + .15), (.0135, H + .175), (.0125, H + .22), (.0145, H + .223), (.0145, H + .235), (.0001, H + .236)], 16, 0x6a4a32, u, v, to='body'); turned(k, [(.032, H + .035), (.032, H + .095)], 16, 0xe7dcc0, u, v, to='body'); turned(k, [(.0151, H + .222), (.0151, H + .237), (.0001, H + .238)], 14, 0xd9b04a, u, v, to='body')
    u, v = -.18, -.17; turned(k, [(.03, H + .001), (.045, H + .012), (.075, H + .045), (.078, H + .048), (.072, H + .047), (.0001, H + .03)], 22, 0xeceaf2, u, v, to='body'); rnd = np.random.default_rng(3)
    for i in range(12): a, r = i * 2.4, .055 * math.sqrt(i / 12); lump(k, 'body', (u + math.cos(a) * r, v + math.sin(a) * r, H + .055 + .012 * (1 - i / 12)), (.0125, .0125, .015), shade(0xd64a52, .9 + .2 * rnd.random()), e=.9, n=(8, 6), tilt=rnd.random() * 2, turn=a); 

def phone(k):
    """lying, its screen up, its top forward, its middle at 0"""
    loose(k); r = .009; w, l = .036, .074; q = [(g * (w - r) + math.cos(a) * r, h * (l - r) + math.sin(a) * r) for g, h, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in (math.pi / 2 * (a0 + t / 3) for t in range(4))]
    poly(k, [(u, v, .004) for u, v in q], 0x2a2b33, (0, 0, 1)); poly(k, [(u * .93, v * .955, .0042) for u, v in q], 0xb9d2ee, (0, 0, 1)); poly(k, [(u, v, -.004) for u, v in q], 0x4b4d5c, (0, 0, -1))
    for h, c in ((.05, 0xf6f4fa), (.02, 0xd9c4ea), (-.012, 0xf6f4fa), (-.04, 0xa9dccb)): poly(k, [(-.026, h - .011, .0044), (.026, h - .011, .0044), (.026, h + .011, .0044), (-.026, h + .011, .0044)], c, (0, 0, 1))
    for i in range(len(q)): a, b = q[i], q[(i + 1) % len(q)]; poly(k, [(*a, -.004), (*b, -.004), (*b, .004), (*a, .004)], 0x6d7080, (a[0] + b[0], a[1] + b[1], 0))
    poly(k, [(.008, .048, -.0055), (.03, .048, -.0055), (.03, .068, -.0055), (.008, .068, -.0055)], 0x2a2b33, (0, 0, -1))

def drill(k):
    """a cordless drill for whoever builds (src/world/elvabuilder.js): the middle of its grip at 0, its bit forward, the battery under the hand; no maker's name"""
    loose(k); BODY, DARK = 0x3f7f86, 0x2b2c30; rod = lambda v0, v1, r0, r1, c, n=12, y=.082: turned(k, [(.0001, v0), (r0, v0 + .001), (r1, v1 - .001), (.0001, v1)], n, c, 0, y, to='body', axis='v')
    rod(-.075, -.062, .024, .031, DARK); rod(-.062, .05, .032, .033, BODY, 14); rod(.05, .075, .033, .024, DARK, 14); rod(.075, .112, .021, .019, 0x4a4b50); rod(.112, .125, .017, .008, 0x8f9499); rod(.12, .196, .0032, .0032, 0xb9bdc2, 6)
    lump(k, 'body', (0, -.004, .004), (.0165, .022, .062), BODY, e=.5, n=(12, 6), tilt=.12); lump(k, 'body', (0, -.021, .004), (.012, .009, .05), DARK, e=.6, n=(10, 5), tilt=.12); lump(k, 'body', (0, .024, .038), (.006, .008, .014), 0xc4553a, e=.6, n=(8, 5))
    lump(k, 'body', (0, .008, -.066), (.031, .05, .012), BODY, e=.25, n=(16, 4)); lump(k, 'body', (0, .01, -.09), (.034, .058, .018), DARK, e=.22, n=(16, 4)); lump(k, 'body', (.0325, .01, -.088), (.003, .03, .008), 0xc9c4b8, e=.3, n=(8, 4))

UNITS = [('phone', ['phone'], phone, ('body',)), ('rack', ['rack'], rack, ('rack', 'plates', 'soft')), ('tree', ['tree'], tree, ('rack', 'plates')), ('floor', ['floor'], floor, ('mat', 'soft')), ('bar', ['bar'], barbell, ('bar', 'plates')),
         ('rackfar', ['rack'], afar(lambda k: (rack(k), tree(k), floor(k))), ('rack', 'plates', 'soft', 'mat')), ('barfar', ['bar'], afar(barbell), ('bar', 'plates')), ('basketfar', ['basket'], afar(basket), ('body', 'chains')),
         ('drill', ['drill'], drill, ('body',)), ('basket', ['basket'], basket, ('body', 'chains')), ('disc', ['disc'], disc, ('disc', 'print')), ('bag', ['bag'], bag, ('body',)),
         ('chair', ['chair'], chair, ('frame', 'soft')), ('sidetable', ['sidetable'], sidetable, ('frame',)), ('glass', ['glass'], glass, ('body', 'clear', 'own')), ('drinks', ['drinks'], drinks, ('body', 'clear'))]
def ahead(fn):
    """v forward is the game's -z, where street.py's file has it as z"""
    def f(k):
        fn(k); m = lambda q: (q[0], -q[1], q[2])
        for p, l in k.parts.items():
            for i, it in enumerate(l):
                if it[0] == 'box': a = it[1]; l[i] = ('box', (a[0], a[1], -a[3], -a[2], a[4], a[5]), it[2])
                elif it[0] == 'smooth': V, F, O = it[1]; l[i] = ('smooth', ([m(v) for v in V], F, [m(o) for o in O]), it[2])
                else: l[i] = ('quads', [[m(v) for v in q] for q in it[1]], it[2], m(it[3]) if it[3] else None)
    return f
if __name__ == '__main__': S.main([(n, a, ahead(f), p) for n, a, f, p in UNITS], 'gear')
