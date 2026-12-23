#!/usr/bin/env python3
"""Hämeenlinna's newer houses as street photographs show them, cut out onto numbered sheets to be looked at by eye
(23 Dec 2026, Martin, of Tartu's new houses: "same approach could be done for other cities as well? Check if you have
mapillary or land board photos or just photo search and do your best?").

  CITY=hameenlinna AREA=<the city's outline in EPSG:3067> python3 tools/realism/list_images.py <images.jsonl>    # 25 minutes
  DRY=1 python3 tools/fin/houses.py 4                                        # writes houses-info.json, changes nothing
  python3 tools/fin/fronts.py <images.jsonl> <folder> [first year] [last year]                       # 1990 and later

-> <folder>/sheet-NN.jpg, and index.json: what each number is (its place, its year and its facade in the building register).
What the eye read goes into tools/fin/looks.txt, which houses.py builds by. The photographs (c) Mapillary contributors, CC BY-SA,
stay in the scratch folder: only what a house is made of and its colours are kept.
"""
import json
import math
import os
import pickle
import sys
import urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

os.environ['CITY'] = 'hameenlinna'
import numpy as np                                # noqa: E402
from PIL import Image, ImageDraw                  # noqa: E402
from scipy.spatial import cKDTree                 # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'realism')]
import world                                      # noqa: E402
import colours as C                               # noqa: E402
import houses as H                                # noqa: E402

COLS, ROWS, XW, XH = 5, 4, 330, 230
G = {}


def every():
    """every house with its walls, as colours.py wants them; those between the years with their register's record"""
    y0, y1 = (int(v) for v in (sys.argv[3:5] + ['1990', '2100'][len(sys.argv[3:5]):]))
    info = json.load(open(os.path.join(H.SRC, 'houses-info.json')))
    at = cKDTree([(q['x'], q['z']) for q in info])
    reg = json.load(open(os.path.join(H.SRC, 'ryhti', 'pts.json')))
    rt = cKDTree([q[:2] for q in reg])
    heights = {}
    for sx, sz, _ in world.META['sector']['list']:
        if os.path.exists(os.path.join(world.DATA, 'sec', f'{sx}_{sz}.kvs')):
            heights[(sx, sz)] = world.read_sector(sx, sz)[0]
    ground = C.Ground(heights)
    out = []
    for g, lk in H.footprints():
        c = g.centroid
        d, i = at.query([c.x, c.y])
        if d > 0.3:
            continue
        ring = H.orient(np.array(g.exterior.coords)[:-1])
        gs = [v for v in (ground(x, z) for x, z in ring) if v is not None]
        if not gs:
            continue
        base = float(np.percentile(gs, 50))
        W = []
        for a, b in zip(ring, np.roll(ring, -1, 0)):
            L = math.hypot(*(b - a))
            if L > 0.3:
                W.append((a[0], a[1], b[0], b[1], -(b[1] - a[1]) / L, (b[0] - a[0]) / L, info[i]['eav'] + 0.5))
        q = [reg[j] for j in rt.query_ball_point([c.x, c.y], math.sqrt(g.area) + 12) if g.buffer(1.5).contains(H.Point(reg[j][0], reg[j][1]))]
        q = max(q, key=lambda q: q[6] or 0) if q else None
        mine = q and q[2] in ('Pientalo', 'Kerrostalo') and y0 <= (q[3] or 0) <= y1 and g.area > 45
        out.append(dict(x0=g.bounds[0], z0=g.bounds[1], x1=g.bounds[2], z1=g.bounds[3], base=base, walls=np.array(W), reg=q, area=g.area, c=(c.x, c.y), info=info[i], quiet=not mine))
    return out, heights


