"""Which few trees of Helsinki and Hämeenlinna are the greatest: very old limes and oaks some 1.7 m through (Martin, 26 Dec 2026, with a photograph of an old bark: "some inspiration for a few
perhaps larger and older trees?"). Picked out of the map's own trees: the highest and widest broad ones that stand by themselves, 4 m and more clear of a road but within sight of it, each some
hundreds of metres from the next, none within 90 m of a timed lap. What they are drawn by: src/trees/kinds.js GREAT, tools/trees/crown.py `-great`.
  /tmp/bv/bin/python tools/trees/greats.py          -> src/trees/greats.json   (after a new bake of the squares; some 20 s)"""
import glob, gzip, json, os, struct
import numpy as np
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
CITY = {'helsinki': dict(dir='hel', laps=('thunder', 'vantaa'), many=18, gap=420, mid=(0, 10600, 3200)), 'hameenlinna': dict(dir='hml', laps=('ahvenisto', 'ahvrx'), many=10, gap=330, mid=(2300, 800, 1500))}
S, G0 = 640, -800


def dense(p, step=2.0):
    p = np.asarray(p, float)[:, :2]; out = [p[:1]]
    for a, b in zip(p[:-1], p[1:]): n = max(1, int(np.hypot(*(b - a)) / step)); out.append(a + (b - a) * (np.arange(1, n + 1) / n)[:, None])
    return np.vstack(out)


def pick(city, c):
    T, soft = [], []
    for f in glob.glob(f'{ROOT}/public/data/{c["dir"]}/sec/*.kvs'):
        b = gzip.open(f).read(); nt, nb, nf = struct.unpack_from('<3I', b, 20); at = len(b) - nf * 6 - nb * 6 - nt * 24; T.append(np.frombuffer(b[at:at + nt * 24], '<f4').reshape(-1, 6))
        hn, sn = struct.unpack_from('<2I', b, 4); K = np.frombuffer(b, 'u1', sn * sn, 32 + hn * hn * 2).reshape(sn, sn); x0, z0 = (G0 + int(q) * S for q in os.path.basename(f)[:-4].split('_')); g = np.ones(nt, bool)      # (grass or earth all round its foot)
        for a in range(9): r = 0 if a == 8 else 2.4; g &= np.isin(K[np.clip((T[-1][:, 2] + r * np.sin(a * 0.785) - z0) / S * sn, 0, sn - 1).astype(int), np.clip((T[-1][:, 0] + r * np.cos(a * 0.785) - x0) / S * sn, 0, sn - 1).astype(int)], (0, 3))
        soft.append(g)
    T = np.vstack(T); v = json.load(open(f'{ROOT}/public/data/{c["dir"]}/vectors.json')); R, W = [], []
    for r in v['roads']:
        if r['type'] in ('Rada', 'Kergliiklustee') or len(r['pts']) < 2: continue
        q = dense(r['pts']); R.append(q); W.append(np.full(len(q), r['w'] / 2))
    road, half = cKDTree(np.vstack(R)), np.concatenate(W); laps = []
    for l in c['laps']:
        j = json.load(open(f'{ROOT}/src/race/{l}.json')); p = np.array(j.get('pts') or j.get('points') or j.get('line')); laps.append(p[:, :2] if p.shape[1] == 2 else p[:, [0, 1]])
    laps = cKDTree(np.vstack(laps)); kind = T[:, 5].astype(int); at = T[:, [0, 2]].astype(float); own = np.isin(kind, (0, 2, 16, 18)); high, wide = T[:, 3], T[:, 4] / (1 if city == 'helsinki' else 0.68)
    d, i = road.query(at, k=6); clear = (d - half[i]).min(1); near = cKDTree(at).query(at, k=2)[0][:, 1]
    ok = own & np.concatenate(soft) & (high > 16) & (high < 30) & (wide > 9) & (clear > 4.5) & (clear < 20) & (laps.query(at)[0] > 90) & (near > 4.5)
    score = np.minimum(high, 24) * np.minimum(wide, 15) * (1 + 0.5 * (np.hypot(*(at - c['mid'][:2]).T) < c['mid'][2])) * (1.25 - clear / 60); out = []
    for k in np.flatnonzero(ok)[np.argsort(-score[ok])]:
        if all(np.hypot(at[k, 0] - q[0], at[k, 1] - q[1]) > c['gap'] for q in out): out.append([round(float(at[k, 0]), 1), round(float(at[k, 1]), 1), 1 if kind[k] in (2, 18) or city == 'hameenlinna' and len(out) % 3 == 1 else 0, round(float(high[k]), 1), round(float(wide[k]), 1), round(float(clear[k]), 1), int(kind[k])])
        if len(out) == c['many']: break
    print(city, len(T), 'trees,', int(ok.sum()), 'might be'); [print(' ', q) for q in out]; return [q[:3] for q in out]


if __name__ == '__main__': json.dump({k: pick(k, c) for k, c in CITY.items()}, open(f'{ROOT}/src/trees/greats.json', 'w'), separators=(',', ':'))
