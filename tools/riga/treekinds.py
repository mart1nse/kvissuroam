"""Which tree each of the scan's trees is, and which of them are none: a square's list from bake.py put right.

    import treekinds; K = treekinds.Kinds(); T = K.better(sx, sz, T)         (in bake.py's square(), T: x, z, height, crown, 16 + kind)
    python3 -I tools/riga/treekinds.py DIR sx_sz ...                     (looks at squares that are baked: before, after, drawn on the infrared photo)

A place and a height are the scan's own and stay. What goes: what is not green in the infrared photo (a pole, a wire, a car, an awning, a statue), what stands in
a tram's or a train's track, and the low tops a hedge has (green.py plants the hedge). What the kinds go by, the first that knows:
  1. somebody's word: OpenStreetMap's trees and the city's list of old ones, within 2.5 m;
  2. a row is of one kind: a row the map has drawn, else the trees along a street, by what is known of that street, else mostly limes, as Riga plants them;
  3. needles: darker than leaves in the infrared and bluer in the photo (`leaves` below); in a wood a stand is judged together;
  4. where it stands: a park's old limes, maples, oaks, elms and ashes; the birches, limes and maples between the blocks of flats; a garden's fruit trees,
     birches and thujas; a wood's birches among its pines, alder and willow by the water. Neighbours are alike more often than not.
"""
import collections
import math
import os
import pickle
import sys

import cv2
import numpy as np
import shapely
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import land as A  # noqa: E402
import photo  # noqa: E402

LIME, BIRCH, OAK, ASPEN, SPRUCE, PINE, MAPLE, ROWAN, ELM, ASH = 0, 1, 2, 3, 4, 5, 7, 8, 9, 10
GENUS = {'Tilia': 0, 'Betula': 1, 'Quercus': 2, 'Fagus': 2, 'Juglans': 2, 'Carpinus': 2, 'Populus': 3, 'Picea': 4, 'Thuja': 4, 'Abies': 4, 'Pseudotsuga': 4, 'Juniperus': 4, 'Taxus': 4, 'Pinus': 5, 'Larix': 5, 'Acer': 7, 'Aesculus': 7, 'Castanea': 7, 'Platanus': 7,
         'Sorbus': 8, 'Malus': 8, 'Prunus': 8, 'Pyrus': 8, 'Crataegus': 8, 'Syringa': 8, 'Ulmus': 9, 'Alnus': 9, 'Salix': 9, 'Fraxinus': 10}
LATV = {'liepa': 0, 'bērz': 1, 'ozol': 2, 'dižskābard': 2, 'skābard': 2, 'riekst': 2, 'papel': 3, 'apse': 3, 'egle': 4, 'tūja': 4, 'duglāz': 4, 'balteg': 4, 'paeglis': 4, 'priede': 5, 'lapeg': 5, 'kļava': 7, 'kastaņ': 7, 'pīlādz': 8, 'ābel': 8,
        'ķirs': 8, 'bumbier': 8, 'goba': 9, 'vīksn': 9, 'alksn': 9, 'osis': 10, 'vītol': 9}
STREET = ((0.58, LIME), (0.73, MAPLE), (0.82, ASH), (0.89, OAK), (0.95, BIRCH), (1.01, ELM))
PARK = ((0.30, LIME), (0.51, MAPLE), (0.65, OAK), (0.77, ELM), (0.88, ASH), (0.96, BIRCH), (1.01, ASPEN))
BLOCKS = ((0.27, BIRCH), (0.50, LIME), (0.72, MAPLE), (0.82, ASH), (0.90, ASPEN), (0.95, OAK), (1.01, ELM))
GARDEN = ((0.30, BIRCH), (0.46, MAPLE), (0.60, OAK), (0.74, LIME), (0.88, ASH), (1.01, ELM))
WOOD = ((0.52, BIRCH), (0.66, ASPEN), (0.76, OAK), (0.88, MAPLE), (0.96, ELM), (1.01, LIME))
SHORE = ((0.44, ELM), (0.70, ASPEN), (0.92, BIRCH), (1.01, ASH))


