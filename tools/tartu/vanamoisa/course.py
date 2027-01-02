"""The course of the Vanamõisa ringrada, the road circuit of 1959 to 1965 at Põvvatu and Vanamõisa (tools/tartu/vanamoisa/README.md).

Where its roads still are (Ringraja tee, Põvvatu külatee, most of the Põvvatu-Luunja road) the line is the map's own; where they are gone
(the last of the main straight, Linna kurv, the Jüriöö S and the way from Põvvatu kurv over road 45) it is the line that the satellite
pictures of 1965 and the maps of 1969 and 1977 show, laid over today's ground. Driven as then, against the clock: from the line south
east down the straight, Vanamõisa kurv, Ringraja tee, over the fields, Põvvatu kurv, the Jüriöö S, Linna kurv. All turns but the S's
second one are left.
Writes src/race/vanamoisa.json: a point every 2 m, its half width, all in the map's metres (x = E - 657800, z = 6477150 - N), and vanamoisaline.json.

  python3 tools/tartu/vanamoisa/course.py
"""
import json
import os

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
LINE = (7640.0, 3517.0)                     # start and finish: on the straight, 260 m out of Linna kurv, where the programmes of 1959 and 1961 have it


def arc(c, r, a, b, n=40):
    t = np.radians(np.linspace(a, b, n))
    return np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], 1)


def fillet(p, d1, d2, r):
    """an arc of r round the corner p, in along d1 and out along d2"""
    d1, d2 = np.array(d1) / np.hypot(*d1), np.array(d2) / np.hypot(*d2)
    turn = np.arccos(np.clip(d1 @ d2, -1, 1))
    T = r * np.tan(turn / 2)
    a, b = np.array(p) - d1 * T, np.array(p) + d2 * T
    s = np.sign(d1[0] * d2[1] - d1[1] * d2[0])                       # (z runs south: + is a right turn)
    c = a + s * r * np.array([-d1[1], d1[0]])
    t0 = np.degrees(np.arctan2(*(a - c)[::-1]))
    return arc(c, r, t0, t0 + s * np.degrees(turn))


# [half width, its points]: driven from the straight on
STRAIGHT = [[7653.2, 3522.5], [7734.3, 3564.6], [7908, 3656], [7956.8, 3681], [8100.5, 3755], [8153.7, 3786.6], [8302.1, 3896.4], [8467, 4019.6], [8537, 4070.1], [8711.4, 4200], [8793.1, 4261.8],
            [8818.6, 4285.2], [8855.8, 4321.7], [8895.9, 4364.6]]
VANAMOISA = [[8904, 4371.5], [8916.8, 4373.4], [8927.9, 4372.4], [8937.4, 4369.8], [8944, 4365.6], [8950.4, 4359], [8956.2, 4349.2], [8960.2, 4337.2], [8965.4, 4300.7]]
RINGRAJA = [[8967.2, 4285.6], [8990.6, 4117.3], [8995.9, 4074.2], [8997.4, 4048.4], [8996.5, 4031], [8993, 4014], [8982, 3985.3], [8962.4, 3938.3], [8930.9, 3863.8], [8918.9, 3835], [8879.3, 3735.4],
            [8869, 3712.1], [8856.6, 3689.9], [8849.2, 3679.2], [8828.4, 3657.8], [8746.1, 3572.6], [8613.2, 3435.7]]
FIELDS = [[8592, 3414.5], [8550, 3375.5], [8508, 3335], [8479, 3312.2], [8459.6, 3300.1], [8439.8, 3289], [8405.7, 3271.1], [8368.2, 3252.1], [8330.9, 3233.3], [8297.1, 3216], [8270.3, 3201.5], [8248.4, 3187.3],
          [8210.2, 3160.7], [8172, 3134], [8159.6, 3125.9], [8148.9, 3119.4], [8139.3, 3114.4], [8130, 3110.5], [8120.3, 3107.6], [8109.6, 3105.3], [8097, 3103.5], [8082, 3102], [8047.5, 3099]]
KULATEE = [[8030, 3097.6], [8016.9, 3097.2], [8005, 3098.3], [7991.2, 3100.8], [7975, 3106.2], [7954, 3115.4], [7905.7, 3138.6], [7833.6, 3171.6], [7791.6, 3191.8], [7762.3, 3206.3], [7738.1, 3217.6], [7716.8, 3224.9], [7696, 3230.4], [7665.4, 3237.8]]
JURIOO = [[7647.8, 3242.5], [7632.8, 3246.7], [7620.1, 3250.5], [7609.5, 3254.4], [7600.4, 3258.5], [7592.6, 3263.3], [7585.6, 3268.9], [7579.2, 3275.7], [7573, 3284], [7566.6, 3294.1], [7559.8, 3305.5], [7553.3, 3315],
          [7546.6, 3323.3], [7539.7, 3330.4], [7532.4, 3336.6], [7524.6, 3341.9], [7516.2, 3346.4], [7507, 3350.3], [7496.9, 3353.6], [7485.8, 3356.5], [7473.6, 3359.1], [7460, 3361.6], [7445.1, 3364], [7428.6, 3366.4]]
