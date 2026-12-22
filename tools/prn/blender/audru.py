"""The Audru circuit's trackside things for the Pärnu preview (?city=parnu&fin=1), one page of the picture: the belt
barriers, the pit wall and its fence, the steel rails, tyre stacks, the boards' frames, the flags, the start gantry.

    python tools/prn/blender/audru.py [--nopack] [--keepao] [--flat]

Looked at while modelling (never copied): Martin's onboard video and his nine photos of the circuit. A run's piece is
2 m long, a stretch between two of a wall's points (src/world/prn/audru-dress.json); the game lays each on its own
stretch (src/world/prn/blend.js), so faces, banners and what stops a car stay where they were."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, bake_page, _lat

U = []
def unit(*a, **k): u = Unit(*a, **k); U.append(u); return u


# ---- the belt barriers: strips of conveyor belt bolted one over the other on both sides of posts, a folded strip on top
BELT, BELT_TOP = 0x6b686c, 0x7b787c
def belt(name, H, post, seed, front, back, rowseed):
    u = unit(name, seed, near=[(-2, 0, 0.12, H), (4, 0, 0.12, H)])
    n = max(3, round((H + 0.2) / 0.3)); ys = [H * k / n for k in range(n + 1)]
    prof = []
    for k in range(n):
        a, b = ys[k], ys[k + 1]
        prof += [(a + 0.004, 0.103), (a + 0.022, 0.116), ((a + b) / 2, 0.120), (b - 0.012, 0.114)]
    bolts = [(x, ys[k + 1] - 0.045, 0.014) for k in range(n) for x in ((0.06, 1.06) if post else (0.94, 1.94))] + [(x, ys[k] + 0.06, 0.012) for k in range(1, n) for x in ((0.06, 1.06) if post else (0.94, 1.94))]
    o = dict(rows=ys[1:-1], top=H, per=2.0, bolts=bolts, rowseed=rowseed)
    for sg, key in ((1, front), (-1, back)):
        P = [[(x, y, sg * d) for x in (0, 2.0)] for y, d in prof]
        u.grid('rubber', P, BELT, (0, 0, sg), key=key, o=o)
        # (and into the ground: it wobbles under the evened line)
        u.quad('flat', (0, -0.3, sg * 0.104), (2, -0.3, sg * 0.104), (2, 0.004, sg * 0.103), (0, 0.004, sg * 0.103), 0x5d5348, (0, 0, sg), key='buried', dens=0.1)
    # the top: a strip folded over
    P = [[(x, y, z) for x in (0, 2.0)] for y, z in ((H - 0.05, 0.126), (H + 0.004, 0.118), (H + 0.018, 0.06), (H + 0.018, -0.06), (H + 0.004, -0.118), (H - 0.05, -0.126))]
    u.grid('rubber', P, BELT_TOP, (0, 1, 0), key=f'belttop{seed % 2}', o=dict(top=9, per=2.0, mud=0, bolts=[]))
    if post:                                                         # a square post, its cap over the top
        u.box('steel', -0.05, 0.05, H - 0.02, H + 0.085, -0.05, 0.05, 0x8d929b, o=dict(rust=0.6))
        u.grid('steel', [[(-0.056, H + 0.085, 0.056), (0.056, H + 0.085, 0.056)], [(-0.056, H + 0.095, -0.056), (0.056, H + 0.095, -0.056)]], 0x9ca1a9, (0, 1, 0))
def beltlo(name, H, front, back, top):
    """The same stretch from afar: three faces on the same places of the picture."""
    u = unit(name + '.lo', ground=False)
    for sg, key in ((1, front), (-1, back)): u.quad('rubber', (0, 0.0, sg * 0.112), (2, 0.0, sg * 0.112), (2, H, sg * 0.112), (0, H, sg * 0.112), BELT, (0, 0, sg), key=key)
    u.grid('rubber', [[(0, H, 0.112), (2, H, 0.112)], [(0, H + 0.02, 0), (2, H + 0.02, 0)], [(0, H, -0.112), (2, H, -0.112)]], BELT_TOP, (0, 1, 0), key=top)
for i, (nm, post, f, b) in enumerate((('belt0', 1, 'bA', 'bC'), ('belt1', 0, 'bB', 'bD'), ('belt2', 1, 'bC', 'bA'), ('belt3', 0, 'bD', 'bB'))): belt(nm, 1.0, post, 11 + i, f, b, 5); beltlo(nm, 1.0, f, b, f'belttop{(11 + i) % 2}')
for i, (nm, post, f, b) in enumerate((('tall0', 1, 'tA', 'tB'), ('tall1', 0, 'tB', 'tA'))): belt(nm, 1.75, post, 31 + i, f, b, 9); beltlo(nm, 1.75, f, b, f'belttop{(31 + i) % 2}')


# ---- the pit wall: 4 m panels of concrete laid as two halves, raw along the straight, painted white by the garages
RAW, RAWT = 0xb6aa98, 0xb8afa2
def pitwall(name, half, seed, front, back, paint=None):
    H, T, FW, FH = 1.0, 0.15, 0.3, 0.09
    u = unit(name, seed, near=[(-2, 0, 0.15, H), (4, 0, 0.15, H)])
    j = [0.0] if half == 0 else [2.0]
    rnd = np.random.default_rng(seed)
    sc = [(rnd.uniform(0.25, 0.7), 0.1 + rnd.uniform(0, 0.6), 1.2 + rnd.uniform(0, 0.7), rnd.uniform(0.25, 0.6)) for _ in range(2)]
    holes = [(0.55, 0.78, 0.018), (1.45, 0.78, 0.018)]
    for sg, key, pt in ((1, front, paint), (-1, back, None)):
        P = [[(x, y, sg * d) for x in (0, 2.0)] for y, d in ((FH, T), (H - 0.02, T), (H, T - 0.02))]
        u.grid('concrete', P, RAW, (0, 0.05, sg), key=key, o=dict(top=H, joints=j, paint=pt, scuffs=sc if sg > 0 else (), per=2, moss=0.15, bolts=holes if not pt else ()))
        F = [[(x, y, sg * d) for x in (0, 2.0)] for y, d in ((-0.35, T + FW + 0.07), (0.0, T + FW + 0.01), (FH - 0.012, T + FW), (FH, T + FW - 0.012), (FH, T))]
        u.grid('concrete', F, RAWT, (0, 1, sg), key=f'foot{half}', dens=0.8, o=dict(top=9, joints=j, per=2, mud=0.8, moss=0.6))
    u.grid('concrete', [[(0, H, T - 0.02), (2, H, T - 0.02)], [(0, H, -T + 0.02), (2, H, -T + 0.02)]], RAWT, (0, 1, 0), key=f'walltop{half}', o=dict(top=9, joints=j, per=2, mud=0, moss=0.0))
pitwall('raw0', 0, 41, 'rA', 'rC'); pitwall('raw1', 1, 42, 'rB', 'rD'); pitwall('raw2', 0, 43, 'rC', 'rA'); pitwall('raw3', 1, 44, 'rD', 'rB')
pitwall('white0', 0, 45, 'wA', 'rA', 0xe9e5dc); pitwall('white1', 1, 46, 'wB', 'rB', 0xe9e5dc); pitwall('white2', 0, 47, 'wC', 'rC', 0xe9e5dc); pitwall('white3', 1, 48, 'wD', 'rD', 0xe9e5dc)

# the catch fence's post, on the wall's pit side: a square galvanised post on a bolted plate, its top bent to the track
u = unit('fpost', 51, ground=False); u.blocks = [(-2, 2, 0, 1.0, -0.15, 0.15)]
Z = -0.21
u.box('steel', -0.05, 0.05, 0.35, 3.55, Z - 0.05, Z + 0.05, 0x9a9ea6, skip='du', o=dict(rust=0.5, mud=0))
u.bar('steel', (0, 3.52, Z), (0, 3.96, Z + 0.46), 0.1, 0x9a9ea6, o=dict(rust=0.4, mud=0))
u.box('steel', -0.11, 0.11, 0.42, 0.72, -0.165, -0.15, 0x868b93, o=dict(rust=0.9, mud=0, bolts=[(-0.075, 0.48, 0.014), (0.075, 0.48, 0.014), (-0.075, 0.66, 0.014), (0.075, 0.66, 0.014)]))
u.box('steel', -0.11, 0.11, 0.80, 0.92, -0.165, -0.15, 0x868b93, o=dict(rust=0.9, mud=0))
for y in (1.1, 1.75, 2.4, 3.05, 3.5): u.box('steel', -0.062, 0.062, y, y + 0.05, Z - 0.062, Z + 0.062, 0x7b8088, skip='ud', o=dict(mud=0, rust=0.8), dens=0.6)


# ---- the steel rails: two W-beams (his 14:52 stills), and three by the start; bolts, a splice every second piece
W = [(0.0, 0.130), (0.012, 0.142), (0.040, 0.188), (0.062, 0.199), (0.092, 0.199), (0.112, 0.188), (0.140, 0.146), (0.155, 0.140), (0.170, 0.146), (0.198, 0.188), (0.218, 0.199), (0.248, 0.199), (0.270, 0.188), (0.298, 0.142), (0.310, 0.130)]
def rail(name, y0s, scale, seed, splice, paints=None, postTop=0.98):
    u = unit(name, seed, near=[])
    for k, y0 in enumerate(y0s):
        ys = [y0 + y * scale for y, d in W]
        bolts = [(0.0 + 0.004, y0 + 0.155 * scale, 0.017)]
        if splice: bolts += [(x, y0 + y * scale, 0.012) for x in (0.86, 1.14) for y in (0.075, 0.235)] + [(x, y0 + 0.155 * scale, 0.012) for x in (0.93, 1.07)]
        kind, col, o = ('steel', 0xc9ced5, dict(rust=0.14, per=2, mud=0.45, bolts=bolts, boltrust=0.5)) if not paints else ('painted', paints[k % len(paints)], dict(chips=0.74, bolts=bolts))
        P = [[(x, y, d) for x in ((0, 2.0) if not splice else (0, 1.0, 1.001, 2.0))] for y, (_, d) in zip(ys, W)]
        if splice:
            for r in P: r[0] = (r[0][0], r[0][1], r[0][2] + 0.0); r[1] = (1.0, r[1][1], r[1][2] + 0.004); r[2] = (1.001, r[2][1], r[2][2] - 0.004)
        u.grid(kind, P, col, (0, 0, 1), key=f'{name}w{k}', o=o)
        B = [[(x, y, d - 0.006) for x in (0, 2.0)] for y, (_, d) in zip(ys, W)]
        u.grid('steel', B, 0x9da2aa, (0, 0, -1), key=f'railback{seed % 2}', dens=0.6, o=dict(rust=0.3, mud=0.4, per=2))
        # the block between the beam and the post
        u.box('steel', -0.05, 0.05, y0 + 0.05 * scale, y0 + 0.26 * scale, 0.03, 0.142, 0x8f949c, skip='', dens=0.6, o=dict(rust=0.5))
    # the post: a channel, open to one side
    for (x0, x1, z0, z1) in ((-0.045, 0.045, 0.022, 0.030), (-0.045, 0.045, -0.050, -0.042), (-0.045, -0.037, -0.050, 0.030)):
        u.box('steel', x0, x1, -0.05, postTop, z0, z1, 0x99a0a8, o=dict(rust=0.45, mud=0.6), dens=0.7)
def raillo(name, y0s, scale, seed, postTop, plain=True):
    u = unit(name + '.lo', ground=False); w = [W[i] for i in (0, 3, 7, 11, 14)]
    for k, y0 in enumerate(y0s):
        for off, sg, key in ((0, 1, f'{name}w{k}'), (0.006, -1, f'railback{seed % 2}')): u.grid('steel', [[(x, y0 + y * scale, d - off) for x in (0, 2.0)] for y, d in w], 0xc9ced5, (0, 0, sg), key=key)
    u.box('steel', -0.04, 0.04, -0.05, postTop, -0.04, 0.03, 0x99a0a8, skip='du', dens=0.15)
rail('rail0', (0.3, 0.64), 1.0, 61, False); rail('rail1', (0.3, 0.64), 1.0, 62, True)
rail('tri0', (0.05, 0.335, 0.62), 0.87, 63, False, postTop=0.93); rail('tri1', (0.05, 0.335, 0.62), 0.87, 64, True, postTop=0.93)
rail('triend', (0.05, 0.335, 0.62), 0.87, 65, False, paints=(0xc4615f, 0xe9e4dc, 0xc4615f), postTop=0.93)
for nm, ys, sc, sd, pt in (('rail0', (0.3, 0.64), 1.0, 61, 0.98), ('rail1', (0.3, 0.64), 1.0, 62, 0.98), ('tri0', (0.05, 0.335, 0.62), 0.87, 63, 0.93), ('tri1', (0.05, 0.335, 0.62), 0.87, 64, 0.93), ('triend', (0.05, 0.335, 0.62), 0.87, 65, 0.93)): raillo(nm, ys, sc, sd, pt)


# ---- the tyre stacks: five road tyres, each a little off the next, its own tread, the top one open
def tyres(name, seed, n=5, H=0.21, band=None, R=0.31, seg=14):
    u = unit(name, seed, near=[(-0.62, 0, 0.3, n * H), (0.62, 0, 0.3, n * H)])
    rnd = np.random.default_rng(seed)
    A = [2 * math.pi * i / seg for i in range(seg + 1)]
    rows, off = [], (0, 0)
    for k in range(n):
        off = (rnd.uniform(-0.018, 0.018), rnd.uniform(-0.018, 0.018)) if k else (0, 0); r = R * rnd.uniform(0.965, 1.0)
        for r_, y in ((r - 0.052, 0.004), (r - 0.012, 0.032), (r, 0.065), (r, H - 0.065), (r - 0.012, H - 0.032), (r - 0.052, H - 0.004)):
            rows.append([(off[0] + r_ * math.cos(a), k * H + y, off[1] + r_ * math.sin(a)) for a in A])
    u.grid('tyre', rows, 0x3e3c42, smooth=True, key=name, o=dict(h=H, n=n, band=band)); u.g[-1]['closed'] = True
    P = np.array(rows); nrm = np.cross(P[:-1, 1:] - P[:-1, :-1], P[1:, :-1] - P[:-1, :-1]); mid = (P[:-1, :-1] + P[1:, 1:]) / 2; mid[..., 1] = 0
    u.g[-1]['flip'] = bool(np.sum(nrm * mid) < 0)
    T = n * H; ox, oz = off
    top = [[(ox + q * math.cos(a), y, oz + q * math.sin(a)) for a in A] for q, y in ((R - 0.055, T - 0.004), (0.20, T + 0.002), (0.185, T - 0.02), (0.20, T - 0.10), (0.02, T - 0.16))]
    u.grid('rubber', top, 0x3f3d43 if band is None else band, (0, 1, 0), smooth=False, dens=0.7, key=name + 't', o=dict(rows=(), mud=0, top=9, bolts=()))
    # (from afar: eight sides, a dark lid)
    lo = unit(name + '.lo', ground=False); A = [2 * math.pi * i / 8 for i in range(9)]
    P = np.array([[(R * 0.98 * math.cos(a), y, R * 0.98 * math.sin(a)) for a in A] for y in (0.0, T)])
    lo.grid('tyre', P, 0x3e3c42, smooth=True, key=name); lo.g[-1]['closed'] = True; lo.g[-1]['flip'] = u.g[0]['flip']
    lo.grid('rubber', [[(q * math.cos(a), y, q * math.sin(a)) for a in A] for q, y in ((R * 0.98, T), (0.02, T - 0.10))], 0x3f3d43, (0, 1, 0), key=name + 't')
for i in range(3): tyres(f'tyres{i}', 71 + i)


# ---- the tall boards: a white face for a banner (its foot 0.45 m up), three battens behind the planks of its back
for nm, H, sd in (('board275', 2.75, 85), ('board375', 3.75, 86)):
    u = unit(nm, sd, dens=0.7, ground=True)
    u.quad('painted', (0, 0.45, 0), (2, 0.45, 0), (2, H, 0), (0, H, 0), 0xe4e1da, (0, 0, 1), o=dict(top=H, mud=0.3, chips=0.74))
    u.quad('wood', (0, 0.45, -0.045), (2, 0.45, -0.045), (2, H, -0.045), (0, H, -0.045), 0x8f7d6b, (0, 0, -1), o=dict(w=0.2, grey=0.6, mud=0.2))
    u.quad('wood', (0, H, 0), (2, H, 0), (2, H, -0.045), (0, H, -0.045), 0x9a8875, (0, 1, 0), dens=0.7, o=dict(w=0.2, mud=0))
    u.quad('wood', (0, 0.45, 0), (2, 0.45, 0), (2, 0.45, -0.045), (0, 0.45, -0.045), 0x8f7d6b, (0, -1, 0), dens=0.4, o=dict(w=0.2))
    for x in (0.0, 2.0): u.box('wood', x - 0.0225, x + 0.0225, 0.45, H, -0.045, -0.0, 0x8f7d6b, skip='udfb', dens=0.4, o=dict(along='t', w=0.2))
    for y in (0.62, (H + 0.45) / 2 - 0.05, H - 0.27): u.box('steel', 0, 2, y, y + 0.08, -0.085, -0.045, 0x8d929b, skip='lrf', dens=0.8, o=dict(rust=0.5, mud=0, per=2))


# ---- the tall boards' frames behind them: a square post, a strut to a stake in the ground, two rails; one a 3 m
for nm, H in (('prop275', 2.75), ('prop375', 3.75)):
    u = unit(nm, 81 + int(H), ground=True)
    G, o = 0x8d929b, dict(rust=0.5, mud=0.6)
    u.box('steel', -0.045, 0.045, -0.02, H + 0.03, -0.17, -0.08, G, o=o, dens=0.7)
    u.bar('steel', (0, H * 0.72, -0.16), (0, 0.0, -0.16 - H * 0.42), 0.06, G, o=o, dens=0.7)
    u.bar('steel', (0, H * 0.33, -0.16), (0, H * 0.24, -0.16 - H * 0.28), 0.045, G, o=o, dens=0.7)
    u.box('concrete', -0.16, 0.16, -0.05, 0.10, -0.32 - H * 0.42, -0.02 - H * 0.42, RAWT, dens=0.5)
    u.box('steel', -0.09, 0.09, 0.0, 0.012, -0.215, -0.05, 0x7f848c, dens=0.5, o=o)


# ---- the flags across from the pits: a tapered white pole with an arm, a tall cloth on it moved by the wind
FONT = next((f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(f)), None)
def word(text, w, h, rot=True):
    """A word as a mask 0..1, h by w cells of 5 mm, read upwards."""
    W_, H_ = int(w / 0.005), int(h / 0.005)
    im = Image.new('L', (H_, W_) if rot else (W_, H_), 0); d = ImageDraw.Draw(im)
    s = 10
    while True:
        f = ImageFont.truetype(FONT, s) if FONT else ImageFont.load_default(s)
        b = d.textbbox((0, 0), text, font=f)
        if b[2] - b[0] > im.width * 0.96 or b[3] - b[1] > im.height * 0.96: break
        s += 2
    d.text(((im.width - b[2] - b[0]) / 2, (im.height - b[3] - b[1]) / 2), text, font=f, fill=255)
    if rot: im = im.rotate(90, expand=True)
    return np.asarray(im, float) / 255
u = unit('flag', 91, dens=0.62)
u.lathe('painted', 0, 0, [(0.055, 0.0), (0.05, 2.5), (0.036, 7.55), (0.0, 7.6)], 8, 0xe4e4e6, o=dict(chips=0.8, top=7.5), dens=0.5)
u.box('concrete', -0.3, 0.3, -0.05, 0.10, -0.3, 0.3, RAWT, dens=0.6)
u.tube('painted', [(0, 7.42, 0), (0.98, 7.42, 0)], 0.014, 4, 0xd8d8dc, dens=0.4)
rows = []
for j in range(15):                                                  # (cells small enough that the two cloths' folds never cross each other)
    v = j / 14; y = 7.40 - v * 4.1; r = []
    for i in range(10):
        s = i / 9; a = 0.03 + 0.10 * s * (0.3 + v)
        r.append((0.05 + 0.9 * s, y - 0.05 * s * v, a * math.sin(s * 4.6 + v * 4.4)))
    rows.append(r)
# (the word reads the right way from both sides, as a flag of two cloths has it)
w_ = word('LINNARING', 0.42, 2.9)
for side in (1, -1): u.grid('cloth', [[(x, y, z + side * 0.009) for x, y, z in r] for r in rows[::-1]], 0xe9e8ec, (0, 0, side), smooth=True, o=dict(wide=0.9, word=(w_[:, ::side], 0.26, 0.68, 3.95, 6.85), ink=0x6b6878), dens=1.2)


# ---- the start gantry 10 m past the line, as the onboard video has it: a flat white box beam on white legs, the start
# lights hung under it, a small dark clock at the pit end; no name on it. Its feet are 20.41 m apart, x from the grass
L, TOP, HB, D = 20.41, 6.4, 1.05, 0.5
u = unit('gantry', 95, dens=0.42)
WH = 0xe6e4e2
for x in (0.0, L):
    for sg in (-1, 1): u.box('painted', x - 0.11, x + 0.11, 0, TOP - HB, sg * 0.3 - 0.09, sg * 0.3 + 0.09, WH, skip='u', o=dict(top=TOP, chips=0.79, mud=0.5))
    for y in (0.9, 2.1, 3.3, 4.5): u.bar('painted', (x, y, -0.21), (x, y + 0.6, 0.21), 0.06, WH, o=dict(top=9))
    u.box('concrete', x - 0.45, x + 0.45, -0.1, 0.16, -0.65, 0.65, RAWT)
    u.box('steel', x - 0.17, x + 0.17, 0.16, 0.18, -0.45, 0.45, 0x8d929b)
n = 10
for sg in (-1, 1):                                                   # the beam's faces: panels 2 m wide with a shadow between
    for i in range(n):
        a, b = -0.35 + (L + 0.7) * i / n, -0.35 + (L + 0.7) * (i + 1) / n
        z = sg * D / 2
        P = [[(a, TOP - HB, z * 0.94), (b, TOP - HB, z * 0.94)], [(a, TOP - HB + 0.02, z), (b, TOP - HB + 0.02, z)], [(a, TOP - 0.02, z), (b, TOP - 0.02, z)], [(a, TOP, z * 0.94), (b, TOP, z * 0.94)]]
        u.grid('painted', P, WH, (0, 0, sg), key=f'beam{(i * 3 + (sg > 0)) % 4}', o=dict(top=TOP, mud=0, chips=0.8, dirt=0.4, shade=(lambda a, b: lambda f: 1 - 0.5 * np.clip(1 - np.minimum(np.abs(f.X - a), np.abs(f.X - b)) / 0.012, 0, 1))(a, b)))
u.box('painted', -0.35, L + 0.35, TOP - HB, TOP, -D / 2 + 0.01, D / 2 - 0.01, WH, skip='fb', o=dict(mud=0, top=TOP), dens=0.7)
u.box('steel', -0.3, L + 0.3, TOP, TOP + 0.05, -0.06, 0.06, 0x8d929b, dens=0.5)
M = L * 0.42                                                         # (the middle of the track from the grass foot)
u.box('painted', M - 1.35, M + 1.35, TOP - HB - 0.62, TOP - HB - 0.06, -0.14, 0.14, 0x2e3037, o=dict(mud=0, dirt=0.2, chips=9), dens=1.4)
for x in (M - 1.1, M + 1.1): u.box('steel', x - 0.03, x + 0.03, TOP - HB - 0.08, TOP - HB + 0.01, -0.03, 0.03, 0x8d929b)
for k in range(5):                                                   # five pairs of lamps, dark lenses in hoods, the low row green
    x = M - 1.04 + 0.52 * k
    for y, col in ((TOP - HB - 0.20, 0x5a2a2c), (TOP - HB - 0.46, 0x3f9a63)):
        A = [2 * math.pi * i / 10 for i in range(11)]
        for sg in (-1, 1):
            z = sg * 0.141
            u.grid('flat', [[(x + r * math.cos(a), y + r * math.sin(a), z + sg * d) for a in A] for r, d in ((0.001, 0.0), (0.085, 0.003))], col, (0, 0, sg), key=f'lamp{col}', dens=2)
            u.grid('painted', [[(x + r * math.cos(a), y + r * math.sin(a), z + sg * d) for a in A[:6]] for r, d in ((0.095, 0.0), (0.10, 0.09))], 0x25272d, (0, -1, 0), key='hood', dens=1, back=True, o=dict(mud=0, chips=9))
u.box('painted', L - 3.6, L - 1.7, TOP - HB + 0.12, TOP - 0.12, -D / 2 - 0.09, -D / 2, 0x1f2127, o=dict(mud=0, dirt=0.1, chips=9), dens=1.4)


# ---- the fences' mesh, a small see-through picture of its own: a tile 1 m wide and 3.2 m high (its top 0.6 m the bent
# part over the posts), woven wire with a cable every 0.65 m
def mesh_picture():
    from kit import OUT
    w, h = 256, 1024; Y, X = np.mgrid[0:h * 2, 0:w * 2] + 0.5
    x, y = X / (w * 2), (h * 2 - Y) / (h * 2) * 3.2
    a = np.zeros(x.shape)
    for s in (1, -1):
        q = (x * 16 + s * y * 16) % 1.0; a = np.maximum(a, np.clip(1.25 - np.abs(q - 0.5) / 0.055, 0, 1))
    a *= 0.75
    for c in (0.03, 0.68, 1.33, 1.98, 2.58, 2.86, 3.14): a = np.maximum(a, np.clip(1.6 - np.abs(y - c) / 0.007, 0, 1))
    im = Image.merge('LA', (Image.new('L', (w * 2, h * 2), 176), Image.fromarray((a * 255).astype(np.uint8)))).resize((w, h), Image.BOX)
    im.save(os.path.join(OUT, 'mesh.png'))


if __name__ == '__main__':
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'data', 'prn', 'bake'), exist_ok=True)
    mesh_picture()
    bake_page('audru', U, size=2048, samples=48, reach=0.7, extra=dict(gantry=L))
