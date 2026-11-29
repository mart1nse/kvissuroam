#!/usr/bin/env python3
"""The ground under the bridges over land (Tallinn, 29 Nov 2026).

The ground's photo tiles are the orthophoto, taken from above: under a road bridge they show the bridge's own top,
its asphalt and its lane lines, and the road on it was painted on the ground under it as well (Martin: "paints the
road from the upper part of the bridge also under the bridge. It should just be railtracks and land"). Here, for
each span (k 1, not over water) that carries a road of the map:

- the photo under it is painted again from the ground on either side, along the line that matches best from one
  side to the other (rails, kerbs and verges run on under the bridge), a shade darker;
- the surface grid of the sector files there is no longer paved, except under the roads that run beneath;
- the span gets `land: 1` in vectors.json: the game draws its top as asphalt of its own (src/world/decks.js,
  terrain.js) and leaves the road on it out of the ground under it (src/world/roadtex.js).

  python3 tools/bake/under_decks.py public/data/tln

Run it after tools/bake/lidar_decks.py, from committed photo tiles (it reads the ground beside each span from the
tiles, so running it twice gives the same pictures).
"""
import gzip
import io
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

DATA = sys.argv[1].rstrip('/')
meta = json.load(open(f'{DATA}/meta.json'))
vec = json.load(open(f'{DATA}/vectors.json'))
S, G0 = meta['sector']['size'], meta['sector']['grid0']
DIV = {(a[0], a[1]): a[2] for a in meta['sector']['list']}
PX = meta['ortho']['px']
HN = meta['height']['n']
SN = meta['surface']['n']
RES = min(S / d for d in DIV.values()) / PX          # the finest photo, metres a pixel
SHADE = 0.88                                         # the ground under a bridge is in its shade
PAD = 1.0                                            # metres round the span repainted (its edge beams, railings)

# ---- roads, with those the ring's map squares keep
roads = [r for r in vec['roads'] if len(r.get('pts', [])) > 1]
SV = f'{DATA}/sv'
if os.path.isdir(SV):
    seen = set()
    for f in sorted(os.listdir(SV)):
        for r in json.load(open(f'{SV}/{f}')).get('roads', []):
            k = r.get('id', json.dumps(r['pts']))
            if k not in seen and len(r.get('pts', [])) > 1:
                seen.add(k)
                roads.append(r)
upper = [LineString(r['pts']) for r in roads if r.get('e') == 1]
lower = [LineString(r['pts']).buffer(r['w'] / 2 + 0.5) for r in roads if not r.get('e') and r.get('type') != 'Rada']
up_tree, low_tree = STRtree(upper), STRtree(lower)


def outline(d, out=0.0):
    """The span's outline, as decks.js edges() draws it."""
    P, L, Rt = d['pts'], [], []
    for i in range(len(P)):
        a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dz) or 1
        hw = (d['ws'][i] if d.get('ws') else d['hw']) + out
        nx, nz = -dz / l * hw, dx / l * hw
        L.append((P[i][0] + nx, P[i][1] + nz))
        Rt.append((P[i][0] - nx, P[i][1] - nz))
    return Polygon(L + Rt[::-1]).buffer(0)


def carries_road(d):
    """Most of the span's centre line has a road of the map on it (rail bridges have none: they keep their photo)."""
    c = LineString([p[:2] for p in d['pts']])
    if c.length < 1:
        return False
    pts = [c.interpolate(t) for t in np.linspace(0, c.length, max(3, int(c.length / 3)))]
    near = up_tree.query(c.buffer(d['hw'] + 1))
    if len(near) == 0:
        return False
    lines = [upper[i] for i in near]
    on = sum(1 for p in pts if min(l.distance(p) for l in lines) < max(d['hw'], 2) + 0.5)
    return on >= 0.6 * len(pts)


decks = vec['decks']
chosen = []
for d in decks:
    d.pop('land', None)
    if d.get('k') == 1 and not d.get('w') and carries_road(d):
        d['land'] = 1
        chosen.append(d)
