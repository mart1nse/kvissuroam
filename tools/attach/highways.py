"""An attached town's highways as wide as they are and with their own paint: the edge lines, the middle line, turning lanes, hatching.

The national map's width of a highway counts its gravel shoulders and its bus bays (11 to 16 m where a car has two lanes and 8 to 9 m of
tarmac), and the game paints every road from 11.5 m on as four lanes (23 Dec 2026, Martin: "btw the highway coming into rõngu and through
rõngu is two wide not four wide - check the pics comparison"). So the road is looked at on the Land Board's newest air photo, straightened
along its middle line, where the painted lines are plain to see; what is read there goes into `<town>-highways.json`, in metres along the
road (s) and across it (r, to the left of the way it is listed in under 0), and from there into the squares' own files (sv/): the tarmac as
wide as it is, a gravel shoulder beside it, every line as a stroke of the square's `marks`, `nomark` on the road itself.

  look   python3 highways.py <town> look OUT [every]    each highway straightened (OUT/<n>.jpg, columns of 100 m) with the edge lines found
         on it (cyan), and the list with those lines in it if the town has none yet: then the wide places are read off the pictures by hand
  write  python3 highways.py <town> write [dry]          the squares' files, and their 1 m grid of what a wheel stands on

A road in the list: `pts` its middle line on the map (kept: the squares lose it), `edge` [s, left line, right line], `mid` [from, to, kind]
(town: 3 m and 3 m, open: 3 and 9, small: 1 and 3, warn: 9 and 3, solid, none; a fourth figure: where across), `tar` [s, left, right] the tarmac where it is
wider than its lines (a turning lane, a bus bay), `short` ranges whose edge lines are short dashes, `gap` [from, to, side] without a line,
`part` [s, label, colour] what the map says of a stretch (the name the HUD shows), `city` 1 the city's own road on the way there, `street`
ranges with kerbs, `flat` [from, to, side] where the flight's kerbs are none (a verge, a hedge), `paint` the rest: ["line", [[s, r], ...]], ["dash", [[s, r], ...], on, off], ["hatch", [[s, left, right], ...], step, lean],
["zebra", from, to, left, right], ["arrow", s, r, way, kind], ["stop", s, left, right], ["free", [[x, z], ...], on, off, width] by the map's own metres (round an island; 0, 0 whole).
"""
import glob
import gzip
import io
import json
import math
import os
import struct
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TOWN = sys.argv[1]
os.environ.setdefault('CITY', json.load(open(f'{HERE}/{TOWN}.json'))['city'])
import town  # noqa: E402

T = town.load(TOWN)
CITY = os.path.join(HERE, '..', '..', 'public', 'data', *([] if T['city'] == 'tartu' else ['tln']))
OWN = os.path.join(HERE, '..', '..', 'public', 'data', TOWN)
LIST = f'{HERE}/{TOWN}-highways.json'
BIG = {'Põhimaantee', 'Tugimaantee', 'Kõrvalmaantee'}
KERBED = {'Tänav', 'Ramp või ühenduste', *BIG}
SHOULDER, PAST = 0.8, 0.5                # gravel beside the tarmac, tarmac past the edge line
OPEN = 700.0                             # (m) the city's roads this near its own stretch keep no painted kerb either: their line would cross its tarmac
LINE = 0.13
S, G0 = town.SECTOR, town.GRID0
AHEAD = 3.0                              # (m) the way along the middle line is taken over this much either side


class Way:
    """A road's middle line, walked by the metre: at(s, r) the place r metres to its side."""

    def __init__(self, pts):
        p = np.array(pts, float)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        self.len = float(d[-1])
        q = np.arange(0, self.len + 0.5, 0.5)
        x, z = np.interp(q, d, p[:, 0]), np.interp(q, d, p[:, 1])
        k = int(AHEAD / 0.5)
        box = np.ones(2 * k + 1) / (2 * k + 1)

        def ease(v):                      # (the ends held where they are)
            w = np.r_[2 * v[0] - v[k:0:-1], v, 2 * v[-1] - v[-2:-k - 2:-1]]
            return np.convolve(w, box, 'valid')
        self.q, self.x, self.z = q, ease(x), ease(z)
        tx, tz = np.gradient(self.x), np.gradient(self.z)
        n = np.hypot(tx, tz) + 1e-9
        self.tx, self.tz = tx / n, tz / n

    def at(self, s, r):
        x, z, tx, tz = (np.interp(s, self.q, v) for v in (self.x, self.z, self.tx, self.tz))
        return x - tz * r, z + tx * r


