#!/usr/bin/env python3
"""What lies under the streets on the big map (src/bigmap.js): the houses as plain blocks, the woods and parks as calm patches
(Martin, 28 Dec 2026: "a very simplified underlay in the map ... just one step more from the current minimalistic approach", then
"houses + woods looks great").

  python3 tools/bake/map_under.py [city ...]      folders of public/data, `tartu` for Tartu's; all of them without a name

Read out of the map squares the game itself drives on (sec/*.kvs: the roofs' triangles, the trees), so run it after a bake that
moves, adds or takes away houses or trees. A minute or two for all cities; needs numpy and opencv (pip install opencv-python-headless).
Writes <city>/under.bin, gzipped, little-endian 16-bit numbers after a head of 32-bit ones:
  head     'KVU1', squares, numbers of houses, numbers of woods
  squares  per map square: its west and north edge (m), where its houses begin and end in the houses' numbers
  houses   per house, the largest first: corners, its size (the root of its area, half metres), the first corner from the square's
           edge and each further one from the one before it, half metres
  woods    per wood: rings, its box (x0, x1, z0, z1, m), then per ring: corners and their x, z (m); a clearing is a ring too
"""
import glob, gzip, json, os, re, struct, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np

DATA = os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'data')
TOWN = {'tartu': 'rongu', 'tln': 'tapa'}      # the towns at the end of a city's road: some squares, and the boundary, are theirs
CITIES = ['tartu', 'tln', 'prn', 'rpl', 'hml', 'hel', 'riga']
FINE, PAD = 0.5, 40                           # houses are drawn into a picture of so many metres a dot, so far past the square's edge
CELL = 8                                      # woods: metres a cell
SMALL = 25                                    # m2: sheds under it are left out
WOOD, CLEARING = 6000, 4000                   # m2: the smallest wood and the smallest hole in one that are kept


def square(path):
    raw = open(path, 'rb').read()
    raw = gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw
    _, hn, sn, dn, nv, nt, _, _ = struct.unpack_from('<4s7I', raw, 0)
    o = 32 + hn * hn * 2 + sn * sn + dn * dn
    p = np.frombuffer(raw, '<i2', nv * 3, o).reshape(-1, 3, 3)[:, :, [0, 2]] * 0.05
    up = np.frombuffer(raw, np.int8, nv * 3, o + nv * 6).reshape(-1, 3, 3)[:, 0, 1] >= 32
    trees = np.frombuffer(raw, np.uint8, nt * 24, o + nv * 15).view('<f4').reshape(-1, 6)
    return p[up], trees[:, [0, 2, 4]].astype(np.float32)


