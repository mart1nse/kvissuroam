"""Endla theatre for the Pärnu preview (?city=parnu&fin=1): the front to Keskväljak with its concrete frame round two bands of
glass, the name over it, the dark canopy hanging under it like a hammock; the round windows beside it, the tall bays behind;
the café's dark glass box along Akadeemia with its fins, its leaning posts and the low concrete walls by the pavement; the
glass pavilion to the east; the stage house's tall piers to the park.

    python tools/prn/blender/endla.py [--nopack] [--keepao] [--flat]

Looked at while modelling (never copied): photographs from passing cars (Mapillary) and the Land Board's oblique air photos of
2023 and 2024; widths and heights are the map block's own. Heights are from the floor, y 5.0 in the game. The game lays them in
src/world/prn/endlafine.js."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import bake_page, fbm, mix, rgb, sm, vn, _lat
from house import House, Win, PI

WALL, FRAME, DARK, STEEL, CONC, TIN, ROOF = 0xc3c1bc, 0xcac8c1, 0x3b4046, 0xb9bec3, 0xbab7b0, 0xc2c8cd, 0x45484c
GL, GLT = 0x46535f, 0x3d4954                                          # the front's glass, the café's darker
LO = -0.9                                                             # a wall's foot, under the lowest ground (to the west)
U = []


def H(*a, **k):
    h = House(*a, **k); U.append(h); return h


def rounds(f):
    """The render with round windows painted on it (the far form shows these)."""
    c, h = kit.PAINT['plaster'](f)
    for x, y, r in f.o.get('rounds', ()):
        d = np.hypot(f.S - x, f.T - y); c = mix(c, c * 0.62, sm(r + 0.10, r + 0.02, d)); c = mix(c, rgb(GL) * (0.6 + 0.5 * (f.T - y + r) / (2 * r))[..., None], sm(r - 0.02, r - 0.05, d))
    return c, h


def poster(f):
    """A play's tall banner: a dark field, a red square, a pale round, a few lines of small print; nobody's in particular."""
    s, t, n = f.S / f.w, f.T / f.h, f.o['n']
    a, b = ((0x2f3038, 0xb7484a), (0x3a3440, 0xc08b52), (0xd9d4cc, 0x4f5a72))[n % 3]
    c = np.broadcast_to(rgb(a), f.S.shape + (3,)) * (0.85 + 0.35 * fbm(s * 3, t * 9, n, 3))[..., None]
    c = mix(c, rgb(b), sm(0.02, 0.0, np.maximum(np.abs(s - 0.22) - 0.14, (np.abs(t - 0.93) - 0.035) * f.h / f.w)))
    v = np.mod(t * 1.7 - s * 0.45 + 0.12 * fbm(s * 2, t * 5, n + 5, 3), 1.0)                                  # two broad slanting fields and a round one over them
    c = mix(c, rgb((0x77747f, 0x8a7681, 0xb9b3a9)[n % 3]) * (0.8 + 0.3 * t)[..., None], sm(0.42, 0.40, np.abs(v - 0.5)) * (t > 0.2) * (t < 0.76) * 0.55)
    c = mix(c, rgb(0xd9c3ae), sm(0.03, 0.0, np.hypot((s - 0.62) * f.w, (t - 0.55) * f.h) - 0.52) * 0.85)
    row = np.floor(t * 60); word = (_lat(np.floor(s * 26), row, n) > 0.3) * (np.abs(t * 60 - row - 0.5) < 0.28) * (s > 0.12) * (s < 0.12 + 0.7 * _lat(row, row * 0 + 1, n + 3))
    c = mix(c, rgb(0xeae6df), word * ((t < 0.16) & (t > 0.05)) * 0.8)
    big = (np.abs(t - 0.815) < 0.028) * (np.abs(np.mod(s * 7.0, 1.0) - 0.5) < 0.33) * (s > 0.1) * (s < 0.9); c = mix(c, rgb(0xe8e3da), big * 0.9)
    f.r = 0.7
    return c, np.zeros(f.S.shape)


def mural(f):
    """Cast concrete with a black drawing on it: a long snake of a line that ends in a bird's head, small dancers on its back."""
    c, h = kit.PAINT['concrete'](f)
    x, y = f.X, f.Y; ink = np.zeros(x.shape)
    line = lambda ax, ay, bx, by, w: sm(w, w * 0.7, np.hypot(x - ax - (bx - ax) * np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / max(1e-6, (bx - ax) ** 2 + (by - ay) ** 2), 0, 1), y - ay - (by - ay) * np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / max(1e-6, (bx - ax) ** 2 + (by - ay) ** 2), 0, 1)))
    P = [(0.62, 1.38), (0.50, 1.25), (0.60, 1.10), (0.72, 0.92), (0.66, 0.66), (0.90, 0.50), (1.4, 0.44), (2.1, 0.40), (2.8, 0.44), (3.4, 0.50), (3.72, 0.72), (3.70, 0.98), (3.80, 1.20), (3.98, 1.26), (4.10, 1.16)]
    for p, q in zip(P, P[1:]): ink = np.maximum(ink, line(*p, *q, 0.05))
    ink = np.maximum(ink, sm(0.12, 0.09, np.hypot(x - 3.90, y - 1.27)))
    for k, bx in enumerate((1.18, 1.75, 2.35, 2.95)):
        d = (-1) ** k * 0.06; g = 0.52; ink = np.maximum(ink, sm(0.075, 0.06, np.hypot(x - bx - d, y - g - 0.70)))
        for a in ((bx + d, g + 0.60, bx, g + 0.32, 0.055), (bx, g + 0.32, bx - 0.14, g + 0.12, 0.035), (bx - 0.14, g + 0.12, bx - 0.05 + d, g, 0.03), (bx, g + 0.32, bx + 0.15, g + 0.16, 0.035), (bx + 0.15, g + 0.16, bx + 0.22, g + 0.02 + 0.08 * (k % 2), 0.03),
                  (bx + d, g + 0.55, bx - 0.20, g + 0.70 + d, 0.028), (bx + d, g + 0.55, bx + 0.22, g + 0.74 - d, 0.028)): ink = np.maximum(ink, line(*a))
    keep = 1 - 0.35 * sm(0.62, 0.75, fbm(x * 9, y * 9, f.seed + 3, 4))
    return mix(c, rgb(0x2c2b2d), ink * keep), h


