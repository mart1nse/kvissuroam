"""How a species' tree stands: its stem and limbs grown towards the light and its sprays (sprays.py) set at the ends of the twigs, then the
light worked out for every corner: how much of the sun comes through the rest of the crown from each of four sides and from above, and how
much of the sky. The game takes the sun's real way in the tree's own frame and mixes those (src/trees/skin.js), so a crown is lit on the sun's
side, dark inside and bright where a gap lets the light in, however the copy is turned; nothing of it is worked out on the page.
Broadleaves and pines are grown (space colonisation: Runions, Lane and Prusinkiewicz 2007, "Modeling Trees with a Space Colonization
Algorithm": the crown's room is filled with points a twig may grow to, and each twig goes to the points nearest it); a spruce is whorl on whorl."""
import math
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates, gaussian_filter

TAU = 2 * math.pi
dome = lambda t: np.sin(np.pi * t ** 0.80) ** 0.55
egg = lambda t: np.sin(np.pi * t ** 0.66) ** 0.75
# H, C: the tree's height and crown width (m); base: where the crown starts; R: its half width; shape: the half width up the crown (0..1);
# lobes: how many parts the crown is of; up: how much a twig wants up (or down); stem: the stem's half width at the foot; tilt: how much a spray
# hangs; sprays: cards on a computer and on a phone; size: metres a spray is drawn at, of its own 2
KIND = {
    'lime':   dict(H=16, C=10.0, base=3.0, R=4.7, shape=dome, lobes=13, lobe=0.50, up=0.30, stem=0.25, hang=0.35, sprays=(300, 150), size=(1.00, 1.42), crook=0.10, top=0.72, seed=11),
    'birch':  dict(H=18, C=8.0, base=4.6, R=3.6, shape=egg, lobes=15, lobe=0.44, up=0.62, stem=0.17, hang=1.10, sprays=(330, 165), size=(1.05, 1.45), crook=0.07, top=0.93, seed=5),
    'oak':    dict(H=15, C=13.0, base=2.8, R=6.1, shape=lambda t: np.sin(np.pi * t ** 0.62) ** 0.5, lobes=11, lobe=0.44, up=0.12, stem=0.42, hang=0.10, sprays=(340, 170), size=(1.15, 1.6), crook=0.28, top=0.55, seed=23),
    'aspen':  dict(H=20, C=8.0, base=6.0, R=3.7, shape=lambda t: np.sin(np.pi * t ** 0.85) ** 0.6, lobes=14, lobe=0.42, up=0.45, stem=0.22, hang=0.35, sprays=(300, 150), size=(1.05, 1.5), crook=0.10, top=0.88, seed=37),
    'maple':  dict(H=14, C=10.5, base=2.8, R=5.0, shape=lambda t: np.sin(np.pi * t ** 0.86) ** 0.5, lobes=12, lobe=0.52, up=0.30, stem=0.24, hang=0.30, sprays=(290, 145), size=(1.05, 1.5), crook=0.08, top=0.62, seed=41),
    'elm':    dict(H=17, C=13.0, base=3.6, R=6.0, shape=lambda t: np.sin(np.pi * t ** 1.15) ** 0.6, lobes=12, lobe=0.46, up=0.48, stem=0.34, hang=0.45, sprays=(330, 165), size=(1.12, 1.55), crook=0.14, top=0.55, seed=47),
    'rowan':  dict(H=8.5, C=5.5, base=1.9, R=2.6, shape=lambda t: np.sin(np.pi * t ** 0.85) ** 0.6, lobes=8, lobe=0.52, up=0.50, stem=0.10, hang=0.30, sprays=(200, 105), size=(0.66, 0.92), crook=0.08, top=0.75, seed=53),
    'ash':    dict(H=19, C=11.0, base=3.8, R=5.1, shape=lambda t: np.sin(np.pi * t ** 0.92) ** 0.6, lobes=17, lobe=0.30, up=0.55, stem=0.30, hang=0.15, sprays=(250, 130), size=(1.05, 1.45), crook=0.12, top=0.50, seed=71, open=0.45, airy=0.80),
    # the same leaves on trees that stand open: limbs bare to where the light is, clumps of leaves with sky between them (Martin, 24 Dec 2026:
    # "could there be some which shows more branches under the leaves? ... nice shadows as it lets more sun gom through")
    'lime-open':  dict(H=17, C=10.5, base=3.4, R=4.9, shape=dome, lobes=15, lobe=0.27, up=0.42, stem=0.28, hang=0.30, sprays=(215, 115), size=(1.00, 1.40), crook=0.12, top=0.55, seed=83, open=0.45, airy=0.74),
    'birch-open': dict(H=19, C=8.0, base=5.4, R=3.6, shape=egg, lobes=17, lobe=0.27, up=0.70, stem=0.17, hang=1.00, sprays=(215, 120), size=(1.00, 1.40), crook=0.10, top=0.88, seed=89, open=0.32, airy=0.62),
    'oak-open':   dict(H=16, C=14.5, base=2.6, R=6.8, shape=lambda t: np.sin(np.pi * t ** 0.70) ** 0.5, lobes=17, lobe=0.27, up=0.16, stem=0.50, hang=0.05, sprays=(270, 140), size=(1.12, 1.55), crook=0.36, top=0.42, seed=97, open=0.52),
    'maple-open': dict(H=15, C=11.0, base=2.9, R=5.2, shape=lambda t: np.sin(np.pi * t ** 0.86) ** 0.5, lobes=17, lobe=0.30, up=0.40, stem=0.27, hang=0.25, sprays=(250, 130), size=(1.02, 1.42), crook=0.12, top=0.45, seed=101, open=0.45, airy=0.80),
    # very old ones of parks and avenues (Martin, 26 Dec 2026, of ten ideas for the northern lights cities: "big old park trees"): a stem of a metre through, boughs as thick as
    # other trees, a wide crown; `old`: their wood is Blender's (oldwood.py): up to which height, roots and how far they reach, burls, hollows (height, half width, half height, way round)
    'lime-old':   dict(H=21, C=14.0, base=4.0, R=6.5, shape=dome, lobes=27, lobe=0.33, up=0.36, stem=0.56, hang=0.35, sprays=(400, 195), size=(1.16, 1.66), crook=0.20, top=0.50, seed=127, open=0.26, airy=0.50,
                       old=dict(top=6.2, roots=8, reach=0.9, burls=7, holes=[(2.15, 0.15, 0.27, 1.1), (0.25, 0.16, 0.55, 3.9)], tris=(900, 360))),
    'oak-old':    dict(H=19, C=15.5, base=2.9, R=7.2, shape=lambda t: np.sin(np.pi * t ** 0.66) ** 0.5, lobes=23, lobe=0.28, up=0.14, stem=0.62, hang=0.05, sprays=(370, 185), size=(1.22, 1.72), crook=0.40, top=0.40, seed=131, open=0.42, airy=0.60,
                       old=dict(top=5.4, roots=7, reach=1.1, burls=5, holes=[(2.7, 0.17, 0.24, 4.4), (0.35, 0.20, 0.75, 0.6)], tris=(900, 360))),
    'maple-old':  dict(H=19, C=14.0, base=3.2, R=6.5, shape=lambda t: np.sin(np.pi * t ** 0.80) ** 0.5, lobes=24, lobe=0.33, up=0.34, stem=0.52, hang=0.28, sprays=(370, 185), size=(1.16, 1.66), crook=0.24, top=0.40, seed=139, open=0.32, airy=0.60,
                       old=dict(top=4.8, roots=9, reach=0.8, burls=4, holes=[(1.75, 0.13, 0.32, 2.6)], tris=(900, 360))),
    # the two in bloom (Riga). bloom: flowers on a computer and on a phone, how high a card of one is (m), how many at a twig's end, how far they part. grow: a lilac is grown three times
    # its size, as the steps a twig takes here are a tree's (0.4 m); its boughs part at the ground
    'chestnut': dict(H=16, C=12.5, base=2.7, R=5.8, shape=lambda t: np.sin(np.pi * t ** 0.80) ** 0.42, lobes=17, lobe=0.50, up=0.36, stem=0.30, hang=0.05, sprays=(330, 165), size=(1.10, 1.55), crook=0.10, top=0.62, seed=107, bloom=(410, 190, 0.66, 1, 0.10)),
    'lilac':  dict(H=12.6, C=11.4, base=0.8, R=5.0, shape=lambda t: np.sin(np.pi * t ** 0.88) ** 0.42, lobes=15, lobe=0.44, up=0.62, stem=0.20, hang=0.0, sprays=(230, 120), size=(1.05, 1.45), crook=0.16, top=0.16, seed=113, open=0.02, airy=0.22, limbs=(30, 12), bloom=(440, 180, 1.20, 2, 0.42), grow=3),
    'pine':   dict(H=20, C=8.0, base=11.2, R=3.8, shape=lambda t: np.sin(np.pi * t ** 1.2) ** 0.5, lobes=10, lobe=0.36, up=0.20, stem=0.27, hang=-0.25, sprays=(230, 120), size=(1.05, 1.45), crook=0.26, top=0.93, seed=61, flat=0.45),
    # and pines and spruces with more leaves before their stems, a third of them or so among the others (Martin, 25 Dec 2026: "occasionally from more far away however you might see the
    # tre trunk from bottom all the way to the top, perhaps a for a few trees every now and then add more leaves in front of the trunk, mor on the upperside too perhaps?")
    # mantle: from which share of the height to which, sprays on a computer and on a phone, how far out from the stem they hang (m)
    'pine-full': dict(H=20, C=8.0, base=9.4, R=3.8, shape=lambda t: np.sin(np.pi * t ** 1.1) ** 0.5, lobes=13, lobe=0.40, up=0.20, stem=0.27, hang=-0.20, sprays=(260, 135), size=(1.05, 1.45), crook=0.20, top=0.93, seed=73, flat=0.50, mantle=(0.49, 0.965, 40, 22, 0.55, 1.75)),
    # and in Riga the other pines too, in the place of the plain ones (Martin, 30 Dec 2026, of the wood by Biķernieki: "just afew more branches and leaves covering the trun from half way up"):
    # the plain pine's own crown, some sprays close before its stem, and the stem itself thinner inside its green (slim: by how much), as the spruce's is
    'pine-half': dict(H=20, C=8.0, base=11.2, R=3.8, shape=lambda t: np.sin(np.pi * t ** 1.2) ** 0.5, lobes=10, lobe=0.36, up=0.20, stem=0.27, hang=-0.25, sprays=(230, 120), size=(1.05, 1.45), crook=0.26, top=0.93, seed=61, flat=0.45, mantle=(0.47, 0.95, 46, 26, 0.26, 1.05), slim=0.68),
}

