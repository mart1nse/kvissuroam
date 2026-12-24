"""What each metre of Riga's ground is beside its streets, in the files Tallinn's and Helsinki's ground come in (tools/hel/cover.py has the shape
of one; src/world/tln/coverfile.js reads it, src/world/roadtex.js paints it, src/world/terrain.js lays lawn, tarmac, stones, gravel and earth there).

    python3 -I tools/riga/cover.py [sx_sz ...]          (7 minutes for the city with 2 processes, JOBS=n; after bake.py and street.py, again after
                                                         each of them: it writes `beside` into bm/ and mends the bake's surfaces)

Riga gives no register of its ground, so land.py works it out, half a metre a cell: street.py's surfaces, OpenStreetMap's lawns, gardens, fields and
beaches, and between those the air photo with its infrared. Here that becomes
  lawns    `beside` in the square's bm/: laid as one fresh lawn whatever the photo's colour, its trees' shadows and dry spots gone with it. A closed
           wood's floor, meadows, reeds, fields and allotments stay the photo's (it is calmed there: PHOTO_CALM);
  yards    paved ground no street has: tarmac, and in the Old Town small stones along their yard; no parked cars, no black shadows;
  paths    a park's paths of tarmac, gravel and earth by street.py's own outlines (those of slabs and pavers are pave.py's);
  gravel, bare earth  what the photo shows bare in a patch of 40 m2 and more; a beach stays the photo's sand, a court its own colour;
  runs     the metres where the bake told the wheels otherwise, in patches of 30 m2 and more.
Nothing under a bridge's deck, in the race track's ground (track.json) or where a landmark lays its own.
"""
import gzip
import json
import multiprocessing as mp
import os
import struct
import sys
import time

import cv2
import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import land  # noqa: E402
import street  # noqa: E402

OTHER, LOOSE, EARTH, STONES, HANDS, FLOOR = 0, 1, 2, 3, 4, 5
OVER = 3.0                                                  # m past the square's edge
R = land.R
ELL = lambda m: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(m / R) | 1,) * 2)
L = OFF = None


