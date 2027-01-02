#!/usr/bin/env python3
"""The finer pictures of the scanned cars' backs, a function a car (kit.py says how).

    <venv python> tools/cars/rear/cars.py <dir> [car ...]      then  sh tools/cars/rear/pack.sh <dir> [car ...]
"""
import sys
import numpy as np
from kit import *

BOLD, FACE = '/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf', '/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf'
box = lambda x0, y0, x1, y1, k=0: [(x0 + k, y0), (x1 + k, y0), (x1, y1), (x0, y1)]
ring = lambda x, y, r, n=24: [(x + r * np.cos(a), y + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]
plain = lambda b: b.crisp()


def cgt(b):
    b.crisp(soft=[[(132, 1222), (472, 1188), (482, 1368), (440, 1392), (330, 1388), (200, 1330), (150, 1275)]])      # (the lamps' rows of diodes)
    b.paint(shape(box(766, 1608, 1279, 1725), 0, 0, False), (243, 245, 248)); b.paint(shape(box(768, 1610, 812, 1723), 0, 0, False), (26, 74, 190))
    for a in np.arange(12) * np.pi / 6: b.paint(shape(ring(791 + 13 * np.cos(a), 1646 + 13 * np.sin(a), 2.4), 0, 0, False), (235, 240, 250))
    b.text('EST', 790, 1700, 15, (240, 244, 250), FACE); b.text('001 POR', 1045, 1672, 62, (18, 20, 26), FACE, wide=.89); b.sure.append((760, 1560, 1290, 1790))


def impreza(b):
    b.crisp(); b.paint(blur(shape(box(640, 1322, 782, 1392, 3), 0, 0, False), 1.5), b.C[1330:1390, 790:840].mean((0, 1)))      # (the badge in a pale rim, or its red is lost on the blue)
    for a in np.arange(12) * np.pi / 6: b.text('STi', 722 + 3.2 * np.cos(a), 1352 + 3.2 * np.sin(a), 38, (244, 232, 238), BOLD, spread=1.35)
    b.text('STi', 722, 1352, 38, (222, 20, 58), BOLD, spread=1.35)


def lfa(b):
    b.crisp(soft=[[(195, 1285), (535, 1305), (480, 1500), (400, 1600), (330, 1612), (180, 1580)], [(320, 1720), (480, 1722), (500, 1775), (600, 1780), (540, 1840), (290, 1836)], box(840, 1160, 1208, 1290), box(860, 1700, 1190, 1870)])


def m3(b):
    b.crisp(soft=[box(690, 1752, 1348, 1884), box(740, 1338, 1310, 1450)]); x, y = 1015, 1288      # the roundel, and the three stripes
    b.paint(shape(ring(x, y, 37), 0, 1, False), (14, 15, 20)); b.paint(shape(ring(x, y, 25), 0, 1, False), (226, 230, 236)); q = shape(ring(x, y, 24), 0, 1, False)
    b.paint(q * ((xx < x) == (yy < y)), (28, 122, 214))
    b.paint(shape(ring(x, y, 37), 2, 1, False), (168, 174, 182)); b.even(box(1250, 1284, 1298, 1310), 10, False, 1)
    for i, c in enumerate([(70, 160, 220), (28, 44, 130), (214, 30, 46)]): b.paint(shape(box(1255 + i * 8, 1290, 1263 + i * 8, 1303, 5), 0, 0, False), c)
    b.text('M', 1290, 1296.5, 13, (150, 154, 162), BOLD)


def passat(b):
    b.crisp(soft=[box(155, 1235, 372, 1555)])


def murcielago(b):
    b.crisp(soft=[box(900, 1330, 1150, 1390)])


audi200 = f40 = focus = rocket = w201 = plain


W = {'cgt': 1.08, 'murcielago': 1.16}
V = {'audi200': (-.62, 1.5), 'passat': (-.62, 1.5), 'm3': (-.62, 1.3), 'w201': (-.62, 1.3)}
if __name__ == '__main__':
    for n in sys.argv[2:] or ['audi200', 'cgt', 'f40', 'focus', 'impreza', 'lfa', 'm3', 'murcielago', 'passat', 'rocket', 'w201']:
        b = Back(f'public/models/{n}.glb', (-W.get(n, 1.0), W.get(n, 1.0), *V.get(n, (-.68, 1.2)))); globals()[n](b); b.write(sys.argv[1], n)
