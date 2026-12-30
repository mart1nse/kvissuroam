#!/usr/bin/env python3
"""Pavement and kerbs that the cities' registers still have where today a bank or a wall stands: laid on the steep ground they stood askew in the air (Martin, 30 Dec 2026, below
Uspenski: "this part seems in the air, do a round around the building").

    python3 -I tools/hel/pavestray.py        (a second; after every run of pave.py; a second run changes nothing)
"""
import os
import sys

import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pavecut  # noqa: E402

STRAY = [
    # Uspenski's bank along Pormestarinrinne: two old kerbs up the slope and a corner of setts; the strip along the street itself stays
    [(825.2, 10050), (830.9, 10050), (830.9, 10082), (831.2, 10086), (831.2, 10096), (828.2, 10096), (827.2, 10086), (826.9, 10062)],
    [(830.9, 10055), (832.5, 10055), (832.5, 10057), (830.9, 10057)],                # the strip's lower tip, a raised point in the road: it comes down to the road there
]

if __name__ == '__main__':
    print(pavecut.cut(os.path.join(HERE, '..', '..', 'public', 'data', 'hel', 'pave'), [shapely.Polygon(p) for p in STRAY]), 'squares written')