def squares():
    """The town's squares' own files, by their key: the ones the town added and those it shares with the old map."""
    keys = {tuple(k) for k in T['new']} | {tuple(k) for k in T.get('touched', [])}
    return {k: f'{CITY}/sv/{k[0]}_{k[1]}.json' for k in keys if os.path.exists(f'{CITY}/sv/{k[0]}_{k[1]}.json')}


def chains(roads):
    """Pieces of one name joined end to end; a piece knows its width along the way."""
    P, out = [([tuple(p) for p in r['pts']], [r]) for r in roads], []
    near = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1]) < 0.6
    while P:
        p, who = P.pop(0)
        go = True
        while go:
            go = False
            for i, (q, w) in enumerate(P):
                if near(p[-1], q[0]): p, who = p + q[1:], who + w
                elif near(p[-1], q[-1]): p, who = p + q[::-1][1:], who + w
                elif near(p[0], q[-1]): p, who = q + p[1:], w + who
                elif near(p[0], q[0]): p, who = q[::-1] + p[1:], w + who
                else: continue
                P.pop(i)
                go = True
                break
        out.append((p, who))
    return out


def parts(who):
    """Where along a chain the map's own label or tone changes: [[metres, label, colour], ...]."""
    out, s = [], 0.0
    for r in who:
        if not out or out[-1][1:] != [r.get('label'), r.get('c')]:
            out.append([round(s, 1), r.get('label'), r.get('c')])
        s += sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(r['pts'], r['pts'][1:]))
    return out


# ---- looking
def ask(e, n, size=100.0, px=1000, keep=None):
    f = f'{keep}/{e:.0f}_{n:.0f}.jpg'
    if not os.path.exists(f):
        u = (f'https://kaart.maaamet.ee/wms/fotokaart?layers=EESTIFOTO&service=WMS&version=1.1.1&request=GetMap&styles=&srs=EPSG:3301'
             f'&format=image/jpeg&bbox={e},{n},{e + size},{n + size}&width={px}&height={px}')
        for k in range(6):
            p = subprocess.run(['curl', '-s', '-f', '--max-time', '90', u], capture_output=True)
            if p.returncode == 0 and p.stdout[:2] == b'\xff\xd8':
                open(f, 'wb').write(p.stdout)
                break
            time.sleep(1 + 2 * k)
        else:
            raise SystemExit('no reply: ' + u)
    return np.asarray(Image.open(f).convert('RGB'))


def straightened(way, keep, half=16.0):
    """The photo along a road: 4 rows and 10 columns a metre."""
    s, r = np.arange(0, way.len, 0.25), np.arange(-half, half, 0.1)
    x, z = way.at(s[:, None], r[None, :])
    here = town.is_town(T, x, z)
    e, n = np.where(here, T['E0'], town.E0) + x, np.where(here, T['N0'], town.N0) - z
    ie, jn = np.floor(e / 100).astype(int), np.floor(n / 100).astype(int)
    need = sorted(set(zip(ie.ravel()[::7].tolist(), jn.ravel()[::7].tolist())))
    with ThreadPoolExecutor(8) as ex:
        tiles = list(ex.map(lambda k: ask(k[0] * 100.0, k[1] * 100.0, keep=keep), need))
    im = np.zeros(e.shape + (3,), 'uint8')
    u, v = ((e / 100 - ie) * 1000).astype(int).clip(0, 999), ((1 - (n / 100 - jn)) * 1000).astype(int).clip(0, 999)
    for k, t in zip(need, tiles):
        m = (ie == k[0]) & (jn == k[1])
        im[m] = t[v[m], u[m]]
    return im


def edge_lines(im, lo=2.6, hi=6.5):
    """The two edge lines, looked for 2.6 to 6.5 m out as the brightest thin way along the road: [s, left, right] every 25 m."""
    g = im[..., :].astype('float32').mean(2)
    c = np.cumsum(np.pad(np.pad(g, ((0, 0), (8, 8)), 'edge'), ((0, 0), (1, 0))), 1)
    w = g.shape[1]
    box = lambda a, b: (c[:, 8 + b + 1:8 + b + 1 + w] - c[:, 8 + a:8 + a + w]) / (b - a + 1)
    rd = box(0, 1) - np.maximum(box(-6, -3), box(4, 7))
    n = len(rd) // 8
    rd = rd[:n * 8].reshape(n, 8, -1).mean(1).clip(-10, 25)
    cs = np.cumsum(np.pad(np.pad(rd, ((5, 5), (0, 0)), 'edge'), ((1, 0), (0, 0))), 0)
    rs = (cs[11:] - cs[:-11]) / 11
    R, out = np.arange(w) * 0.1 - w * 0.05, []
    for a, b in ((-hi, -lo), (lo, hi)):
        on = (R >= a) & (R <= b)
        cost, q = -rs[:, on], R[on]
        D, back = cost[0].copy(), []
        for i in range(1, n):
            best, arg = D.copy(), np.arange(len(q))
            for t in (-1, 1):
                k = np.roll(D, t) + 6.0
                k[0 if t > 0 else -1] = 1e9
                m = k < best
                best[m], arg[m] = k[m], (np.arange(len(q)) - t)[m]
            back.append(arg)
            D = best + cost[i]
        j = int(D.argmin())
        way = [j]
        for arg in back[::-1]:
            j = int(arg[j])
            way.append(j)
        out.append(q[np.array(way[::-1])])
    s = np.arange(n) * 2.0
    return [[int(k), *(round(float(np.median(v[max(0, int(k / 2) - 10):int(k / 2) + 11])), 1) for v in out)] for k in range(0, int(s[-1]) + 1, 25)]


