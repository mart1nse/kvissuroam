"""Where the woods along Tallinn's Pirita-Kose lap are, for Rapla's wood floor there (src/world/tln/piritawoods.js; Martin,
16 Dec 2026: "the nice rapla grass to velodrome and new trees and undergrowth to the forest parts of the race track", and
"possible to preload when city is being loaded ... waiting 2 sec more behind the loading bar is better than issue later on").

  python3 tools/race/pirita-woods.py [preview.png]

The plants are made on the page at its start, before DRIVE, so they need the woods and the ground's height along the whole
lap before its map squares are loaded (a page loads 410 m round the car). So they are read here from the squares' files
(public/data/tln/sec/*.kvs) once, and written as one picture, public/data/tln/pirita-woods.png, 4 m a pixel over the square
X0, Z0, W (the lap and 120 m round it):
  red   255 where a wood's floor is: trees standing close (at least DENSE stems in 20 by 20 m), no house within HOUSE m (a
        garden's trees are not a wood: Kose and Merivälja are lived in under their pines), and no road, path or water in
        the cell (the map's surface); the ground's program reads it as the floor's mask (WOOD in src/world/terrain.js)
  green, blue  the ground's height in the cell's middle, centimetres + 10000, high byte in green, wherever the lap is
        within REACH m (0 elsewhere)
  alpha 255 (a browser would change the colours of a pixel that is not wholly opaque).
And public/data/tln/pirita-woods.json: the stems within REACH of the lap that stand in a wood, [x, z] at a decimetre,
for the young trees beside them. Run it again after a new bake of the squares along the lap.
"""
import gzip, json, os, struct, sys
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
X0, Z0, W, C = -1250.0, -1258.0, 2560.0, 4.0
NC = int(W / C)
DENSE, HOUSE, REACH = 6, 22.0, 80.0
meta = json.load(open(ROOT + 'public/data/tln/meta.json'))
S, G0 = meta['sector']['size'], meta['sector']['grid0']
hn, hres, hs, hoff = meta['height']['n'], meta['height']['res'], meta['height']['scale'], meta['height']['offset']
sn, sres, dn = meta['surface']['n'], meta['surface']['res'], meta['sdf']['n']
LAP = json.load(open(ROOT + 'src/race/pirita.json'))
P = np.array(LAP['pts'], float)