print(len(chosen), 'spans over land that carry a road, of', sum(1 for d in decks if d.get('k') == 1))
shapes = [outline(d, PAD) for d in chosen]
everything = unary_union([outline(d, PAD) for d in decks if d.get('k') == 1])   # (a rail span beside one too)


# ---- photo tiles
tiles = {}


def tile_rect(k):
    sx, sz, tx, ty = k
    t = S / DIV[(sx, sz)]
    return G0 + sx * S + tx * t, G0 + sz * S + ty * t, t


def tile(k):
    if k not in tiles:
        p = f'{DATA}/ortho/{k[0]}_{k[1]}_{k[2]}_{k[3]}.jpg'
        if os.path.exists(p):
            im = Image.open(p)
            tiles[k] = [np.asarray(im.convert('RGB')).copy(), False, im.quantization]   # (saved again with its own tables)
        else:
            tiles[k] = None
    return tiles[k]


def tiles_over(x0, z0, x1, z1):
    out = []
    for sx in range(math.floor((x0 - G0) / S), math.floor((x1 - G0) / S) + 1):
        for sz in range(math.floor((z0 - G0) / S), math.floor((z1 - G0) / S) + 1):
            dv = DIV.get((sx, sz))
            if not dv:
                continue
            t = S / dv
            for tx in range(dv):
                for ty in range(dv):
                    ax, az = G0 + sx * S + tx * t, G0 + sz * S + ty * t
                    if ax < x1 and ax + t > x0 and az < z1 and az + t > z0 and tile((sx, sz, tx, ty)) is not None:
                        out.append((sx, sz, tx, ty))
    return out


def mosaic(x0, z0, W, H):
    """The photo over a rectangle at RES (each tile sampled at its nearest pixel)."""
    img = np.zeros((H, W, 3), np.float32)
    have = np.zeros((H, W), bool)
    xs, zs = x0 + (np.arange(W) + 0.5) * RES, z0 + (np.arange(H) + 0.5) * RES
    for k in tiles_over(x0, z0, x0 + W * RES, z0 + H * RES):
        ax, az, t = tile_rect(k)
        ci = np.nonzero((xs >= ax) & (xs < ax + t))[0]
        ri = np.nonzero((zs >= az) & (zs < az + t))[0]
        if not len(ci) or not len(ri):
            continue
        a = tiles[k][0]
        cc = np.minimum(((xs[ci] - ax) / t * PX).astype(int), PX - 1)
        rr = np.minimum(((zs[ri] - az) / t * PX).astype(int), PX - 1)
        img[np.ix_(ri, ci)] = a[np.ix_(rr, cc)]
        have[np.ix_(ri, ci)] = True
    return img, have


def raster(polys, x0, z0, W, H):
    im = Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(im)
    for g in polys:
        for p in getattr(g, 'geoms', [g]):
            if p.is_empty:
                continue
            dr.polygon([((x - x0) / RES, (z - z0) / RES) for x, z in p.exterior.coords], fill=1)
            for h in p.interiors:
                dr.polygon([((x - x0) / RES, (z - z0) / RES) for x, z in h.coords], fill=0)
    return np.asarray(im, bool)


MARGIN = 70.0
MAXRUN = int(70 / RES)
BEYOND = int(1.0 / RES)                            # past the edge: not the span's own edge line
SHADOW = int(14 / RES)                             # how far on past its shadow, at most


