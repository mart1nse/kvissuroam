"""Shop windows where a shop's sign hangs, in the houses of a city whose shops no register gives (Helsinki).

    python3 tools/hel/shopfronts.py [hel] [dry]      (after tools/tartu/houses.py; it can run again: a wall that has its shop keeps it)

houses.py puts shop windows (SHOP in a wall's style) where a city's own list of shops says so; Helsinki has none, so its
ground floors were homes behind a thousand shops' signs. The signs themselves say it: public/data/<city>/signs.json, each
at its place on a front. A front that has one gets shop windows from end to end, and so do the pieces of the same house's
front beside it as far as REACH along the street (a front with bays is in many short pieces).
Only the look: a shop's window is paint in the wall and an awning over it, nothing of it is met by a car.
"""
import glob
import gzip
import json
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = next((a for a in sys.argv[1:] if a != 'dry'), 'hel')
DATA = os.path.join(HERE, '../../public/data', CITY)
HOUSES = os.path.join(DATA, 'town/houses')
WINDOWLESS, FIREWALL, SHOP, DORMER = 1, 3, 4, 64          # (tools/tartu/houses.py)
HALL, SHED, FUNKIS = 12, 0, 14
REACH = 13.0


def signs():
    d = json.load(open(os.path.join(DATA, 'signs.json')))
    st, out = d['stride'], []
    for a in d['sectors'].values():
        for i in range(0, len(a), st):
            if a[i] == 0:
                out.append((a[i + 1], a[i + 2], a[i + 3], math.radians(a[i + 4])))
    return np.array(out)


def table():
    b = gzip.open(os.path.join(HOUSES, 'looks.bin')).read()
    n = struct.unpack_from('<I', b, 4)[0]
    at = {struct.unpack_from('<2i', b, 8 + 12 * i): struct.unpack_from('<I', b, 16 + 12 * i)[0] for i in range(n)}
    return at, np.frombuffer(b, '<u4', offset=12 + 12 * n).reshape(-1, 8)


def main():
    meta = json.load(open(os.path.join(DATA, 'meta.json')))['sector']
    S, G0, sg, (at, rows), dry = meta['size'], meta['grid0'], signs(), table(), 'dry' in sys.argv
    total = fronts = 0
    for f in sorted(glob.glob(os.path.join(HOUSES, '*_*.bin'))):
        sx, sz = (int(v) for v in os.path.basename(f)[:-4].split('_'))
        x0, z0 = G0 + sx * S, G0 + sz * S
        near = sg[(sg[:, 0] > x0 - 5) & (sg[:, 0] < x0 + S + 5) & (sg[:, 2] > z0 - 5) & (sg[:, 2] < z0 + S + 5)]
        if not len(near):
            continue
        b = bytearray(gzip.open(f).read())
        tris, houses, walls, pts, eaves, chims = struct.unpack_from('<6I', b, 4)
        o = 28
        h32 = np.frombuffer(b, '<i4', houses * 3, o).reshape(-1, 3); o += houses * 12
        h16 = np.frombuffer(b, '<i2', houses * 4, o).reshape(-1, 4); o += houses * 8
        w16 = np.frombuffer(b, '<i2', walls * 7, o).reshape(-1, 7).astype(float); o += walls * 14 + pts * 4 + eaves * 26 + chims * 16
        w8 = np.frombuffer(b, 'u1', walls * 5, o).reshape(-1, 5)
        row = at[(sx, sz)]
        ax, az, bx, bz = (w16[:, i] / 80 + S / 2 + (x0, z0, x0, z0)[i] for i in range(4))
        L = np.hypot(bx - ax, bz - az) + 1e-6
        ux, uz = (bx - ax) / L, (bz - az) / L
        nx, nz, of = -uz, ux, w16[:, 5].astype(int)
        kind = rows[row + h32[of, 2], 0] >> 24
        style, y0 = w8[:, 3], h16[of, 0] / 100
        good = (w8[:, 0] > 0) & (w8[:, 1] > 1) & (L > 2.4) & ((style & 3) != WINDOWLESS) & ((style & 3) != FIREWALL) & ((style & DORMER) == 0) & (kind != HALL) & (kind != SHED) & (kind != FUNKIS)
        mark = np.zeros(walls, bool)
        for x, y, z, yaw in near:
            t, d = (x - ax) * ux + (z - az) * uz, (x - ax) * nx + (z - az) * nz
            # (a sign hangs some 3 m over the pavement: so high over the ground floor's own floor, or the shop would stand up a stair)
            on = good & (t > -0.6) & (t < L + 0.6) & (d > -1.2) & (d < 1.8) & (nx * math.sin(yaw) + nz * math.cos(yaw) > 0.85) & (y - y0 < 5.4) & (y - y0 > 1.7)
            if not on.any():
                continue
            fronts += 1
            for w in np.flatnonzero(on):
                # the same front's pieces beside it: the same house, the same way, no more than 1.6 m in or out of line
                cx, cz = (ax + bx) / 2, (az + bz) / 2
                along, off = np.abs((cx - x) * ux[w] + (cz - z) * uz[w]) - L / 2, np.abs((cx - ax[w]) * nx[w] + (cz - az[w]) * nz[w])
                mark |= good & (of == of[w]) & (nx * nx[w] + nz * nz[w] > 0.9) & (off < 1.6) & (along < REACH)
        new = mark & ((style & SHOP) == 0)
        if not new.any():
            continue
        total += int(new.sum())
        for w in np.flatnonzero(new):
            b[o + w * 5 + 3] |= SHOP
        if not dry:
            open(f, 'wb').write(gzip.compress(bytes(b), 9, mtime=0))
    print(f'{CITY}: {len(sg)} signs, {fronts} on a front, {total} pieces of front got shop windows')


main()
