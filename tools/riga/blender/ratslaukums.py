"""Riga's Town Hall Square (Ratslaukums): the Town Hall, the Museum of the Occupation with its white house of 2022, Roland, the Riflemen, and what stands about on the setts.
(The House of the Blackheads is its own: melngalvji.py.)
"""
import math
import os
import sys

import numpy as np

import bpy                                                       # noqa: F401

from flatwork import *                                           # noqa: F401,F403
from riga import *                                               # noqa: F401,F403
from riga import M, Site
import laukums
import okupacija
import parts
import ratusnams

parts.hold(0.45); Y0 = 5.6
S = Site('ratslaukums', (470, 466), Y0); k, f = Kit(Y0, 3), Kit(Y0, 5)
ground = lambda x, z: 5.7
RINGS = [ratusnams.build(S, k, f, ground), okupacija.RING]
laid, turned = okupacija.build(S, k, f); laukums.square(S, k, f); laukums.riflemen(S, k, f, laid, turned)

GARAGE = [(464, 453.6), (497.3, 426.5), (511.8, 444.3), (517.5, 447.4), (531.3, 470.3), (538, 471.4), (520.4, 479.8), (512.3, 467), (498.4, 472.8), (485.6, 480.2)]      # (Ratslaukums 9 in the register is the garage UNDER the square)

S.free(495.0, 454.7, -39.2, 24.25, 21.5); S.free(524.7, 469.9, -39.2, 10.75, 11)      # (nor its walls: the squares' bake has them as something to run into)
S.free(*okupacija.W(20.25, 8.75), okupacija.DEG, 21.25, 10.25)            # (under the copper box one drives through: its own pillars, block and foyer are what is met)

if __name__ == '__main__':
    for r in RINGS: gone(S, M, r)
    had = len(S.houses)
    if gone(S, M, GARAGE):                                                 # (if the city stands it up as a house: neither drawn nor met)
        [S.drop(h['base'], 462, 425, 540, 482) for h in S.houses[had:]]; print('  the garage under the square stood there as a house: taken away')
    if 'draft' not in sys.argv: k.shade(1.6, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k]); lighter(k, f)
    outward(S)
    S.save({'main': k, 'fine': f})
