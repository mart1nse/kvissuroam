"""Raketti's carriage at Linnanmäki, the one thing of the park that moves (Martin, 28 Dec 2026: "there is something that shoots you straight up. perhaps allow
for the car to go onto it, and theen shoot to the air?"): the white frame that goes up the mast with its seats on three sides, and on the fourth, west, a deck
for a car with a disc in it that turns the car. Drawn and moved by src/world/hel/raketti.js, which reads where it stands from raketti.json; the mast, its foot
and the ramps up to the deck are linnanmaki.py's, which takes the figures from here.
    <Blender python> tools/hel/blender/raketti.py"""
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from linna import BLACK, G, IRON, Kit, Site, TAU, WHITE, bulbs, dim, word  # noqa: E402

MAST = (-205.8, 7774.0); FOOT = G(*MAST)                               # the mast's middle, the ground there
OUT, HALF = 4.85, 3.1                                                  # the deck's middle from the mast's, and half its side: a car is 4.8 m long and may turn on it
DECK = (MAST[0] - OUT, MAST[1])
REST = round(max(G(DECK[0] + a / 2, DECK[1] + b / 2) for a in range(-7, 8) for b in range(-7, 8)) + 0.16, 2)      # the deck's top at rest, clear of the ground under all of it
PIT = REST - 0.1                                                       # the floor it leaves behind
MAG, STEEL, LIT, CYAN = 0x8e2f83, 0x3b3646, 0xff7ae6, 0x59f2ff


def chevron(t, x, z, y, w, l, thick, col, way=-1):
    """A lit arrowhead lying flat, its point towards way * v."""
    for s in (-1, 1): t.face('lamp', [(x, z + way * l, y), (x + s * w, z, y), (x + s * w, z - way * thick, y), (x, z + way * (l - thick), y)], col, (0, 0, 1), True)


def make():
    S = Site('raketti', DECK, REST); k, d, f = Kit(REST), Kit(REST), Kit(REST); T, D, F = S.turn(k, DECK), S.turn(d, DECK), S.turn(f, DECK); Y = REST; h = HALF
    # ---- the deck: a dark plate on a white girder, a lit line round its rim, dots of light in its corners
    T.box('paint', -h, h, -h, h, Y - 0.16, Y, STEEL); T.box('paint', -h + 0.25, h, -h + 0.25, h - 0.25, Y - 0.5, Y - 0.16, 0xd9d5de); T.face('paint', [(-h, -h, Y - 0.161), (h, -h, Y - 0.161), (h, h, Y - 0.161), (-h, h, Y - 0.161)], 0x2c2836, (0, 0, -1))
    for a, b in (((-h, -h), (h, -h)), ((-h, h), (h, h)), ((-h, -h), (-h, h))): T.bar('lamp', (*a, Y - 0.05), (*b, Y - 0.05), 0.07, 0.07, LIT)
    T.face('paint', [(2.95 * math.cos(TAU * i / 40), 2.95 * math.sin(TAU * i / 40), Y + 0.004) for i in range(40)], MAG, (0, 0, 1))
    for a in (-1, 1):
        for b in (-1, 1): bulbs(T, [(a * (h - 0.28), b * (h - 0.28), Y + 0.02)], LIT, 0.12)
    # ---- what holds it: two arms from the frame, a brace under each
    for s in (-1, 1):
        T.bar('paint', (OUT - 1.6, s * 1.55, Y - 0.3), (-h + 0.6, s * 1.55, Y - 0.3), 0.18, 0.3, WHITE); T.bar('paint', (OUT - 1.6, s * 1.55, Y - 2.1), (0.4, s * 1.55, Y - 0.45), 0.14, 0.14, WHITE)
        T.bar('paint', (OUT - 1.6, s * 1.55, Y - 2.1), (OUT - 1.6, s * 1.55, Y), 0.14, 0.14, WHITE)
        for q in (0.7, 1.05): T.bar('paint', (h - 0.12, s * (h - 0.1), Y + q * 0.9), (h - 0.12, s * 1.3, Y + q * 0.9), 0.06, 0.06, WHITE)
        T.bar('paint', (h - 0.12, s * (h - 0.1), Y), (h - 0.12, s * (h - 0.1), Y + 0.98), 0.08, 0.08, WHITE)
    # ---- the frame round the mast, four black seats on each of its other three sides (deg 0 looks south, 90 west)
    for i in range(4):
        e = T.turn((OUT, 0), 90.0 * i); y = Y + 0.12
        for q in (0.0, 1.9, 3.1): e.bar('paint', (-1.6, 1.6, y + q), (1.6, 1.6, y + q), 0.12, 0.12, WHITE)
        for a in (-1.55, -0.5, 0.5, 1.55): e.bar('paint', (a, 1.6, y), (a, 1.6, y + 3.1), 0.07, 0.07, WHITE, 'az')
        e.box('paint', -0.95, 0.95, 1.66, 1.74, y + 2.0, y + 2.8, MAG, ''); word(e, 'RAKETTI', 0, 1.76, y + 2.25, 0.3, 0xffe0f4)
        if i == 1: continue                                                                  # (the car's side)
        for a in range(4): x = -1.35 + 0.9 * a; e.box('paint', x - 0.34, x + 0.34, 1.7, 2.3, y + 0.35, y + 0.5, BLACK, ''); e.box('paint', x - 0.3, x + 0.3, 1.66, 1.84, y + 0.5, y + 1.5, BLACK, 'n'); e.bar('paint', (x, 2.0, y + 1.45), (x, 2.28, y + 0.6), 0.3, 0.1, 0xe07a28)
    # ---- the disc the car turns on, its arrows the way the nose goes at 0 degrees (north)
    D.lathe('paint', 0, 0, [(2.86, Y - 0.02), (2.84, Y + 0.016), (0.0, Y + 0.016)], 0x4a4458, 36)
    for i, y in enumerate((-1.95, -1.35)): chevron(D, 0, y, Y + 0.024, 1.15 - 0.1 * i, 0.55, 0.24, (LIT, 0xc65bd8)[i])
    for i in range(24): a = TAU * i / 24; D.face('lamp', [(r * math.cos(a + w), r * math.sin(a + w), Y + 0.024) for r, w in ((2.62, -0.04), (2.62, 0.04), (2.78, 0.04), (2.78, -0.04))], CYAN, (0, 0, 1), True)
    # ---- four nozzles' fire, shown while it shoots
    for a in (-1, 1):
        for b in (-1, 1):
            for r0, r1, l, c in ((0.42, 0.06, 3.2, 0xb04cff), (0.24, 0.03, 2.0, 0xffe9ff)): F.lathe('lamp', a * 1.9, b * 1.9, [(r1, Y - 0.5 - l), (r0, Y - 0.95), (r0 * 0.7, Y - 0.5)], c, 8, False)
            T.lathe('paint', a * 1.9, b * 1.9, [(0.5, Y - 0.86), (0.3, Y - 0.5)], IRON, 10, False)
    k.shade(1.2, 12, 0.55)
    S.save({'deck': k, 'disc': d, 'fire': f}, 'raketti')
    out = dict(mast=[*MAST], at=[*DECK], half=HALF, rest=float(REST), foot=round(float(FOOT), 2))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../src/world/hel/raketti.json'), 'w') as fh: json.dump(out, fh); fh.write('\n')
    print(out)


if __name__ == '__main__': make()
