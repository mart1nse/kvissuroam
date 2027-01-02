"""The walls of the map's houses, straightened out of the slanted photographs (photos.py): each photograph shifted till the map's own
house outlines lie on its edges (over a 340 m cell, then house by house), the nearer houses cut away, 6 cm a pixel."""

import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import fft as ft
from scipy import ndimage as nd
from photos import W, crop, frames, height, proj, sec, served, solve, tiles


def near_houses(x, z, r):
    out = []
    for i in range(int((x - r + 800) // 640), int((x + r + 800) // 640) + 1):
        for k in range(int((z - r + 800) // 640), int((z + r + 800) // 640) + 1):
            try:
                q = sec((i, k))
            except FileNotFoundError:
                continue
            if not q['nv']:
                continue
            for a, e in W.houses(q):
                P = q['P'][a:e]
                c = (P.min(0) + P.max(0)) / 2
                if abs(c[0] - x) < r and abs(c[2] - z) < r:
                    out.append((q, a, e, c))
    return out


def outline(f, P, N):
    """The edges of a house's triangles that show as an edge in the photograph: between two faces of different ways, or one seen and one unseen."""
    T = P.reshape(-1, 3, 3)
    g = proj(f, T)
    ed = {}
    way = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    view = f['C'] - T[:, 0]
    n = N[::3]
    seen = (n * view).sum(1) > 0
    for t in range(len(T)):
        for i in range(3):
            a, b = tuple(np.round(T[t, i], 2)), tuple(np.round(T[t, (i + 1) % 3], 2))
            ed.setdefault((min(a, b), max(a, b)), []).append(t)
    out = []
    for (a, b), ts in ed.items():
        s = [t for t in ts if seen[t]]
        if not s:
            continue
        if len(ts) > 1 and len(s) == len(ts) and all(n[ts[0]] @ n[t] > 0.97 for t in ts):
            continue
        out.append((a, b))
    return proj(f, np.array(out)) if out else np.zeros((0, 2, 2))


K_ = 6


def edges_of(im):
    """The picture's edges by the way they run: K_ sheets."""
    a = nd.gaussian_filter(np.asarray(im.convert('L')).astype(np.float32), 1.0, truncate=3.0)
    gy, gx = nd.sobel(a, 0), nd.sobel(a, 1)
    m2 = gx * gx + gy * gy
    m = np.sqrt(m2)
    k_ = np.minimum(m, 170) / np.maximum(m2, 1e-6) ** 4
    out = []
    for k in range(K_):                                        # (the way the edge runs: (-gy, gx); its cosine to the sheet's way, to the eighth)
        c = -gy * np.float32(math.cos(np.pi * k / K_)) + gx * np.float32(math.sin(np.pi * k / K_))
        c *= c
        c *= c
        out.append(k_ * c * c)
    return out


def match(im, lines, reach, soft=0, fine=None):
    """The shift (px) of the drawn lines that lies best on the picture's edges; soft: how far (px) it may stray before it costs."""
    F = 0
    lines = np.asarray(lines)
    w = lines[:, 1] - lines[:, 0]
    L = np.hypot(w[:, 0], w[:, 1])
    way = np.arctan2(w[:, 1], w[:, 0])
    E = edges_of(im) if fine is None else fine
    for k in range(K_):
        q = np.abs((way - np.pi * k / K_ + np.pi / 2) % np.pi - np.pi / 2)
        sel = np.flatnonzero((q < np.pi / K_) & (L > 3))
        if not len(sel):
            continue
        g = E[k] - nd.uniform_filter(E[k], 31)
        m = Image.new('L', im.size)
        d = ImageDraw.Draw(m)
        for i in sel:
            d.line([tuple(lines[i][0]), tuple(lines[i][1])], fill=int(255 * np.cos(q[i]) ** 4))
        m = nd.gaussian_filter(np.asarray(m).astype(np.float32), 0.9)
        q = [ft.next_fast_len(n, True) for n in g.shape]
        F = F + ft.irfft2(ft.rfft2(g, q) * np.conj(ft.rfft2(m, q)), q)
    if np.isscalar(F):
        return 0, 0, 0.0, 0.0
    F = np.roll(F, (reach, reach), (0, 1))[: 2 * reach + 1, : 2 * reach + 1]
    sd = F.std() + 1e-6
    F = (F - F.mean()) / sd
    if soft:
        yy, xx = np.mgrid[-reach : reach + 1, -reach : reach + 1]
        F = F - (xx**2 + yy**2) / (2 * soft**2)
    k = np.unravel_index(F.argmax(), F.shape)
    pk = F[k]
    G = F.copy()
    y0, x0 = k
    G[max(0, y0 - 6) : y0 + 7, max(0, x0 - 6) : x0 + 7] = -1e9
    return x0 - reach, y0 - reach, float(pk), float(G.max())


def register(f, x, z, r=170, down=2):
    H = near_houses(x, z, r)
    y = height(x, z)
    u, v = proj(f, [x, y, z])
    R = r * 1.25 / 0.075
    im, X0, Y0 = crop(f, u - R, v - R, u + R, v + R, down)
    k = 2**down
    L = [l for q, a, e, c in H for l in (outline(f, q['P'][a:e], q['N'][a:e]) - [X0, Y0]) / k]
    return match(im, L, 60), len(H)


PX = 0.06  # m a pixel of a straightened wall
PAD = 28  # px round a house in its cut-out


def frames_of(x, z, r=170):
    """The best photograph each way over a cell: of the city's flights (frame.py), by how low, how early in the year and how new."""
    y = height(x, z)
    out = {}
    G = W.frame
    near = ((0, 0), (300, 0), (-300, 0), (0, 300), (0, -300)) if G.WIDE else ((0, 0),)
    F = {f['name']: f for dx, dz in near for f in frames(x + dx, z + dz) if f['name'][:4] in G.FLIGHTS}
    C = []
    for f in F.values():
        s = solve(f)
        p = proj(s, [x, y, z])
        m = min(p[0], s['w'] - p[0], p[1], s['h'] - p[1])
        if m < (800 if G.WIDE else 1200) or s['tilt'] < 30:
            continue
        off = abs((s['az'] + 45) % 90 - 45)
        n = s['name']
        good = G.LOW * (2600 - s['C'][1]) + (n[4] == '-' and n[5:7] in ('03', '04')) * G.BARE + (n[:4] >= G.NEW) * 400 + (s['F'] > 19000) * 300      # (Tallinn's big camera sees twice as far to the side)
        C.append((('NESW'[int(((s['az'] + 45) % 360) // 90)]), good + min(m, 2600) - off * 12, s))
    for d in 'NESW':
        q = sorted([c for c in C if c[0] == d], key=lambda c: -c[1])[:5]
        best = None
        for _, _, s in q:
            if not served(s['name']):
                continue
            try:
                (dx, dy, a, b), n = register(s, x, z, r)
                sh = np.array([dx * 4.0, dy * 4.0])
                at, n, good = settle(s, sh, x, z, r)
            except OSError as e:
                print('  ', e, flush=True)
                continue
            if good > 1:  # (too few houses to say)
                good = 0.45
            if best is None or good > best[0]:
                best = (good, n, at, s, sh)
            if good > 0.6 or s['F'] > 19000 and good > 0.45:
                break
        if best:
            out[d] = best
            print('  ', d, best[3]['name'], best[4], 'houses', best[1], 'agree %.2f' % best[0], flush=True)
    return out


def settle(f, sh, x, z, r=170):
    """The shift of a cell's houses in one photograph: a plane over it, from each house's own best one."""
    H = near_houses(x, z, r)
    y = height(x, z)
    u, v = proj(f, [x, y, z]) + sh
    R = r * 1.3 / 0.075
    im, X0, Y0 = crop(f, u - R, v - R, u + R, v + R, 1)
    got = []
    E = edges_of(im)
    for q, a, e, c in H:
        P = q['P'][a:e]
        g = (proj(f, P) + sh - [X0, Y0]) / 2
        x0, y0 = np.floor(g.min(0)).astype(int) - 26
        x1, y1 = np.ceil(g.max(0)).astype(int) + 26
        if x0 < 0 or y0 < 0 or x1 > im.width or y1 > im.height or (P[:, 1].max() - P[:, 1].min()) < 4:
            continue
        L = (outline(f, P, q['N'][a:e]) + sh - [X0, Y0]) / 2 - [x0, y0]
        if not len(L):
            continue
        dx, dy, a1, b1 = match(im.crop((int(x0), int(y0), int(x1), int(y1))), L, 22, 0, [m[y0:y1, x0:x1] for m in E])
        got.append(((x0 + x1) / 2 - im.width / 2, (y0 + y1) / 2 - im.height / 2, dx, dy, max(0.1, a1 - b1)))
    if len(got) < 3:
        return lambda p: sh, len(got), 9.0
    G = np.array(got)
    A = np.c_[np.ones(len(G)), G[:, :2] / 400]
    W_ = G[:, 4].copy()
    reg = np.diag([0.01, 3.0, 3.0])
    med = np.array([np.median(G[:, 2]), np.median(G[:, 3])])
    B = np.stack([[med[0], 0, 0], [med[1], 0, 0]], 1).astype(float)
    for _ in range(12):
        e = np.hypot(*(G[:, 2:4] - A @ B).T)
        w = W_ / (1 + (e / 2.5) ** 2) ** 2
        B = np.linalg.solve(A.T @ (A * w[:, None]) + reg * w.sum() / len(G), A.T @ (G[:, 2:4] * w[:, None]))
    e = np.hypot(*(G[:, 2:4] - A @ B).T)
    return (
        (lambda p: sh + 2 * (np.array([1, ((p[0] - X0) / 2 - im.width / 2) / 400, ((p[1] - Y0) / 2 - im.height / 2) / 400]) @ B)),
        len(G),
        float(np.mean(e < 3.5)),
    )


def zbuf(f, shift, H, X0, Y0, w, h, k):
    """How far the nearest house stands, on a grid of k pixels."""
    Z = np.full((h // k + 1, w // k + 1), 1e9, np.float32)
    for q, a, e, c in H:
        T = q['P'][a:e].reshape(-1, 3, 3)
        g = (proj(f, T) + shift - [X0, Y0]) / k
        d = np.linalg.norm(T - f['C'], axis=2)
        for t, dd in zip(g, d):
            x0, y0 = np.floor(t.min(0)).astype(int)
            x1, y1 = np.ceil(t.max(0)).astype(int)
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, Z.shape[1] - 1), min(y1, Z.shape[0] - 1)
            if x1 < x0 or y1 < y0:
                continue
            xx, yy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            (ax, ay), (bx, by), (cx, cy) = t
            D = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(D) < 1e-6:
                continue
            l0 = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / D
            l1 = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / D
            l2 = 1 - l0 - l1
            m = (l0 >= -0.01) & (l1 >= -0.01) & (l2 >= -0.01)
            v = l0 * dd[0] + l1 * dd[1] + l2 * dd[2]
            S = Z[y0 : y1 + 1, x0 : x1 + 1]
            S[m] = np.minimum(S[m], v[m])
    return Z


def walls_in(x, z, r, want=None, ways=None):
    """[(house key, centre, [wall dict with 'pics': [(direction, rgb picture, seen mask, cos)]])]; ways(house, photographs): the
    directions a house is wanted from, where all four are more than it is worth."""
    H = near_houses(x, z, r + 60)
    F = frames_of(x, z)
    out = []
    own = [h for h in H if abs(h[3][0] - x) < r and abs(h[3][2] - z) < r and (want is None or want(h))]
    hs = []
    for q, a, e, c in own:
        ws, _ = W.walls_of(q, a, e)
        if ws:
            hs.append(dict(key=q['key'], base=int(q['B'][a]), c=c, a=a, e=e, q=q, ws=ws, d=[]))
    for d, (good, n_, at, f, sh0) in F.items():
        if good < 0.4:
            continue
        bx = []
        of = [h for h in hs if ways is None or d in ways(h, F)]
        for h in of:
            g = proj(f, h['q']['P'][h['a'] : h['e']])
            g = g + at(g.mean(0) + sh0)
            bx.append((*(g.min(0) - PAD), *(g.max(0) + PAD)))
        tiles(f, [b for b in bx if b[0] >= 0 and b[1] >= 0 and b[2] <= f['w'] and b[3] <= f['h']])
        for h in of:
            P = h['q']['P'][h['a'] : h['e']]
            g = proj(f, P)
            sh = at(g.mean(0) + sh0)
            g = g + sh
            x0, y0 = g.min(0) - PAD
            x1, y1 = g.max(0) + PAD
            if x0 < 0 or y0 < 0 or x1 > f['w'] or y1 > f['h']:
                continue
            try:
                im, X0, Y0 = crop(f, x0, y0, x1, y1)
            except OSError:
                continue
            L = [l - [X0, Y0] + sh for l in outline(f, P, h['q']['N'][h['a'] : h['e']])]
            fx, fy, a2, b2 = match(im, L, 9, 5)
            s2 = sh + [fx, fy]
            R = [n for n in H if abs(n[3][0] - h['c'][0]) < 45 and abs(n[3][2] - h['c'][2]) < 45]
            Z = zbuf(f, s2, R, X0, Y0, im.width, im.height, 3)
            A = np.asarray(im).astype(np.float32)
            h['d'].append((d, f['name'], fx, fy, round(a2, 1), round(b2, 1)))
            for w in h['ws']:
                m = np.array([w['x'] + w['ux'] * w['L'] / 2, 0, w['z'] + w['uz'] * w['L'] / 2])
                v = f['C'] - m
                cs = (v[0] * w['nx'] + v[2] * w['nz']) / math.hypot(v[0], v[2])
                if cs < 0.35:
                    continue
                top = max(p[1] for p in w['pts'])
                gy = height(m[0] + w['nx'], m[2] + w['nz']) or w['foot'] + 2
                foot = max(w['foot'], min(gy, top - 2))
                nu, nv = max(2, int(w['L'] / PX)), max(2, int((top - foot) / PX))
                uu, vv = np.meshgrid((np.arange(nu) + 0.5) * PX, top - (np.arange(nv) + 0.5) * PX)
                Q = np.stack([w['x'] + w['ux'] * uu + w['nx'] * 0.02, vv, w['z'] + w['uz'] * uu + w['nz'] * 0.02], -1)
                p = proj(f, Q) + s2 - [X0, Y0]
                pic = np.stack([nd.map_coordinates(A[:, :, k], [p[..., 1], p[..., 0]], order=1, mode='nearest') for k in range(3)], -1)
                dist = np.linalg.norm(Q - f['C'], axis=2)
                zz = Z[np.clip((p[..., 1] / 3).astype(int), 0, Z.shape[0] - 1), np.clip((p[..., 0] / 3).astype(int), 0, Z.shape[1] - 1)]
                seen = zz > dist - 0.7
                w.setdefault('pics', []).append((d, pic.clip(0, 255).astype(np.uint8), seen, float(cs), foot, top))
    return hs