def exits(block, have, lum, ref, r, c, ux, uz):
    """From each pixel along (ux, uz) to the first lit pixel outside the spans: (row, col, steps) or -1. (The
    photo's sun throws a span's shadow on one side: the ground beyond it is what is under the span.)"""
    H, W = block.shape
    rr, cc = r.astype(np.float32), c.astype(np.float32)
    out = np.full(len(r), -1, np.int32)
    live = np.ones(len(r), bool)
    for s in range(1, MAXRUN):
        R_ = np.round(rr + uz * s).astype(int)
        C_ = np.round(cc + ux * s).astype(int)
        inside = (R_ >= 0) & (R_ < H) & (C_ >= 0) & (C_ < W)
        live &= inside
        idx = np.nonzero(live)[0]
        free = ~block[R_[idx], C_[idx]]
        hit = idx[free]
        out[hit] = s
        live[hit] = False
        if not live.any():
            break
    # past the edge, then on while the ground is in the span's shadow (darker than the ground round about)
    s = np.where(out > 0, out + BEYOND, 0)
    for _ in range(SHADOW):
        R_ = np.clip(np.round(rr + uz * s).astype(int), 0, H - 1)
        C_ = np.clip(np.round(cc + ux * s).astype(int), 0, W - 1)
        dark = (out > 0) & (lum[R_, C_] < 0.7 * ref) & ~block[R_, C_] & (s < out + BEYOND + SHADOW)
        if not dark.any():
            break
        s = np.where(dark, s + 1, s)
    R_ = np.round(rr + uz * s).astype(int)
    C_ = np.round(cc + ux * s).astype(int)
    ok = (out > 0) & (R_ >= 0) & (R_ < H) & (C_ >= 0) & (C_ < W)
    R_, C_ = np.clip(R_, 0, H - 1), np.clip(C_, 0, W - 1)
    ok &= have[R_, C_] & ~block[R_, C_]
    return R_, C_, np.where(ok, s, -1)


ANGLES = np.radians(np.arange(0, 180, 3))


def energy(gx, gy, ring, axis):
    """How strongly the edges in the ring round a span run each way (ANGLES, a half turn): rails, kerbs, verges.
    Edges along the span itself (its shadow, its own approach roads) are left out."""
    m = np.hypot(gx[ring], gy[ring])
    phi = np.arctan2(gy[ring], gx[ring]) + math.pi / 2          # the edge runs across its gradient
    off = np.abs(np.sin(phi - axis)) > math.sin(math.radians(30))
    m, phi = m[off], phi[off]
    e = np.array([(m * np.cos(phi - t) ** 8).sum() for t in ANGLES])   # (cos^8: sharp, the same for t and t + 180)
    return e / e.max() if e.max() > 0 else e


def across(e_piece, e_deck, axis):
    """The way across for a piece of a span: where the lines beside it run, the span's as a whole counting as
    much as the piece's own; at least 35 degrees off the span's own way."""
    e = e_piece + e_deck
    ok = np.abs(np.sin(ANGLES - axis)) >= math.sin(math.radians(35))
    if not ok.any() or e[ok].max() <= 0:
        return axis + math.pi / 2
    return float(ANGLES[ok][np.argmax(e[ok])])


def fill_piece(img, have, block, lum, ref, t, piece, axis):
    r, c = np.nonzero(piece)
    if not len(r):
        return 0
    if os.environ.get('UD_DEBUG'):
        print('  piece', len(r), 'axis', round(math.degrees(axis)), 'across', round(math.degrees(t - axis)) % 180, '')
    ux, uz = math.cos(t), math.sin(t)
    Ra, Ca, da = exits(block, have, lum, ref, r, c, ux, uz)
    Rb, Cb, db = exits(block, have, lum, ref, r, c, -ux, -uz)
    A, B = img[Ra, Ca], img[Rb, Cb]
    wa = np.where(da > 0, 1.0 / np.maximum(da, 1), 0.0)
    wb = np.where(db > 0, 1.0 / np.maximum(db, 1), 0.0)
    tot = wa + wb
    got = tot > 0
    col = (A * wa[:, None] + B * wb[:, None]) / np.maximum(tot, 1e-9)[:, None]
    img[r[got], c[got]] = col[got] * SHADE
    # (nothing on either side within reach: the mean of what was found)
    if (~got).any() and got.any():
        img[r[~got], c[~got]] = col[got].mean(0) * SHADE
    return len(r)