def sash(f):
    """A tall sheet of the café's glass: dark, the trees and the sky in it, a joint each way (o['xs'], o['ys'])."""
    S, T, sd = f.S, f.T, f.seed; t = T / f.h
    c = np.broadcast_to(f.base, S.shape + (3,)) * (0.72 + 0.50 * t)[..., None]
    tree = sm(0.46, 0.60, fbm(S * 0.55 + sd, T * 0.42, sd, 5) + 0.18 * (0.55 - t)); c = mix(c, c * 0.55, tree * 0.7)
    twig = sm(0.05, 0.0, np.abs(fbm(S * 1.1, T * 0.9, sd + 4, 4) - 0.5)) * sm(0.2, 0.5, t); c = mix(c, c * 0.7, twig * 0.22)
    c = mix(c, rgb(0x9fb0c2), sm(0.62, 0.86, fbm(S * 0.3 + 9, T * 0.25, sd + 7, 3)) * t * 0.35)
    if f.o.get('lit'):                                                                                       # the lamps inside, in rows
        k = f.o['lit'] * f.h; row = np.maximum(sm(0.09, 0.03, np.hypot(np.mod(S, 0.65) - 0.33, (T - k) * 1.3)), 0.7 * sm(0.07, 0.02, np.hypot(np.mod(S + 0.3, 0.65) - 0.33, (T - k + 0.38) * 1.3)))
        c = mix(c, rgb(0xb98c5e), sm(1.5, 0.0, np.abs(T - k + 0.3)) * 0.22); c = mix(c, rgb(0xf0cf9a), row * 0.85)
    n = _lat(np.searchsorted(f.o.get('xs', (99,)), S.ravel()).reshape(S.shape).astype(float), np.searchsorted(f.o.get('ys', (99,)), T.ravel()).reshape(S.shape).astype(float), sd); c = c * (0.92 + 0.16 * n)[..., None]
    for x in f.o.get('xs', ()): c = mix(c, rgb(0x23262a), sm(0.032, 0.024, np.abs(S - x)))
    for y in f.o.get('ys', ()): c = mix(c, rgb(0x23262a), sm(0.032, 0.024, np.abs(T - y)))
    f.r = 0.07 + 0.1 * sm(0.6, 0.0, T); return c, np.zeros(S.shape)


