"""What nobody sees and a car still meets, out of the eastern squares' field of distances (README.md here): after ground.py and tidy.py,
after every new bake or felling there. Can be run again.

Each square keeps how far the nearest solid thing is, worked out by the bake. A tree taken off the list later leaves its trunk in that field,
an unseen post: 2,669 of them stood in the gardens east of the river and along the vanished parts of the lap (2 Jan 2027), and the ruin's wall
across the lap by the field road, which the map draws cut back.

 - a solid of 1.5 m2 or less with no tree of today's list within a metre goes;
 - whatever is solid on the lap or within 1.2 m of its tarmac goes, a tree of today's list apart (ground.py takes those); of the ruin's walls by Põvvatu kurv whatever is within 7 m.

  python3 tools/tartu/vanamoisa/stumps.py [check]
"""
import os
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from common import DATA, G0, S, SDFN, Square, lap

CHECK = 'check' in sys.argv[1:]
LO, SPAN, ZERO = -4.0, 16.0, 64                                      # (meta.json's sdf; a byte under ZERO is inside something)
CLEAR, SMALL, REACH = 1.2, 6, 24                                     # metres past the tarmac; cells; cells the field counts from a solid
X0, X1, Z0, Z1 = 11, 15, 5, 8                                        # the squares of the east


def main():
    P, W, _ = lap()
    sq = {(a, b): Square(f'{a}_{b}') for a in range(X0, X1 + 1) for b in range(Z0, Z1 + 1) if os.path.exists(f'{DATA}/sec/{a}_{b}.kvs')}
    n = SDFN - 1                                                     # (neighbours share their border's cells)
    field = np.full(((Z1 - Z0 + 1) * n + 1, (X1 - X0 + 1) * n + 1), 255, 'u1')
    at = {k: (slice((k[1] - Z0) * n, (k[1] - Z0) * n + SDFN), slice((k[0] - X0) * n, (k[0] - X0) * n + SDFN)) for k in sq}
    own = {k: np.frombuffer(s.rest, 'u1', SDFN * SDFN).reshape(SDFN, SDFN) for k, s in sq.items()}
    for k, d in own.items():
        field[at[k]] = np.minimum(field[at[k]], d)
    solid = field < ZERO
    gz, gx = np.nonzero(solid)
    xz = np.stack([G0 + X0 * S + gx / 2, G0 + Z0 * S + gz / 2], 1)
    lab, k = ndimage.label(solid, np.ones((3, 3)))
    ids = lab[gz, gx] - 1
    cells = np.bincount(ids, minlength=k)
    mid = np.stack([np.bincount(ids, xz[:, j], k) / cells for j in (0, 1)], 1)
    trees = cKDTree(np.concatenate([s.tr[:, [0, 2]] for s in sq.values()]))
    stump = (cells <= SMALL) & (trees.query(mid)[0] > 1)
    d, i = cKDTree(P).query(xz)
    lies = (d < W[i] + CLEAR) & ~((cells[ids] <= SMALL) & ~stump[ids])
    ruin = (np.abs(xz[:, 0] - 8098) < 32) & (np.abs(xz[:, 1] - 3078) < 32) & (d < W[i] + 7.0)      # (tidy.py's RUIN)
    lies |= ruin & (cells[ids] > SMALL)
    gone = stump[ids] | lies
    print(f'{int(stump.sum())} trunks of trees no longer there, {int((lies & ~stump[ids]).sum())} cells of other things on the lap')
    keep = solid.copy()
    keep[gz[gone], gx[gone]] = False
    take = np.zeros_like(solid)
    take[gz[gone], gx[gone]] = True
    take = ndimage.distance_transform_edt(~take) <= REACH
    far = (ndimage.distance_transform_edt(~keep) - ndimage.distance_transform_edt(keep)) / 2
    new = np.where(take, np.maximum(field, np.clip(np.round((far - LO) / SPAN * 255), 0, 255).astype('u1')), field)
    for k, s in sq.items():
        d = np.where(take[at[k]], np.maximum(own[k], new[at[k]]), own[k]).astype('u1')
        if (d != own[k]).any():
            s.rest = d.tobytes() + s.rest[SDFN * SDFN:]
            if not CHECK:
                s.write()


if __name__ == '__main__':
    main()
