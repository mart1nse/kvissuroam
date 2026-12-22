"""The narrow under- and side faces of the house parts lightened (22 Dec 2026): a step of a few centimetres is under a pixel high from the
road, and in its own dark shade it drew a row of dashes along every window frame. Such faces up to 8 cm deep lean to the front
and take the front's own shade; a sill's, a hood's or a roof's deeper ones stay dark.
  python3 tools/tartu/blender/soften.py [folder of houseparts.bin]      (houseparts.py runs it after a bake; again changes nothing)"""
import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROW = np.dtype([('p', '<i2', 4), ('n', 'i1', 4), ('c', 'u1', 4), ('at', '<u2', 2)])
DEEP = 0.08                                       # m: what counts as narrow


def soften(folder, name='houseparts'):
    path = os.path.join(folder, f'{name}.bin')
    raw = open(path, 'rb').read()
    ao = np.asarray(Image.open(os.path.join(folder, f'{name}-ao.png')).convert('L'))
    H, W = ao.shape
    units, o, done = struct.unpack_from('<I', raw)[0], 4, 0
    out = [raw[:4]]
    for _ in range(units):
        n = struct.unpack_from('<I', raw, o)[0]
        v = np.frombuffer(raw, ROW, n, o + 4).copy()
        o += 4 + n * ROW.itemsize
        t = v['p'][:, :3].reshape(-1, 3, 3) / 200
        narrow = np.ptp(t[:, :, 2], axis=1) <= DEEP
        n3 = v['n'].reshape(-1, 3, 4)
        lean = [((n3[:, :, 1] < -90).all(1) & narrow, (0, -70, 106)), ((n3[:, :, 0] < -100).all(1) & narrow, (-76, 0, 102)), ((n3[:, :, 0] > 100).all(1) & narrow, (76, 0, 102))]
        front = np.flatnonzero(v['n'][:, 2] > 110)
        if len(front):
            px = np.clip((v['at'][front] / 65535 * [W, H]).astype(int), 0, [W - 1, H - 1])
            light = ao[H - 1 - px[:, 1], px[:, 0]]
            best = v['at'][front[np.argsort(light)[len(light) * 3 // 4]]]      # (a front corner in good light)
            for which, way in lean:
                sel = np.repeat(which, 3)
                v['n'][sel, :3] = way
                v['at'][sel] = best
                done += int(which.sum())
        out += [struct.pack('<I', n), v.tobytes()]
    open(path, 'wb').write(b''.join(out))
    print('softened', done, 'narrow faces')


if __name__ == '__main__':
    soften(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'public', 'data', 'tartu', 'bake'))