FONT = next((p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(p)), None)
def strokes(h, text, x, y, z, hi, w, t, col, gap=0.36, deep=0.1, kind='painted', lo='front'):
    """Letters of straight bars, hi high, w wide, t thick, from x on; returns where they end."""
    B = {'E': ['l', 't', 'm', 'b'], 'L': ['l', 'b'], 'T': ['c', 't'], 'O': ['l', 'r', 't', 'b'], 'D': ['l', 'r', 't', 'b'], 'U': ['l', 'r', 'b'], 'H': ['l', 'r', 'm'], 'I': ['c'], 'R': ['l', 't', 'm', 'ru', 'rd'], 'N': ['l', 'r', 'dn'], 'A': ['l', 'r', 't', 'm'], 'K': ['l', 'ku', 'kd'], 'V': ['v1', 'v2'], 'S': ['t', 'm', 'b', 'ul', 'rd'], 'F': ['l', 't', 'm'], 'P': ['l', 't', 'm', 'ru'], 'M': ['l', 'r', 'm1', 'm2'], 'J': ['r', 'jl', 'b']}
    o = dict(mud=0, dirt=0.2, chips=0.9)
    for ch in text:
        if ch == ' ': x += w * 0.9; continue
        ww = t if ch == 'I' else w; n = f'{h.name}.{t}{hi}'
        box = lambda a, b, c, d, k: h.box(kind, x + a, x + b, y + c, y + d, z, z + deep, col, skip='b', lo=lo, o=o, name=n + k)
        bar = lambda a, c, b, d: h.grid(kind, [[(x + a - t / 2, y + c, z + deep), (x + a + t / 2, y + c, z + deep)], [(x + b - t / 2, y + d, z + deep), (x + b + t / 2, y + d, z + deep)]], col, (0, 0, 1), o=o, name=n + 'bar')
        tx = t * 0.62
        for s in B[{'Õ': 'O', 'Ä': 'A'}.get(ch, ch)]:
            if s == 'l': box(0, t, 0, hi, 'v')
            elif s == 'r' and ch == 'D':                              # its round side: an upright and two cut corners
                c0, c1 = ww - t * 1.9, hi * 0.27; box(ww - t, ww, c1, hi - c1, 'v')
                for ya, yb, yc in ((hi, hi - tx, hi - c1), (0, tx, c1)):
                    q = [[(x + c0, y + yb, z + deep), (x + ww - t, y + yc, z + deep)], [(x + c0, y + ya, z + deep), (x + ww, y + yc, z + deep)]]
                    h.grid(kind, q if ya else q[::-1], col, (0, 0, 1), o=o, name=n + 'cut')
            elif s == 'r': box(ww - t, ww, 0, hi, 'v')
            elif s == 'c': box(ww / 2 - t / 2, ww / 2 + t / 2, 0, hi, 'v')
            elif s == 't': box(t if ch != 'T' else 0, ww - (t * 1.9 if ch == 'D' else t if ch in 'OAÕPÄ' else 0), hi - tx, hi, 'h')
            elif s == 'b': box(t, ww - (t * 1.9 if ch == 'D' else t if ch in 'OUÕ' else 0), 0, tx, 'h')
            elif s == 'm': box(t, ww - (t if ch in 'HARPÄ' else ww * 0.12), hi * 0.46, hi * 0.46 + tx, 'h')
            elif s == 'ru': box(ww - t, ww, hi * 0.46, hi, 'u')
            elif s == 'ul': box(0, t, hi * 0.5, hi, 'u')
            elif s == 'rd': bar(ww * 0.5, hi * 0.46, ww - t / 2, 0) if ch == 'R' else box(ww - t, ww, 0, hi * 0.5, 'u')
            elif s == 'dn': bar(t * 0.7, hi, ww - t * 0.7, 0)
            elif s == 'ku': bar(t * 1.2, hi * 0.45, ww - t / 2, hi)
            elif s == 'kd': bar(t * 1.6, hi * 0.55, ww - t / 2, 0)
            elif s == 'v1': bar(t / 2, hi, ww / 2, 0)
            elif s == 'v2': bar(ww - t / 2, hi, ww / 2, 0)
            elif s == 'm1': bar(t * 0.7, hi, ww / 2, hi * 0.30)
            elif s == 'm2': bar(ww - t * 0.7, hi, ww / 2, hi * 0.30)
            elif s == 'jl': box(0, t, 0, hi * 0.32, 'j')
        if ch == 'Ä':
            for c in (0.30, 0.70): box(ww * c - t * 0.45, ww * c + t * 0.45, hi * 1.10, hi * 1.10 + t * 0.85, 'd')
        if ch == 'Õ': box(ww * 0.2, ww * 0.8, hi * 1.12, hi * 1.12 + tx, 'h')
        x += ww + gap
    return x


kit.PAINT.update(rounds=rounds, poster=poster, mural=mural, sash=sash)
kit.ROUGH.update(rounds=0.9, poster=0.7, mural=0.92, sash=0.07)
RW = dict(dirt=1.15, mud=0.55, mend=1.0, crack=0.5)                    # the old render, streaked

# ================================================================ the front (x 0 the middle of the map's own, z 0 its plane)
XL, XR, ZF = -14.7, 13.85, 0.30                                       # its two corners, the plane of the walls beside the frame
FA, FB, IA, IB = -10.0, 9.3, -8.9, 8.2                                # the frame's outer and inner edges
YF, YG, YB1, YB0, YL, YC = 13.6, 12.75, 10.0, 9.25, 4.95, 14.9        # frame's top, glass's top, the beam's edges, the glass's foot
top = lambda x: 15.05 + 0.80 * (1 - abs((x - (XL + XR) / 2) / ((XR - XL) / 2)))
f = H('efront', 11, dens=0.8, reach=1.6)
f.wall('plaster', XL, FA, LO, YC, ZF, WALL, wins=[Win(-13.1, -11.9, 0.95, 2.85, depth=0.2, frame=DARK, glass=GL, curtain=0, n=1)], o=dict(RW))
f.wall('plaster', FB, XR, LO, YC, ZF, WALL, wins=[Win(10.95, 12.15, 0.95, 2.85, depth=0.2, frame=DARK, glass=GL, curtain=0, n=2)], o=dict(RW, sx=30))
f.wall('plaster', FA, FB, YF, YC, ZF, WALL, o=dict(RW, sx=14, mud=0))
xs = [XL + (XR - XL) * k / 8 for k in range(9)]
f.grid('plaster', [[(x, YC, ZF) for x in xs], [(x, top(x), ZF) for x in xs]], WALL, (0, 0, 1), o=dict(RW, mud=0))
# the frame: two piers that lean out as they rise, a deep lintel, the pale beam between the bands
fo = dict(dirt=0.9, mud=0.5, moss=0.1)
z0, z1, zb = 0.72, 1.30, -0.30
zat = lambda y: z0 + (z1 - z0) * (y - LO) / (YF - LO)
for s, a, b in ((-1, FA, IA), (1, IB, FB)):
    f.grid('stone_', [[(a, LO, z0), (b, LO, z0)], [(a, YF, z1), (b, YF, z1)]], FRAME, (0, 0, 1), o=fo)
    for x, n in ((a, -1), (b, 1)):
        inner = (n > 0) == (s < 0)
        f.grid('stone_', [[(x, LO, zb if inner else ZF), (x, LO, z0)], [(x, YF, zb if inner else ZF), (x, YF, z1)]], FRAME, (n, 0, 0), o=fo, dens=0.8)