def look(out, every=''):
    os.makedirs(f'{out}/tiles', exist_ok=True)
    if os.path.exists(LIST):
        L = json.load(open(LIST))
    else:
        got = {}
        for f in squares().values():
            for r in json.load(open(f)).get('roads', []):
                if r['type'] in BIG:
                    got[(r['name'], tuple(map(tuple, r['pts'][:2])))] = r
        L = []
        for name in sorted({k[0] for k in got}):
            for p, who in chains([r for k, r in got.items() if k[0] == name]):
                L.append({'name': name, 'type': who[0]['type'], 'pts': [[round(a, 1), round(b, 1)] for a, b in p], 'part': parts(who)})
    for i, r in enumerate(L):
        w = Way(r['pts'])
        if w.len < 40:
            continue
        im = straightened(w, f'{out}/tiles')
        found = edge_lines(im)
        r.setdefault('edge', found)
        n = math.ceil(w.len / 100)
        page = Image.new('RGB', (n * 336, 830))
        d = ImageDraw.Draw(page)
        for k in range(n):
            c = im[k * 400:(k + 1) * 400]
            page.paste(Image.fromarray(c).resize((320, len(c) * 2), 1), (k * 336, 24))
            d.text((k * 336 + 4, 2), f'{r["name"]} {k * 100} m', fill=(255, 255, 0))
            for m in range(-16, 17, 2):
                d.line([(k * 336 + (m + 16) * 10, 16), (k * 336 + (m + 16) * 10, 23)], fill=(255, 60, 60) if m == 0 else (0, 255, 0))
            for a, b in zip(r['edge'], r['edge'][1:]):
                for j in (1, 2):
                    if k * 100 <= a[0] < k * 100 + 100 and not every:
                        d.line([(k * 336 + (a[j] + 16) * 10, 24 + (a[0] - k * 100) * 8), (k * 336 + (b[j] + 16) * 10, 24 + (b[0] - k * 100) * 8)], fill=(0, 255, 255))
        page.save(f'{out}/{i}.jpg', quality=85)
        print(i, r['name'], round(w.len), 'm; lines', np.median([e[1] for e in r['edge']]), np.median([e[2] for e in r['edge']]))
    if not os.path.exists(LIST):
        save(L)


def save(L):
    rows = []
    for r in L:
        rows.append('  {' + ',\n   '.join(f'{json.dumps(k)}: {json.dumps(v, ensure_ascii=False, separators=(",", ":"))}' for k, v in r.items()) + '}')
    open(LIST, 'w').write('[\n' + ',\n'.join(rows) + '\n]\n')


# ---- writing
def knots(K, s, j):
    return np.interp(s, [k[0] for k in K], [k[j] for k in K])


