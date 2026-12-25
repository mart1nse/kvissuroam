"""What lies and what stands under Riga's bridges: the air photo there painted again as the ground it is, and a list of everything that stands where a bridge is.

    python3 -I tools/riga/underdecks.py photo [sx_sz ...]     (JOBS=2: 7 min for the 159 squares with a bridge; after vectors.py, i.e. after any change of ends.py)
    python3 -I tools/riga/underdecks.py check [n]             (a minute: what reaches a deck or stands on a road below one; n: how many of each to list)
    python3 -I tools/riga/underdecks.py squares               (the squares with a bridge, for the other tools: `pave.py $(... squares)`)
    python3 -I tools/riga/underdecks.py roads                 (6 s: ALWAYS THE LAST after anything that writes vectors.json: the streets' ends on bridges, the piers' columns)
    python3 -I tools/riga/underdecks.py houses                (a few seconds, after buildings.py: a house that stands inside the end of a bridge is not drawn)

photo: the photo was taken from above, so on the ground under a bridge lies the picture of its top, tarmac and lane lines and lorries, and beside it its shadow.
(The other cities' way, tools/bake/under_decks.py, draws the ground on either side in under the span line by line; here a bridge is up to 30 m wide with streets, tracks
and yards beneath, and that came out as stripes.) What lies there is known: the streets' outlines go on below, land.py says lawn, earth, gravel or yard for the rest.
So every pixel under a deck, 1.5 m beside it (the photo leans that far) and in the shadow it threw takes the mean colour that its own kind of ground has near by, and the
grain of real ground of that kind from the same photo; in the middle under a wide bridge a shade darker. The tile is made from the raw photo each time, so a second run
gives the same picture; a tile that somebody else had changed is taken from its copy as it was before the first run (UNDER_WAS, a folder, only to look at otherwise).
Written: public/data/riga/ortho/<square>_0_0.jpg and the list RIGA_SRC/work/underdecks.txt of the tiles made; then `node tools/bake/ortho-ktx2.mjs` packs them.
The race track's five squares are left alone.
"""
import gzip
import json
import math
import multiprocessing as mp
import os
import shutil
import struct
import sys
import time

import cv2
import numpy as np
import shapely
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import land  # noqa: E402
import photo  # noqa: E402
import under  # noqa: E402

cv2.setNumThreads(1)                                      # (its threads do not live through a fork)

GRASS, PAVED, GRAVEL, EARTH, WATER = 0, 1, 2, 3, 4
WAS = os.environ.get('UNDER_WAS', C.work('ortho_was', 'x')[:-2])
PX, PAD = 1024, 64                                       # a tile's pixels, and how many more are looked at round it
MPX = C.S / PX                                            # 0.625 m
TO = os.environ.get('UNDER_OUT', os.path.join(C.OUT, 'ortho'))
LEAN = 1.5                                                # m a deck's picture may lie beside its place
N = 512                                                   # a grain picture's pixels
PATCH = {0: (48, 14), 1: (24, 8), 2: (30, 10)}  # its patches and how far they run into one another: as big as the kind has them in one piece
KINDS = (GRASS, PAVED, GRAVEL, EARTH)
REAL = (GRASS, PAVED, GRAVEL)                             # (those whose grain is cut out of the photo)
DUST = np.array([152, 144, 128], 'float32')               # bare earth under a bridge, where it never rains: pale and dry (street photographs of 2022 to 2025)


def grade(a):
    import bake
    return bake.grade(a)


def raw(sx, sz):
    """A square's photo with PAD pixels round it, in the game's tone."""
    p = PAD * MPX
    x0, z0 = C.G0 + sx * C.S - p, C.G0 + sz * C.S - p
    return grade(photo.crop('rgb', x0, z0, x0 + C.S + 2 * p, z0 + C.S + 2 * p, PX + 2 * PAD))


def onto(a, q, n):
    """A raster of land.look() (0.5 m a cell, `q.x0` its corner) on the photo's pixels."""
    x0 = -PAD * MPX - (q.x0 - (q.x0 + q.pad))              # (metres from the look's corner to the picture's)
    i = np.clip(((np.arange(n) + 0.5) * MPX + x0) / land.R, 0, a.shape[0] - 1).astype(int)
    return a[np.ix_(i, i)]


def see(L, sx, sz):
    q = L.look(sx, sz, int(PAD * MPX) + 8)
    q.pad = int(PAD * MPX) + 8
    return q


def clean(q, im):
    """Where the photo shows open ground: not under or beside a deck, a crown, a house, nor in a shadow. By kind."""
    n = im.shape[0]
    k = onto(q.kind, q, n)
    lum = im.astype('float32').mean(2)
    bad = onto(cv2.dilate(((q.crown > 1.5) | q.house).astype('uint8'), np.ones((5, 5), 'uint8')), q, n) > 0
    return k, lum, ~bad


