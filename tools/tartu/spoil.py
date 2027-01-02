"""Heaps of soil that stood in gardens of the new estates east of Tartu while the laser flew over them and are gone on the newer air photo: their places made level with the ground round them, in the map squares' own heights.
After every bake of squares 13_5 to 15_8, before the recipes there are run:    python3 tools/tartu/spoil.py    (numpy, scipy; a second run changes nothing that matters)"""
import gzip, os, struct

import numpy as np
from scipy import ndimage as nd

SEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/data/sec')
HEAPS = [(8880, 3848, 8924, 3887), (8740, 3876, 8784, 3896), (8780, 3894, 8798, 3920), (8740, 3918, 8766, 3952), (8748, 3948, 8782, 3975), (8778, 3946, 8804, 3974), (8778, 3970, 8812, 3998), (8816, 3966, 8830, 3984),
         (8814, 3996, 8842, 4020), (8852, 3980, 8880, 4012), (8872, 3924, 8894, 3946), (8845, 3820, 8872, 3844), (8642, 3704, 8656, 3718), (8654, 3714, 8694, 3750), (8568, 3792, 8588, 3814), (8680, 4274, 8696, 4292),
         (8536, 3696, 8554, 3712), (8834, 3584, 8852, 3602)]                                                                            # (x0, z0, x1, z1) in game metres

S = {}
for i in range(13, 16):
    for j in range(4, 9):
        p = f'{SEC}/{i}_{j}.kvs'
        if os.path.exists(p): S[i, j] = [p, bytearray(gzip.decompress(open(p, 'rb').read()))]
X0, Z0 = -800 + 640 * 13, -800 + 640 * 4; A = np.full((1601, 961), np.nan)
at = lambda i, j: (slice((j - 4) * 320, (j - 4) * 320 + 321), slice((i - 13) * 320, (i - 13) * 320 + 321))
for (i, j), (p, b) in S.items():
    assert struct.unpack('<4s7I', b[:32])[1] == 321; A[at(i, j)] = np.frombuffer(b, '<u2', 321 * 321, 32).reshape(321, 321) * 0.01 - 100
low = np.where(np.isnan(A), 0, A); d = A - nd.grey_opening(low, size=(27, 27)); M = np.zeros(A.shape, bool)
for x0, z0, x1, z1 in HEAPS:
    s = (slice((z0 - Z0) // 2, (z1 - Z0) // 2 + 1), slice((x0 - X0) // 2, (x1 - X0) // 2 + 1)); m = np.zeros(A.shape, bool); m[s] = d[s] > 0.35
    k = np.zeros(A.shape, bool); k[s] = nd.binary_dilation(m[s], iterations=1); M |= k
B = A.copy(); B[M] = np.nan; f = nd.distance_transform_edt(np.isnan(B), return_distances=False, return_indices=True); B = B[tuple(f)]
for _ in range(1500): B[M] = ((np.roll(B, 1, 0) + np.roll(B, -1, 0) + np.roll(B, 1, 1) + np.roll(B, -1, 1)) / 4)[M]
print(int(M.sum()) * 4, 'm2 made level, by', round(float((A - B)[M].max()), 2), 'm at most')
for q, (p, b) in S.items():
    if not M[at(*q)].any(): continue
    b[32:32 + 321 * 321 * 2] = np.round((B[at(*q)] + 100) * 100).astype('<u2').tobytes(); open(p, 'wb').write(gzip.compress(bytes(b), 9, mtime=0)); print(os.path.basename(p))
