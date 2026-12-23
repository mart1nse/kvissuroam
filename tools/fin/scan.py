#!/usr/bin/env python3
"""The 2008 laser scan's returns over the ground, as tools/fin/houses.py reads them (its roofs):

  python3 tools/fin/scan.py <folder with the scan's .laz sheets>        -> $FIN_HOUSES/lid.npy, float32 [x, z, height N2000], game metres

The sheets are the National Land Survey's laser scanning data (CC BY 4.0), 3 by 3 km each, by hand from
https://mirrors.nic.funet.fi/index/geodata/mml/laserkeilaus/2008_latest/2008/ : M4131A1-A4 and C1-C4, L4242B2, B4, D2, D4
(needs laspy with lazrs). Nothing of it goes into the build.
"""
import glob
import os
import sys

import laspy
import numpy as np

E0, N0 = 360365.0, 6765950.0
OUT = os.path.join(os.environ.get('FIN_HOUSES', '/tmp/fin'), 'lid.npy')


def main():
    parts = []
    for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.laz'))):
        with laspy.open(f) as r:
            for q in r.chunk_iterator(3_000_000):
                up = np.asarray(q.classification) != 2          # (2: the ground)
                x, z = np.asarray(q.x)[up] - E0, N0 - np.asarray(q.y)[up]
                m = (x > -3500) & (x < 7700) & (z > -2200) & (z < 5100)
                parts.append(np.stack([x[m], z[m], np.asarray(q.z)[up][m]], 1).astype('f4'))
        print(os.path.basename(f), sum(map(len, parts)), flush=True)
    np.save(OUT, np.concatenate(parts))


if __name__ == '__main__':
    main()