trees, houses = [], []
H = np.zeros((NC, NC), np.float32)          # ground height at each cell's middle
road = np.zeros((NC, NC), bool)             # a road, path or water anywhere in the cell
cx = X0 + (np.arange(NC) + 0.5) * C
for sx in range(int((X0 - G0) // S), int((X0 + W - G0) // S) + 1):
    for sz in range(int((Z0 - G0) // S), int((Z0 + W - G0) // S) + 1):
        f = ROOT + f'public/data/tln/sec/{sx}_{sz}.kvs'
        if not os.path.exists(f):
            continue
        b = open(f, 'rb').read()
        if b[:2] == b'\x1f\x8b':
            b = gzip.decompress(b)
        h = struct.unpack('8I', b[:32]); nv, nt = h[4], h[5]
        o = 32
        Hs = np.frombuffer(b[o:o + hn * hn * 2], np.uint16).reshape(hn, hn).astype(np.float32) * hs + hoff; o += hn * hn * 2
        Ss = np.frombuffer(b[o:o + sn * sn], np.uint8).reshape(sn, sn); o += sn * sn
        o += dn * dn
        pq = np.frombuffer(b[o:o + nv * 6], np.int16).reshape(-1, 3); o += nv * 15
        trees.append(np.frombuffer(b[o:o + nt * 24], np.float32).reshape(-1, 6))
        sx0, sz0 = G0 + sx * S, G0 + sz * S
        if nv:
            houses.append(np.stack([sx0 + pq[:, 0] * 0.05, sz0 + pq[:, 2] * 0.05], 1))
        # the cells whose middle is in this square: height (bilinear, as heightAt), and the surface over the cell
        ix = np.nonzero((cx >= sx0) & (cx < sx0 + S))[0]
        iz = np.nonzero((cx - X0 + Z0 >= sz0) & (cx - X0 + Z0 < sz0 + S))[0]
        if not len(ix) or not len(iz):
            continue
        fx = (cx[ix] - sx0) / hres; fz = (Z0 + (iz + 0.5) * C - sz0) / hres
        c0 = np.minimum(fx.astype(int), hn - 2); r0 = np.minimum(fz.astype(int), hn - 2)
        tx = (fx - c0)[None, :]; tz = (fz - r0)[:, None]
        R, Cc = r0[:, None], c0[None, :]
        H[np.ix_(iz, ix)] = (Hs[R, Cc] * (1 - tx) + Hs[R, Cc + 1] * tx) * (1 - tz) + (Hs[R + 1, Cc] * (1 - tx) + Hs[R + 1, Cc + 1] * tx) * tz
        k = int(C / sres)
        for dz in range(k):
            for dx in range(k):
                px = np.minimum(((cx[ix] - C / 2 - sx0) / sres).astype(int) + dx, sn - 1)
                pz = np.minimum(((Z0 + iz * C - sz0) / sres).astype(int) + dz, sn - 1)
                road[np.ix_(iz, ix)] |= Ss[pz[:, None], px[None, :]] != 0
T = np.concatenate(trees)
HO = np.concatenate(houses) if houses else np.zeros((0, 2))

def grid(xz):
    ix = ((xz[:, 0] - X0) / C).astype(int); iz = ((xz[:, 1] - Z0) / C).astype(int)
    ok = (ix >= 0) & (iz >= 0) & (ix < NC) & (iz < NC)
    g = np.zeros((NC, NC), np.float32); np.add.at(g, (iz[ok], ix[ok]), 1)
    return g

def box(a, k):
    p = np.pad(a, k // 2); c = np.pad(np.cumsum(np.cumsum(p, 0), 1), ((1, 0), (1, 0)))
    return c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]

def near(mask, r):
    """cells within r cells of a set cell (a disc)"""
    out = np.zeros_like(mask)
    for dz in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dz * dz <= r * r:
                out |= np.roll(np.roll(mask, dz, 0), dx, 1)
    return out

dense = box(grid(T[:, [0, 2]]), 5) >= DENSE
house = near(grid(HO) > 0, int(HOUSE / C))
stem = near(grid(T[:, [0, 2]]) > 0, 2)                  # within about 7 m of a stem, as Rapla's floor
# metres from each cell to the lap's middle
d = np.full((NC, NC), 1e9, np.float32)
gx, gz = np.meshgrid(cx, Z0 + (np.arange(NC) + 0.5) * C)
for i in range(0, len(P), 3):
    x, z = P[i]
    a0, a1 = max(0, int((x - X0 - REACH - 10) / C)), min(NC, int((x - X0 + REACH + 10) / C) + 1)
    b0, b1 = max(0, int((z - Z0 - REACH - 10) / C)), min(NC, int((z - Z0 + REACH + 10) / C) + 1)
    sub = np.hypot(gx[b0:b1, a0:a1] - x, gz[b0:b1, a0:a1] - z)
    d[b0:b1, a0:a1] = np.minimum(d[b0:b1, a0:a1], sub)
lapnear = d <= REACH
wood = dense & stem & ~house & ~road & lapnear
# (a lone cell or two of wood between gardens is no wood: keep cells with wood round them)
wood &= box(wood.astype(np.float32), 5) >= 8
hc = np.where(d <= REACH + 8, np.clip(np.round(H * 100) + 10000, 1, 65535), 0).astype(np.uint16)
img = np.zeros((NC, NC, 4), np.uint8)
img[..., 0] = wood * 255
img[..., 1] = hc >> 8
img[..., 2] = hc & 255
img[..., 3] = 255
Image.fromarray(img, 'RGBA').save(ROOT + 'public/data/tln/pirita-woods.png', optimize=True)
tw = T[:, [0, 2]]
ti = ((tw - [X0, Z0]) / C).astype(int)
ok = (ti[:, 0] >= 0) & (ti[:, 1] >= 0) & (ti[:, 0] < NC) & (ti[:, 1] < NC)
tw, ti = tw[ok], ti[ok]
inw = wood[ti[:, 1], ti[:, 0]] | near(wood, 1)[ti[:, 1], ti[:, 0]]
inw &= d[ti[:, 1], ti[:, 0]] <= 60
keep = tw[inw]
json.dump({'x0': X0, 'z0': Z0, 'cell': C, 'n': NC, 'reach': REACH, 'trees': [round(float(v), 1) for v in keep.ravel()]},
          open(ROOT + 'public/data/tln/pirita-woods.json', 'w'), separators=(',', ':'))
print(f'wood cells {int(wood.sum())} ({wood.sum() * C * C / 1e4:.1f} ha), stems kept {len(keep)}, png {os.path.getsize(ROOT + "public/data/tln/pirita-woods.png")} B, json {os.path.getsize(ROOT + "public/data/tln/pirita-woods.json")} B')
if len(sys.argv) > 1:
    pv = np.zeros((NC, NC, 3), np.uint8)
    pv[..., 1] = np.where(dense, 70, 0); pv[..., 2] = np.where(house, 120, 0); pv[..., 0] = np.where(road, 60, 0)
    pv[wood] = (60, 230, 60)
    for x, z in P[::2]:
        pv[int((z - Z0) / C), int((x - X0) / C)] = (255, 255, 255)
    Image.fromarray(pv).save(sys.argv[1])
