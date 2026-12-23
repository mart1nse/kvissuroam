#!/usr/bin/env python3
"""Sheets of Tartu's real house fronts: for each house the photograph that shows its street wall best,
cut out round it, thirty to a sheet, so the kind of house, its storeys, its rows of windows and its door can be read
off (tools/tartu/looks.txt is what was read; a house it has already is left out).

  python3 tools/tartu/fronts.py <images.jsonl> <workdir> <square> [<square> ...]      (a square as 3_7)
  SMALL=2 python3 tools/tartu/fronts.py <images.jsonl> <workdir> all 4000              (the whole town's most useful ones, 90 a sheet; read with kinds.py)

images.jsonl comes from tools/realism/list_images.py; the photographs (Mapillary contributors, CC BY-SA) are fetched into
the work folder and never go into the build."""
import json
import math
import os
import pickle
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, '..', 'realism'))
import colours                                                    # noqa: E402
import walls as W                                                 # noqa: E402

colours.E0, colours.N0 = W.frame.E0, W.frame.N0                  # (a town at the end of a city's road has its own: frame.py)

CAM = 1.9                                                         # (m) how high a photograph is taken from
XW, XH, COLS, ROWS = {'1': (250, 172, 8, 7), '2': (200, 138, 10, 9)}.get(os.environ.get('SMALL'), (380, 262, 5, 6))       # a house's picture on a sheet; SMALL=1 or 2 more of them


def segs_of(sqs):
    out = []
    for s in sqs.values():
        for h in s['hs']:
            for w in h['walls']:
                out.append((w['x'], w['z'], w['x'] + w['ux'] * w['L'], w['z'] + w['uz'] * w['L']))
    return np.array(out)


def loaded(k):
    """a square with its houses' walls"""
    s = W.load(k)
    s['hs'] = []
    for a, e in W.houses(s) if s['nv'] else ():
        if not (s['K'][a:e] == 2).any():
            continue
        ws, used = W.walls_of(s, a, e)
        if ws:
            s['hs'].append(dict(a=a, base=int(s['B'][a]), walls=ws))
    return s


def known_fronts():
    """the houses looks.txt has already, by their front's middle"""
    known = {}
    for f in [W.frame.LOOKS, *W.frame.KINDS]:
        for ln in open(f) if os.path.exists(f) else ():
            f = ln.split('#')[0].split()
            if f and f[0][0] == '[':
                sq = tuple(map(int, f[0][1:-1].split('_')))
            elif f:
                known.setdefault(sq, []).append((float(f[0]), float(f[1])))
    return known


G = {}                                                            # (what the four processes share: the photographs, the squares asked for)


