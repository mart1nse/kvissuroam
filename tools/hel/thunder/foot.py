"""The ground before a wall that stands under a bridge (tools/hel/thunder/README.md, step 5; ground.py calls it at its end).

The terrain model has Itäväylä's fill beside the course as a hill: from the walk up to the bridge's own height within 4 m, over what is an upright
wall with a walk before it (street photographs of 2024 and 2025). The heights stand 2 m apart, so the hill's foot came out in front of the wall and the
wall stood in it to its middle. Here the walk goes on level to the wall and one step of the heights behind it, where the wall hides the rest.

And where a bridge leaves its fill the model has the bridge's own height to its first node and the street's after it, teeth 6 m high under the beam's end
(Junatie, station 760: a cone of rubble in life). There the cone is worked out: from the fill's edge down at an even slope.

  python3 tools/hel/thunder/foot.py        (a second run changes nothing)
"""
import gzip
import json
import os

import numpy as np

HEL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'data', 'hel'))
S, G0, RES = 640, -800, 2.0
# each: the square, a point of the course's edge, the way along the wall, the way out to it, from and to along it, m from the edge at which the
# walk's height is read, the wall's m from the edge, the walk's rise a metre
FEET = [((4, 13), (1809.6, 8015.2), (0.293, -0.956), (-0.956, -0.293), -26.2, 13.0, 2.0, 5.5, 0.03)]

# each: the square, the deck's end on the fill, the way along the deck off it, half the fill's width there, its height at the edge, how much the slope falls a metre
CONES = [((3, 13), (1432.7, 7862.7), (0.918, 0.396), 5.6, 10.9, 0.75)]


def nodes(sx, sz, n):
    return np.meshgrid(G0 + sx * S + np.arange(n) * RES, G0 + sz * S + np.arange(n) * RES)


def cone(X, Z, at, e, half, top, fall):
    """(metres along the deck past its end, the slope's height) at points."""
    a, b = X - at[0], Z - at[1]
    d = a * e[0] + b * e[1]
    out = np.hypot(np.maximum(d, 0), np.maximum(np.abs(b * e[0] - a * e[1]) - half, 0))
    return d, out, top - fall * out


def write():
    m = json.load(open(f'{HEL}/meta.json'))['height']
    q, off, n = m['scale'], m['offset'], m['n']

    def save(f, r, H):
        r[32:32 + n * n * 2] = np.clip(np.round((H - off) / q), 0, 65535).astype('<u2').tobytes()
        with open(f, 'wb') as g:
            g.write(gzip.compress(bytes(r), 6, mtime=0))

    for (sx, sz), *c in CONES:
        f = f'{HEL}/sec/{sx}_{sz}.kvs'
        r = bytearray(gzip.open(f).read())
        H = np.frombuffer(bytes(r), '<u2', n * n, 32).reshape(n, n) * q + off
        d, out, y = cone(*nodes(sx, sz, n), *c)
        # past the fill's end the cone itself down to the street, beside its last 5 m nothing over it
        low = float(np.median(H[(out > 11) & (out < 14) & (d > 0)]))
        new = np.where((d > -1) & (out > 0.05) & (y > low), y, np.where((d > -6) & (out > 0.05) & (out < 10), np.minimum(H, y + 0.4), H))
        print(f'{sx}_{sz}: {int((np.abs(H - new) > 0.02).sum())} heights of the cone, {(new - H).min():.2f} to {(new - H).max():.2f} m')
        save(f, r, new)
    for (sx, sz), at, e, o, s0, s1, t0, t1, rise in FEET:
        f = f'{HEL}/sec/{sx}_{sz}.kvs'
        r = bytearray(gzip.open(f).read())
        H = np.frombuffer(bytes(r), '<u2', n * n, 32).reshape(n, n) * q + off
        X, Z = nodes(sx, sz, n)
        a, b = X - at[0], Z - at[1]
        s, t = a * e[0] + b * e[1], a * o[0] + b * o[1]
        in_ = (s > s0) & (s < s1) & (t > t0 + 0.3) & (t < t1 + 2.1)
        # (the walk's height t0 metres from the edge, beside each node: between the four heights round that point)
        px, pz = (X - o[0] * (t - t0) - G0 - sx * S) / RES, (Z - o[1] * (t - t0) - G0 - sz * S) / RES
        i, j = np.clip(px.astype(int), 0, n - 2), np.clip(pz.astype(int), 0, n - 2)
        u, v = px - i, pz - j
        walk = (H[j, i] * (1 - u) + H[j, i + 1] * u) * (1 - v) + (H[j + 1, i] * (1 - u) + H[j + 1, i + 1] * u) * v
        new = np.where(in_, np.minimum(H, walk + rise * (t - t0)), H)
        print(f'{sx}_{sz}: {int((H - new > 0.02).sum())} heights before the wall come down, most {(H - new).max():.2f} m')
        save(f, r, new)


if __name__ == '__main__':
    write()
