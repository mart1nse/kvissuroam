#!/usr/bin/env python3
"""The forecourt before Linnanmäki's gate cut into the grass bank across the street (Martin, 28 Dec 2026, of the spot where one comes to stand there: "make it a lot nicer").

    python3 tools/hel/linnacourt.py [look]            (a second; after street_bumps.py; a second run finds nothing)

A player's car stood on the foot of a bank of nearly one in one. A half ellipse of the bank is as low as the street now (its height goes on out from the street, so it falls
along it as the street does), and round it the bank goes up at LEAN. Only ever lower than it was. What is drawn there is tools/hel/blender/linnaentry.py's, in the same frame:
u along the street, v out from the gate. Then linnaentry.py runs again.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LOOK = 'look' in sys.argv
sys.argv = [sys.argv[0], 'city=hel'] + (['look'] if LOOK else [])
sys.path.insert(0, os.path.join(HERE, '..', 'bake'))
import bridge_ends as B                                    # noqa: E402

GATE, TURN = (-224.5, 7706.8), math.radians(-135)
MID, HALF = (-5.4, 9.0), (10.0, 11.0)                      # the ellipse (u, v): its middle by the street's far edge, its half axes
OVER, LEAN = 0.6, 0.85                                     # m past it that are level too (the ground's nodes are 2 m apart); how steep the bank is
STREET = [(-30, 36.6), (-24, 35.75), (-18, 35.02), (-12, 34.42), (-6, 33.8), (0, 33.1), (6, 32.5), (12, 31.8), (18, 31.1)]       # its height along u, 8 m out


def main():
    P = B.Patch(-240, 7670, -185, 7725)
    x, z, c, s = P.X - GATE[0], P.Z - GATE[1], math.cos(TURN), math.sin(TURN)
    u, v = x * c + z * s, -x * s + z * c
    y = np.interp(u, *zip(*STREET))
    a, b = (u - MID[0]) / HALF[0], (v - MID[1]) / HALF[1]
    r = np.maximum(np.hypot(a, b), 1e-6)
    past = np.where(r > 1, np.hypot(u - MID[0], v - MID[1]) * (1 - 1 / r), 0)
    top = y + np.maximum(0, past - OVER) * LEAN
    here = (v > 9) & (past < 12)
    new = np.where(here, np.minimum(P.h, top), P.h)
    print(int((P.h - new > 0.02).sum() * 4), 'm2 lower, by', round(float((P.h - new).max()), 2), 'm at most')
    P.h = new
    P.put(lids=False)
    if LOOK:
        return
    k = [q for q in B.SQ.values() if q.file and q.moved]
    for q in k:
        q.write()
    print(len(k), 'squares written')


main()