total = 0
# ---- the tops' own photo (Martin 29 Nov: "bridge tops should also keep the picture"): for each tile, the photo
# over the tops of its spans' pieces (a piece is the tile's whose middle is in it, as decks.js draws them), cut out
# before the ground under them is painted, at the tile's own sharpness: ortho/top/{tile}.jpg, its rectangle in
# vectors.json deckTops. UD_ORIG=<git revision> takes the photo from that revision (the tiles were painted already).
ORIG = os.environ.get('UD_ORIG')


def orig_tile(k):
    p = f'ortho/{k[0]}_{k[1]}_{k[2]}_{k[3]}.jpg'
    if ORIG:
        import subprocess
        b = subprocess.run(['git', '-C', DATA, 'show', f'{ORIG}:./{p}'], capture_output=True).stdout
        return Image.open(io.BytesIO(b)) if b else None
    return Image.open(f'{DATA}/{p}') if os.path.exists(f'{DATA}/{p}') else None


_orig = {}


def orig_px(k):
    if k not in _orig:
        im = orig_tile(k)
        _orig[k] = (np.asarray(im.convert('RGB')), im.quantization) if im is not None else None
    return _orig[k]


def quad(d, i):
    out = []
    for j in (i, i + 1):
        P = d['pts']
        a, b = P[max(j - 1, 0)], P[min(j + 1, len(P) - 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dz) or 1
        hw = d['ws'][j] if d.get('ws') else d['hw']
        out += [(P[j][0] - dz / l * hw, P[j][1] + dx / l * hw), (P[j][0] + dz / l * hw, P[j][1] - dx / l * hw)]
    return out


tops = {}
for d in chosen:
    P = d['pts']
    for i in range(len(P) - 1):
        mx, mz = (P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2
        sx, sz = math.floor((mx - G0) / S), math.floor((mz - G0) / S)
        dv = DIV.get((sx, sz))
        if not dv:
            continue
        t = S / dv
        k = (sx, sz, int((mx - G0 - sx * S) // t), int((mz - G0 - sz * S) // t))
        b = tops.setdefault(k, [1e18, 1e18, -1e18, -1e18])
        for x, z in quad(d, i):
            b[0], b[1], b[2], b[3] = min(b[0], x), min(b[1], z), max(b[2], x), max(b[3], z)
os.makedirs(f'{DATA}/ortho/top', exist_ok=True)
for f in os.listdir(f'{DATA}/ortho/top'):
    os.remove(f'{DATA}/ortho/top/{f}')
deck_tops, top_bytes = {}, 0
for k, b in sorted(tops.items()):
    ax, az, t = tile_rect(k)
    tr = t / PX
    rx0, rz0 = ax + math.floor((b[0] - 1 - ax) / tr) * tr, az + math.floor((b[1] - 1 - az) / tr) * tr
    W, H = math.ceil((b[2] + 1 - rx0) / tr), math.ceil((b[3] + 1 - rz0) / tr)
    img = np.zeros((H, W, 3), np.uint8)
    xs, zs = rx0 + (np.arange(W) + 0.5) * tr, rz0 + (np.arange(H) + 0.5) * tr
    qt = None
    for kk in tiles_over(rx0, rz0, rx0 + W * tr, rz0 + H * tr):
        bx, bz, tt = tile_rect(kk)
        o = orig_px(kk)
        if o is None:
            continue
        qt = o[1] if kk == k or qt is None else qt
        ci = np.nonzero((xs >= bx) & (xs < bx + tt))[0]
        ri = np.nonzero((zs >= bz) & (zs < bz + tt))[0]
        if len(ci) and len(ri):
            cc = np.minimum(((xs[ci] - bx) / tt * PX).astype(int), PX - 1)
            rr = np.minimum(((zs[ri] - bz) / tt * PX).astype(int), PX - 1)
            img[np.ix_(ri, ci)] = o[0][np.ix_(rr, cc)]
    name = f'{k[0]}_{k[1]}_{k[2]}_{k[3]}'
    Image.fromarray(img).save(f'{DATA}/ortho/top/{name}.jpg', qtables=qt, subsampling=2)
    top_bytes += os.path.getsize(f'{DATA}/ortho/top/{name}.jpg')
    deck_tops[name] = [round(rx0, 3), round(rz0, 3), round(rx0 + W * tr, 3), round(rz0 + H * tr, 3)]
vec['deckTops'] = deck_tops
print(len(deck_tops), 'tiles keep their spans\' tops:', f'{top_bytes / 1e6:.2f} MB of pictures')
if os.environ.get('UD_TOPS_ONLY'):                # (the ground under them painted already: only the tops again)
    with open(f'{DATA}/vectors.json', 'w') as fh:
        json.dump(vec, fh, ensure_ascii=False, separators=(',', ':'))
    sys.exit(0)

for n, (d, shp) in enumerate(zip(chosen, shapes)):
    if os.environ.get('UD_ONLY') and str(decks.index(d)) not in os.environ['UD_ONLY'].split(','):
        continue
    if os.environ.get('UD_DEBUG'):
        print('deck', decks.index(d))
    x0, z0, x1, z1 = shp.bounds
    x0, z0 = x0 - MARGIN, z0 - MARGIN
    W, H = int((x1 + MARGIN - x0) / RES) + 1, int((z1 + MARGIN - z0) / RES) + 1
    img, have = mosaic(x0, z0, W, H)
    if not have.any():
        continue
    from shapely.geometry import box
    near = [g for g in getattr(everything, 'geoms', [everything]) if g.intersects(box(x0, z0, x0 + W * RES, z0 + H * RES))]
    block = raster(near, x0, z0, W, H)
    mine = raster([shp], x0, z0, W, H) & have
    lum = img.mean(2)
    g = lum.copy()
    for _ in range(2):                                            # (a little blur: edges, not the photo's grain)
        g[1:-1, 1:-1] = (g[1:-1, 1:-1] * 4 + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]) / 8
    gy, gx = np.gradient(g)
    from scipy import ndimage
    near_ring = ndimage.binary_dilation(mine, iterations=int(25 / RES)) & ~block & have
    ref = np.median(lum[near_ring]) if near_ring.any() else 128
    # in pieces of about 25 m along the span, each with its own direction across
    P = [p[:2] for p in d['pts']]
    c = LineString(P)
    L = c.length
    k = max(1, round(L / 25))
    e0 = (P[0][0] - P[-1][0], P[0][1] - P[-1][1])
    e_deck = energy(gx, gy, raster([c.buffer(28, cap_style=2)], x0, z0, W, H) & near_ring & (lum > 0.7 * ref),
                    math.atan2(-e0[1], -e0[0]))
    for j in range(k):
        s0, s1 = L * j / k, L * (j + 1) / k
        a, b = c.interpolate(s0), c.interpolate(s1)
        axis = math.atan2(b.y - a.y, b.x - a.x)
        seg = LineString([c.interpolate(s).coords[0] for s in np.linspace(s0, s1, 6)])
        ends = (j == 0, j == k - 1)
        # (the end pieces reach past the span's ends by its padding)
        if ends[0] or ends[1]:
            ext = [seg.coords[0], seg.coords[-1]]
            dx, dz = math.cos(axis) * (PAD + 1), math.sin(axis) * (PAD + 1)
            pts = list(seg.coords)
            if ends[0]:
                pts[0] = (pts[0][0] - dx, pts[0][1] - dz)
            if ends[1]:
                pts[-1] = (pts[-1][0] + dx, pts[-1][1] + dz)
            seg = LineString(pts)
        region = seg.buffer(60, cap_style=2).intersection(shp)
        piece = raster([region], x0, z0, W, H) & mine
        ring = raster([seg.buffer(28, cap_style=2)], x0, z0, W, H) & near_ring & (lum > 0.7 * ref)
        t = across(energy(gx, gy, ring, axis) if ring.any() else np.zeros(len(ANGLES)), e_deck, axis)
        total += fill_piece(img, have, block, lum, ref, t, piece, axis)
    # back into the tiles: each pixel whose middle lies on this span
    for kk in tiles_over(x0, z0, x0 + W * RES, z0 + H * RES):
        ax, az, t = tile_rect(kk)
        tr = t / PX
        c0, c1 = max(0, int((x0 - ax) / tr)), min(PX, int((x0 + W * RES - ax) / tr) + 1)
        r0, r1 = max(0, int((z0 - az) / tr)), min(PX, int((z0 + H * RES - az) / tr) + 1)
        if c0 >= c1 or r0 >= r1:
            continue
        cx = ax + (np.arange(c0, c1) + 0.5) * tr
        rz = az + (np.arange(r0, r1) + 0.5) * tr
        mc = np.clip(((cx - x0) / RES).astype(int), 0, W - 1)
        mr = np.clip(((rz - z0) / RES).astype(int), 0, H - 1)
        m = mine[np.ix_(mr, mc)]
        if not m.any():
            continue
        a = tiles[kk][0]
        sub = a[r0:r1, c0:c1]
        sub[m] = np.clip(img[np.ix_(mr, mc)][m], 0, 255).astype(np.uint8)
        tiles[kk][1] = True
    if n % 20 == 0:
        print(f' {n}/{len(chosen)} spans', flush=True)

dirty = [k for k, v in tiles.items() if v and v[1]]
for k in dirty:
    Image.fromarray(tiles[k][0]).save(f'{DATA}/ortho/{k[0]}_{k[1]}_{k[2]}_{k[3]}.jpg', qtables=tiles[k][2], subsampling=2)
print(f'{total * RES * RES:.0f} m2 of photo repainted in {len(dirty)} tiles')

# ---- the surface grid: not paved under the spans, except where a road runs beneath
per = {}
for shp in [outline(d, 0.5) for d in chosen]:
    x0, z0, x1, z1 = shp.bounds
    for sx in range(math.floor((x0 - G0) / S), math.floor((x1 - G0) / S) + 1):
        for sz in range(math.floor((z0 - G0) / S), math.floor((z1 - G0) / S) + 1):
            per.setdefault((sx, sz), []).append(shp)
cells = 0
for (sx, sz), lst in per.items():
    p = f'{DATA}/sec/{sx}_{sz}.kvs'
    if not os.path.exists(p):
        continue
    sx0, sz0, cs = G0 + sx * S, G0 + sz * S, S / SN
    raw = open(p, 'rb').read()
    b = bytearray(gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw)
    Sg = np.frombuffer(b, 'u1', SN * SN, 32 + HN * HN * 2).reshape(SN, SN)
    im = Image.new('L', (SN, SN), 0)
    dr = ImageDraw.Draw(im)
    for g in lst:
        for q in getattr(g, 'geoms', [g]):
            dr.polygon([((x - sx0) / cs, (z - sz0) / cs) for x, z in q.exterior.coords], fill=1)
    under = np.asarray(im, bool)
    from shapely.geometry import box
    sq = box(sx0, sz0, sx0 + S, sz0 + S)
    keep = [lower[i] for i in low_tree.query(sq)]
    if keep:
        im2 = Image.new('L', (SN, SN), 0)
        dr2 = ImageDraw.Draw(im2)
        for g in keep:
            for q in getattr(g, 'geoms', [g]):
                dr2.polygon([((x - sx0) / cs, (z - sz0) / cs) for x, z in q.exterior.coords], fill=1)
        under &= ~np.asarray(im2, bool)
    m = under & (Sg == 1)
    if m.any():
        Sg[m] = 0
        cells += int(m.sum())
        open(p, 'wb').write(gzip.compress(bytes(b), 6))
print(cells, 'surface cells under the spans no longer paved')

with open(f'{DATA}/vectors.json', 'w') as fh:
    json.dump(vec, fh, ensure_ascii=False, separators=(',', ':'))