f.grid('stone_', [[(IA, YG, zat(YG)), (IB, YG, zat(YG))], [(IA, YF, z1), (IB, YF, z1)]], FRAME, (0, 0, 1), o=dict(fo, mud=0))
f.grid('stone_', [[(IA, YG, zb), (IB, YG, zb)], [(IA, YG, zat(YG)), (IB, YG, zat(YG))]], FRAME, (0, -1, 0), o=dict(fo, mud=0), dens=0.6)
f.grid('tin', [[(FA - 0.03, YF, z1 + 0.04), (FB + 0.03, YF, z1 + 0.04)], [(FA - 0.03, YF + 0.10, ZF), (FB + 0.03, YF + 0.10, ZF)]], ROOF, (0, 1, 0.1), dens=0.4)
f.box('stone_', IA, IB, YB0, YB1, zb, 0.42, FRAME, skip='blr', o=dict(fo, mud=0))
# the glass: eleven tall sheets a band, dark rails at foot and head, slim posts between
N = 11; pw = (IB - IA) / N
for y0, y1, nm in ((YL, YB0, 'a'), (YB1, YG, 'b')):
    for k in range(N):
        a = IA + pw * k; v = (k * 7 + (nm == 'b') * 2) % 4
        o = dict(win=dict(glass=GL, frame=DARK, curtain=0, n=v + 1, bw=0.05, bars=((0.0, pw), (0.0, y1 - y0)) if nm == 'b' else ((0.0, pw), (0.0, 1.15, y1 - y0))))
        f.grid('pane', [[(a, y0, zb + 0.04), (a + pw, y0, zb + 0.04)], [(a, y1, zb + 0.04), (a + pw, y1, zb + 0.04)]], 0xffffff, (0, 0, 1), o=o, name=f'ep{nm}{v}')
        if k: f.box('painted', a - 0.035, a + 0.035, y0, y1, zb + 0.04, zb + 0.17, DARK, skip='bdu', lo=None, o=dict(mud=0, chips=0.95), name=f'emul{nm}')
    for y in (y0, y1 - 0.10): f.box('painted', IA, IB, y, y + 0.10, zb + 0.04, zb + 0.15, DARK, skip='blr', lo=None, o=dict(mud=0, chips=0.95), name='erail')
# the ground floor behind: five wide openings between its piers, doors in the three in the middle
wins = []
for k in range(5):
    c = -0.35 + (k - 2) * 3.42; door = 0 < k < 4
    wins.append(Win(c - 1.15, c + 1.15, 0.15 if door else 0.75, 2.95, depth=0.25, frame=DARK, glass=GL, curtain=0, n=k + 3, mull=[1.15] if door else [0.77, 1.53], panel=0.35 if door else 0.0, trans=[2.15] if door else (), fw=0.09))
f.wall('plaster', IA, IB, LO, YL, zb + 0.10, 0xadaba7, wins=wins, o=dict(RW, sx=50, dirt=0.4))
f.box('stone_', FA + 0.6, FB - 0.6, LO, 0.14, 0.0, 2.3, 0xb5b2ab, skip='bd', o=dict(w=1.3, moss=0.25))
for c in (-3.77, -0.35, 3.07): f.box('flat', c - 0.9, c + 0.9, 0.14, 0.155, 0.35, 1.25, 0x4b4846, skip='bdlr', lo=None, name='emat')
# the canopy: a dark sheet slung between the piers, lowest and widest in the middle
A = [k / 16 for k in range(17)]; hang = lambda t: math.sin(PI * t) ** 0.8
ca = lambda t, u: (IA - 0.9 + (IB - IA + 1.8) * t, 5.75 - 1.15 * hang(t) + 0.10 * u, zb + 0.3 + (0.95 + 2.5 * hang(t)) * u)
co = dict(mud=0, chips=0.93, dirt=0.3)
f.grid('painted', [[tuple(np.add(ca(t, u), (0, 0.24, 0))) for t in A] for u in (0, 0.5, 1)], DARK, (0, 1, 0), smooth=True, o=co, lo=[[tuple(np.add(ca(t, u), (0, 0.24, 0))) for t in A[::2]] for u in (0, 1)])
f.grid('painted', [[ca(t, u) for t in A] for u in (0, 1)], 0x4b5157, (0, -1, 0), smooth=True, o=co, lo=[[ca(t, u) for t in A[::2]] for u in (0, 1)])
f.grid('painted', [[ca(t, 1) for t in A], [tuple(np.add(ca(t, 1), (0, 0.24, 0.05))) for t in A]], 0x2f3338, (0, 0, 1), smooth=True, o=co, lo=[[ca(t, 1) for t in A[::2]], [tuple(np.add(ca(t, 1), (0, 0.24, 0.05))) for t in A[::2]]])
for k in range(1, 12):                                                # its ribs
    t = k / 12; f.a.bar('painted', ca(t, 0.05), ca(t, 0.98), 0.07, DARK, o=co, h=0.10)