def picks(part):
    k, n = part
    B, heights, im = G['B'], G['heights'], G['im']
    order = np.argsort([b['x0'] for b in B])
    mine = [int(i) for i in order[len(B) * k // n:len(B) * (k + 1) // n]]
    x0, x1 = min(B[i]['x0'] for i in mine) - 60, max(B[i]['x1'] for i in mine) + 60
    me = set(mine)
    near = mine + [i for i in range(len(B)) if i not in me and B[i]['x1'] > x0 and B[i]['x0'] < x1]
    idx = np.flatnonzero((im['x'] > x0) & (im['x'] < x1))
    sub = {q: (v[idx] if isinstance(v, np.ndarray) else [v[i] for i in idx]) for q, v in im.items()}
    got = C.select([B[i] for i in mine] + [dict(B[i], quiet=True) for i in near[len(mine):]], heights, sub)
    return [(i, [(int(idx[a]), w, s) for a, w, s in ch]) for i, ch in zip(mine, got)]


def crop(b, wi, i, im, ground, path):
    """the part of the photograph the house is in, the wall's outline dotted"""
    g = Image.open(path).convert('RGB')
    if max(g.size) < 300:
        return None, 0
    bw, bh = g.size
    cam = np.array([im['x'][i], ground(im['x'][i], im['z'][i]) + C.CAM_H, im['z'][i]])
    P = [(a + (c - a) * f, y, z + (d - z) * f) for a, z, c, d, _, _, t in [b['walls'][wi]] for f in np.linspace(0, 1, 7) for y in (b['base'], b['base'] + t)]
    u, v, f = C.project(np.array(P) - cam, im['R'][i], im['f'][i], im['k1'][i], im['k2'][i], im['fish'][i], im['aspect'][i])
    if f.sum() < 4:
        return None, 0
    x, y = u[f] * bw, v[f] * bh
    x0, x1, y0, y1 = max(0, x.min()), min(bw, x.max()), max(0, y.min()), min(bh, y.max())
    w, h = max((x1 - x0) * 1.8, 90), max((y1 - y0) * 1.7, 62)
    w, h = max(w, h * XW / XH), max(h, w * XH / XW)
    s = min(1, bw / w, bh / h)
    w, h = w * s, h * s
    mx, my = min(max((x0 + x1) / 2, w / 2), bw - w / 2), min(max((y0 + y1) / 2 - 0.06 * h, h / 2), bh - h / 2)
    out = g.crop((int(mx - w / 2), int(my - h / 2), int(mx + w / 2), int(my + h / 2))).resize((XW - 3, XH), Image.LANCZOS)
    # (leaves and the dark before the wall: a hedge says nothing of the house behind it)
    a = np.asarray(g.crop((int(x0), int(y0), int(x1) + 1, int(y0 + 0.75 * (y1 - y0)) + 1)).resize((60, 30)), float)
    r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
    hid = float(((g_ > r_ * 1.03) & (g_ > b_ * 1.12) | (a.mean(2) < 42) | (b_ > r_ * 1.25) & (b_ > 130)).mean())
    good = max(0, 1 - 1.7 * hid) * min(1, max(0.05, (a.mean() - 30) / 60)) * min(1, (x1 - x0) / 160)
    d = ImageDraw.Draw(out)
    for p, q in zip((x - mx + w / 2) * XW / w, (y - my + h / 2) * XH / h):
        d.ellipse([p - 1.5, q - 1.5, p + 1.5, q + 1.5], fill=(255, 230, 0))
    return out, good


def main():
    images, work = sys.argv[1:3]
    os.makedirs(os.path.join(work, 'photos'), exist_ok=True)
    G['B'], G['heights'] = every()
    im = G['im'] = C.load_images(images)
    print(sum(not b['quiet'] for b in G['B']), 'houses of those years,', len(im['id']), 'photos with a pose', flush=True)
    kept = os.path.join(work, 'picks.pkl')
    if os.path.exists(kept):
        P = pickle.load(open(kept, 'rb'))
    else:
        P = [[] for _ in G['B']]
        with ProcessPoolExecutor(4) as ex:
            for l in ex.map(picks, [(k, 16) for k in range(16)]):
                for i, ch in l:
                    P[i] = ch
        pickle.dump(P, open(kept, 'wb'))
    see = [i for i, p in enumerate(P) if p]
    need = sorted({im['id'][c[0]] for i in see for c in P[i]})
    need = [q for q in need if not os.path.exists(os.path.join(work, 'photos', q + '.jpg'))]
    print(len(see), 'of them photographed,', len(need), 'photographs to fetch', flush=True)
    urls = {}

    def ask(k):
        u = 'https://graph.mapillary.com/?ids=' + ','.join(need[k:k + 40]) + '&fields=id,thumb_1024_url'
        for _ in range(3):
            try:
                urls.update({q: v['thumb_1024_url'] for q, v in json.loads(urllib.request.urlopen(u, timeout=60).read()).items() if 'thumb_1024_url' in v})
                return
            except Exception as e:                # noqa: BLE001
                print('again', e, flush=True)

    def get(q):
        for _ in range(3):
            try:
                d = urllib.request.urlopen(urls[q], timeout=60).read()
                open(os.path.join(work, 'photos', q + '.jpg'), 'wb').write(d)
                return
            except Exception:                     # noqa: BLE001
                pass
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(ask, range(0, len(need), 40)))
    with ThreadPoolExecutor(20) as ex:
        list(ex.map(get, [q for q in need if q in urls]))
    ground = C.Ground(G['heights'])
    # (neighbours beside each other, street by street as near as a grid says it)
    see.sort(key=lambda i: (G['B'][i]['c'][1] // 400, G['B'][i]['c'][0] // 400, G['B'][i]['c'][1] // 60, G['B'][i]['c'][0]))
    idx, n, sh = [], 0, None
    for i in see:
        b, best = G['B'][i], (None, 0, None)
        for a, wi, s in P[i]:
            p = os.path.join(work, 'photos', im['id'][a] + '.jpg')
            if os.path.exists(p):
                g, good = crop(b, wi, a, im, ground, p)
                if g and good * s > best[1]:
                    best = g, good * s, im['id'][a]
        if not best[0] or best[1] < 0.12:
            continue
        if n % (COLS * ROWS) == 0:
            sh = Image.new('RGB', (XW * COLS, (XH + 13) * ROWS), (24, 24, 32))
        x, y = n % COLS * XW, n // COLS % ROWS * (XH + 13)
        sh.paste(best[0], (x, y + 13))
        q = b['reg']
        ImageDraw.Draw(sh).text((x + 3, y + 1), f"{n}  {q[3]} {(q[5] or '?')[:9]} f{q[4]} {'K' if q[2] == 'Kerrostalo' else ''}  {b['c'][0]:.0f},{b['c'][1]:.0f} {b['info']['rec']}", fill=(255, 235, 120))
        idx.append(dict(n=n, x=round(b['c'][0], 1), z=round(b['c'][1], 1), year=q[3], mat=q[5], use=q[2], floors=q[4], area=round(b['area']), photo=best[2]))
        n += 1
        if n % (COLS * ROWS) == 0:
            sh.save(os.path.join(work, f'sheet-{n // (COLS * ROWS) - 1:02d}.jpg'), quality=82)
    if n % (COLS * ROWS):
        sh.save(os.path.join(work, f'sheet-{n // (COLS * ROWS):02d}.jpg'), quality=82)
    json.dump(idx, open(os.path.join(work, 'index.json'), 'w'), indent=0)
    print(n, 'on', (n + COLS * ROWS - 1) // (COLS * ROWS), 'sheets')


if __name__ == '__main__':
    main()