# the greatest of them, a few in each city (Martin, the same day, with a photograph of an old bark: "a few perhaps larger and older trees?"): the crown is the very old ones' own, leaf by leaf, so they
# share its far views and its shadow; the stem under it is half as thick again, fluted, with burls, two hollows and boughs that broke off long ago
KIND['lime-great'] = dict(KIND['lime-old'], stem=0.72, old=dict(top=6.6, roots=11, reach=1.25, burls=6, snags=[(4.3, 2.4, 0.15, 0.9), (3.1, 5.2, 0.12, 0.6)], holes=[(2.35, 0.20, 0.42, 0.9), (0.30, 0.22, 0.78, 3.7)], tris=(1500, 520), bough=3.6))
KIND['oak-great'] = dict(KIND['oak-old'], stem=0.80, old=dict(top=5.8, roots=10, reach=1.5, burls=5, snags=[(3.6, 1.2, 0.18, 1.1), (4.4, 3.9, 0.13, 0.7)], holes=[(2.9, 0.21, 0.34, 4.6), (0.38, 0.27, 0.95, 0.5)], tris=(1500, 520), bough=3.6))


def colonise(c, rng):
    """Points of the crown's lobes, and the tree grown to them: places, and each one's parent."""
    H, base, R = c['H'], c['base'], c['R']; pts = []
    shape = lambda y: R * c['shape'](np.clip((y - base) / (H - base), 1e-3, 1 - 1e-3))
    lean = lambda y: np.stack([0.30 * np.sin(y / H * 2.2 + c['seed']) * c['crook'] * 8, 0.22 * np.sin(y / H * 3.1 + 1 + c['seed']) * c['crook'] * 8], -1)
    L = []
    for i in range(c['lobes']):                                # the lobes: turned round the stem as limbs are, from low to the top
        t = (i + 0.5) / c['lobes']; y = base + (H - base) * (0.13 + 0.80 * t); az = i * 2.39996 + rng.normal(0, 0.25); d = shape(np.array(y)) * (rng.uniform(0.62, 0.84) if c.get('open') else rng.uniform(0.50, 0.72)) * (1 if t < 0.93 else 0.25)
        q = lean(np.array(y)); r = c['lobe'] * R * rng.uniform(0.75, 1.15) * (1 - 0.25 * t)
        L.append((q[0] + math.cos(az) * d, y, q[1] + math.sin(az) * d, r))
    L = np.array(L); n = 2600
    for lx, ly, lz, r in L:
        q = rng.normal(size=(n // len(L), 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q *= (rng.uniform(0.05, 1, len(q)) ** 0.42)[:, None] * r; q[:, 1] *= c.get('flat', 0.80)
        pts.append(q + (lx, ly, lz))
    P = np.vstack(pts); q = lean(P[:, 1]); out = np.hypot(P[:, 0] - q[:, 0], P[:, 2] - q[:, 1])
    P = P[(P[:, 1] > base * 0.9) & (P[:, 1] < H * 0.995) & (out < shape(P[:, 1]) * 1.06)]
    # the stem, then growth
    ys = np.arange(0, H * c['top'], 0.40); s = lean(ys); N = [np.array([s[i, 0], ys[i], s[i, 1]]) for i in range(len(ys))]; par = [-1] + list(range(len(ys) - 1)); step, kill = 0.40, 0.75
    left = P.copy(); trunk = len(N); dirs = [np.array([0, 1.0, 0])] * trunk
    first = int(base * 0.72 / 0.40)
    for it in range(90):
        if not len(left): break
        A = np.array(N); T = cKDTree(A[first:]); dist, idx = T.query(left); idx = idx + first
        ok = dist < 6.0
        if not ok.any(): break
        push = np.zeros_like(A); np.add.at(push, idx[ok], (left[ok] - A[idx[ok]]) / dist[ok][:, None]); who = np.nonzero(np.abs(push).sum(1))[0]
        for i in who:
            d = push[i] / (np.linalg.norm(push[i]) + 1e-9) + np.array([0, c['up'] * 0.55, 0]) + rng.normal(0, 0.16 + c['crook'], 3) + dirs[i] * (0.45 if i >= trunk else 0.0); d /= np.linalg.norm(d)
            q = N[i] + d * step
            N.append(q); par.append(int(i)); dirs.append(d)
        T = cKDTree(np.array(N)); dist, _ = T.query(left); left = left[dist > kill]
    return np.array(N), np.array(par), trunk, lean, L


def grown(name, lite, pic=None):
    c = KIND[name]; rng = np.random.default_rng(c['seed']); N, par, trunk, lean, lobes = colonise(c, rng); n = len(N)
    kids = [[] for _ in range(n)]
    for i in range(1, n):
        if par[i] >= 0: kids[par[i]].append(i)
    load = np.zeros(n)
    for i in range(n - 1, -1, -1):                              # (a child always stands after its parent)
        load[i] = max(load[i], 0) + (1 if not kids[i] else 0)
        if par[i] >= 0: load[par[i]] += load[i]
    bare = c.get('open', 0); rad = 0.0088 * load ** 0.58 if bare else 0.0075 * load ** 0.47; rad = np.minimum(rad, c['stem'] * 0.62); fine = rad
    ys = N[:trunk, 1]; stem = 0.022 + c['stem'] * np.clip(1 - ys / (c['H'] * c['top']), 0, 1) ** 0.85
    if 'slim' in c: stem *= 1 - c['slim'] * np.clip((ys / c['H'] - 0.50) / 0.14, 0, 1)
    if bare:                                                   # (an open tree's wood is seen: a bough as thick as what it carries, and a stem that keeps its girth until boughs take their share)
        rad = np.minimum(0.0088 * load ** 0.70, c['stem'] * 0.62); stem = (0.022 + c['stem']) * np.sqrt(load[:trunk] / load[0]) * (1 - 0.42 * ys / ys[-1])
    if 'old' in c:                                             # (an old tree's boughs: thick, and bent slowly, not at every joint)
        rad = np.minimum(0.0125 * load ** 0.70, c['stem'] * 0.60)
        for _ in range(5):
            M = N.copy()
            for i in range(trunk, n):
                if kids[i]: M[i] = 0.5 * N[i] + 0.25 * N[par[i]] + 0.25 * N[max(kids[i], key=lambda q: load[q])]
            N = M
    rad = rad.copy(); rad[:trunk] = np.maximum(rad[:trunk] * 0.8, stem); rad[0] *= 1.40; rad[1] *= 1.06
    # the limbs drawn: chains from fork to fork, the thickest first
    chains = []
    def chain(i):
        q = [par[i], i] if par[i] >= 0 else [i]
        while kids[q[-1]]: q.append(max(kids[q[-1]], key=lambda k: load[k]))
        return q
    seen = np.zeros(n, bool); seen[:trunk] = True; todo = sorted(range(trunk, n), key=lambda i: -load[i])
    for i in todo:
        if seen[i]: continue
        q = chain(i); [seen.__setitem__(k, True) for k in q]; chains.append(q)
    want = c['limbs'][1 if lite else 0] if 'limbs' in c else (24 if lite else 62) if 'old' in c else (26 if lite else 84) if bare else 12 if lite else 30
    chains = [q for q in chains if fine[q[1]] > (0.0086 if bare and not lite else 0.0098 if bare else 0.0105)][:want]
    up = [*range(0, trunk - 2, 3), trunk - 1]; limbs = [(N[up], rad[up], 5 if lite else 8)]
    for q in chains:
        k = [q[0], *q[1::(4 if 'old' in c and rad[q[1]] < 0.09 else 3) if len(q) > 6 else 2]]; k = k if k[-1] == q[-1] else k + [q[-1]]; rr = rad[k].copy(); rr[0] = rr[1] * 1.1
        limbs.append((N[k], rr, 3 if rad[q[1]] < 0.075 or lite else 7 if 'old' in c and rad[q[1]] > 0.13 else 5))
    # the sprays: at the twigs' ends first, then along the thin ones, evenly over the crown
    thin = np.array([i for i in range(trunk, n) if fine[i] < 0.034]); tips = np.array([not kids[i] for i in thin]); many = c['sprays'][1 if lite else 0]; size = c['size'][1 if lite else 0]
    if bare:                                                    # (an open crown: no leaves in its middle, nor on the under side of a limb)
        q = lean(N[thin, 1]); out = np.hypot(N[thin, 0] - q[:, 0], N[thin, 2] - q[:, 1]) / np.maximum(0.4, c['R'] * c['shape'](np.clip((N[thin, 1] - c['base']) / (c['H'] - c['base']), 1e-3, 1 - 1e-3)))
        far = np.maximum(out, (N[thin, 1] - c['base']) / (c['H'] - c['base']) * 1.02); ok = far + rng.normal(0, 0.06, len(thin)) > bare; thin, tips = thin[ok], tips[ok]
    order = np.concatenate([rng.permutation(thin[tips]), rng.permutation(thin[~tips])]); A = N[order]
    lo, hi, over = 0.05, 3.0, None
    for _ in range(16):                                         # the gap between two sprays that leaves as many as wanted
        gap = (lo + hi) / 2; keep = []; T = cKDTree(A); dead = np.zeros(len(A), bool)
        for j in range(len(A)):
            if dead[j]: continue
            keep.append(j); dead[T.query_ball_point(A[j], gap)] = True
        if len(keep) > many: lo, over = gap, keep
        else: hi, best = gap, keep
    if over and len(best) < many * 0.85: best = over[:many]                # (the nodes stand 0.4 m apart: a hair's more of a gap can leave half as many)
    keep = best; cards = []; mid = c['base'] + (c['H'] - c['base']) * 0.45
    for j in keep:
        i = order[j]; p = N[i]; d = p - N[par[i]]; d /= np.linalg.norm(d) + 1e-9; q = lean(np.array(p[1])); axis = np.array([q[0], mid, q[1]])
        out = (p - axis) * np.array([1, 0.8, 1]); lay = np.linalg.norm(out); out /= lay + 1e-9
        way = d * 0.5 + out * 0.75 + np.array([0, 0.25 - c['hang'] * 0.9, 0]) + rng.normal(0, 0.26, 3); way /= np.linalg.norm(way)
        face = out * 0.55 + np.array([0, 0.62, 0]) + rng.normal(0, 0.55, 3); s = size * rng.uniform(0.82, 1.15)
        # (the bare branches of an airy spray stand towards the stem, the full ones at the outside, where the light is)
        airy = rng.random() < (c.get('airy', 0.62) if bare else 0.12)
        cards.append((p - way * (0.62 if airy else 0.42) * s, way, face, s, 2 if airy and 'bloom' in c else int(rng.integers(0, 2)) + (2 if airy else 0), c['hang'] * 0.45 + rng.normal(0.10, 0.12)))
    if 'bloom' in c:                                            # (the flowers: upright at the ends of the outer twigs and of their side ones, two sheets crossed each, evenly over the crown)
        many, few, tall, pair, part = c['bloom']; k = few if lite else many; tall *= 1.18 if lite else 1.0; at = []
        for foot, way, face, s, cell, droop in cards:
            side = np.cross(way, face); side /= np.linalg.norm(side) + 1e-9
            for a, b in ((1.80, 0.0), (1.62, 0.16), (1.62, -0.16), (1.45, 0.38), (1.45, -0.38), (1.10, 0.50), (1.10, -0.50), (0.80, 0.42), (0.80, -0.42)):
                x, y = CELL[cell]; x += 192 + int(b * 256); m = x + 2 * (CELL[cell][0] + 192 - x); y += 512 - int(a * 256)          # (only where the spray has leaves, turned either way)
                if min(pic[y - 6:y + 7, x - 6:x + 7].mean(), pic[y - 6:y + 7, m - 6:m + 7].mean()) < 0.6: continue
                t = a / 2; q = foot + way * a * s + side * b * s - face * droop * 2 * s * t * t - np.array([0, 1.0, 0]) * max(0, droop) * 0.7 * s * t * t
                m = lean(np.array(q[1])); o = q - np.array([m[0], mid, m[1]]); far = np.hypot(o[0], o[2]) / max(0.4, c['R'] * c['shape'](np.clip((q[1] - c['base']) / (c['H'] - c['base']), 1e-3, 1 - 1e-3)))
                if far > 0.72 or q[1] > c['H'] * 0.86: at.append((q, o / (np.linalg.norm(o) + 1e-9)))
        P = np.array([q for q, _ in at]); order = rng.permutation(len(P)); T = cKDTree(P); lo, hi = 0.05, 4.0
        for _ in range(16):
            gap = (lo + hi) / 2; keep = []; dead = np.zeros(len(P), bool)
            for j in order:
                if not dead[j]: keep.append(j); dead[T.query_ball_point(P[j], gap)] = True
            lo, hi, best = (gap, hi, keep) if len(keep) * pair > k else (lo, gap, keep)
        for j in best:
            q, o = at[j]; turn = rng.uniform(0, TAU); s = tall / 2 * rng.uniform(0.78, 1.12)
            for i in range(pair):
                r, z = (part * rng.uniform(0.25, 1.1), 1 if not i else rng.uniform(0.55, 0.92)) if pair > 1 else (0, 1); x = np.array([math.cos(turn), 0, math.sin(turn)]) * (r if i else -r); w = np.array([0, 1.0, 0]) + o * np.array([0.34, 0, 0.34]) + x + rng.normal(0, 0.09, 3); w /= np.linalg.norm(w); n = 4 + int(rng.integers(0, 6)); az = rng.uniform(0, TAU)
                for e in (0, 1): cards.append((q - w * 0.05 * tall, w, np.array([math.cos(az + e * math.pi / 2), 0, math.sin(az + e * math.pi / 2)]), s * z, n, 0.0, 0.0, 2 / 3))
    if 'mantle' in c:                                           # (leaves close round the stem on every side, more of them higher up)
        y0, y1, many, few, near, wide = c['mantle']; k = few if lite else many
        for j in range(k):
            t = ((j + rng.uniform(0, 1)) / k) ** 0.8; y = c['H'] * (y0 + (y1 - y0) * t); az = j * 2.39996 + rng.normal(0, 0.35); o = np.array([math.cos(az), 0, math.sin(az)]); q = lean(np.array(y))
            side = np.array([-o[2], 0, o[0]]) * (1 if rng.random() < 0.5 else -1); way = side * rng.uniform(0.35, 1.0) + np.array([0, rng.uniform(0.15, 0.9), 0]) + o * rng.uniform(0.1, 0.5); way /= np.linalg.norm(way)
            s = size * rng.uniform(0.74, 1.0) * (1 - 0.25 * t); p = np.array([q[0], y, q[1]]) + (o * rng.uniform(near, wide) + side * rng.normal(0, 0.40)) * (1 - 0.55 * t)
            cards.append((p - way * s, way, o + np.array([0, 0.35, 0]) + rng.normal(0, 0.22, 3), s, int(rng.integers(0, 2)), 0.08))
    return c, limbs, cards, None


def spruce(name, lite):
    """Norway spruce: whorl on whorl, the boughs sagging and lifting at their ends, every bough a run of sprays laid flat with its twigs hanging."""
    c = dict(H=20, C=7.0, base=0.9, stem=0.21, top=0.985, R=3.3); rng = np.random.default_rng(7); H = c['H']; limbs, cards, marks = [], [], []
    ys = np.linspace(0, H * c['top'], 7); r = 0.012 + c['stem'] * np.clip(1 - ys / H, 0, 1) ** 0.95; r[0] *= 1.35; r *= 1 - 0.45 * np.clip((ys / H - 0.28) / 0.2, 0, 1)      # (inside its green a stem as thick as it is showed as a dark line up the tree)
    limbs.append((np.stack([ys * 0, ys, ys * 0], 1), r, 6 if lite else 8)); marks.append(0)
    cone = lambda y: max(0.16, 3.25 * max(0, 1 - (y - c['base']) / (H - c['base'])) ** 0.80)
    y, k = c['base'] + 0.3, 0
    while y < H - 0.9:
        t = (y - c['base']) / (H - c['base']); R = cone(y); n = (5 if lite else 6) if t < 0.62 else (4 if lite else 5) if t < 0.86 else 3; turn = k * 0.8 + rng.uniform(0, 0.5)
        for j in range(n):
            az = turn + j / n * TAU + rng.normal(0, 0.13); L = R * rng.uniform(0.80, 1.12); o = np.array([math.cos(az), 0, math.sin(az)]); sag = 0.42 * (1 - t) - 0.30 * t
            yy = y + rng.normal(0, 0.12); line = lambda u, o=o, L=L, yy=yy, sag=sag: np.array([0, yy, 0]) + o * L * u + np.array([0, L * (-sag * u + 0.30 * u ** 2.6 * (1 - t)), 0])
            if L > 2.0 and j % 2 == 0 and not lite: limbs.append((np.array([line(0.02), line(0.45), line(0.9)]), np.array([0.030, 0.020, 0.007]) * (0.6 + 0.4 * (1 - t)), 3)); marks.append(yy / H)
            m = max(1, round(L / (1.75 if lite else 1.35)))
            for q in range(m):                                  # the sprays along it, the last one its tip
                u = (q + 0.22) / m; p = line(u); way = line(min(1, u + 0.1)) - p; way /= np.linalg.norm(way); s = max(0.40 - 0.18 * max(0, (t - 0.8) / 0.2), min(1.1, (L * (1 - u) * 0.62 if q == m - 1 else L / m * 0.85)) * (1.18 if lite else 1.0))
                side = np.cross(way, [0, 1.0, 0]); face = np.array([0, 1.0, 0]) + side * rng.normal(0, 0.35)
                cards.append((p - way * 0.12, way, face, s * rng.uniform(0.92, 1.12), int(rng.integers(0, 2)), 0.10, yy / H))
                if L > 0.9 and q < m - 1:                       # and its curtain: the hanging twigs, seen from the side
                    dn = np.array([0, -1.0, 0]) + way * 0.42 + side * rng.normal(0, 0.15); dn /= np.linalg.norm(dn)
                    cards.append((p + way * 0.25 * s + np.array([0, 0.10, 0]), way, np.cross(way, dn) * (1 if rng.random() < .5 else -1), s * rng.uniform(0.85, 1.05), 2 + int(rng.integers(0, 2)), 0.05, yy / H))
                elif L > 0.5:                                   # at its end the curtain hangs across it, as a skirt round the tree: what hides the stem from every side
                    ac = np.array([-o[2], 0, o[0]]) * (1 if rng.random() < .5 else -1) + o * rng.normal(0, 0.30); ac /= np.linalg.norm(ac); dn = np.array([0, -1.0, 0]) + o * rng.uniform(0.1, 0.45); dn /= np.linalg.norm(dn)
                    a = max(0.55, s); cards.append((p + way * s * rng.uniform(0.1, 0.7) - ac * a + np.array([0, 0.16, 0]), ac, np.cross(ac, dn), a, 2 + int(rng.integers(0, 2)), 0.0, yy / H))
        if name == 'spruce-full' and t < 0.93:                  # (twigs hanging across close before the stem, on every side)
            for j in range(3):
                az = turn + 0.5 + j / 3 * TAU + rng.normal(0, 0.25); o = np.array([math.cos(az), 0, math.sin(az)]); ac = np.array([-o[2], 0, o[0]]) * (1 if rng.random() < .5 else -1); dn = np.array([0, -1.0, 0]) + o * 0.30; dn /= np.linalg.norm(dn)
                a = float(np.clip(0.42 * R, 0.42, 1.0)) * rng.uniform(0.85, 1.1); cards.append((np.array([0, y + 0.22, 0]) + o * (0.26 + 0.16 * R * rng.uniform(0.5, 1.2)) - ac * a, ac, np.cross(ac, dn), a, 2 + int(rng.integers(0, 2)), 0.0, y / H))
        y += (0.80 if lite else 0.62) * (1.15 - 0.45 * t); k += 1
    for j in range(3): cards.append((np.array([0, H - 1.50, 0]), np.array([0.03, 1.0, 0.02]), np.array([math.cos(j * 2.1), 0, math.sin(j * 2.1)]), 0.80, 0, 0.0, 1.0, 0.5))      # (its leader: a point, not a tuft)
    # dry stubs under the green of a spruce grown in a wood (shown only there: a negative mark, src/world/realtrees.js WOOD_GROWN), none so low that it
    # would come out through the sacks tied round the stems beside Tallinn's lap (2.1 m, on a tree of 14 m and more)
    for j in range(8 if lite else 18):
        yy = rng.uniform(3.8, 0.42 * H); az = rng.uniform(0, TAU); o = np.array([math.cos(az), 0, math.sin(az)]); L = rng.uniform(0.4, 1.5)
        limbs.append((np.array([o * 0.12 + (0, yy, 0), o * L + (0, yy - rng.uniform(0.05, 0.5), 0)]), np.array([0.024, 0.006]), 3)); marks.append(-yy / H)
    return c, limbs, cards, marks


# ---- corners: place, where on the picture, which way the crown faces there, light and what it is
CELL = [(0, 0), (384, 0), (0, 512), (384, 512)]; A = 1024.0; M = 5            # a spray's cell in the picture (px, from its top left)
CELL += [(384 + n % 3 * 128, 768 - n // 3 * 256) for n in range(6)]          # and the six flowers of a kind in bloom, in its fourth (sprays.py blooms)
BARK = (772.0, 1020.0)


def build(name, lite, cover, pic=None):
    c, limbs, cards, marks = spruce(name, lite) if name.startswith('spruce') else grown(name, lite, pic); rng = np.random.default_rng(99)
    H, C = c['H'], c['C']; V, UV, N, K, W, F = [], [], [], [], [], []; nv = 0
    mid = c['base'] + (H - c['base']) * 0.42; line = limbs[0]; wood = None
    if 'old' in c:                                             # (the stem with the feet of its boughs is one body: oldwood.py)
        import oldwood
        wood, limbs = oldwood.old_wood(c, limbs, lite, c['seed'])
    for li, (p, r, sides) in enumerate(limbs):
        p = np.asarray(p, float); r = np.asarray(r, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
        ref = np.where(np.abs(d[:, 1:2]) > 0.9, [[1.0, 0, 0]], [[0, 1.0, 0]]); u = np.cross(ref, d); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(d, u)
        ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); a = np.arange(sides + 1) / sides * TAU
        n = u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]; v = p[:, None] + n * r[:, None, None]
        turns = max(1, round(TAU * r[0] / 0.9)) if li == 0 else 1; k = np.arange(sides + 1) / sides * (1 if li == 0 else 0.35); x = BARK[0] + (BARK[1] - BARK[0]) * k
        uv = np.stack([np.broadcast_to(x[None], v.shape[:2]) / A, np.broadcast_to((ln / (4.0 if li == 0 else 2.6) + li * 0.37 % 1)[:, None], v.shape[:2])], -1)
        i, j = np.meshgrid(np.arange(len(p) - 1), np.arange(sides), indexing='ij'); q = nv + i * (sides + 1) + j; q = q.ravel(); s1 = sides + 1
        F.append(np.concatenate([np.stack([q, q + 1, q + s1], 1), np.stack([q + 1, q + s1 + 1, q + s1], 1)]))
        V.append(v.reshape(-1, 3)); UV.append(uv.reshape(-1, 2)); N.append(n.reshape(-1, 3)); K.append(np.full(v.shape[0] * v.shape[1], 0.04 if 'old' in c else 0.0)); W.append(np.full(len(K[-1]), marks[li] if marks else 0.0)); nv += len(K[-1])
    if wood:
        q = wood; V.append(q['V']); UV.append(np.stack([(BARK[0] + (BARK[1] - BARK[0]) * q['UV'][:, 0]) / A, q['UV'][:, 1]], 1)); N.append(q['N']); W.append(np.zeros(len(q['V']))); F.append(q['F'] + nv)
        K.append(0.03 + 0.37 * q['moss']); body = slice(nv, nv + len(q['V'])); nv += len(q['V'])      # (under a half it is wood, and how much of it moss and lichen have: src/trees/skin.js)
    leaf0 = nv; area = []
    for cd in cards:
        foot, way, face, s, cell, droop = cd[:6]; side = np.cross(way, face); side /= np.linalg.norm(side) + 1e-9; face = np.cross(side, way)
        w, h = 1.5 * s * (cd[7] if len(cd) > 7 else 1), 2.0 * s; flip = 1 if rng.random() < 0.5 else -1; rows = 2 if lite or cell > 3 or name.startswith('spruce') or rng.random() < 0.55 else 3
        x0, y0 = CELL[cell]; wc, hc, m = (192, 512, M) if cell < 4 else (64, 256, 2); v, uv = [], []
        for j in range(rows):
            t = j / (rows - 1); mc = foot + way * h * t - (face * droop * h * t * t) + (np.array([0, -1.0, 0]) * max(0, droop) * h * 0.35 * t * t)
            for sd in (-0.5, 0.5):
                v.append(mc + side * sd * w * flip); uv.append(((x0 + wc + sd * 2 * (wc - m)) / A, 1 - (y0 + hc - m - t * (hc - 2 * m)) / A))
        v = np.array(v); b = nv; f = []
        for j in range(rows - 1): f += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 2), (b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2)]
        cr = (v - (0, mid, 0)) * (1, 0.75, 1); cr[:, 1] += 0.22 * c['R']; cr /= np.linalg.norm(cr, axis=1)[:, None]
        V.append(v); UV.append(np.array(uv)); N.append(cr); K.append(np.ones(len(v))); W.append(np.full(len(v), cd[6] if len(cd) > 6 else 0.0)); F.append(np.array(f)); nv += len(v)
        area.append((v, cover[min(cell, 3)] * w * h, cell))
    if 'bloom' in c: H = max(H, max(float(v[:, 1].max()) for v in V))              # (the topmost flowers stay in the far form's picture)
    V, UV, N, K, W, F = np.vstack(V), np.vstack(UV), np.vstack(N), np.concatenate(K), np.concatenate(W), np.vstack(F)
    # the leaves as a cloud of so many square metres a cubic metre
    g = 0.40; lo = np.array([V[:, 0].min(), 0, V[:, 2].min()]) - 1.2; dim = np.ceil((V.max(0) + 1.2 - lo) / g).astype(int); D = np.zeros(dim)
    for v, a, _ in area:
        t, s = np.meshgrid(np.linspace(0.12, 0.95, 5), np.linspace(0.12, 0.88, 4)); foot0, foot1, e0, e1 = v[0], v[1], v[-2], v[-1]; t, s = t.ravel()[:, None], s.ravel()[:, None]
        q = (foot0 * (1 - s) + foot1 * s) * (1 - t) + (e0 * (1 - s) + e1 * s) * t; i = np.clip(((q - lo) / g).astype(int), 0, dim - 1); np.add.at(D, tuple(i.T), a / 20 / g ** 3)
    D = gaussian_filter(D, 0.7)
    def through(P, d, k=0.26 if name.startswith('spruce') else 0.42, far=9.0):
        d = np.asarray(d, float); d /= np.linalg.norm(d); s = np.arange(0.35, far, 0.40); q = (P[:, None] + d * s[None, :, None] - lo) / g - 0.5
        return np.exp(-k * 0.40 * map_coordinates(D, q.reshape(-1, 3).T, order=1, mode='constant').reshape(len(P), -1).sum(1))
    e = 0.30                                                     # (the sun stands some 17 to 30 degrees up: each side's light comes a little from above)
    L = np.stack([through(V, (1, e, 0)), through(V, (-1, e, 0)), through(V, (0, e, 1)), through(V, (0, e, -1)), through(V, (0, 1, 0))], 1)
    S = np.zeros(len(V)); tot = 0
    for i in range(26):
        y = 1 - (i + 0.5) / 26 * 1.30; r = math.sqrt(max(0, 1 - y * y)); a = i * 2.39996; w = (0.45 + 0.55 * max(0, y)) if y > 0 else 0.20; S += w * through(V, (r * math.cos(a), y, r * math.sin(a)), far=7.0); tot += w
    S /= tot
    foot = K < 0.5
    S[foot] = S[foot] * (0.55 + 0.45 * np.clip(V[foot, 1] / 0.7, 0, 1))       # (a stem's foot stands in its own dark)
    if wood: S[body] *= wood['sky']; L[body] *= wood['side']
    tris = {'all': len(F), 'cards': len(cards), 'limbs': len(limbs)}
    k = c.get('grow', 1)
    return dict(V=V / (C, H, C), UV=UV, N=N, K=K, W=W, F=F, L=L, S=S, H=H / k, C=C / k, stats=tris, stem=[[*(np.array(q) / (C, H, C)), rr / C] for q, rr in zip(line[0], line[1])],
                half=float(np.percentile(np.hypot(V[leaf0:, 0], V[leaf0:, 2]) / C, 99.5)), top=float(V[:, 1].max() / H), marked=marks is not None)