def trace(m, q, rough, least):
    """A mask's outlines as rings of decimetres from the square's corner, corners rounded, wobbles under `rough` m taken out."""
    e = int((land.PAD - OVER) / R)
    a = np.zeros(m.shape, 'float32')
    a[e:-e, e:-e] = m[e:-e, e:-e]
    a = cv2.resize(cv2.GaussianBlur(a, (0, 0), 1.0), None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
    cs, tree = cv2.findContours((a > 0.5).astype('uint8'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out, h = {}, R / 2
    for i, c in enumerate(cs):
        up = tree[0, i, 3]
        if cv2.contourArea(c) * h * h < least or up >= 0 and up not in out:
            continue
        p = cv2.approxPolyDP(c, rough / h, True)[:, 0]
        if len(p) > 2:
            out.setdefault(up if up >= 0 else i, []).append(np.round(((p + 0.5) * h - land.PAD) * 10).astype(int))
    return list(out.values())                                # (a patch: its outline, then its holes)


def flat(patches):
    return [r for p in patches for r in p]


def ring(r, x0, z0):
    q = np.round((shapely.get_coordinates(r)[:-1] - (x0, z0)) * 10).astype(int)
    return q[np.r_[True, np.any(q[1:] != q[:-1], axis=1)]]


def way(r):
    """The direction a yard's long side runs, half a turn in 255."""
    (_, _), (w, h), a = cv2.minAreaRect(r.astype('float32'))
    return int(round(((a + (90 if h > w else 0)) / 180 + 1) % 1 * 255))


def least(m, v):
    """A mask without its patches of under v m2."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype('uint8'), connectivity=4)
    return m & (st[lab, cv2.CC_STAT_AREA] >= v / R ** 2)


def square(k):
    t = time.time()
    sx, sz = k
    q = L.look(sx, sz)
    x0, z0 = q.x0 + land.PAD, q.z0 + land.PAD
    clip = C.box(sx, sz, OVER)
    # (under a bridge the ground goes on: lawn, earth, a yard; only a dam between its walls has none)
    off = shapely.union_all([shapely.buffer(d.g, 0.5) for d in L.under.at(clip) if d.wall] + [shapely.intersection(g, clip.buffer(20)) for g in OFF])
    no = L.paint(land.polys(off), q.x0, q.z0, q.n) > 0
    free = ~q.wet & ~no
    hard = q.road > 0
    # ---- the lawns: not where wood closes over the ground, nor where grass grows as it likes
    wood = cv2.blur((q.crown > 2.2).astype('float32'), (49, 49)) > 0.62
    kept = L.paint([p for a in q.areas if a.k in ('park', 'garden', 'graves') and a.a < 6e5 for p in land.polys(a.g)], q.x0, q.z0, q.n) > 0
    wild = q.is_('field', 'wet', 'plots', 'rails', 'waste', 'site', 'sand') | q.is_('meadow', 'scrub') & ~kept | q.is_('wood') & (wood | (q.crown > 2.2))
    # (in a real wood nobody mows between the pines nor on a felled strip: what lies there is the wood's floor, src/world/terrain.js by driven.png)
    wild |= q.is_('wood') & (L.paint([p for a in q.areas if a.k == 'wood' and a.a > 1.5e4 for p in land.polys(a.g)], q.x0, q.z0, q.n) > 0)
    # (a park's paths have their own shape from the streets' tool: what the photo shows of one beside it, its worn edge or a stretch of it seen between two crowns, is lawn)
    park = L.paint([p for a in q.areas if a.k in ('park', 'garden') and a.a < 6e5 for p in land.polys(a.g)], q.x0, q.z0, q.n) > 0
    bit = park & free & ~hard & ~q.house & (q.kind != land.GRASS) & ~q.is_('pitch', 'play', 'sand')
    wide = least(cv2.morphologyEx(bit.astype('uint8'), cv2.MORPH_OPEN, ELL(5)) > 0, 50)
    q.kind = np.where(bit & ~(cv2.dilate(wide.astype('uint8'), ELL(3)) > 0), land.GRASS, q.kind).astype('uint8')
    grass = q.kind == land.GRASS
    lawn = least(cv2.morphologyEx((grass & free & ~wild & ~q.house).astype('uint8'), cv2.MORPH_OPEN, np.ones((3, 3), 'uint8')) > 0, 12)
    under = cv2.dilate(lawn.astype('uint8'), ELL(2.5)) > 0                                   # (a metre on under a street's edge, a wall: laid over it)
    lawn |= under & (hard | q.house) & free
    # (and through under a house or shed that stands in it: nobody sees that, and a garden suburb's outlines are half as long without a hole for each)
    n, lab = cv2.connectedComponents((~lawn).astype('uint8'), connectivity=4)
    size, built = np.bincount(lab.ravel(), minlength=n), np.bincount(lab.ravel(), q.house.ravel(), minlength=n)
    lawn |= ((built > 0.55 * size) & (size < 2500 / R ** 2))[lab] & ~lawn & free & ~hard
    beside = flat(trace(lawn, q, 0.5, 10.0))
    # ---- the yards, the bare ground
    shapes = []
    own = free & ~hard & ~q.house
    meet = lambda m, on=hard: m | (cv2.dilate(m.astype('uint8'), ELL(1.5)) > 0) & on & free
    court = q.is_('pitch', 'play') & (q.hard > 1)                                              # (a court's clay, its red or blue floor: the photo's own colour)
    yard = least(own & (q.kind == land.PAVED) & ~q.is_('sand') & ~court, 24)
    rings = flat(trace(meet(yard), q, 0.6, 20.0))
    if rings:
        shapes.append((FLOOR, 0, rings))
    if clip.intersects(street.OLD):
        old = L.paint([street.OLD], q.x0, q.z0, q.n) > 0
        shapes += [(STONES, way(p[0]), p) for p in trace(meet(yard & old), q, 0.4, 12.0)]
    sand = q.is_('sand')
    for v, kind in ((land.GRAVEL, LOOSE), (land.EARTH, EARTH)):                             # (over the lawn's edge too, or a strip of what lies under both shows between them)
        rings = flat(trace(meet(least(own & (q.kind == v) & ~sand & ~court, 40), hard | lawn), q, 0.7, 30.0))
        if rings:
            shapes.append((kind, 0, rings))
    rings = flat(trace(least(own & (sand & (q.kind == land.GRAVEL) | court), 30), q, 0.6, 24.0))
    if rings:
        shapes.append((OTHER, 0, rings))
    # ---- the paths and yards the streets' own tool has drawn
    cut = shapely.difference(clip, shapely.union_all([off] + [g for g in L.under.tails() if shapely.intersects(g, clip)]))
    for kind, f in ((FLOOR, lambda s: s['role'] == 'path' and s['mat'] == 'asphalt'),
                    (LOOSE, lambda s: s['role'] in ('path', 'lot', 'drive', 'walk', 'square', 'cycle') and s['mat'] == 'gravel'),
                    (EARTH, lambda s: s['role'] in ('path', 'lot', 'drive', 'walk', 'square', 'cycle') and s['mat'] == 'earth')):
        g = [land.ok(s['g']) for s in q.street if f(s)]
        if g:
            u = shapely.simplify(shapely.intersection(shapely.union_all(g), cut), 0.12)
            rings = [r for r in (ring(r, x0, z0) for p in land.polys(u, 0.5) for r in (p.exterior, *p.interiors)) if len(r) > 2]
            if rings:
                shapes.append((kind, 0, rings))
    # ---- what the wheels feel
    e = int(land.PAD / R)
    sec = gzip.decompress(open(f'{C.OUT}/sec/{sx}_{sz}.kvs', 'rb').read())
    nh = struct.unpack_from('<I', sec, 4)[0]
    surf = np.frombuffer(sec, 'u1', C.S * C.S, 32 + nh * nh * 2).reshape(C.S, C.S)
    kind = q.kind[e:-e, e:-e][1::2, 1::2]
    fine = own[e:-e, e:-e][1::2, 1::2] | (hard & free)[e:-e, e:-e][1::2, 1::2]
    m = fine & (kind != surf) & (surf != land.WATER) & (kind != land.WATER)
    m = cv2.morphologyEx(m.astype('uint8'), cv2.MORPH_OPEN, np.ones((3, 3), 'uint8'))
    _, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
    m = (m > 0) & (st[lab, cv2.CC_STAT_AREA] >= 30)
    v = np.where(m, kind, 255).ravel()
    at, runs = 0, []
    edge = np.r_[0, np.flatnonzero(np.diff(v)) + 1, len(v)]
    for a, b in zip(edge[:-1], edge[1:]):
        if v[a] == 255:
            continue
        while a < b:
            while a - at > 65535:
                runs.append((65535, 0, 0))
                at += 65535
            n = min(255, b - a)
            runs.append((a - at, n, v[a]))
            a += n
            at = a
    f = f'{C.OUT}/bm/{sx}_{sz}.json'
    bm = json.load(open(f))
    bm['beside'] = [r.ravel().tolist() for r in beside]                                      # (empty too: the yards are painted right after it)
    json.dump(bm, open(f + '.new', 'w'), separators=(',', ':'))
    os.replace(f + '.new', f)
    b = [struct.pack('<I', len(runs)), b''.join(struct.pack('<HBB', *r) for r in runs), struct.pack('<H', len(shapes))]
    for kind, w, rings in shapes:
        b.append(struct.pack('<BBH', kind, w, len(rings)))
        for r in rings:
            b.append(struct.pack('<H', len(r)) + r.astype('<i2').tobytes())
    z = gzip.compress(b''.join(b), 9, mtime=0)
    open(f'{C.OUT}/cover/{sx}_{sz}.bin', 'wb').write(z)
    count = [sum(len(r) for r in beside), sum(len(r) for _, _, s in shapes for r in s), int(m.sum())]
    return k, len(z), os.path.getsize(f), count, time.time() - t


def main():
    global L, OFF
    sq = [tuple(int(v) for v in a.split('_')) for a in sys.argv[1:] if '_' in a] or C.squares()
    sq = [k for k in sq if os.path.exists(f'{C.OUT}/bm/{k[0]}_{k[1]}.json')]
    os.makedirs(f'{C.OUT}/cover', exist_ok=True)
    t = time.time()
    L = land.Land()
    OFF = L.clear()
    print(len(sq), 'squares; read in', round(time.time() - t), 's', flush=True)
    a = []
    with mp.get_context('fork').Pool(min(int(os.environ.get('JOBS', 2)), len(sq))) as pool:
        for r in pool.imap_unordered(square, sq):
            a.append(r[1:4])
            if len(sq) < 40 or len(a) % 40 == 0:
                print(r[0], '%d B, bm %d B, points: lawns %d, the rest %d; %d m2 mended, %.1f s' % (r[1], r[2], *r[3], r[4]), f'{len(a)}/{len(sq)}', flush=True)
    c = np.array([p[2] for p in a])
    print('%d KB of ground, %d KB of outlines; points a square: lawns %d (%d at most), the rest %d (%d at most); %.0f ha mended for the wheels; %d s' % (
        sum(p[0] for p in a) / 1024, sum(p[1] for p in a) / 1024, c[:, 0].mean(), c[:, 0].max(), c[:, 1].mean(), c[:, 1].max(), c[:, 2].sum() / 1e4, time.time() - t))


if __name__ == '__main__':
    main()
