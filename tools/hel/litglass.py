"""The landmarks' lit windows as glass, so that they get rooms (26 Dec 2026).

    python3 tools/hel/litglass.py [names ...] [dry]     (after a landmark's recipe; run again it finds nothing more)

The recipes drew a lit window as one flat bright pane (part `lamp`). Since src/world/landrooms.js draws a room behind each pane of `glass` and
says itself which are lit, those flat panes are moved into the model's glass: whole upright panes of a warm colour, of a window's size. Signs,
lanterns, screens and round lights stay as they are. Nothing else in the file changes."""
import glob
import gzip
import json
import os
import struct
import sys

import numpy as np

BAKE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/data/hel/bake')
GLASS = np.array([0x57, 0x64, 0x7a], np.float64)
UNIT = 200.0
KEEP = ('rolling', 'metro', 'linnanmaki', 'thunder', 'kruunu')      # (trains, a fair, the bridges' lamps)


def read(path):
    b = gzip.decompress(open(path, 'rb').read())
    n = struct.unpack_from('<I', b)[0]
    head = json.loads(b[4:4 + n])
    for q in head:
        o = 4 + n + q['off']
        q['data'] = []
        for dt, k, w in (('<i2', q['n'], 3), ('i1', q['n'], 4), ('u1', q['n'], 4), ('<u2', q['n'], 2), ('<u2' if q['n'] < 65536 else '<u4', q['t'], 3)):
            a = np.frombuffer(b, dt, k * w, o).reshape(k, w)
            q['data'].append(a); o += (a.nbytes + 3) & ~3
    return head


def write(path, head):
    body, off, out = [], 0, []
    for q in head:
        P, N, C, U, I = q['data']
        if not len(I): continue
        mid = (P.min(0) / UNIT + P.max(0) / UNIT) / 2
        r = {**{k: q[k] for k in ('part',)}, 'n': len(P), 't': len(I), 'at': q['at'] if not q.get('new') else [round(float(v), 3) for v in mid],
             'r': q['r'] if not q.get('new') else round(float(np.sqrt((((P / UNIT) - mid) ** 2).sum(1)).max()), 3), 'model': q['model'], 'off': off}
        for a, dt in zip((P, N, C, U, I), ('<i2', 'i1', 'u1', '<u2', '<u2' if len(P) < 65536 else '<u4')):
            d = a.astype(dt).tobytes(); d += b'\0' * (-len(d) % 4)
            body.append(d); off += len(d)
        out.append(r)
    h = json.dumps(out, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    with open(path, 'wb') as fh, gzip.GzipFile(filename='', mode='wb', fileobj=fh, mtime=0) as z: z.write(struct.pack('<I', len(h)) + h + b''.join(body))


def panes(q):
    """The lamp part's triangles that are whole windows, as (a list of them)."""
    P, N, C, U, I = q['data']
    up, at = list(range(len(I))), {}

    def top(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for t, tri in enumerate(I):
        for i in tri:
            key = (*P[i], *(np.round(N[i][:3] / 12).astype(int)))
            if key in at: up[top(t)] = top(at[key])
            else: at[key] = t
    groups = {}
    for t in range(len(I)): groups.setdefault(top(t), []).append(t)
    out = []
    for ts in groups.values():
        v = I[ts]; n = N[v[0][0]][:3] / 127.0
        if abs(n[1]) > 0.2 or len(ts) > 14: continue
        p = P[v] / UNIT; u = (p[..., 0] * n[2] - p[..., 2] * n[0]) / np.hypot(n[0], n[2]); y = p[..., 1]
        w, h = np.ptp(u), np.ptp(y)
        area = np.abs((u[:, 1] - u[:, 0]) * (y[:, 2] - y[:, 0]) - (u[:, 2] - u[:, 0]) * (y[:, 1] - y[:, 0])).sum() / 2
        c = C[v.ravel()][:, :3].mean(0)
        if not (0.7 < w < 12 and 1.0 < h < 5 and area > 0.62 * w * h): continue
        if not (c[0] > 120 and 0.55 < c[1] / c[0] < 0.93 and 0.28 < c[2] / c[0] < 0.8): continue
        out += ts
    return out


if __name__ == '__main__':
    names, dry = [a for a in sys.argv[1:] if a != 'dry'], 'dry' in sys.argv
    for path in sorted(glob.glob(os.path.join(BAKE, '*.bin'))):
        name = os.path.basename(path)[:-4]
        if names and name not in names or name.startswith(('cars_', *KEEP)): continue
        try: head = read(path)
        except (OSError, struct.error, ValueError): continue
        moved = 0
        for q in [q for q in head if q['part'] == 'lamp']:
            ts = panes(q)
            g = next((e for e in head if e['part'] == 'glass' and e['model'] == q['model']), None)
            if not ts or g is None: continue
            P, N, C, U, I = q['data']
            took = np.zeros(len(I), bool); took[ts] = True
            ids, back = np.unique(I[took], return_inverse=True)
            # (its shade kept a little: a pane of the recipe's own glass, darker or lighter by a tenth)
            col = np.clip(GLASS * (0.86 + 0.28 * (ids % 7) / 6)[:, None], 0, 255).round()
            n0 = len(g['data'][0])
            g['data'] = [np.concatenate(a) for a in zip(g['data'], (P[ids], N[ids], np.c_[col, np.full(len(ids), 255)].astype(np.uint8), U[ids], back.reshape(-1, 3) + n0))]
            left, again = np.unique(I[~took], return_inverse=True)
            q['data'] = [P[left], N[left], C[left], U[left], again.reshape(-1, 3)]
            g['new'] = q['new'] = True
            moved += len(ts)
        if moved:
            print(f'{name}: {moved} triangles of flat light made glass')
            if not dry: write(path, head)