for t in (0.2, 0.4, 0.6, 0.8): f.a.tube('painted', [ca(t, 0.85), (ca(t, 0)[0], 7.1, zb + 0.15)], 0.022, 5, STEEL, o=co)
# the name, and the square between its two words
x = strokes(f, 'ENDLA', -7.35, 14.0, ZF, 0.82, 0.62, 0.15, 0x35383c, gap=0.62)
f.box('painted', x - 0.05, x + 0.85, 13.95, 14.85, ZF, ZF + 0.12, 0x4a3a44, skip='b', lo='front', o=co)
strokes(f, 'TEATER', x + 1.45, 14.0, ZF, 0.82, 0.62, 0.15, 0x35383c, gap=0.62)
# the plays' banners
for n, (a, b) in enumerate(((-13.45, -11.25), (10.45, 12.65))):
    f.box('painted', a - 0.05, b + 0.05, 5.6, 13.45, ZF, ZF + 0.06, DARK, skip='b', lo=None, o=co)
    f.grid('poster', [[(a, 5.65, ZF + 0.07), (b, 5.65, ZF + 0.07)], [(a, 13.4, ZF + 0.07), (b, 13.4, ZF + 0.07)]], 0xffffff, (0, 0, 1), o=dict(n=n))
for x in (-10.5, 9.85): f.a.tube('painted', [(x, LO, ZF + 0.08), (x, 14.6, ZF + 0.08)], 0.06, 6, 0x8f9194, o=co)      # downpipes
# the roof's thin dark edge along the front, up to the middle
m = (XL + XR) / 2
for s, xe in ((-1, XL - 0.62), (1, XR + 0.62)):
    a, b = (xe, top(XL if s < 0 else XR) - 0.035), (m, top(m))
    f.rake('painted', a, b, [(0.0, -0.10), (0.66, -0.04), (0.66, 0.16)], ZF, 0x55585c, o=co, dens=0.5)
    f.rake('tin', a, b, [(0.66, 0.16), (-0.9, 0.24)], ZF, ROOF, dens=0.35)

# ================================================================ the sides (x along, y from the wings' roofs up)
EY = 15.05
def roundwin(h, cx, cy, r, z, col, k):
    n = 24; A = [2 * PI * i / n for i in range(n + 1)]; q = r + 0.10; b = z - 0.24
    ring = lambda R, zz: [(cx + R * math.cos(a), cy + R * math.sin(a), zz) for a in A]
    sq = [(cx + q * math.cos(a) / max(abs(math.cos(a)), abs(math.sin(a))), cy + q * math.sin(a) / max(abs(math.cos(a)), abs(math.sin(a))), z) for a in A]
    h.grid('plaster', [ring(r, z), sq], col, (0, 0, 1), lo=None, o=dict(dirt=0.6, mud=0), name='ercor')
    h.a.grid('plaster', h._p([ring(r, z), ring(r - 0.05, b)]), 0xd4d2cc, key='erev', smooth=True, o=dict(dirt=0.8, mud=0))
    h.grid('pane', [ring(0.01, b + 0.01), ring(r - 0.04, b + 0.01)], 0xffffff, (0, 0, 1), lo=None, o=dict(xy=(cx - r, cy - r, 2 * r), win=dict(glass=GL, frame=DARK, curtain=0, n=k, bw=0.02, bars=((r,), ()))), name=f'erp{k % 3}')
h = H('eround', 31, dens=0.8); R0 = 0.52; cs = [(1.3 + 2.2 * i, 7.5 + 2.45 * j) for j in range(3) for i in range(3)]
q3 = lambda v: round(v, 3)
X, Y = sorted({0, 7.0} | {q3(c[0] + s * (R0 + 0.1)) for c in cs for s in (-1, 1)}), sorted({4.0, EY} | {q3(c[1] + s * (R0 + 0.1)) for c in cs for s in (-1, 1)})
h.grid('rounds', [[(x, y, 0) for x in X] for y in Y], WALL, (0, 0, 1), lo=[[(0, 4.0, 0), (7.0, 4.0, 0)], [(0, EY, 0), (7.0, EY, 0)]],
       holes=[(X.index(q3(c[0] - R0 - 0.1)), Y.index(q3(c[1] - R0 - 0.1))) for c in cs], o=dict(RW, mud=0, rounds=[(c[0], c[1] - 4.0, R0) for c in cs]))