def pick(k):
    """a square's houses, each with the best few photographs of a street wall of its, no two of one drive"""
    im, ok, tree = G['im'], G['ok'], G['tree']
    x0, z0 = k[0] * 640 - 800, k[1] * 640 - 800
    if not tree.query_ball_point([x0 + 320, z0 + 320], 480, return_length=True):
        return k, []
    s = loaded(k)
    if not s['hs']:
        return k, []
    # (what stands before a wall may stand in the next square)
    sqs = {k: s, **{q: loaded(q) for q in ((k[0] + a, k[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b) if q in W.frame.SQUARES}}
    segs = segs_of(sqs)
    mid = (segs[:, :2] + segs[:, 2:]) / 2
    stree = cKDTree(mid)
    picks = []
    for h in s['hs']:
        if any(math.hypot(w['x'] + w['ux'] * w['L'] / 2 - x, w['z'] + w['uz'] * w['L'] / 2 - z) < 2.2 for x, z in G['known'].get(k, []) for w in h['walls']):
            continue
        cand = []
        for wi, w in enumerate(h['walls']):
            if w['L'] < 5:
                continue
            mx, mz = w['x'] + w['ux'] * w['L'] / 2, w['z'] + w['uz'] * w['L'] / 2
            idx = np.array(tree.query_ball_point([mx, mz], 34), int)
            if not len(idx):
                continue
            idx = idx[ok[idx]]
            dx, dz = im['x'][idx] - mx, im['z'][idx] - mz
            d = np.hypot(dx, dz)
            c = (dx * w['nx'] + dz * w['nz']) / np.maximum(d, 1e-6)
            keep = (d > 4.5) & (c > 0.35)
            idx, d, c = idx[keep], d[keep], c[keep]
            o = np.argsort(-(c * np.minimum(1, 14 / d)))[:G['try']]
            gy = float(W.ground(s, mx + w['nx'], mz + w['nz']))
            top = max(p[1] for p in w['pts'])
            near = segs[stree.query_ball_point([mx, mz], 45)]
            own = (np.abs(near[:, 0] - w['x']) + np.abs(near[:, 1] - w['z']) < 0.2)
            near = near[~own]
            for i, dd, cc in zip(idx[o], d[o], c[o]):
                gc = float(W.ground(s, im['x'][i], im['z'][i]))
                C = np.array([im['x'][i], gc + CAM, im['z'][i]])
                fr = np.array([0.03, 0.27, 0.5, 0.73, 0.97])
                X, Z = w['x'] + w['ux'] * w['L'] * fr, w['z'] + w['uz'] * w['L'] * fr
                see = 0.0
                bl = colours.blocked(np.full(5, C[0]), np.full(5, C[2]), X, Z, near)
                for y, wt in ((gy + 0.8, 0.4), ((gy + top) / 2, 0.35), (top - 0.3, 0.25)):
                    u, v, f = colours.project(np.stack([X, np.full(5, y), Z], 1) - C, im['R'][i], im['f'][i], im['k1'][i], im['k2'][i], im['fish'][i], im['aspect'][i])
                    see += wt * (f & (u > 0.01) & (u < 0.99) & (v > 0.01) & (v < 0.92) & ~bl).mean()
                sc = see ** 1.5 * (0.35 + 0.65 * cc) * min(1, 13 / dd) * min(1.0, w['L'] / 11) * (1 if im['t'][i] > 1.53e12 else 0.7)
                cand.append((float(sc), wi, int(i)))
        cand.sort(reverse=True)
        if cand and cand[0][0] > G['least']:
            few, seq = [], set()
            for c in cand:
                if im['seq'][c[2]] not in seq:
                    seq.add(im['seq'][c[2]])
                    few.append(c)
                if len(few) == G['few']:
                    break
            picks.append((k, h, few))
    return k, picks


def clear(q):
    """a square's houses with the one photograph each that shows most wall, where one shows enough"""
    k, mine = q
    s, out = W.load(k), []
    for kk, h, few in mine:
        best = (0, None)
        for c in few:
            got = paint(s, h, h['walls'][c[1]], c[2], G['im'], G['work'], 'thumbs')
            if got and got[1] * c[0] > best[0]:
                best = got[1] * c[0], c
        if best[1]:
            out.append((kk, h, [best[1]]))
    return out


def spread(picks, most):
    """the houses worth looking at first when all of the town is asked for: two in every 90 m, so each street has read
    ones for its others to go by, then those players pass most (public/data/driven.png, tools/race/driven-mask.py)"""
    g = Image.open(os.path.join(W.DATA, 'driven.png')).convert('RGB')
    a, box = np.asarray(g)[:, :, 0] / 255, json.load(open(os.path.join(W.DATA, 'driven.json')))
    cells, first, rest = {}, [], []
    for p in sorted(picks, key=lambda p: -p[2][0][0]):
        w = p[1]['walls'][p[2][0][1]]
        n = cells[c] = cells.get(c := (int(w['x'] // 90), int(w['z'] // 90)), 0) + 1
        i, j = (int((v - o) / s * m) for v, o, s, m in ((w['x'], box['x0'], box['w'], a.shape[1]), (w['z'], box['z0'], box['h'], a.shape[0])))
        v = a[j, i] if 0 <= j < a.shape[0] and 0 <= i < a.shape[1] else 0
        (first if n <= 2 else rest).append((p[2][0][0] * (0.3 + v), p))
    rest.sort(key=lambda q: -q[0])
    return [p for _, p in (first + rest)[:most]]


def main():
    img, work = sys.argv[1], sys.argv[2]
    every = sys.argv[3] == 'all'                                  # (all <how many houses>: the whole town's most useful ones)
    keys = [k for k in W.frame.SQUARES if k not in W.frame.FIRST] if every else [tuple(map(int, a.split('_'))) for a in sys.argv[3:]]
    os.makedirs(os.path.join(work, 'photos'), exist_ok=True)
    im = colours.load_images(img)
    ok = ~im['sph']
    G.update(im=im, ok=ok, tree=cKDTree(np.c_[im['x'], im['z']]), known=known_fronts(), few=5, least=0.05 if every else 0.1, **{'try': 24 if every else 60})
    kept = os.path.join(work, 'picks.pkl')                        # (which photographs: some minutes' work, kept beside them)
    if every and os.path.exists(kept):
        picks = pickle.load(open(kept, 'rb'))
    else:
        with Pool(4) as pool:
            by = dict(pool.imap_unordered(pick, keys))
        picks = [p for k in keys for p in by[k]]
        if every:
            pickle.dump(picks, open(kept, 'wb'))
    print(len(picks), 'fronts a photograph shows', flush=True)
    if every:
        # (a tree or the dark before a wall no map knows of: the small pictures say, before a big one is fetched)
        colours.download(im, sorted({c[2] for p in picks for c in p[2]}), os.path.join(work, 'thumbs'))
        G.update(work=work)
        by = {}
        for p in picks:
            by.setdefault(p[0], []).append(p)
        with Pool(4) as pool:
            picks = [p for g in pool.imap_unordered(clear, by.items()) for p in g]
        print(len(picks), 'with the wall in the open', flush=True)
        picks = spread(picks, int(sys.argv[4]))
    need = sorted({im['id'][c[2]] for p in picks for c in p[2]})
    need = [q for q in need if not os.path.exists(os.path.join(work, 'photos', q + '.jpg'))]
    print(len(picks), 'to look at,', len(need), 'photographs to fetch', flush=True)
    urls = {}

    def ask(i):
        u = 'https://graph.mapillary.com/?ids=' + ','.join(need[i:i + 40]) + '&fields=id,thumb_1024_url'
        for t in range(3):
            try:
                urls.update({q: v['thumb_1024_url'] for q, v in json.loads(urllib.request.urlopen(u, timeout=60).read()).items() if 'thumb_1024_url' in v})
                return
            except Exception as e:                                # noqa: BLE001
                print('again', e, flush=True)

    def get(q):
        for t in range(3):
            try:
                d = urllib.request.urlopen(urls[q], timeout=60).read()
                open(os.path.join(work, 'photos', q + '.jpg'), 'wb').write(d)
                return
            except Exception:                                     # noqa: BLE001
                pass
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(ask, range(0, len(need), 40)))
    with ThreadPoolExecutor(20) as ex:
        list(ex.map(get, [q for q in need if q in urls]))
    print('photos there', flush=True)
    order = lambda p: (round(p[1]['walls'][p[2][0][1]]['z'] / 60), p[1]['walls'][p[2][0][1]]['x'])
    if every:                                                     # (sheets of neighbours, whichever squares they are in)
        picks.sort(key=lambda p: (p[0][1] // 2, p[0][0], *order(p)))
        sheets('town', None, picks, im, work)
        return
    for k in keys:
        sheets(f'{k[0]}_{k[1]}', loaded(k), sorted([p for p in picks if p[0] == k], key=order), im, work)


def crop(s, w, i, im, work, cw, ch):
    """the part of the photograph the wall is in, its outline dotted as the photograph's place would have it (a few metres
    off as often as not: the picture shows the house, the dots only say which)"""
    p = os.path.join(work, 'photos', im['id'][i] + '.jpg')
    if not os.path.exists(p):
        return None
    g = Image.open(p).convert('RGB')
    B, H = g.size
    C = np.array([im['x'][i], float(W.ground(s, im['x'][i], im['z'][i])) + CAM, im['z'][i]])
    gy = float(W.ground(s, w['x'] + w['ux'] * w['L'] / 2 + w['nx'], w['z'] + w['uz'] * w['L'] / 2 + w['nz']))
    P, top = [], max(q[1] for q in w['pts'])
    for f in np.linspace(0, 1, 7):
        for y in (gy, W.eaves_of(w)):
            P.append((w['x'] + w['ux'] * w['L'] * f, y, w['z'] + w['uz'] * w['L'] * f))
    P.append((w['x'] + w['ux'] * w['L'] / 2, top + 1.5, w['z'] + w['uz'] * w['L'] / 2))
    u, v, f = colours.project(np.array(P) - C, im['R'][i], im['f'][i], im['k1'][i], im['k2'][i], im['fish'][i], im['aspect'][i])
    if f.sum() < 4:
        return None
    x, y = u[f] * B, v[f] * H
    x0, x1, y0, y1 = np.clip(x.min(), 0, B), np.clip(x.max(), 0, B), np.clip(y.min(), 0, H), np.clip(y.max(), 0, H)
    w_, h_ = max((x1 - x0) * 1.55, 60), max((y1 - y0) * 1.35, 60)
    if w_ / h_ < cw / ch:
        w_ = h_ * cw / ch
    else:
        h_ = w_ * ch / cw
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    k = min(1, B / w_, H / h_)
    w_, h_ = w_ * k, h_ * k
    mx, my = min(max(mx, w_ / 2), B - w_ / 2), min(max(my, h_ / 2), H - h_ / 2)
    out = g.crop((int(mx - w_ / 2), int(my - h_ / 2), int(mx + w_ / 2), int(my + h_ / 2))).resize((cw, ch), Image.LANCZOS)
    d = ImageDraw.Draw(out)
    for a, b in zip(x[:-1], y[:-1]):
        a, b = (a - mx + w_ / 2) * cw / w_, (b - my + h_ / 2) * ch / h_
        d.ellipse([a - 2, b - 2, a + 2, b + 2], fill=(255, 230, 0))
    return out


def light(s, w, i, im, work):
    """how well lit a photograph is: night, a black windscreen and a burnt sky count for little"""
    g = crop(s, w, i, im, work, 60, 44)
    if g is None:
        return 0.0
    a = np.asarray(g, float)
    m = a.mean((0, 1))
    y = m @ (0.3, 0.59, 0.11)
    warm = m[0] / max(m[2], 1)
    return min(1.0, max(0.05, (y - 25) / 60)) * (0.2 if warm > 2.4 else 1.0) * min(1.0, a.std() / 34)


def paint(s, h, w, i, im, work, kind='photos'):
    """the wall's colour in the photograph, as tools/realism/colours.py takes it, by this one picture alone: ((r, g, b), how much
    of the wall it is and how well lit) or None"""
    p = os.path.join(work, kind, im['id'][i] + '.jpg')
    if not os.path.exists(p):
        return None
    y0 = h['base'] / 100
    b = dict(base=y0, walls=[(w['x'], w['z'], w['x'] + w['ux'] * w['L'], w['z'] + w['uz'] * w['L'], w['nx'], w['nz'], W.eaves_of(w) - y0)])
    try:
        g = Image.open(p).convert('RGB')
    except OSError:
        return None
    g.thumbnail((512, 512))
    a = np.asarray(g)
    m = float(np.median(a[:int(len(a) * 0.8)].mean(2)))
    if m < 58:                                                    # (night, a black windscreen)
        return None
    rgb, _ = colours.wall_pixels(b, 0, i, im, lambda x, z: float(W.ground(s, x, z)), a)
    if len(rgb) < 30:
        return None
    lab = colours.to_lab(rgb)
    good = lab[~((lab[:, 1] < -5) & (lab[:, 2] > 5) | (lab[:, 0] > 70) & (lab[:, 2] < -8) | (lab[:, 0] < 22))]      # (leaves, sky, deep shade)
    if len(good) < 0.45 * len(lab):
        return None
    c, share = colours.dominant(good)
    share *= len(good) / len(lab)
    return (tuple(int(v) for v in colours.to_rgb(np.array([c]))[0]), share * min(1, m / 100)) if share > 0.2 else None


def sheets(name, s, mine, im, work):
    n, idx, cols, rows, sqs = 0, [], COLS, ROWS, {}
    for o in range(0, len(mine), cols * rows):
        sh = Image.new('RGB', (XW * cols, (XH + 13) * rows), (24, 24, 32))
        d = ImageDraw.Draw(sh)
        for j, (kk, h, cand) in enumerate(mine[o:o + cols * rows]):
            if name == 'town':
                s = sqs.get(kk) or sqs.setdefault(kk, W.load(kk))
            sc, wi, i = max(cand, key=lambda c: c[0] * light(s, h['walls'][c[1]], c[2], im, work))
            w = h['walls'][wi]
            x, y = (j % cols) * XW, (j // cols) * (XH + 13)
            idx.append(dict(n=n, sq=f'{kk[0]}_{kk[1]}', a=h['a'], base=h['base'], wall=wi, L=round(float(w['L']), 1), x=round(float(w['x'] + w['ux'] * w['L'] / 2), 1), z=round(float(w['z'] + w['uz'] * w['L'] / 2), 1), photo=im['id'][i]))
            g = crop(s, w, i, im, work, XW - 3, XH)
            if g:
                sh.paste(g, (x, y + 13))
            if name == 'town':                                    # (the colour it will get, for the eye to pass or put right)
                c = (paint(s, h, w, i, im, work) or [None])[0]
                idx[-1]['rgb'] = c and f'{c[0]:02x}{c[1]:02x}{c[2]:02x}'
                d.rectangle([x + XW - 45, y, x + XW - 4, y + 25], fill=c or (24, 24, 32), outline=(255, 255, 255))
            d.text((x + 3, y + 1), f"{n}  L{w['L']:.0f} H{W.eaves_of(w) - w['foot'] - 2:.1f}  {idx[-1]['x']:.0f},{idx[-1]['z']:.0f}", fill=(255, 235, 120))
            n += 1
        sh.save(os.path.join(work, f'{name}-{o // (cols * rows):02d}.jpg'), quality=80)
    json.dump(idx, open(os.path.join(work, f'{name}.json'), 'w'))
    print(name, n, 'fronts,', (len(mine) + cols * rows - 1) // (cols * rows), 'sheets', flush=True)


if __name__ == '__main__':
    main()