LINNA = fillet((7359.5, 3376.5), (-0.9895, 0.145), (0.892, 0.451), 11.0)
LOST = [[7455, 3424.8], [7507.5, 3451.3], [7570.9, 3483.3], [7599, 3497]]


def resample(p, step):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n = int(round(d[-1] / step))
    s = np.arange(n) * d[-1] / n
    return np.stack([np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])], 1), d[-1]


def smooth(p, sig, h):
    """round a closed line, each place by its own sigma (metres)"""
    out = np.zeros_like(p)
    for s in np.unique(sig):
        k = np.arange(-int(4 * s / h), int(4 * s / h) + 1)
        w = np.exp(-0.5 * (k * h / s) ** 2)
        w /= w.sum()
        q = sum(wi * np.roll(p, -ki, 0) for ki, wi in zip(k, w))
        out[sig == s] = q[sig == s]
    return out


def ease(v, m, h):
    k = np.arange(-int(3 * m / h), int(3 * m / h) + 1)
    w = np.exp(-0.5 * (k * h / m) ** 2)
    w /= w.sum()
    return sum(wi * np.roll(v, -ki, 0) for ki, wi in zip(k, w))


def main():
    parts = [(3.7, 9, STRAIGHT), (3.6, 7, VANAMOISA), (3.0, 9, RINGRAJA), (3.0, 9, FIELDS), (3.0, 8, KULATEE), (3.1, 6, JURIOO), (4.6, 2, LINNA), (3.7, 7, LOST)]
    p = np.concatenate([np.array(q, float) for _, _, q in parts])
    ring = np.r_[p, p[:1]]
    h = 0.5
    fine, _ = resample(ring, h)
    from scipy.spatial import cKDTree
    own = np.concatenate([np.full(len(q), k) for k, (_, _, q) in enumerate(parts)])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))]
    k = np.searchsorted(d, np.arange(len(fine)) * d[-1] / len(fine), 'right') - 1
    part = own[np.clip(k, 0, len(own) - 1)]
    hw = ease(np.array([parts[i][0] for i in part]), 7, h)
    # each place evened by every sigma there is, mixed by a weight that goes over slowly
    sigs = np.array([parts[i][1] for i in part], float)
    mix = np.zeros_like(fine)
    tot = np.zeros(len(fine))
    for s in np.unique(sigs):
        w = ease((sigs == s).astype(float), 5, h)
        mix += w[:, None] * smooth(fine, np.full(len(fine), s), h)
        tot += w
    fine = mix / tot[:, None]
    start = np.argmin(np.hypot(*(fine - LINE).T))
    fine, hw = np.roll(fine, -start, 0), np.roll(hw, -start)
    P, L = resample(np.r_[fine, fine[:1]], 2.0)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[fine, fine[:1]], axis=0).T))]
    HW = np.interp(np.arange(len(P)) * L / len(P), d, np.r_[hw, hw[:1]])
    t = np.roll(P, -3, 0) - np.roll(P, 3, 0)
    a = np.unwrap(np.arctan2(t[:, 1], t[:, 0]))
    kap = (np.roll(a, -3) - np.roll(a, 3) + np.pi) % (2 * np.pi) - np.pi
    r = 12 * L / len(P) / 2 / np.maximum(np.abs(kap), 1e-6) * 1.0
    print(f'{L:.0f} m, {len(P)} points')
    for i in range(len(P)):
        if r[i] < 120 and r[i] == r[np.arange(i - 15, i + 16) % len(P)].min():
            print(f'  {i * L / len(P):5.0f} m  x {P[i, 0]:.0f} z {P[i, 1]:.0f}  radius {r[i]:4.0f} m  {"left" if kap[i] < 0 else "right"}  {2 * HW[i]:.1f} m wide')
    out = dict(name='VANAMÕISA RINGRADA', step=2, length=round(float(L), 1), pts=[[round(float(x), 2), round(float(z), 2)] for x, z in P], hw=[round(float(w), 2) for w in HW])
    json.dump(out, open(f'{ROOT}/src/race/vanamoisa.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    # (and the line that the track's picture on a button is drawn from, on every city's page: a point every 8 m)
    line = dict(length=out['length'], pts=[[round(x, 1), round(z, 1)] for x, z in out['pts'][::4]])
    json.dump(line, open(f'{ROOT}/src/race/vanamoisaline.json', 'w'), separators=(',', ':'))


if __name__ == '__main__':
    main()