for k, (x, y) in enumerate(cs): roundwin(h, x, y, R0, 0, WALL, k)
# a tall bay behind: a pier, two tiers of dark windows, the beam under the roof
for v in range(2):
    h = H(f'ebay{v}', 41 + v * 9, dens=0.7)
    w = dict(depth=0.12, frame=DARK, glass=GL, fw=0.06, curtain=0 if v else 1)
    h.wall('plaster', 0, 2.55, 4.0, EY, 0, 0xb2b0ab, wins=[Win(0.80, 2.42, 5.75, 9.15, mull=[0.81], trans=[2.35], n=v * 5 + 1, **w), Win(0.80, 2.42, 10.0, 13.6, mull=[0.81], trans=[2.45], n=v * 5 + 3, **w)], o=dict(RW, mud=0, fields=[(0.72, 2.50, 5.2, 5.75, 0x8f9194)]), reveal=0xb2b0ab)
    h.box('stone_', 0.0, 0.62, 4.0, 14.35, 0, 0.38, WALL, skip='bdu', lo='same', o=dict(dirt=1.0, mud=0), name='epier')
    h.box('stone_', 0.0, 2.55, 14.35, EY, 0, 0.42, WALL, skip='blru', lo='same', o=dict(dirt=1.0, mud=0), name='ebeam')
# plain render, 6 m, foot to eaves
h = H('eplain', 57, dens=0.5); h.wall('plaster', 0, 6, LO, 15.6, 0, WALL, o=dict(RW, sx=5))
# the main roof's edge, 2 m (its foot 0: the eaves); the pale tin one of the stage house; a flat roof's dark coping
co2 = dict(mud=0, chips=0.95, dirt=0.4)
h = H('eedge', 61, dens=0.7); h.sweep('painted', [(0, -0.10), (0.60, -0.06), (0.60, 0.13)], 0, 2, 0, 0x55585c, o=co2); h.sweep('tin', [(0.60, 0.13), (-0.8, 0.26)], 0, 2, 0, ROOF)
h = H('etin', 63, dens=0.7); h.sweep('plaster', [(0, -0.42), (0.10, -0.42), (0.10, -0.16), (0.42, -0.10)], 0, 2, 0, WALL, o=dict(mud=0)); h.sweep('tin', [(0.42, -0.10), (0.45, -0.10), (0.45, 0.02), (-0.7, 0.16)], 0, 2, 0, TIN, o=dict(old=0.4))
h = H('ecap', 65, dens=0.7); h.sweep('painted', [(0.0, -0.45), (0.05, -0.45), (0.05, 0.12), (-0.30, 0.12), (-0.30, -0.10)], 0, 2, 0, 0x4a4e53, o=co2)

# ================================================================ the café: dark glass from the pavement up
YT = 12.75
for v in range(3):
    h = H(f'eglass{v}', 71 + v * 13, dens=0.75, reach=1.0); W = 2.6
    ys = (1.4, 2.8, 4.2, 6.3, 9.3)
    h.grid('concrete', [[(0, LO, 0.06), (W, LO, 0.06)], [(0, 0.3, 0.06), (W, 0.3, 0.06)]], CONC, (0, 0, 1), o=dict(mud=0.7, top=0.3))
    h.grid('concrete', [[(0, 0.3, 0.06), (W, 0.3, 0.06)], [(0, 0.3, -0.06), (W, 0.3, -0.06)]], CONC, (0, 1, 0), lo=None, dens=0.5)
    h.grid('sash', [[(0, 0.3, 0), (W, 0.3, 0)], [(0, YT, 0), (W, YT, 0)]], GLT, (0, 0, 1), o=dict(xs=(0.0, 1.3, 2.6), ys=tuple(y - 0.3 for y in ys), lit=0.12 if v != 1 else 0))
    for k, x in enumerate((0.0, 1.3)): h.box('painted', x - 0.03, x + 0.03, 1.0, YT, 0, 0.20 if k else 0.26, 0x34393f, skip='bdu', lo='same' if not k else None, o=co2, name=f'efin{k}')
    for y in (4.2, 9.3): h.box('painted', 0, W, y - 0.05, y + 0.05, 0, 0.07, 0x34393f, skip='blr', lo=None, o=co2, name='etran')
    a = ((0.15, 1.15), (1.15, 0.35), (1.45, 2.4))[v]; h.a.tube('painted', h._p([(a[0], 4.3, 0.30), (a[1], 9.3, 0.30)]), 0.03, 5, 0x6f757b, o=co2)      # a slanted strut
    if v == 0: h.a.tube('steel', h._p([(1.3, -0.5, 0.62), (1.3, 4.9, 0.50)]), 0.055, 7, STEEL, o=dict(rust=0.05))
