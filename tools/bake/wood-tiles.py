"""The ground photo's tiles that lie under the woods round a lap, at half their sharpness (Martin, 23 Dec 2026, of ten ideas for
Rapla: "8", smaller ground photos under the woods). A tile of 1024 px is 270 KB to fetch and 0.7 to 1.4 MB on the card; under
a wood it is a picture of crowns seen from above, which the car sees from the side, at a wood's edge, with the wood floor's own
litter over it. At 512 px it is a quarter of both.

    python3 tools/bake/wood-tiles.py public/data/rpl src/race/rapla.json src/race/raplasm.json

Writes `ortho.half` into the city's meta.json: the ids of the fine tiles (under 200 m a side) with COVER of their ground under
crowns, no lap within NEAR m and no paved road (ROAD of the tile). `node tools/bake/ortho-ktx2.mjs <dir>/ortho --half` then packs those at half size, and any later
run of that tool keeps them so. The JPGs stay as they are (the fallback). Run both after a new bake of the squares there."""
import gzip, json, os, re, struct, sys
import numpy as np
COVER, NEAR, ROAD, Q = 0.18, 45, 0.004, 2.0
root, laps = sys.argv[1], sys.argv[2:]
raw = open(f'{root}/meta.json').read()
meta = json.loads(raw)
S, G0, hn, dn, sn = meta['sector']['size'], meta['sector']['grid0'], meta['height']['n'], meta['sdf']['n'], meta['surface']['n']
L = np.array([p[:2] for f in laps for p in json.load(open(f))['pts']], float)
half = []
for sx, sz, n in meta['sector']['list']:
    t = S / n
    x0, z0 = G0 + sx * S, G0 + sz * S
    if t > 200 or np.hypot(L[:, 0] - x0 - S / 2, L[:, 1] - z0 - S / 2).min() > 1500: continue
    b = open(f'{root}/sec/{sx}_{sz}.kvs', 'rb').read()
    if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
    h = struct.unpack('8I', b[:32])
    o = 32 + hn * hn * 2 + sn * sn + dn * dn + h[4] * 15
    T = np.frombuffer(b[o:o + h[5] * 24], np.float32).reshape(-1, 6)
    paved = np.frombuffer(b[32 + hn * hn * 2:][:sn * sn], np.uint8).reshape(sn, sn) == 1
    N, k = int(S / Q), int(sn * t / S)
    crown = np.zeros((N, N), bool)
    for x, _, z, hgt, wd, *_ in T:
        r = np.clip(max(wd if wd < 14 else 0, hgt * 0.28) / 2, 1.8, 5)            # (the made-up trees of the bake are drawn wider: woodTree)
        a, c = (x - x0) / Q, (z - z0) / Q
        i, j = np.arange(max(0, int(a - r / Q)), min(N, int(a + r / Q) + 1)), np.arange(max(0, int(c - r / Q)), min(N, int(c + r / Q) + 1))
        if len(i) and len(j): crown[np.ix_(j, i)] |= (j[:, None] + 0.5 - c) ** 2 + (i[None, :] + 0.5 - a) ** 2 < (r / Q) ** 2
    m = int(t / Q)
    for tx in range(n):
        for tz in range(n):
            X, Z = x0 + tx * t, z0 + tz * t
            dx = np.maximum(np.maximum(X - L[:, 0], L[:, 0] - X - t), 0); dz = np.maximum(np.maximum(Z - L[:, 1], L[:, 1] - Z - t), 0)
            d, c = np.hypot(dx, dz).min(), crown[tz * m:(tz + 1) * m, tx * m:(tx + 1) * m].mean()
            if c >= COVER and d > NEAR and paved[tz * k:(tz + 1) * k, tx * k:(tx + 1) * k].mean() < ROAD:
                half.append(f'{sx}_{sz}_{tx}_{tz}')
                print(half[-1], f'{c * 100:.0f} % under crowns, {d:.0f} m from the lap')
raw = re.sub(r', ?"half": ?\[[^\]]*\]', '', raw)
raw = re.sub(r'("ortho":\s*\{"ktx2": ?1)', lambda m: m.group(1) + ', "half": ' + json.dumps(half), raw)
assert json.loads(raw)['ortho']['half'] == half
open(f'{root}/meta.json', 'w').write(raw)
print(len(half), 'tiles at half size')
