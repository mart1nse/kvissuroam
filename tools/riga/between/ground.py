"""What a wheel is on between Biķernieki's circuit and the speedway, in the map's two squares (tools/riga/between/README.md, 1): tarmac on the apron and
the yard, gravel on the riders' road and its beds, grass beside them; the saplings the laser saw on the paving go. The heights stay: the ground there
is the laser's own to a few centimetres. Safe to run again, and LAST of all that writes those squares.

    python tools/riga/between/ground.py"""
import gzip
import importlib.util
import os
import struct
import sys

import numpy as np
import shapely

import between as B

_s = importlib.util.spec_from_file_location('circuit_ground', os.path.join(B.ROOT, 'tools', 'riga', 'bikernieki', 'ground.py'))
sys.path.insert(0, os.path.join(B.ROOT, 'tools', 'riga', 'bikernieki')); G = importlib.util.module_from_spec(_s); _s.loader.exec_module(G)

LAY = [(B.EASTSIDE, 0), (B.WESTSIDE, 0), (B.ISLAND, 0), (B.TAR, 1), (B.SAND, 2), (B.RAMP, 2)] + [(b, 2) for b in B.BEDS] + [(p, 1) for p in B.PADS]


def main():
    bare = shapely.unary_union([B.TAR, B.RAMP, B.SAND] + B.BEDS + B.PADS).buffer(.9)
    for name in B.SQUARES:
        sx, sz = map(int, name.split('_')); X0, Z0 = G.G0 + sx * G.S, G.G0 + sz * G.S
        path = f'{B.ROOT}/public/data/riga/sec/{name}.kvs'; r = gzip.open(path).read()
        o = 32 + G.HN * G.HN * 2
        sur = np.frombuffer(r, 'u1', G.SN * G.SN, o).reshape(G.SN, G.SN).copy(); was = sur.copy()
        gx, gz = np.meshgrid(X0 + np.arange(G.SN) + .5, Z0 + np.arange(G.SN) + .5)
        for area, v in LAY: sur[shapely.contains_xy(area, gx, gz)] = v
        o += G.SN * G.SN
        nv, nt = struct.unpack_from('<2I', r, 16)
        sdf = np.frombuffer(r, 'u1', G.DN * G.DN, o).reshape(G.DN, G.DN); b0 = o + G.DN * G.DN
        walls, V, gone = G.kept(r, b0, nv, X0, Z0, B.GONE)
        tr = np.frombuffer(r, '<f4', nt * 6, b0 + nv * 15).reshape(-1, 6)
        bad = shapely.contains_xy(bare, tr[:, 0], tr[:, 2]); tr = tr[~bad]
        sdf = G.field(sdf, V, tr, X0, Z0, B.OUTLINE.union(B.GONE.buffer(1)))
        head = bytearray(r[:32]); struct.pack_into('<2I', head, 16, len(walls) // 15, len(tr))
        with open(path, 'wb') as f: f.write(gzip.compress(bytes(head) + r[32:32 + G.HN * G.HN * 2] + sur.tobytes() + sdf.tobytes() + walls + tr.astype('<f4').tobytes(), 9, mtime=0))
        print(f'{name}: {int((sur != was).sum())} squares of 1 m another ground, {int(bad.sum())} trees go, {gone} triangles of plain blocks go')


if __name__ == '__main__':
    main()