# the low front to the square, one bay of 2 m: glass, its grid, the canopy's sheet of glass tilted up over it, a leaning post
for v in range(2):
    h = H(f'ecafe{v}', 111 + v * 7, dens=0.9, reach=1.0); W = 2.0
    h.grid('concrete', [[(0, LO, 0.05), (W, LO, 0.05)], [(0, 0.15, 0.05), (W, 0.15, 0.05)]], CONC, (0, 0, 1), o=dict(mud=0.7, top=0.15))
    h.grid('sash', [[(0, 0.15, 0), (W, 0.15, 0)], [(0, 4.05, 0), (W, 4.05, 0)]], 0x47525c, (0, 0, 1), o=dict(xs=(0, 1.0, 2.0), ys=(1.0, 2.6), lit=0.62))
    for x in (0.0, 1.0): h.box('painted', x - 0.03, x + 0.03, 0.15, 4.05, 0, 0.10, 0x34393f, skip='bdu', lo=None, o=co2, name='ecm')
    for y in (1.15, 2.75): h.box('painted', 0, W, y - 0.03, y + 0.03, 0, 0.06, 0x34393f, skip='blr', lo=None, o=co2, name='ect')
    h.box('painted', 0, W, 4.05, 4.62, -0.05, 0.10, 0x40454b, skip='blr', o=co2, name='ecf')
    P = lambda z, y: [(0.03, y, z), (W - 0.03, y, z)]
    h.grid('sash', [P(1.95, 5.02), P(0.05, 4.46)], 0x3f474f, (0, 1, 0), o=dict(xs=(1.0,), ys=(0.98,))); h.grid('sash', [P(0.05, 4.42), P(1.95, 4.98)], 0x5b6670, (0, -1, 0), o=dict(xs=(1.0,), ys=(0.98,)))
    h.grid('painted', [P(1.95, 4.96), P(1.95, 5.04)], DARK, (0, 0, 1), o=co2)
    for x in (0.0, 1.0): h.a.bar('painted', h._p([(x, 4.40, 0.05)])[0], h._p([(x, 4.96, 1.98)])[0], 0.06, 0x34393f, o=co2, h=0.11)
    h.a.tube('steel', h._p([(0.0, -0.6, 1.10), (0.0, 4.85, 1.62)]), 0.055, 7, STEEL, o=dict(rust=0.05))
h = H('eword', 121, dens=1.4); strokes(h, 'TEATRI KOHVIK', 0, 0, 0, 0.32, 0.24, 0.055, 0xd9d9d4, gap=0.14, deep=0.03)
h = H('erodu', 123, dens=1.0); x = strokes(h, 'RÕDUKOHVIK', 0, 0, 0, 0.72, 0.60, 0.12, 0x8d9298, gap=0.50, deep=0.08); h.box('painted', -0.2, x, -0.12, -0.06, 0, 0.06, DARK, o=co2)
# the low concrete walls by the pavement: the drawing on one, plain ones low and high
holes = lambda w, hh: [(x, y, 0.02) for x in np.arange(0.4, w, 0.9) for y in (0.35, hh - 0.35)]
h = H('emural', 131, dens=1.3); W = 4.6
h.grid('mural', [[(0, LO, 0.14), (W, LO, 0.14)], [(0, 1.75, 0.14), (W, 1.75, 0.14)]], 0xc4c0b7, (0, 0, 1), o=dict(top=1.75, mud=0.4, moss=0.1)); h.box('concrete', 0, W, LO, 1.75, -0.14, 0.14, CONC, skip='fd', o=dict(top=1.75))
h.box('painted', 0.10, 0.52, 0.95, 1.55, 0.14, 0.19, 0x8c4a48, skip='b', o=co2); h.grid('flat', [[(0.15, 1.0, 0.195), (0.47, 1.0, 0.195)], [(0.15, 1.5, 0.195), (0.47, 1.5, 0.195)]], 0xddd8ce, (0, 0, 1))
for name, W, hh, sd in (('ewl', 2.6, 0.75, 133), ('ewh', 2.4, 1.75, 135)):
    h = H(name, sd, dens=0.9); h.box('concrete', 0, W, LO, hh, -0.13, 0.13, CONC, skip='d', o=dict(top=hh, bolts=holes(W, hh), mud=0.5, moss=0.2, joints=(0.0, W)))

# ================================================================ the pavilion to the east: a 3.2 m bay of its street side, one of its long side
o = dict(mud=0.5, dirt=0.7)
h = H('epav', 141, dens=0.8, reach=1.2); W = 3.2
h.grid('concrete', [[(0, LO, 0.04), (W, LO, 0.04)], [(0, 0.35, 0.04), (W, 0.35, 0.04)]], CONC, (0, 0, 1), o=dict(mud=0.7, top=0.35)); h.grid('concrete', [[(0, 0.35, 0.04), (W, 0.35, 0.04)], [(0, 0.35, -0.25), (W, 0.35, -0.25)]], CONC, (0, 1, 0), lo=None, dens=0.5)
h.grid('sash', [[(0, 0.35, -0.22), (W, 0.35, -0.22)], [(0, 4.7, -0.22), (W, 4.7, -0.22)]], 0x4a545d, (0, 0, 1), o=dict(xs=(0, 0.8, 1.6, 2.4, 3.2), ys=(1.45, 2.9), lit=0.75))
for x in (0.8, 1.6, 2.4): h.box('painted', x - 0.03, x + 0.03, 0.35, 4.7, -0.22, -0.10, 0x34393f, skip='bdu', lo=None, o=co2, name='epm')
h.a.tube('steel', h._p([(0, LO, 0.72), (0, 4.75, 0.72)]), 0.07, 8, STEEL, o=dict(rust=0.08)); h.b.box('steel', -0.06, 0.06, LO, 4.75, 0.66, 0.78, STEEL, skip='bdu')
h.box('stone_', 0, W, 4.72, 5.55, -0.25, 1.05, 0xb3b1ab, skip='blru', o=dict(dirt=1.0, mud=0)); h.grid('tin', [[(0, 5.55, 1.08), (W, 5.55, 1.08)], [(0, 5.62, -0.8), (W, 5.62, -0.8)]], ROOF, (0, 1, 0), dens=0.5)
h = H('epavs', 143, dens=0.7)
h.wall('stone_', 0, W, LO, 4.9, 0, 0xb3b1ab, wins=[Win(0.55, 2.95, 0.75, 4.35, depth=0.22, frame=DARK, glass=GL, fw=0.07, curtain=0, mull=[1.2], trans=[1.1], n=3)], o=dict(RW))
h.box('stone_', 0, 0.40, LO, 4.9, 0, 0.32, 0xb3b1ab, skip='bdu', o=dict(RW)); h.box('stone_', 0, W, 4.9, 5.55, -0.1, 0.55, 0xb3b1ab, skip='blru', o=dict(dirt=1.0, mud=0)); h.grid('tin', [[(0, 5.55, 0.58), (W, 5.55, 0.58)], [(0, 5.62, -0.8), (W, 5.62, -0.8)]], ROOF, (0, 1, 0), dens=0.5)