def sm(a, s):
    a = a.astype('float32')
    if s < 8:
        return cv2.GaussianBlur(a, (0, 0), s)
    n = a.shape[0]                                          # (a wide one on a quarter or an eighth of the picture: a tenth of the time)
    k = 4 if s < 30 else 8
    return cv2.resize(cv2.GaussianBlur(cv2.resize(a, (n // k, n // k), interpolation=cv2.INTER_AREA), (0, 0), s / k), (n, n), interpolation=cv2.INTER_LINEAR)


def near(im, w, sig):
    """The mean colour and how much of it there is within a reach."""
    m = sm(w, sig)
    a = sm(im * w[..., None].astype('float32'), sig)
    return a.reshape(im.shape) / np.maximum(m, 1e-5)[..., None], m


# ---- the grain of each kind: real patches of it, laid into one another

def dust(grain, mean):
    """Bare earth lies nowhere in the city in a piece big enough: gravel's grain, finer to see, in its own colour."""
    return {**grain, EARTH: grain[GRAVEL] * 0.75}, {**mean, EARTH: DUST}


def grains(sq):
    """{kind: N x N x 3 of what a pixel differs from the mean round it}, {kind: its mean colour in the city}. Kept in work/."""
    f = C.work('undergrain.npz')
    if os.path.exists(f):
        d = np.load(f)
        return dust({v: d[f'g{v}'] for v in REAL}, {v: d[f'm{v}'] for v in REAL})
    rng = np.random.default_rng(7)
    got = {v: [] for v in REAL}
    for sx, sz in sq:
        im, q = raw(sx, sz).astype('float32'), see(L, sx, sz)
        k, lum, ok = clean(q, im)
        u = L.under.look(q.x0, q.z0, q.n, land.R, 6.0)
        if u is not None:
            ok &= ~onto(u.und | u.dam, q, len(im))
        for v in REAL:
            CELL = PATCH[v][0]
            w = ok & (k == v)
            if v == PAVED:
                w &= onto(q.road, q, len(im)) == 0              # (a yard's: a street's tarmac is the game's own)
            inside = cv2.erode(w.astype('uint8'), np.ones((3, 3), 'uint8'))
            full = cv2.boxFilter(inside.astype('float32'), -1, (CELL, CELL), normalize=True)
            y, x = np.nonzero(full > (0.985 if v == GRASS else 0.93))
            keep = (y > CELL) & (x > CELL) & (y < len(im) - CELL) & (x < len(im) - CELL)
            y, x = y[keep], x[keep]
            for j in rng.permutation(len(y))[:80]:
                a = im[y[j] - CELL // 2:y[j] + CELL // 2, x[j] - CELL // 2:x[j] + CELL // 2]
                b = w[y[j] - CELL // 2:y[j] + CELL // 2, x[j] - CELL // 2:x[j] + CELL // 2]
                m = (a * b[..., None]).sum((0, 1)) / b.sum()
                r = np.where(b[..., None], a - cv2.GaussianBlur(np.where(b[..., None], a, m), (0, 0), 5), 0)
                # (no car, no lane line; nothing that runs one way, tracks or furrows: laid beside one another that is a parquet)
                g = cv2.GaussianBlur(r.mean(2), (0, 0), 0.8)
                gy, gx = np.gradient(g)
                xx, yy, xy = (gx * gx).mean(), (gy * gy).mean(), (gx * gy).mean()
                if np.abs(r).max() > 42 or math.hypot(xx - yy, 2 * xy) > 0.3 * (xx + yy + 1e-6):
                    continue
                got[v].append((float(np.abs(r).mean()), m, r))
    out, mean = {}, {}
    for v in REAL:
        g = got[v]
        # (the middling ones: neither a mown pitch without a blade in it nor what a car or a shadow stood on)
        g = sorted(g, key=lambda t: t[0])
        g = g[int(len(g) * 0.3):int(len(g) * 0.7)]
        mean[v] = np.median([t[1] for t in g], 0).astype('float32')
        CELL, LAP = PATCH[v]
        step = CELL - LAP
        c = math.ceil(N / step)
        size = c * step
        a = np.zeros((size, size, 3), 'float32')
        ramp = np.clip((np.arange(CELL) + 0.5) / LAP, 0, 1)
        ramp = np.sin(np.minimum(ramp, ramp[::-1]) * math.pi / 2)            # (sin and cos: the grain keeps its strength where two patches meet)
        win = np.outer(ramp, ramp)[..., None]
        for i in range(c):
            for j in range(c):
                r = g[rng.integers(len(g))][2]
                r = np.rot90(r, rng.integers(4))
                if rng.random() < 0.5:
                    r = r[:, ::-1]
                yy, xx = (np.arange(CELL) + i * step) % size, (np.arange(CELL) + j * step) % size
                a[np.ix_(yy, xx)] += r * win
        out[v] = a[:N, :N] if size == N else cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA)
        print('grain', v, len(got[v]), 'patches, mean', mean[v].round(), 'strength', np.abs(out[v]).mean().round(1), flush=True)
    np.savez(f, **{f'g{v}': out[v] for v in REAL}, **{f'm{v}': mean[v] for v in REAL})
    return dust(out, mean)


# ---- a square's photo

def tile(key):
    t = time.time()
    sx, sz = key
    q = see(L, sx, sz)
    im = raw(sx, sz)
    n = len(im)
    name = f'{sx}_{sz}_0_0.jpg'
    now, was = os.path.join(TO, name), os.path.join(WAS, name)
    inner, own = slice(PAD, PAD + PX), False
    if not os.path.exists(was) and f'{sx}_{sz}' not in DONE:
        shutil.copy2(os.path.join(C.OUT, 'ortho', name), was)
    if os.path.exists(was):
        # (made as the bake makes it, or changed since by some other tool: then from the copy)
        old = np.asarray(Image.open(was).convert('RGB'))
        own = np.abs(old.astype(int) - im[inner, inner]).mean() > 3.5
        if own:
            im[inner, inner] = old
    im = im.astype('float32')
    x0, z0 = q.x0 + q.pad - PAD * MPX, q.z0 + q.pad - PAD * MPX
    u = L.under.look(x0, z0, n, MPX, LEAN)
    if u is None:                                          # (its bridge is gone, or never was: the photo as it came)
        if os.path.exists(was):
            shutil.copy2(was, now)
        return key, 0, 0, own, time.time() - t
    deck = u.und | u.dam
    k = onto(q.kind, q, n).copy()
    road = onto(q.road, q, n) > 0
    crown = onto(q.crown, q, n)
    house = onto(q.house, q, n)
    lum = im.mean(2)
    open_ = ~deck & ~house & (cv2.dilate((crown > 1.5).astype('uint8'), np.ones((3, 3), 'uint8')) == 0)
    # each kind's light near by, without what lies in a shadow (twice: the second time without what the first took for one)
    kinds = [(k == v) & ~road for v in KINDS] + [road & (k == PAVED), road & (k != PAVED)]
    grain = [GRASS, PAVED, GRAVEL, EARTH, PAVED, GRAVEL]
    lit = open_.copy()
    dark = np.zeros((n, n), bool)
    for _ in range(2):
        ref = np.zeros((n, n), 'float32')
        for m in kinds:
            a, w = near(lum[..., None], lit & m, 16)
            b, w2 = near(lum[..., None], lit & m, 48)
            v = np.where(w > 0.03, a.reshape(n, n), b.reshape(n, n))
            ref = np.where(m, np.where(w2 > 0.003, v, 150), ref)
        dark = open_ & (lum < 0.8 * ref)
        lit = open_ & ~cv2.dilate(dark.astype('uint8'), np.ones((3, 3), 'uint8')).astype(bool)
    # a deck's own shadow: dark, within its height to the north, joined to it
    cast = reach(u, x0, z0, n) & ~deck & ~house & (crown < 4)
    s = cv2.morphologyEx((cast & (lum < 0.86 * ref)).astype('uint8'), cv2.MORPH_OPEN, np.ones((3, 3), 'uint8'))
    s = cv2.morphologyEx(s, cv2.MORPH_CLOSE, np.ones((5, 5), 'uint8')) & cast
    c, lab = cv2.connectedComponents((s | deck).astype('uint8'), connectivity=8)
    touch = np.unique(lab[deck])
    s = (s > 0) & np.isin(lab, touch)
    s = (cv2.dilate(s.astype('uint8'), np.ones((5, 5), 'uint8')) > 0) & cast            # (its soft edge)
    M = (deck | s) & (k != WATER)
    if not M[inner, inner].any():
        return key, 0, 0, own, time.time() - t
    src = lit & ~(cv2.dilate((deck | s).astype('uint8'), np.ones((5, 5), 'uint8')) > 0)
    yy, xx = (np.floor(z0 / MPX).astype(int) + np.arange(n)) % N, (np.floor(x0 / MPX).astype(int) + np.arange(n)) % N
    total, new = np.zeros((n, n), 'float32'), np.zeros((n, n, 3), 'float32')
    for m, g in zip(kinds, grain):
        if not (m & M).any():
            continue
        a, w = near(im, src & m, 13)
        b, w2 = near(im, src & m, 40)
        f = np.clip(w / 0.06, 0, 1)[..., None]
        f2 = np.clip(w2 / 0.01, 0, 1)[..., None]
        col = a * f + (b * f2 + MEAN[g] * (1 - f2)) * (1 - f)
        if g == EARTH:
            col = 0.3 * col + 0.7 * DUST
        soft = sm(m, 0.9)
        new += (col + GRAIN[g][np.ix_(yy, xx)]) * soft[..., None]
        total += soft
    new /= np.maximum(total, 1e-3)[..., None]
    new = np.where((total > 0.02)[..., None], new, im)
    # no light from above: a shade darker in the middle, by how wide the bridge is for its height
    d = np.where(deck, u.deep, 0)
    h = np.where(u.und, np.clip(u.clear, 1.5, 14), 14)
    new *= 1 - 0.2 * np.clip((d - 0.5) / (1.5 * h + 1), 0, 1)[..., None]
    f = sm(cv2.dilate(M.astype('uint8'), np.ones((3, 3), 'uint8')), 1.1)
    f = np.where(M, np.maximum(f, 0.9), f)[..., None] * (k != WATER)[..., None]
    out = np.clip(im * (1 - f) + new * f, 0, 255).astype('uint8')[inner, inner]
    Image.fromarray(out).save(now + '.new', format='JPEG', quality=86)
    os.replace(now + '.new', now)
    return key, float((deck & (k != WATER))[inner, inner].sum()) * MPX ** 2, float(s[inner, inner].sum()) * MPX ** 2, own, time.time() - t


def reach(u, x0, z0, n):
    """Where the decks' shadows can lie: moved to the north by up to one and a quarter of their height (the sun stood 40 to 55 degrees up)."""
    out = np.zeros((n, n), 'uint8')
    for d in u.near:
        g = L.under.G.at(d.P)
        for j in range(0, len(d.P) - 1):
            h = float(np.clip((d.H[j] + d.H[j + 1]) / 2 - (g[j] + g[j + 1]) / 2, 0, 18))
            if h < 0.8:
                continue
            q = np.array([d.L[j], d.L[j + 1], d.R[j + 1], d.R[j]])
            r = 1.25 * h + 1
            hull = np.concatenate([q] + [q + r * np.array([math.sin(a), -math.cos(a)]) for a in (-1.0, -0.5, 0, 0.5, 1.0)])
            c = np.round(((hull - (x0, z0)) / MPX - 0.5)).astype('int32')
            if (c.max(0) < 0).any() or (c.min(0) >= n).any():
                continue
            cv2.fillConvexPoly(out, cv2.convexHull(c), 1)
    return out > 0


def paint(sq):
    global L, GRAIN, MEAN, DONE
    t = time.time()
    L = land.Land()
    sq = sq or L.under.squares()
    print(len(sq), 'squares with a bridge; read in', round(time.time() - t), 's', flush=True)
    with mp.get_context('fork').Pool(1) as pool:            # (in a process of its own: what reads the photo does not live through a fork)
        GRAIN, MEAN = pool.apply(grains, ([(4, 0), (7, 1), (9, 4), (6, -2), (3, -5), (10, 2), (1, 5), (-3, 3), (5, 7), (8, -4), (12, 3), (2, 2)],))
    f = C.work('underdecks.txt')
    DONE = set(open(f).read().split()) if os.path.exists(f) else set()
    done, area, dark = [], 0, 0
    if len(sq) > 100:                                      # (all of them: with those that had a bridge the last time)
        sq = sorted({*sq, *(tuple(map(int, k.split('_'))) for k in DONE)})
    with mp.get_context('fork').Pool(min(int(os.environ.get('JOBS', 2)), len(sq))) as pool:
        for k, a, b, own, s in pool.imap_unordered(tile, sq):
            if a or b:
                done.append(f'{k[0]}_{k[1]}')
            area, dark = area + a, dark + b
            if len(sq) < 30 or len(done) % 20 == 0:
                print(k, '%d m2 under decks, %d m2 of shadow%s, %.1f s' % (a, b, ' (from its copy: another tool had changed it)' if own else '', s), len(done), flush=True)
    if TO == os.path.join(C.OUT, 'ortho'):
        open(f, 'w').write('\n'.join(sorted(DONE | set(done))) + '\n')
    print('%d tiles, %.1f ha under decks, %.1f ha of shadow, %d s' % (len(done), area / 1e4, dark / 1e4, time.time() - t))


# ---- what stands where a bridge is

# (metres a prop of bm `lamps` stands high: src/world/props.js; a sign on its post 2.9)
TALL = {0: 8.3, 1: 8.5, 2: 3.5, 3: 1.0, 4: 0.9, 5: 1.0, 6: 1.2, 8: 1.0, 9: 4.2, 41: 6.1, 43: 10.2, 45: 6.0, 57: 10.2, 58: 3.9, 59: 3.9, 60: 9.0, 64: 9.0, 65: 9.0, 66: 9.2, 68: 7.4, 69: 4.0, 70: 3.4, 71: 2.6, 72: 2.2, 73: 2.9, 74: 1.0, 75: 2.2, 76: 2.2}
BY = 4.3                                                    # (metres beside a bridge where src/world/riga/river.js leaves the map's trees out: 4.5 m in eight directions)
LAMPS = {0, 41, 43, 57, 60, 65, 66}


class Site:
    """The bridges and the lower streets, asked point by point."""

    def __init__(self):
        import pickle
        self.U = under.Under()
        self.spans = [d for d in self.U.decks if not d.wall]
        self.tree = shapely.STRtree([d.g for d in self.spans])
        S_ = [s for s in pickle.load(open(C.work('street.pkl'), 'rb')) if s['role'] in ('drive', 'lot')]
        self.road = [land.ok(s['g']) for s in S_]
        self.rtree = shapely.STRtree(self.road)
        # (what is a street's lane, not a yard's: the net's middle lines)
        v = json.load(open(os.path.join(C.OUT, 'vectors.json')))
        self.lanes = [shapely.LineString(r['pts']) for r in v['roads'] if len(r['pts']) > 1 and not r.get('e')]
        self.lw = np.array([r['w'] for r in v['roads'] if len(r['pts']) > 1 and not r.get('e')], float)
        self.ltree = shapely.STRtree(self.lanes)
        self.tops = [shapely.LineString(r['pts']) for r in v['roads'] if len(r['pts']) > 1 and r.get('e') and r['w'] >= 4.5]    # (their carriageways, not their footways)
        self.ttree = shapely.STRtree(self.tops)

    def deck(self, x, z):
        """The lowest bridge over a point: (its height, the ground's, the deck, metres in from its edge) or None."""
        return self.U.over(x, z)

    def lane(self, x, z, r=0.4):
        """Whether a point is on a lower street's carriageway, r m in from its edge."""
        p = shapely.Point(x, z)
        if not len(self.rtree.query(p, predicate='within')):
            return False
        i = self.ltree.query(p, predicate='dwithin', distance=9)
        return any(self.lanes[k].distance(p) < self.lw[k] / 2 - r for k in i)


def check(most=12):
    t, W = time.time(), Site()
    out = {}

    def say(what, x, z, why, d=None):
        out.setdefault(what, []).append((round(float(x), 1), round(float(z), 1), why, (d.name if d else '')))

    def post(what, x, z, high, solid=True, up=False):
        """Something on the ground (or, where the deck is less than 1.5 m up, on the deck: src/world/data.js topAt). up: one that belongs on the bridge."""
        q = W.deck(x, z)
        if q is None:
            return
        top, g, d, e = q
        c = top - g
        n[what] = n.get(what, 0) + 1
        if up:
            if solid and W.ttree.query(shapely.Point(x, z), predicate='dwithin', distance=1.0).size:
                say(what + ' on a bridge\'s roadway', x, z, f'{c:.1f} m up', d)
            return
        if c <= 1.5:
            if solid and W.ttree.query(shapely.Point(x, z), predicate='dwithin', distance=1.0).size:
                say(what + ' on a bridge\'s roadway', x, z, f'{c:.1f} m up', d)
            return
        if high > c - under.SLAB:
            say(what + ' reaches into a deck', x, z, f'{high:.1f} m high, {c - under.SLAB:.1f} m free, {e:.1f} m in', d)
        if solid and W.lane(x, z):
            say(what + ' on the road below', x, z, f'{e:.1f} m in', d)
    n = {}
    sq = [f'{a}_{b}' for a, b in W.U.squares(True)]
    for k in sq:
        f = f'{C.OUT}/bm/{k}.json'
        L = json.load(open(f)).get('lamps') or [] if os.path.exists(f) else []
        for i in range(0, len(L), 5):
            v, x, z = int(L[i]), L[i + 1], L[i + 2]
            if v == 66 and L[i + 4]:                         # (a lamp on a wires' pole that stands on the bridge)
                post('a lamp on a bridge\'s pole', x, z, 2, True, True)
                continue
            post('a lamp or mast' if v in LAMPS else 'a hung lamp' if v == 68 else 'a sign' if 10 <= v < 41 else 'a small thing of the street', x, z, TALL.get(v, 2.9), v != 68)
    J = lambda f: json.load(open(os.path.join(C.OUT, f)))
    s = J('signs.json')
    for L in s['sectors'].values():
        for i in range(0, len(L), s['stride']):
            post('a shop\'s sign', L[i + 1], L[i + 3], L[i + 2] - float(W.U.G.at((L[i + 1], L[i + 3]))[0]) + L[i + 6] / 2, False)
    for q in J('busstops.json')['stops']:
        post('a bus shelter', q[0], q[1], 2.7)
    for q in J('fuel.json')['st']:
        post('a petrol station\'s price post', q['p'][0], q['p'][1], 7)
    for x, z, a, h in J('wires.json')['l']:
        post('a lamp\'s wire', x / 10, z / 10, 7.3, False)
    R = J('rails.json')
    y0 = lambda x, z: float(W.U.G.at((x, z))[0])
    for x, z, y, *_ in R['p']:
        q = W.deck(x / 10, z / 10)
        post('a wires\' pole', x / 10, z / 10, y / 100 - y0(x / 10, z / 10), True, bool(q) and y / 100 - q[0] > 4.8)
    for q in R['m']:
        u = W.deck(q[0] / 10, q[1] / 10)
        post('a railway mast', q[0] / 10, q[1] / 10, 8.0, True, bool(u) and abs(q[3] / 100 - u[0]) < abs(q[3] / 100 - u[1]))
    # (a wire goes through a slab where it hangs between its underside and its top)
    # (the railway's: the one over the rails, the one it hangs from, which sags; lower where rails.py says so under a bridge)
    def over_rail(w, f, hung):
        if len(w) > 6:
            return 0.17 + (w[6] + (w[7] - w[6]) * f if hung else w[8] + (w[9] - w[8]) * f) / 100
        return 0.17 + 7.05 - min(1.15, (w[3] ** 2 + w[4] ** 2) / 100 / 3000) * 4 * f * (1 - f) if hung else 5.77
    for name, key, hung in (('the trams\' wire', 's', None), ('the trolleybuses\' wire', 'u', None), ('the railway\'s wire', 'c', False), ('the wire the railway\'s hangs from', 'c', True)):
        for w in R[key]:
            x, z, y, dx, dz, dy = w[:6]
            for f in np.linspace(0.02, 0.98, max(3, int(np.hypot(dx, dz) / 20))):
                px, pz, py = (x + dx * f) / 10, (z + dz * f) / 10, (y + dy * f) / 100 + (0 if hung is None else over_rail(w, f, hung))
                q = W.deck(px, pz)
                if q and q[0] - under.SLAB - 0.05 < py < q[0] + 0.05 and q[0] - q[1] > 2:
                    say(name + ' through a deck', px, pz, f'{py - q[1]:.1f} m over the ground, the slab from {q[0] - q[1] - under.SLAB:.1f}', q[2])
                    break
    P = J('platforms.json')
    for x, z, y, *_ in P['w']:
        q = W.deck(x / 10, z / 10)
        if q and q[0] - q[1] > 1.5 and y / 100 + 3.9 > q[0] - under.SLAB and y / 100 < q[0] - 1:
            say('a carriage reaches into a deck', x / 10, z / 10, f'{y / 100 + 3.9 - q[1]:.1f} m high, {q[0] - q[1] - under.SLAB:.1f} free', q[2])
    for x, z, y, a, k, *_ in P['o']:
        post('a thing on a platform', x / 10, z / 10, (0.9, 2.4, 3.2, 5.0)[k] + y / 100 - y0(x / 10, z / 10), False)
    here = os.path.join(C.ROOT, 'src', 'world', 'riga')
    for x, z, a in json.load(open(f'{here}/streetcars.json')):
        post('a parked car', x, z, 1.6)
    if os.path.exists(f'{here}/meets.json'):
        for k, L in json.load(open(f'{here}/meets.json')).items():
            for q in L if isinstance(L, list) else L.get('cars', []):
                if isinstance(q, list) and len(q) > 2:
                    x, z = [v for v in q if isinstance(v, (int, float))][:2]
                    post(f'a car of {k}', x, z, 1.6)
    # ---- fences, hedges, shrubs, beds
    names = {0: 'a fence', 7: 'a hedge'}
    import green
    for k in sq:
        f = f'{C.OUT}/green/{k}.bin'
        if not os.path.exists(f):
            continue
        a, b = map(int, k.split('_'))
        X, Z = C.G0 + a * C.S, C.G0 + b * C.S
        d = gzip.open(f).read()
        nf, nb, nd, _ = struct.unpack_from('<4H', d, 0)
        o = 8 + green.W * green.W
        for _ in range(nf):
            kind, v, m, hh = struct.unpack_from('<4B', d, o)
            p = np.frombuffer(d, '<u2', m * 2, o + 4).reshape(-1, 2) / 100.0 + (X, Z)
            o += 4 + 4 * m
            for x, z in (p[:-1] + p[1:]) / 2:
                post('a hedge' if kind == green.HEDGE else 'a guard rail' if kind == green.RAIL else 'a fence', x, z, hh / 50)
        for _ in range(nb):
            x, z, q, hh = struct.unpack_from('<2H2B', d, o)
            o += 6
            u = W.deck(X + x / 100, Z + z / 100)
            if u and u[0] - u[1] > 1.5:
                n['a shrub'] = n.get('a shrub', 0) + 1
                say('a shrub in the shade of a deck' if u[3] > 1.6 + 0.4 * (u[0] - u[1]) else 'a shrub at a deck\'s edge', X + x / 100, Z + z / 100, f'{hh / 50:.1f} m high, {u[3]:.1f} m in', u[2])
    # ---- what is painted on the ground: a bar or a carriageway that no street below has
    import pickle
    lots = [land.ok(s['g']) for s in pickle.load(open(C.work('street.pkl'), 'rb')) if s['role'] == 'lot']      # (a car park under a bridge is OpenStreetMap's: no fault)
    feet = shapely.union_all([g for g, _ in W.U.feet(0.5, 2.2)])
    tails, tops, lots = shapely.STRtree(W.U.tails()), shapely.STRtree(W.U.bare()), shapely.STRtree(lots)
    for k in sq:
        f = f'{C.OUT}/bm/{k}.json'
        if not os.path.exists(f):
            continue
        a, b = map(int, k.split('_'))
        X, Z = C.G0 + a * C.S, C.G0 + b * C.S
        bm = json.load(open(f))
        D = [land.ok(shapely.Polygon(np.array(r, float).reshape(-1, 2) / 10 + (X, Z))) for r in bm.get('drive') or [] if len(r) > 5]
        T = shapely.STRtree(D)
        M = np.array(bm.get('marks') or [], float).reshape(-1, 5) / 100
        for x, z in np.c_[(M[:, 0] + M[:, 2]) / 2 + X, (M[:, 1] + M[:, 3]) / 2 + Z]:
            q = W.deck(x, z)
            if q and q[0] - q[1] > 1.5:
                n['a painted bar'] = n.get('a painted bar', 0) + 1
                if not W.lane(x, z, -1.5):
                    say('a bar painted where no street is', x, z, f'{q[3]:.1f} m in', q[2])
        for g in tails.geometries[tails.query(C.box(a, b), predicate='intersects')]:
            on = shapely.Polygon()
            for i in T.query(g, predicate='intersects'):              # (rings and their holes: even and odd)
                on = shapely.symmetric_difference(on, shapely.intersection(D[i], g))
            if on.area > 2:                                           # (less what bake.py's foot() lays under a deck's very end)
                on = shapely.difference(on, feet)
            if on.area > 2:
                say('the bridge\'s own tarmac on the ground under its end', g.centroid.x, g.centroid.y, f'{on.area:.0f} of {g.area:.0f} m2')
        for g in tops.geometries[tops.query(C.box(a, b), predicate='intersects')]:          # (strips of street below where there is none)
            on = shapely.Polygon()
            for i in T.query(g, predicate='intersects'):
                on = shapely.symmetric_difference(on, shapely.intersection(D[i], g))
            if on.area > 40:
                on = shapely.difference(on, shapely.union_all(lots.geometries[lots.query(g, predicate='intersects')]).buffer(1))
            if on.area > 40:
                q = on.representative_point()
                say('the bridge\'s own tarmac on the ground where no street is', q.x, q.y, f'{on.area:.0f} m2')
    # ---- the map's trees (src/world/riga/river.js leaves out those whose stem stands under a deck)
    for k in sq:
        d = gzip.open(f'{C.OUT}/sec/{k}.kvs').read()
        hn, sn, nd, nv, nt = struct.unpack('<5I', d[4:24])
        T = np.frombuffer(d, '<f4', nt * 6, 32 + hn * hn * 2 + sn * sn + nd * nd + nv * 15).reshape(-1, 6)
        pt = shapely.points(T[:, [0, 2]])
        for i, j in zip(*W.tree.query(pt, predicate='dwithin', distance=BY)):
            n['a tree (left out in the game)'] = n.get('a tree (left out in the game)', 0) + 1
        i, j = W.tree.query(pt, predicate='dwithin', distance=6)
        for a, b in zip(i, j):
            e = W.spans[b].g.distance(pt[a])
            h, c = T[a, 3], T[a, 4] / 2
            if e <= BY or e > c - 1.6:
                continue
            g = W.spans[b]
            m = int(np.argmin(np.hypot(*(g.P - T[a][[0, 2]]).T)))
            c_ = g.H[m] - T[a, 1]
            if c_ > 1.5 and h > c_ - 0.7 and h * 0.3 < c_ + 2:
                say('a crown through a deck', T[a, 0], T[a, 2], f'{h:.0f} m high, its crown {c - e:.1f} m in over the edge, the deck {c_:.1f} m up', g)
    for h, d in inside():
        c = h['g'].centroid
        if walls(h)[3].any() and not json.load(open(os.path.join(C.OUT, 'walls.json'))).get('extra'):
            say('a house in a bridge', c.x, c.y, h['kind'], d)
    print('things where a bridge is:', dict(sorted(n.items())))
    for k in sorted(out):
        L = out[k]
        print(f'\n{len(L)} x {k}')
        for q in L[:most]:
            print('   ', *q)
    json.dump(out, open(C.work('underdecks.json'), 'w'), ensure_ascii=False)
    print('\n%d s' % (time.time() - t))


def inside():
    """The houses that stand wholly within the end of a bridge and higher than its slab (the pumping stations in Akmens tilts' two ends): (house, bridge)."""
    import pickle
    U, H = under.Under(), pickle.load(open(C.work('houses.pkl'), 'rb'))
    T, out = shapely.STRtree([h['g'] for h in H]), {}
    for d in U.decks:
        for i in [] if d.wall else T.query(d.g, predicate='intersects'):
            h = H[i]
            a = shapely.intersection(h['g'], d.g)
            if a.area > 0.95 * h['g'].area and (o := U.over(a.centroid.x, a.centroid.y)) and float(h['y']) + float(h['h']) > o[0] - under.SLAB:
                out[i] = h, d
    return list(out.values())


def walls(h):
    """A house's square, the base of each corner of the walls there, and which of them are this house's (none, where clear.py took it out)."""
    c = h['g'].centroid
    sx, sz = math.floor((c.x - C.G0) / C.S), math.floor((c.y - C.G0) / C.S)
    z = gzip.open(f'{C.OUT}/sec/{sx}_{sz}.kvs').read()
    hn, sn, nd, nv, nt = struct.unpack('<5I', z[4:24])
    o = 32 + hn * hn * 2 + sn * sn + nd * nd
    p = np.frombuffer(z, '<i2', nv * 3, o).reshape(-1, 3)
    base = np.frombuffer(z, '<i2', nv, o + nv * 13)
    return sx, sz, base, shapely.contains_xy(h['g'].buffer(0.4), p[:, 0] / 20 + C.G0 + sx * C.S, p[:, 2] / 20 + C.G0 + sz * C.S)


def houses():
    """Those are not drawn (walls.json: the way a house gives way to one made in Blender; src/world/riga/river.js frees the ground of the same two)."""
    f = os.path.join(C.OUT, 'walls.json')
    w = json.load(open(f))
    w['sectors'], w['extra'] = {}, {}
    for h, d in inside():
        c = h['g'].centroid
        sx, sz, base, m = walls(h)
        if not m.any():
            print('not in its square any more (clear.py):', h['at'])
            continue
        b, n = np.unique(base[m], return_counts=True)
        L = w['sectors'].setdefault(f'{sx}_{sz}', [])
        w['extra'].setdefault(f'{sx}_{sz}', {})[str(len(L) // 4)] = {'hide': 1}
        L += [int(b[n.argmax()]), round(c.x * 10), round(c.y * 10), 0xb8b2a8]
        r = np.asarray(shapely.minimum_rotated_rectangle(h['g']).exterior.coords)
        print(h['kind'], d.name, (round(c.x, 1), round(c.y, 1)), 'base', dict(zip(b.tolist(), n.tolist())), 'sides', np.hypot(*(r[1] - r[0])).round(1), np.hypot(*(r[2] - r[1])).round(1), 'yaw', round(math.degrees(math.atan2(*(r[1] - r[0])[::-1])), 1))
    json.dump(w, open(f, 'w'), separators=(',', ':'))


WALL = [(1081.1, 2343.4)]                                   # (piers that stay a wall: the painted one under Salu tilts, blender/cars_patilts.py)


def once(P):
    """Each point of a street once (the cuts' own points came again with every run of roads())."""
    P = [p for i, p in enumerate(P) if i == 0 or math.dist(p[:2], P[i - 1][:2]) > 0.05] if len(P) > 2 else P
    return P


def whole(roads):
    """The streets as they were before roads() cut their ends off (its pieces stand beside the rest of the street in the list): the bridges may end elsewhere now."""
    out, was = [], False
    for r in roads:
        end = bool(r.get('end'))
        q = {k: a for k, a in r.items() if not (end and k in ('e', 'end'))}
        p = out[-1] if out else None
        if (end or was) and p and {**p, 'pts': 0} == {**q, 'pts': 0} and p['pts'][-1] == q['pts'][0]:
            out[-1] = {**p, 'pts': p['pts'] + q['pts'][1:]}
        else:
            out.append(q)
        was = end
    for q in out:
        q['pts'] = once(q['pts'])
    return out


def roads():
    """The last metres of a street under the end of its own bridge belong to the bridge (vectors.json: a piece of its own with e 1), so that nothing of it is painted below."""
    f = os.path.join(C.OUT, 'vectors.json')
    v = json.load(open(f))
    U = under.Under()
    U.roads = v['roads'] = whole(v['roads'])
    U.tails()
    f = sys.argv[2] if len(sys.argv) > 2 else f              # (another place to write it, to look at)
    cut = {}
    for (p, way), (l, _) in zip(U.of, U.lines):
        if way:                                            # (0: a piece made by an earlier run)
            cut.setdefault(json.dumps(p), []).append((way, l.length))
    out = []
    for r in v['roads']:
        c = None if r.get('e') else cut.get(json.dumps(r['pts']))
        if not c:
            out.append(r)
            continue
        g = shapely.LineString(r['pts'])
        ends = [(w, s) for w, s in c if not isinstance(w, tuple)]
        a, b = max([s for w, s in ends if w > 0], default=0), g.length - max([s for w, s in ends if w < 0], default=0)
        parts = [(0, a, 1), (b, g.length, 1)]
        for lo, hi in sorted(w for w, _ in c if isinstance(w, tuple)):               # (a bridge somewhere along the street's way)
            parts.append((a, lo, 0))
            parts.append((max(a, lo), hi, 1))
            a = max(a, hi)
        parts.append((a, b, 0))
        for lo, hi, up in sorted(parts):
            if hi - lo > 0.3:
                q = {**r, 'pts': once([[round(x, 1), round(z, 1)] for x, z in shapely.ops.substring(g, lo, hi).coords])}
                out.append({**q, 'e': 1, 'end': 1} if up else q)
    print(sum(map(len, cut.values())), 'ends of streets given to their bridges,', len(U.lines), 'in all')
    v['roads'] = list({json.dumps(q, sort_keys=True): q for q in out}.values())          # (each once: a piece of 5 m by Akmens tilts came again with every run, 16 times by 25 Dec 2026)
    # a pier on dry land is a row of columns with heads (street photographs of Slavu, Deglava and Zemgale's bridges), not a wall across: how many, its third figure
    wet = shapely.STRtree([land.ok(shapely.Polygon(p['outer'], p.get('holes') or p.get('inner') or [])) for w in v['water'] for p in w['polys'] if len(p['outer']) > 2])
    plan = os.path.join(C.ROOT, 'src', 'world', 'riga', 'plan.json')
    own = [shapely.Point(q[:2]) for t in json.load(open(plan)).values() for q in t.get('decks', [])]      # (a landmark's: its recipe has made what holds it)
    rows = 0
    for d in v['decks']:
        mine = len(d['pts']) > 1 and any(shapely.dwithin(shapely.LineString([q[:2] for q in d['pts']]), q, 1.5) for q in own)
        for p in [] if d.get('wall') or d.get('tube') or mine else d.get('pr') or []:
            k = min(range(len(d['pts'])), key=lambda i: math.dist(d['pts'][i][:2], p[:2]))
            a = 0.8 * (d['ws'][k] if d.get('ws') else d['hw'])
            p[2:] = [] if any(math.dist(p[:2], q) < 8 for q in WALL) or len(wet.query(shapely.Point(p[:2]), predicate='dwithin', distance=1)) else [1 if a < 1.5 else max(2, round(2 * a / 4.2) + 1)]
            rows += len(p) > 2
    print(rows, 'piers are rows of columns')
    json.dump(v, open(f + '.new', 'w'), ensure_ascii=False, separators=(',', ':'))
    os.replace(f + '.new', f)


if __name__ == '__main__':
    a = [tuple(int(v) for v in k.split('_')) for k in sys.argv[2:] if '_' in k and '/' not in k]
    what = sys.argv[1] if len(sys.argv) > 1 else ''
    if what == 'photo':
        paint(a)
    elif what == 'check':
        check(int(sys.argv[2]) if len(sys.argv) > 2 else 12)
    elif what == 'roads':
        roads()
    elif what == 'houses':
        houses()
    elif what == 'squares':
        print(' '.join(f'{x}_{z}' for x, z in under.Under().squares()))
    else:
        sys.exit(__doc__)