def hash01(*k):
    n = 2166136261
    for v in k:
        n = ((n ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
    n ^= n >> 15
    n = (n * 2246822519) & 0xffffffff
    n ^= n >> 13
    return n / 4294967296


def text(s):
    n = 0
    for c in s:
        n = (n * 131 + ord(c)) & 0xffffffff
    return n


def pick(table, u):
    return next(k for m, k in table if u < m)


def patch(x, z, m, seed):
    """A number that is the same for trees of one clump of some m metres, clumps of odd shapes."""
    i, j = math.floor(x / m), math.floor(z / m)
    best, u = 1e9, 0.0
    for a in range(i - 1, i + 2):
        for b in range(j - 1, j + 2):
            d = (x / m - a - hash01(a, b, seed)) ** 2 + (z / m - b - hash01(a, b, seed + 1)) ** 2
            if d < best:
                best, u = d, hash01(a, b, seed + 2)
    return u


class Kinds:
    def __init__(self, land=None):
        W = os.path.join(C.SRC, 'work')
        L = land or None
        ar, d = (L.areas, L.osm) if L else A.areas()
        self.word(d)
        # rows of trees, and the streets with their names
        self.rows = [shapely.LineString(p) for p, t, _ in d['w'] if t.get('natural') == 'tree_row' and len(p) > 1]
        tags = [t for p, t, _ in d['w'] if t.get('natural') == 'tree_row' and len(p) > 1]
        self.rowk = [self.genus(t) if self.genus(t) >= 0 else SPRUCE if t.get('leaf_type') == 'needleleaved' else -1 for t in tags]
        self.rowt = shapely.STRtree(self.rows)
        links = [r for r in pickle.load(open(f'{W}/links.pkl', 'rb')) if not r['foot'] and r['lvl'] == 0 and r['cls'] <= 6]
        self.road = [shapely.LineString(r['pts'][:, :2]) for r in links]
        self.name = [r['name'] or f'w{r["id"]}' for r in links]
        self.half = np.array([r['w'] / 2 for r in links])
        self.roadt = shapely.STRtree(self.road)
        self.near_streets()
        self.hedge = [shapely.LineString(p) for p, t, _ in d['w'] if t.get('barrier') == 'hedge' and len(p) > 1]
        self.hedget = shapely.STRtree(self.hedge)
        self.rail = [shapely.LineString(p) for p, t, _ in d['w'] if t.get('railway') in ('tram', 'rail', 'light_rail') and len(p) > 1 and t.get('tunnel') != 'yes']
        self.railt = shapely.STRtree(self.rail)
        pick_ = {'wood': 1, 'park': 2, 'graves': 2, 'plots': 3, 'golf': 2}
        ar = [a for a in ar if a.k in pick_]
        ar.sort(key=lambda a: (a.k != 'wood', -a.a))
        self.area, self.areak = [a.g for a in ar], np.array([pick_[a.k] for a in ar] + [0])
        self.areat = shapely.STRtree(self.area)
        H = pickle.load(open(f'{W}/houses.pkl', 'rb'))
        c = np.array([h['g'].centroid.coords[0] for h in H])
        a = np.array([h['g'].area for h in H])
        self.small, self.big = cKDTree(c[(a > 45) & (a < 320)]), cKDTree(c[a > 600])

    @staticmethod
    def genus(t):
        g = (t.get('genus') or (t.get('species') or t.get('taxon') or '').split(' ')[0]).strip()
        return GENUS.get(g, -1)

    def word(self, d):
        T = [(x, z, self.genus(t) if self.genus(t) >= 0 else -2 if t.get('leaf_type') == 'needleleaved' else -3 if t.get('leaf_type') == 'broadleaved' else -1) for x, z, t in d['n'] if t.get('natural') == 'tree']
        import pyogrio
        _, _, g, c = pyogrio.raw.read(os.path.join(C.SRC, 'small', 'rigas_dizkoku_datubaze.gpkg'), columns=['suga'])
        for q, s in zip(C.to_game(shapely.from_wkb(g)), c[0]):
            k = next((v for w, v in LATV.items() if w in (s or '').lower()), -1)
            T.append((q.centroid.x, q.centroid.y, k))
        self.said = np.array(T, float)
        self.saidt = cKDTree(self.said[:, :2])

    def near_streets(self):
        """What is known of the trees along each street."""
        self.along = collections.defaultdict(collections.Counter)
        k = self.said[:, 2] >= 0
        p = shapely.points(self.said[k, :2])
        i, j = self.roadt.query_nearest(p, max_distance=14, all_matches=False)
        for a, b in zip(i, j):
            self.along[self.name[b]][int(self.said[k, 2][a])] += 1
        self.of = {}

    def street(self, name):
        if name not in self.of:
            c = self.along.get(name)
            if c and sum(c.values()) >= 3 and c.most_common(1)[0][1] >= 0.5 * sum(c.values()):
                self.of[name] = c.most_common(1)[0][0]
            else:
                self.of[name] = pick(STREET, hash01(text(name), 7))
        return self.of[name]

    def leaves(self, T, x0, z0, n):
        """For each tree out of both photos and the scan: how much it looks like needles (over 0: the lit half of a pine's or a spruce's crown is dark in
        the infrared, blue in its green and dark; both woods and city parks told apart by it in 16 squares of the city), how much of its crown is green,
        how many metres its crown covers, how much of it lies in a house's shade."""
        cir, rgb = photo.crop('cir', x0, z0, x0 + n, z0 + n, 2 * n).astype('float32'), photo.crop('rgb', x0, z0, x0 + n, z0 + n, 2 * n).astype('float32')
        top = cv2.resize(A.canopy(x0, z0, n), (2 * n, 2 * n), interpolation=cv2.INTER_NEAREST)
        nd = cv2.blur((cir[..., 0] - cir[..., 1]) / (cir[..., 0] + cir[..., 1] + 8), (3, 3))
        lum = rgb.mean(2)
        dark = rgb.max(2) < 46
        out = np.zeros((len(T), 5))
        for i, (x, z, h, w) in enumerate(T[:, :4]):
            c, r, k = int((x - x0) * 2), int((z - z0) * 2), int(np.clip(w * 0.85, 2, 9))
            s = np.s_[max(r - k, 0):r + k + 1, max(c - k, 0):c + k + 1]
            m = top[s] > max(0.4 * h, 1.6)
            if m.sum() < 5:
                m = np.ones(m.shape, bool)
            else:
                out[i, 2] = m.sum() / 4
            l = lum[s][m]
            hi = l >= np.percentile(l, 60)
            g, b, v, y = (q[s][m][hi].mean() for q in (rgb[..., 1], rgb[..., 2], cir[..., 0], lum))
            out[i, 0] = ((143 - v) / 10 + np.clip((b / max(g, 1) - 0.96) / 0.035, -2.5, 1.5) + np.clip((88 - y) / 8, -2.5, 1.2)) / 3
            out[i, 1] = (nd[s][m] > 0.09).mean()
            out[i, 3] = dark[s][m].mean()
            out[i, 4] = v
        return out

    def better(self, sx, sz, T):
        if not len(T):
            return T
        x0, z0, n = C.G0 + sx * C.S - 8, C.G0 + sz * C.S - 8, C.S + 16
        P = shapely.points(T[:, :2])
        F = self.leaves(T, x0, z0, n)
        d, j = self.saidt.query(T[:, :2], distance_upper_bound=2.5)
        j = np.where(np.isfinite(d), j, 0)
        said = np.where(np.isfinite(d), self.said[j, 2], -9)
        known = np.isfinite(d)
        h = T[:, 2]
        # ---- what is no tree
        rail, hedge = self.to(self.railt, P, 4.0), self.to(self.hedget, P, 3.0)
        keep = known | (F[:, 1] > 0.3) & (F[:, 2] >= 2.0)
        keep &= known | ~((F[:, 3] > 0.6) & (F[:, 4] < 62) & (h < 12))                             # (in a house's shade, and dark in the infrared even there)
        keep &= rail > 1.7
        keep &= ~((hedge < 1.6) & (h < 3.6))
        T, F, P, said, h = T[keep], F[keep], P[keep], said[keep], h[keep]
        m = len(T)
        if not m:
            return T
        # ---- where it stands
        at = np.zeros(m, int)
        i, j = self.areat.query(P, predicate='intersects')
        for a, b in zip(i, j):
            at[a] = self.areak[b] if at[a] != 1 else 1                             # (a wood in a park is a wood)
        ts, tb = self.small.query(T[:, :2])[0], self.big.query(T[:, :2])[0]
        tree = cKDTree(T[:, :2])
        closed = cv2.blur((A.canopy(x0, z0, n) > 2.2).astype('float32'), (27, 27))[np.clip((T[:, 1] - z0).astype(int), 0, n - 1), np.clip((T[:, 0] - x0).astype(int), 0, n - 1)]      # (how much of the ground round it lies under crowns)
        i, j = self.roadt.query_nearest(P, max_distance=16, all_matches=False)
        road, off = np.full(m, -1), np.full(m, 99.0)
        road[i] = j
        off[i] = shapely.distance(P[i], np.array(self.road, object)[j]) - self.half[j]
        i, j = self.rowt.query_nearest(P, max_distance=3.6, all_matches=False)
        row = np.full(m, -1)
        row[i] = j
        wood = (at == 1) & (closed > 0.42) | (at == 0) & (closed > 0.8)
        shore = self.shore(T)
        # ---- needles
        s = F[:, 0].clip(-2.2, 1.6)
        nb = tree.query_ball_point(T[:, :2], 17.0)
        stand = np.array([s[q].mean() for q in nb])
        line = self.lines(T, tree, wood, at == 2)
        for q in np.unique(line[line >= 0]):
            on = line == q
            s[on] = s[on].mean()
        s = np.where(wood, 0.62 * s + 0.6 * stand, s - np.select([row >= 0, off < 6], [3.0, 1.3], 0.5))
        s = np.where(((F[:, 3] > 0.45) | (F[:, 4] < 92)) & ~wood, -9, s)                      # (in a house's shade: too dark to tell)
        # ---- the kinds
        k = np.zeros(m, int)
        for a in range(m):
            x, z = T[a, :2]
            if said[a] >= 0:
                k[a] = said[a]
                continue
            need = said[a] == -2 or s[a] > 0 and said[a] != -3
            q = text(self.name[road[a]]) if road[a] >= 0 else 0
            if row[a] >= 0 and self.rowk[row[a]] >= 0:
                k[a] = self.rowk[row[a]]
            elif row[a] >= 0 and said[a] != -2:
                k[a] = self.street(self.name[road[a]]) if road[a] >= 0 and off[a] < 9 else pick(STREET, hash01(row[a], 3))
            elif need:
                if wood[a]:
                    # (a spruce stands under the pines, or by itself as tall as they; a pine keeps its head in the light)
                    tall = np.median(h[nb[a]])
                    k[a] = SPRUCE if h[a] < 0.62 * tall or patch(x, z, 30, 11) < 0.1 else PINE
                else:
                    k[a] = SPRUCE if h[a] < 6.5 or T[a, 3] < 0.27 * h[a] or patch(x, z, 16, 5) < 0.45 else PINE
            elif line[a] >= 0 and off[a] > 9:
                b = line[a]
                k[a] = ROWAN if np.median(h[line == b]) < 5.5 and hash01(b, 23) < 0.5 else pick(STREET, hash01(T[b, 0] * 10, T[b, 1] * 10))
            elif (line[a] >= 0 or off[a] < 5.5) and not wood[a] and at[a] in (0, 2) and (line[a] >= 0 or ts[a] > 9):
                k[a] = self.street(self.name[road[a]])
                if h[a] < 5.5 and hash01(q, 21) < 0.4:
                    k[a] = ROWAN
            elif wood[a]:
                u = patch(x, z, 22, 31)
                k[a] = pick(SHORE if shore[a] < 25 else WOOD, u if hash01(x * 10, z * 10) < 0.72 else hash01(z * 10, x * 10))
                if h[a] < 7 and hash01(x * 9, z * 9) < 0.35:
                    k[a] = ROWAN
            else:
                own = hash01(x * 10, z * 10) < 0.45
                town = at[a] == 2
                house = ts[a] < 24 and not town and tb[a] > 22
                if (house or at[a] == 3) and h[a] < 6.8 and hash01(x * 7, z * 7) < 0.7:
                    k[a] = ROWAN
                elif not house and h[a] < 5.6 and hash01(x * 7, z * 7) < 0.4:
                    k[a] = ROWAN
                elif shore[a] < 14 and not town:
                    k[a] = pick(SHORE, hash01(x * 5, z * 5) if own else patch(x, z, 18, 41))
                else:
                    t = PARK if town else GARDEN if house or at[a] == 3 else BLOCKS
                    k[a] = pick(t, hash01(x * 5, z * 5) if own else patch(x, z, 16, 51))
        T = T.copy()
        T[:, 4] = 16 + k
        # a kind's own shape: a crown the scan has cut short under its neighbours is not thinner than its kind grows
        wide = np.array([0.62, 0.45, 0.68, 0.38, 0.34, 0.42, 0.6, 0.64, 0.62, 0.6, 0.56])[k] * h
        T[:, 3] = np.clip(T[:, 3], np.where(wood, 0.5, 0.6) * wide, 1.4 * wide)
        return T

    @staticmethod
    def to(tree, P, far):
        """How far each point stands from the nearest line, far + 1 where none is near."""
        i, j = tree.query(P, predicate='dwithin', distance=far)
        out = np.full(len(P), far + 1)
        np.minimum.at(out, i, shapely.distance(P[i], tree.geometries[j]))
        return out

    @staticmethod
    def lines(T, tree, wood, park):
        """Trees that stand in a line of four and more, 3 to 15 m apart, of about a size: the number of each one's line (-1: in none).
        In a park, where three trees in a line are chance, everything round such a tree must lie along the line too."""
        up = list(range(len(T)))

        def top(a):
            while up[a] != a:
                up[a] = up[up[a]]
                a = up[a]
            return a
        near = tree.query_ball_point(T[:, :2], 15.0)
        for a in range(len(T)):
            if wood[a]:
                continue
            v = [(b, *(T[b, :2] - T[a, :2])) for b in near[a] if b != a and not wood[b] and 0.55 < T[b, 2] / T[a, 2] < 1.8]
            best = None
            for b, dx, dz in v:
                l = math.hypot(dx, dz)
                if l < 2.5:
                    continue
                for c, ex, ez in v:
                    # (one on the other side of this one, in line with it within some 9 degrees, about as far)
                    m = math.hypot(ex, ez)
                    if c > b and m > 2.5 and dx * ex + dz * ez < -0.987 * l * m and 0.5 < l / m < 2.0 and (best is None or l + m < best[0]):
                        best = (l + m, b, c)
            if best and park[a] and len(v) > 2:
                q = np.array([p[1:] for p in v])
                e = np.linalg.eigvalsh(q.T @ q)
                if e[0] > 0.05 * e[1]:
                    best = None
            if best:
                up[top(best[1])] = top(a)
                up[top(best[2])] = top(a)
        r = np.array([top(a) for a in range(len(T))])
        n = np.bincount(r, minlength=len(T))
        return np.where(n[r] >= 4, r, -1)

    def shore(self, T):
        if not hasattr(self, 'wet'):
            net = pickle.load(open(os.path.join(C.SRC, 'work', 'net.pkl'), 'rb'))
            e = [shapely.boundary(g) for g in [net['sea']] + [g for _, g in net['ponds']]]
            e = [p for g in e for p in shapely.get_parts(g)]
            pts = np.concatenate([shapely.get_coordinates(shapely.segmentize(p, 8.0)) for p in e if p.length > 60])
            self.wet = cKDTree(pts)
        return self.wet.query(T[:, :2], distance_upper_bound=60)[0]


NAMES = {0: ('lime', (80, 255, 80)), 1: ('birch', (255, 255, 255)), 2: ('oak', (0, 120, 255)), 3: ('aspen', (255, 255, 0)), 4: ('spruce', (255, 0, 0)), 5: ('pine', (255, 0, 200)), 7: ('maple', (0, 255, 255)), 8: ('rowan', (120, 120, 255)),
         9: ('elm', (0, 160, 160)), 10: ('ash', (180, 120, 60))}


def baked(sx, sz):
    """A baked square's trees: x, z, height, crown, 16 + kind."""
    import gzip
    import struct
    b = gzip.decompress(open(f'{C.OUT}/sec/{sx}_{sz}.kvs', 'rb').read())
    nh, S, nd, _, nt, _, _ = struct.unpack_from('<7I', b, 4)
    o = 32 + nh * nh * 2 + S * S + nd * nd
    r = np.frombuffer(b[o:], '<f4', nt * 6).reshape(-1, 6)
    return np.c_[r[:, 0], r[:, 2], r[:, 3], r[:, 4], r[:, 5]].astype(float)


def draw(im, T, x0, z0, k):
    for x, z, h, w, d in T:
        cv2.circle(im, (int((x - x0) * k * 16), int((z - z0) * k * 16)), max(int(w / 2 * k * 16), 16), NAMES[int(d) - 16][1], 1, cv2.LINE_AA, 4)
    y = 4
    for n, (a, c) in NAMES.items():
        y += 18
        cv2.putText(im, f'{a} {int((T[:, 4] == 16 + n).sum())}', (6, y), 0, 0.55, c, 1, cv2.LINE_AA)
    return im


if __name__ == '__main__':
    K = Kinds()
    for s in sys.argv[2:]:
        sx, sz = map(int, s.split('_'))
        x0, z0 = C.G0 + sx * C.S, C.G0 + sz * C.S
        a = baked(sx, sz)
        b = K.better(sx, sz, a)
        cir = photo.crop('cir', x0, z0, x0 + C.S, z0 + C.S, 1600)[..., ::-1]
        cv2.imwrite(os.path.join(sys.argv[1], f'trees_{s}.jpg'), np.concatenate([draw(cir.copy(), a, x0, z0, 2.5), draw(cir.copy(), b, x0, z0, 2.5)], 1), [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(s, len(a), 'trees,', len(a) - len(b), 'of them none;', {NAMES[k][0]: int((b[:, 4] == 16 + k).sum()) for k in NAMES})