# ================================================================ the stage house: its tall piers to the park, its side walls' windows
S1, S2, W = 13.9, 15.6, 2.48
for v in range(2):
    h = H(f'estage{v}', 151 + v * 11, dens=0.7)
    fl = [2.0 + 2.4 * k for k in range(5)]
    h.wall('plaster', 0, W, LO, S2, 0, 0x9c9b98, wins=[Win(0.92, 2.32, y, y + 1.55, depth=0.12, frame=0xd8d8d4, fw=0.06, mull=[0.7], n=k * 3 + v * 7) for k, y in enumerate(fl)] + [Win(0.98, 2.26, 0.35, 1.25, depth=0.12, frame=0x7c7e80, fw=0.06, curtain=0, n=2)], o=dict(RW, base=(1.5, 0x8e8c89)), reveal=0xa9a7a3)
    h.box('stone_', 0.0, 0.78, 1.5, S1, 0, 0.50, 0xcfcdc7, skip='bu', o=dict(dirt=1.1, mud=0.0), name='espier')
    h.box('stone_', 0.0, W, S1, S2, 0, 0.55, 0xc9c7c1, skip='blru', o=dict(dirt=1.1, mud=0), name='esfr')
for v in range(2):
    h = H(f'ewin{v}', 171 + v * 11, dens=0.62); W2 = 3.0
    h.wall('plaster', 0, W2, LO, 15.6, 0, WALL, wins=[Win(0.78, 2.22, y, y + 1.6, depth=0.12, frame=0xe0e0dc, fw=0.06, mull=[0.72], n=k * 3 + v * 5 + 1) for k, y in enumerate((1.3, 4.9, 8.5, 12.1))], o=dict(RW, sx=v * 6), sill=(0x9a9b9c, 0.05, 0.06, 0.05))
# a side block's low gable over its eaves, 15 m (stretched to the wall; its height by the wall's own)
h = H('egab', 187, dens=0.6); W = 15.0; R = 1.6
h.grid('plaster', [[(0, -0.1, 0), (W / 2, -0.1, 0), (W, -0.1, 0)], [(0, 0, 0), (W / 2, R, 0), (W, 0, 0)]], WALL, (0, 0, 1), o=dict(RW, mud=0))
for a, b in (((-0.42, -0.09), (W / 2, R)), ((W + 0.42, -0.09), (W / 2, R))): h.rake('plaster', a, b, [(0.0, -0.22), (0.10, -0.20), (0.40, -0.05)], 0, WALL, o=dict(mud=0), dens=0.6); h.rake('tin', a, b, [(0.40, -0.05), (0.43, 0.02), (-0.8, 0.10)], 0, TIN, dens=0.5)
# on the roofs: a vent under its cap, a low box, a raised pane
h = H('event', 191, dens=0.9)
h.lathe('steel', 0, 0, [(0.46, -0.3), (0.46, 0.85)], 14, 0xb4b8bb, lo_n=6, o=dict(rust=0.1, mud=0)); h.lathe('steel', 0, 0, [(0.40, 0.95), (0.66, 0.95), (0.66, 1.25), (0.30, 1.42), (0.02, 1.44)], 14, 0xb4b8bb, lo_n=6, o=dict(rust=0.15, mud=0), smooth=False)
h = H('eskyl', 193, dens=0.8); h.box('painted', -0.75, 0.75, -0.2, 0.32, -0.55, 0.55, 0xc9cbca, skip='du', o=co2); h.grid('glass', [[(-0.75, 0.34, 0.55), (0.75, 0.34, 0.55)], [(-0.75, 0.42, -0.55), (0.75, 0.42, -0.55)]], 0xc8d0d4, (0, 1, 0))
h = H('ebox', 195, dens=0.8); h.box('sheet', -0.9, 0.9, -0.2, 0.8, -0.6, 0.6, 0x8d9092, skip='d', o=dict(rib=0.12, mud=0))

if __name__ == '__main__':
    bake_page('endla', [u for h in U for u in h.units()], size=2048, samples=40, reach=1.4)