def simple(P, tol=0.04):
    """A line with no more points than it needs (tol metres off at most)."""
    P = np.asarray(P, float)
    keep = [0, len(P) - 1]
    stack = [(0, len(P) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        d = P[b] - P[a]
        off = np.abs(d[0] * (P[a + 1:b, 1] - P[a, 1]) - d[1] * (P[a + 1:b, 0] - P[a, 0])) / (np.hypot(*d) + 1e-9)
        k = int(off.argmax())
        if off[k] > tol:
            k += a + 1
            keep.append(k)
            stack += [(a, k), (k, b)]
    return P[sorted(keep)]


def on_road(roads):
    """near(x, z): whether a side road's tarmac reaches there (roads: those the list does not hold)."""
    seg = [(a, b, r['w'] / 2) for r in roads for a, b in zip(r['pts'], r['pts'][1:])]
    if not seg:
        return lambda x, z: False
    A, B, W = np.array([s[0] for s in seg]), np.array([s[1] for s in seg]), np.array([s[2] for s in seg])
    D = B - A
    LL = (D ** 2).sum(1) + 1e-9

    def near(x, z, more=0.0):
        p = np.array([x, z]) - A
        t = np.clip((p * D).sum(1) / LL, 0, 1)
        return bool((np.hypot(*(p - D * t[:, None]).T) < W + more).any())
    return near


def paint(r, w, side):
    """All the strokes of a road, [x1, z1, x2, z2, width]."""
    out = []

    def stroke(s0, r0, s1, r1, wide=LINE):
        a, b = w.at(s0, r0), w.at(s1, r1)
        out.append([float(a[0]), float(a[1]), float(b[0]), float(b[1]), wide])

    def along(K, on=0, off=0, wide=LINE, skip=None):
        """A line over knots [s, r]: whole in pieces of 5 m, or dashes."""
        s0, s1 = K[0][0], min(K[-1][0], w.len)
        s = s0
        while s < s1 - 0.2:
            e = min(s1, s + (on or 5.0))
            m = skip and skip((s + e) / 2)
            if not m:
                stroke(s, knots(K, s, 1), e, knots(K, e, 1), wide)
            s = e + off
        return out

    E, short, gap = r['edge'], r.get('short', []), r.get('gap', [])
    inside = lambda s, L: any(a <= s <= b for a, b, *_ in L)
    for j in (1, 2):
        s = 0.0
        while s < w.len - 0.5:                     # (a metre's dash and a metre's gap where a road joins, whole pieces of 5 m between)
            here = lambda q: knots(E, q, j)
            if any(a <= s <= b and k in ('LR'[j - 1], 'LR') for a, b, k in gap):
                s += 1
                continue
            broken = inside(s, short)
            if not broken:
                broken = any(side(*w.at(s + d, here(s + d) + (0.8 if j == 2 else -0.8))) for d in (0, 2.5, 5))
            if broken:
                stroke(s, here(s), s + 1, here(s + 1))
                s += 3 if inside(s, short) else 2
            else:
                e = min(w.len, s + 5)
                stroke(s, here(s), e, here(e))
                s = e
    KIND = {'town': (3, 3), 'open': (3, 9), 'small': (1, 3), 'warn': (9, 3), 'solid': (0, 0), 'dots': (1, 1)}
    for a, b, kind, *at in r.get('mid') or [[0, w.len, 'open']]:
        if kind == 'none':
            continue
        q = np.arange(a, b + 5, 5.0).clip(a, b)
        along([[s, at[0] if at else (knots(E, s, 1) + knots(E, s, 2)) / 2] for s in q], *KIND[kind])
    for p in r.get('paint', []):
        if p[0] == 'line':
            along(p[1])
        elif p[0] == 'dash':
            along(p[1], p[2], p[3])
        elif p[0] == 'hatch':                      # its two sides, and bars across, `lean` metres along the road from side to side
            K, step, lean = p[1], p[2], p[3]
            along([[k[0], k[1]] for k in K])
            along([[k[0], k[2]] for k in K])
            for s in np.arange(K[0][0] + abs(lean) / 2 + 0.5, K[-1][0] - abs(lean) / 2 - 0.3, step):
                a, b = knots(K, s - lean / 2, 1), knots(K, s + lean / 2, 2)
                if b - a > 0.5:
                    stroke(s - lean / 2, a, s + lean / 2, b, 0.4 if b - a > 1.4 else 0.3)
        elif p[0] == 'zebra':
            _, s0, s1, a, b = p
            for q in np.arange(a + 0.25, b, 1.0):
                stroke(s0, q, s1, q, 0.5)
        elif p[0] == 'free':
            _, K, on, off, wide = p
            for _ in range(2 if K[0] == K[-1] else 0):          # (round an island: its corners cut)
                K = [[a[i] + (b[i] - a[i]) * f for i in (0, 1)] for a, b in zip(K, K[1:]) for f in (0.25, 0.75)]
                K.append(K[0])
            for (ax, az), (bx, bz) in zip(K, K[1:]):
                long = math.hypot(bx - ax, bz - az)
                for q in np.arange(0, long - 0.05, (on or 5.0) + off):
                    u, v = q / long, min(1, (q + (on or 5.0)) / long)
                    out.append([float(ax + (bx - ax) * u), float(az + (bz - az) * u), float(ax + (bx - ax) * v), float(az + (bz - az) * v), wide])
        elif p[0] == 'stop':
            stroke(p[1], p[2], p[1], p[3], 0.4)
        elif p[0] == 'arrow':                      # 5 m, its head to where `way` (1 with s, -1 against it) goes; kind: on, left, right, merge
            _, s, q, way, kind = p
            t = {'on': 0, 'left': -1, 'right': 1, 'merge': -0.6}[kind] * way
            stroke(s - 2.5 * way, q + (0.7 * way if kind == 'merge' else 0), s + (1.2 if kind == 'on' else 0.9) * way, q, 0.18)
            if kind == 'on':
                for d in (-0.42, 0.42):
                    stroke(s + 1.0 * way, q + d, s + 2.5 * way, q, 0.26)
                stroke(s + 1.1 * way, q, s + 2.3 * way, q, 0.3)
            else:
                stroke(s + 0.9 * way, q, s + 1.3 * way, q + 0.75 * t, 0.22)
                for d in (0.55, -0.55):
                    stroke(s + (1.3 + d) * way, q + 0.6 * t, s + 1.75 * way, q + 1.25 * t, 0.24)
    return out


def write(dry=False):
    L, files = json.load(open(LIST)), squares()
    sq = {k: json.load(open(f)) for k, f in files.items()}
    mine = {r['name'] for r in L if not r.get('city')}
    other = {}
    for v in sq.values():
        for q in v.get('roads', []):
            if not (q['name'] in mine and q['type'] in BIG) and not q.get('hw') and q['type'] not in ('Rada', 'Kergliiklustee') and q.get('e', 0) == 0:
                other[(q['name'], *q['pts'][0], *q['pts'][-1])] = q
        v['roads'] = [q for q in v.get('roads', []) if not (q.get('hw') or (q['name'] in mine and q['type'] in BIG))]
        v['areas'] = [a for a in v.get('areas', []) if not a.get('hw')]
        v.pop('marks', None)
        for q in v['roads']:                                  # (a street the map has wide enough for a middle line, where the photo shows none)
            if q['type'] == 'Tänav' and q['w'] >= 6.4:
                q['nomark'] = 1
            q.pop('noKerb', 0)
            if q['type'] in KERBED and q['w'] >= 4.5:         # (its kerbs are measured, stones of their own where there is one: none is painted, or its line runs over the tarmac where a street joins)
                q['noKerb'] = 1
    whole = json.load(open(f'{CITY}/vectors.json'))
    along = [r for r in L if r.get('city')]                   # the city's own stretch of the highway, before the join
    own = [q for q in whole['roads'] if q['type'] in BIG and any(q['name'] == r['name'] and on_line(q['pts'], r['pts']) for r in along)]
    beside = [q for q in whole['roads'] if q not in own and q['type'] not in ('Rada', 'Kergliiklustee') and q.get('e', 0) == 0
              and any(near_line(q['pts'], r['pts']) for r in along)]
    roads, areas, marks, ours = [], [], [], []
    for i, r in enumerate(L):
        w = r['way'] = Way(r['pts'])
        if w.len < 5:
            continue
        E = r['edge']
        near = on_road((beside if r.get('city') else list(other.values())) + [{'w': 8.0, 'pts': q['pts']} for q in L if q is not r])
        # the tarmac: its lines and half a metre more; pieces of one width, the wide places' own outlines over them
        lay = np.arange(0, w.len + 1.9, 2.0).clip(0, w.len)
        half = (knots(E, lay, 2) - knots(E, lay, 1)) / 2 + PAST
        mid = (knots(E, lay, 2) + knots(E, lay, 1)) / 2
        street = np.array([any(a0 <= s <= b0 for a0, b0 in r.get('street', [])) for s in lay])
        part = np.array([max([k for k, q in enumerate(r['part']) if q[0] <= s + 0.01], default=0) for s in lay])
        a = 0
        for b in range(1, len(lay) + 1):
            if b < len(lay) and abs(half[b] - np.median(half[a:b + 1])) < 0.22 and street[b] == street[a] and part[b] == part[a]:
                continue
            e = min(b, len(lay) - 1)
            if e > a:
                P = simple(np.stack(w.at(lay[a:e + 1], mid[a:e + 1]), 1))
                _, label, colour = r['part'][part[a]]
                q = {'name': r['name'], 'type': r['type'], 'w': round(float(np.median(half[a:e + 1])) * 2, 1), 'pts': [[round(float(x), 1), round(float(z), 1)] for x, z in P],
                     'nomark': 1, 'noKerb': 1, 'hw': 1, 'id': 900000 + 1000 * i + a}
                if colour:
                    q['c'] = colour
                if label:
                    q['label'] = label
                if not street[a]:                             # (out of town the tarmac ends in gravel)
                    roads.append({'name': '', 'type': 'Rada', 'w': round(q['w'] + 2 * SHOULDER, 1), 's': 2, 'pts': q['pts'], 'hw': 1, 'verge': 1, 'id': q['id'] + 500000})
                (ours if r.get('city') else roads).append(q)
            a = e
        for run in r.get('tar', []):
            s = np.unique(np.r_[np.arange(run[0][0], run[-1][0], 4.0), [k[0] for k in run]])
            A, B = np.stack(w.at(s, knots(run, s, 1)), 1), np.stack(w.at(s, knots(run, s, 2)), 1)
            ring = np.r_[simple(A), simple(B)[::-1]]
            areas.append({'t': 0, 'outer': [[round(float(x), 1), round(float(z), 1)] for x, z in np.r_[ring, ring[:1]]], 'hw': 1})
        marks += paint(r, w, near)
    # the city's own squares on the way get such a file too, in the town's folder: only a page with the town asks for it
    at = lambda v: math.floor((v - G0) / S)
    ground = lambda k: any(os.path.exists(f'{d}/sec/{k[0]}_{k[1]}.kvs') for d in (OWN, CITY))      # (a highway goes on past the map's last square: nothing there)
    for k in sorted(k for k in {(at((q[0] + q[2]) / 2), at((q[1] + q[3]) / 2)) for q in marks} - set(sq) if ground(k)):
        sq[k], files[k] = {'roads': [], 'areas': []}, f'{OWN}/sv/{k[0]}_{k[1]}.json'
    def over(pts, k, m=12.0):
        x0, z0 = G0 + k[0] * S, G0 + k[1] * S
        x, z = [p[0] for p in pts], [p[1] for p in pts]
        return max(x) > x0 - m and min(x) < x0 + S + m and max(z) > z0 - m and min(z) < z0 + S + m
    size = 0
    for k, v in sq.items():
        v['roads'] += [q for q in roads if over(q['pts'], k)]
        v['areas'] += [q for q in areas if over(q['outer'], k)]
        m = [round(c, 2) for q in marks if (at((q[0] + q[2]) / 2), at((q[1] + q[3]) / 2)) == k for c in (*q[:4], 0, q[4])]
        if m:
            v['marks'] = m
        t = json.dumps(v, separators=(',', ':'), ensure_ascii=False)
        size += len(t)
        if not dry:
            os.makedirs(os.path.dirname(files[k]), exist_ok=True)
            open(files[k], 'w').write(t)
    n = grid([r for r in L if not r.get('city')], sq, dry)
    gone = verges(L, sq, dry)
    shut = closed(dry)
    if not dry:
        put(f'{OWN}/meta.json', lambda m: m['sector'].update(
            sv=sorted(set(m['sector']['sv']) | {f'{a}_{b}' for a, b in sq}), ownsv=sorted(set(m['sector'].get('ownsv', [])) | {f'{k[0]}_{k[1]}' for k, f in files.items() if f.startswith(OWN)})))
        X, Z = zip(*[p for r in along for p in r['pts']]) if along else ((), ())
        put(f'{OWN}/vectors.json', lambda v: v.update(roads=ours, instead=[[q['name'], q['w'], *q['pts'][0], *q['pts'][-1]] for q in own],
                                                      open=[round(v) for v in (min(X) - OPEN, min(Z) - OPEN, max(X) + OPEN, max(Z) + OPEN)] if along else []))
        put(f'{OWN}/svmap.json', lambda v: big_map(L, v))
    print(len(roads) + len(ours), 'pieces of road,', len(own), 'of the city\'s own gone,', len(areas), 'wide places,', len(marks), 'strokes;', n, 'cells of 1 m from tarmac to gravel or grass;', round(gone), 'm of kerb gone,', shut, 'gaps between kerbs closed;',
          size // 1024, 'KB of squares')


def put(f, change):
    v = json.load(open(f))
    change(v)
    json.dump(v, open(f, 'w'), separators=(',', ':'), ensure_ascii=False)


def off_line(p, line):
    P = np.array(line, float)
    A, D = P[:-1], np.diff(P, axis=0)
    t = np.clip(((np.array(p) - A) * D).sum(1) / ((D ** 2).sum(1) + 1e-9), 0, 1)
    return float(np.hypot(*(np.array(p) - A - D * t[:, None]).T).min())


def on_line(pts, line):
    return all(off_line(p, line) < 0.8 for p in pts)


def near_line(pts, line):
    return any(off_line(p, line) < 25 for p in pts)


def grid(L, sq, dry):
    """The 1 m grid of what a wheel stands on: tarmac no further than it is painted, the shoulder gravel."""
    meta = json.load(open(f'{CITY}/meta.json'))
    HN, SN = meta['height']['n'], meta['surface']['n']
    PAVED, GRAVEL, GRASS = 1, 2, 0
    n = 0
    streets = [q for v in sq.values() for q in v['roads'] if not q.get('hw') and q.get('s') not in (2, 3)]
    for k in sq:
        f = next((d for d in (f'{OWN}/sec/{k[0]}_{k[1]}.kvs', f'{CITY}/sec/{k[0]}_{k[1]}.kvs') if os.path.exists(d)), '')
        x0, z0 = G0 + k[0] * S, G0 + k[1] * S
        near = [r for r in L if any(x0 - 20 < p[0] < x0 + S + 20 and z0 - 20 < p[1] < z0 + S + 20 for p in np.stack(Way(r['pts']).at(np.arange(0, Way(r['pts']).len, 20.0), 0), 1))]
        if not near or not f:
            continue
        b = bytearray(gzip.decompress(open(f, 'rb').read()))
        o = 32 + HN * HN * 2
        g = np.frombuffer(bytes(b[o:o + SN * SN]), 'u1').reshape(SN, SN).copy()
        cell = S / SN
        X, Z = np.meshgrid(x0 + (np.arange(SN) + 0.5) * cell, z0 + (np.arange(SN) + 0.5) * cell)
        # (drawn as pictures: what was the old road's reach, what is tarmac now, what is shoulder)
        def drawn(shapes):
            im = Image.new('L', (SN * 2, SN * 2))
            d = ImageDraw.Draw(im)
            for P in shapes:
                d.polygon([((x - x0) / cell * 2, (z - z0) / cell * 2) for x, z in P], fill=255)
            return np.asarray(im.resize((SN, SN), Image.BOX)) > 127
        def ribbon(r, more, j=0):
            w = Way(r['pts'])
            s = np.arange(0, w.len + 1.9, 2.0).clip(0, w.len)
            A = np.stack(w.at(s, knots(r['edge'], s, 1) - more), 1)
            B = np.stack(w.at(s, knots(r['edge'], s, 2) + more), 1)
            return [np.r_[A[i:i + 2], B[i:i + 2][::-1]] for i in range(len(s) - 1)]
        def flat(pts, h):
            return [np.array([[a[0] - u[1] * h, a[1] + u[0] * h], [b[0] - u[1] * h, b[1] + u[0] * h], [b[0] + u[1] * h, b[1] - u[0] * h], [a[0] + u[1] * h, a[1] - u[0] * h]])
                    for a, b in zip(pts, pts[1:]) for l in [math.hypot(b[0] - a[0], b[1] - a[1])] if l > 0.05 for u in [((b[0] - a[0]) / l, (b[1] - a[1]) / l)]]
        tar = drawn([p for r in near for p in ribbon(r, PAST)] + [np.array(a['outer']) for a in sq[k]['areas']]
                    + [p for q in streets for p in flat(q['pts'], q['w'] / 2 + 0.3)])
        rim = drawn([p for r in near for p in ribbon(r, PAST + SHOULDER + 0.2)])
        reach = drawn([p for r in near for p in ribbon(r, 4.0)])
        was = (g == PAVED) & reach & ~tar
        street = drawn([p for r in near for a, b in r.get('street', []) for w in [Way(r['pts'])]
                        for p in flat(np.stack(w.at(np.arange(a, min(b, w.len), 4.0), 0), 1).tolist(), 12.0)])
        was &= ~street                                      # (a street's pavements stay hard)
        g[was & rim], g[was & ~rim], g[tar & (g != 4)] = GRAVEL, GRASS, PAVED
        g[rim & ~tar & (g == GRASS) & ~street] = GRAVEL
        n += int(was.sum())
        if not dry:
            b[o:o + SN * SN] = g.tobytes()
            open(f, 'wb').write(gzip.compress(bytes(b), 9, mtime=0))
    return n


def verges(L, sq, dry):
    """Kerbs the flight saw where the photo has a verge, a ditch's rim or a hedge (`flat` in the list) taken out of the measured ones (tools/tartu/walks.py)."""
    gone = 0.0
    line, dot = '<iiHBBBBBB', np.dtype([('d', '<i2', 2), ('r', 'u1', 4)])
    for k in sq:
        f = f'{CITY}/{"town" if T["city"] == "tallinn" else "tartu"}/walks/{k[0]}_{k[1]}.bin'
        if not os.path.exists(f):
            continue
        b = gzip.decompress(open(f, 'rb').read())
        o, out, cut = 8, [], 0.0
        for _ in range(struct.unpack_from('<I', b, 4)[0]):
            x, z, m, *head = struct.unpack_from(line, b, o)
            q = np.frombuffer(b, dot, m, o + 16)
            o += 16 + 8 * m
            P = np.cumsum(q['d'].astype(int), axis=0) + (x, z)
            off = np.zeros(m, bool)
            for r in L:
                for s0, s1, *side in r.get('flat', []):
                    w = r['way']
                    t = np.arange(s0, min(s1, w.len) + 0.5, 1.0)
                    X, Z = w.at(t, 0)
                    D = P[:, None] / 100 - np.stack([X, Z], 1)[None]
                    i = np.hypot(D[..., 0], D[..., 1]).argmin(1)
                    A = np.stack(w.at(t[i], 1.0), 1) - np.stack([X[i], Z[i]], 1)
                    d = P / 100 - np.stack([X[i], Z[i]], 1)
                    a, c = (d * A).sum(1), np.abs(d[:, 0] * A[:, 1] - d[:, 1] * A[:, 0])
                    off |= (np.abs(a) < 13) & (c < 1.5) & ((a < 0) == (side[0] == 'L') if side else True)
            if off.any():
                at = np.flatnonzero(np.diff(np.r_[False, ~off, False].astype(int)))
                run = [(a, c) for a, c in zip(at[::2], at[1::2]) if c - a > 2]
                cut += np.hypot(*np.diff(P, axis=0).T).sum() / 100 - sum(np.hypot(*np.diff(P[a:c], axis=0).T).sum() / 100 for a, c in run)
            else:
                run = [(0, m)]
            for a, c in run:
                piece = q[a:c].copy()
                piece['d'][0] = 0
                if a:
                    piece['r'][0, 1] = piece['r'][0, 3] = 0       # (a kerb begins and ends at the ground)
                if c < m:
                    piece['r'][-1, 1] = piece['r'][-1, 3] = 0
                out.append(struct.pack(line, *P[a], c - a, *head) + piece.tobytes())
        gone += cut
        if not dry and not out:                               # (a square with none left has no file)
            os.remove(f)
            put(os.path.join(os.path.dirname(f), 'list.json'), lambda v: v.remove(f'{k[0]}_{k[1]}'))
        elif cut and not dry:
            open(f, 'wb').write(gzip.compress(struct.pack('<4sI', b'TWK1', len(out)) + b''.join(out), 9, mtime=0))
    return gone


def closed(dry):
    """The metre walks.py leaves open where one kind of kerb line goes over into the next (a walk along the stone, then a strip of grass) closed: in a town's
    street the road's own width hides it, by a highway as wide as its paint the verge's grass came through it onto the tarmac."""
    line, dot, all_ = '<iiHBBBBBB', np.dtype([('d', '<i2', 2), ('r', 'u1', 4)]), []
    for k in T['new']:
        f = f'{CITY}/{"town" if T["city"] == "tallinn" else "tartu"}/walks/{k[0]}_{k[1]}.bin'
        if os.path.exists(f):
            b, o = gzip.decompress(open(f, 'rb').read()), 8
            for _ in range(struct.unpack_from('<I', b, 4)[0]):
                x, z, m, *head = struct.unpack_from(line, b, o)
                q = np.frombuffer(b, dot, m, o + 16)
                o += 16 + 8 * m
                all_.append([f, np.cumsum(q['d'].astype(int), axis=0) + (x, z), head, q['r'].copy()])
    way = lambda v: v / max(1e-6, np.hypot(*v))
    ends, starts = [(l[1][-1], way(l[1][-1] - l[1][-2])) for l in all_], [(l[1][0], way(l[1][1] - l[1][0])) for l in all_]
    pairs = [(i, j) for i, (a, u) in enumerate(ends) for j, (c, v) in enumerate(starts) if 30 < np.hypot(*(c - a)) < 130 and u @ v > 0.8 and way(c - a) @ u > 0.8]
    for j in {j for _, j in pairs}:
        all_[j][3][0, [1, 3]] = all_[j][3][1, [1, 3]]
    for i, j in {i: j for i, j in pairs}.items():
        l, to = all_[i], starts[j][0]
        l[3][-1, [1, 3]] = l[3][-2, [1, 3]]
        l[1], l[3] = np.vstack([l[1], to]), np.vstack([l[3], l[3][-1:]])
    if pairs and not dry:
        for f in {l[0] for l in all_}:
            out = []
            for _, P, head, r in (l for l in all_ if l[0] == f):
                q = np.zeros(len(P), dot)
                q['d'][1:], q['r'] = np.diff(P, axis=0), r
                out.append(struct.pack(line, *map(int, P[0]), len(P), *head) + q.tobytes())
            open(f, 'wb').write(gzip.compress(struct.pack('<4sI', b'TWK1', len(out)) + b''.join(out), 9, mtime=0))
    return len({tuple(ends[i][0]) for i, _ in pairs})


def big_map(L, v):
    """The big map's own list of the town's roads (svmap.json): the highways' width there."""
    wide = {r['name']: round(float(np.median([e[2] - e[1] for e in r['edge']])) + 2 * PAST, 1) for r in L if not r.get('city')}
    for r in v['roads']:
        if r['name'] in wide and r['type'] in BIG:
            r['w'] = wide[r['name']]


if __name__ == '__main__':
    if sys.argv[2] == 'look':
        look(sys.argv[3], *sys.argv[4:5])
    else:
        write(len(sys.argv) > 3)
