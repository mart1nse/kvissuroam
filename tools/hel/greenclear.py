"""Takes the map's own fences, hedges, bushes and flower beds away where a landmark has cleared the ground for its own (`clear` of src/world/hel/plan.json), in the
files as they are: green.py does the same when it writes them anew from the registers (2 minutes and the registers at hand; this is a second).

    /tmp/bv/bin/python tools/hel/greenclear.py linnagate [name ...] [dry]        (any Python with numpy and shapely; a second run finds nothing more)"""
import gzip
import json
import os
import struct
import sys

import numpy as np
import shapely

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
GREEN = os.path.join(ROOT, 'public', 'data', 'hel', 'green')


def main():
    names = [a for a in sys.argv[1:] if a != 'dry']; dry = 'dry' in sys.argv
    plan = json.load(open(os.path.join(ROOT, 'src', 'world', 'hel', 'plan.json')))
    area = shapely.union_all([shapely.make_valid(shapely.Polygon(np.reshape(c, (-1, 2)))) for n in names for c in plan[n].get('clear', [])])
    x0, z0, x1, z1 = area.bounds
    for a in range(int((x0 + 800) // 640), int((x1 + 800) // 640) + 1):
        for b in range(int((z0 + 800) // 640), int((z1 + 800) // 640) + 1):
            path = os.path.join(GREEN, f'{a}_{b}.bin')
            if not os.path.exists(path): continue
            raw = gzip.open(path).read(); o = np.array([-800 + a * 640, -800 + b * 640]); nf, nb, nd, more = struct.unpack_from('<4H', raw); at = 8 + 160 * 160; F, B, D, cut = [], [], [], [0, 0, 0]
            for _ in range(nf):
                head = struct.unpack_from('<4B', raw, at); whole = raw[at:at + 4 + 4 * head[2]]; pts = np.frombuffer(raw, '<u2', head[2] * 2, at + 4).reshape(-1, 2) / 100 + o; at += len(whole)
                l = shapely.LineString(pts) if len(pts) > 1 else None
                if l is None or not l.intersects(area): F.append(whole); continue
                left = l.difference(area)
                if left.length > l.length - 0.3: F.append(whole); continue
                cut[0] += 1
                for p in shapely.get_parts(left):
                    if p.geom_type == 'LineString' and p.length >= 1: c = np.clip(np.round((np.asarray(p.coords) - o) * 100), 0, 64000).astype('<u2'); F.append(struct.pack('<4B', head[0], head[1], len(c), head[3]) + c.tobytes())
            for _ in range(nb):
                whole = raw[at:at + 6]; x, z = struct.unpack_from('<2H', whole); at += 6
                if shapely.Point(x / 100 + o[0], z / 100 + o[1]).within(area): cut[1] += 1
                else: B.append(whole)
            for _ in range(nd):
                n = raw[at]; whole = raw[at:at + 2 + 4 * n]; pts = np.frombuffer(raw, '<u2', n * 2, at + 2).reshape(-1, 2) / 100 + o; at += len(whole)
                if shapely.Point(pts.mean(0)).within(area): cut[2] += 1
                else: D.append(whole)
            assert at == len(raw), (path, at, len(raw))
            print(f'{a}_{b}: {cut[0]} fences and hedges cut, {cut[1]} bushes and {cut[2]} beds taken away')
            if not dry and any(cut): open(path, 'wb').write(gzip.compress(struct.pack('<4H', len(F), len(B), len(D), more) + raw[8:8 + 160 * 160] + b''.join(F + B + D), 9, mtime=0))


if __name__ == '__main__': main()