def houses(job):
    path, x0, z0, size, edge = job
    roofs, trees = square(path)
    n = int((size + 2 * PAD) / FINE)
    im = np.zeros((n, n), np.uint8)
    for t in np.round((roofs + PAD) / FINE * 16).astype(np.int32):
        cv2.fillConvexPoly(im, t, 255, cv2.LINE_8, 4)
    rings, _ = cv2.findContours(im, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    for r in rings:
        area = cv2.contourArea(r) * FINE * FINE
        if area < SMALL:
            continue
        q = cv2.approxPolyDP(r, 2.6, True)[:, 0]
        if len(q) < 4:                        # (a small house: its box)
            q = np.round(cv2.boxPoints(cv2.minAreaRect(r))).astype(np.int32)
        m = q.mean(0) * FINE - PAD
        if cv2.pointPolygonTest(edge, (float(m[0] + x0), float(m[1] + z0)), False) < 0:
            continue
        out.append((area, np.round(q - PAD / FINE).astype(np.int64)))
    out.sort(key=lambda h: -h[0])
    nums = []
    for area, q in out:
        nums += [len(q), round(area ** 0.5 / 0.5), *q[0], *np.diff(q, axis=0).ravel()]
    return x0, z0, nums, trees


def woods(trees, edge):
    x0, z0 = np.floor(edge.min(0)) - 64
    x1, z1 = np.ceil(edge.max(0)) + 64
    w, h = int((x1 - x0) / CELL) + 1, int((z1 - z0) / CELL) + 1
    i, j = ((trees[:, 0] - x0) / CELL).astype(int), ((trees[:, 1] - z0) / CELL).astype(int)
    ok = (i >= 0) & (i < w) & (j >= 0) & (j < h)
    r = np.clip(trees[:, 2] / 2, 1.5, 6) + 1.5
    sum_ = np.bincount((j * w + i)[ok], (np.pi * r * r)[ok], w * h).reshape(h, w)
    # how much of the ground the crowns cover, meaned over some 25 m
    cover = 1 - np.exp(-cv2.GaussianBlur(sum_.astype(np.float32), (0, 0), 1.6) / CELL ** 2)
    im = (cv2.GaussianBlur(cover, (0, 0), 1.2) > 0.5).astype(np.uint8)
    inside = np.zeros_like(im)
    cv2.fillPoly(inside, [np.round((edge - [x0, z0]) / CELL).astype(np.int32)], 1)
    # (four dots a cell and evened, or every edge is a stair)
    big = cv2.GaussianBlur(cv2.resize((im & inside) * 255, None, fx=4, fy=4, interpolation=cv2.INTER_LINEAR), (0, 0), 4)
    rings, tree = cv2.findContours((big > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    m = CELL / 4
    nums, count = [], 0
    line = lambda r: np.round(cv2.approxPolyDP(r, 2.2, True)[:, 0] * m + [x0, z0]).astype(int)
    for a, r in enumerate(rings):
        if tree[0][a][3] >= 0 or cv2.contourArea(r) * m * m < WOOD:
            continue
        all_, c = [line(r)], tree[0][a][2]
        while c >= 0:
            if cv2.contourArea(rings[c]) * m * m >= CLEARING:
                all_.append(line(rings[c]))
            c = tree[0][c][0]
        q = all_[0]
        nums += [len(all_), q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()]
        for q in all_:
            nums += [len(q), *q.ravel()]
        count += 1
    return nums, count


def bake(city):
    d = os.path.join(DATA, '' if city == 'tartu' else city)
    town = os.path.join(DATA, TOWN[city]) if city in TOWN else d
    meta = json.load(open(os.path.join(town, 'meta.json')))
    size, g = meta['sector']['size'], meta['sector']['grid0']
    edge = np.array(meta['boundary'], np.float32)
    files = {}
    for folder in (d, town):
        for f in glob.glob(os.path.join(folder, 'sec', '*.kvs')):
            files[tuple(map(int, re.findall(r'-?\d+', os.path.basename(f))[:2]))] = f
    jobs = [(files[k], g + k[0] * size, g + k[1] * size, size, edge) for k in sorted(files)]
    with ProcessPoolExecutor() as ex:
        done = list(ex.map(houses, jobs, chunksize=8))
    head, nums, n = [], [], 0
    for x0, z0, h, _ in done:
        if h:
            head += [int(x0), int(z0), len(nums), len(nums) + len(h)]
            nums += h
    trees = np.concatenate([t for *_, t in done])
    wood, nw = woods(trees, edge)
    raw = b'KVU1' + struct.pack('<3i', len(head) // 4, len(nums), len(wood)) + np.array(head, '<i4').tobytes() \
        + np.array(nums, '<i2').tobytes() + np.array(wood, '<i2').tobytes()
    out = os.path.join(d, 'under.bin')
    open(out, 'wb').write(gzip.compress(raw, 9, mtime=0))
    print(f'{city}: {len(head) // 4} squares, {nw} woods, {len(raw) / 1e6:.2f} MB, {os.path.getsize(out) // 1024} KB packed')


if __name__ == '__main__':
    for c in sys.argv[1:] or CITIES:
        bake(c)
