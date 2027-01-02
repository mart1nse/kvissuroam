"""Everything beside and on the Biķernieki lap as the game reads it (tools/riga/bikernieki/README.md, step 4).

    python3 tools/riga/bikernieki/plan.py            -> src/world/riga/bikernieki-plan.json

From the survey (survey/sec*.json: metres along the lap from the start line, metres to the right of its middle; its form is told in the README)
and the painted pieces' own list (things/graffiti.json):
 - kerbs    [side, from, to, how far out it begins, how wide, how high, metres a block, look, 1 where it is level behind]
 - runs     [kind, side, [m, q, m, q ...]]: the walls and fences, laid bay by bay in the game (src/world/riga/biksides.js)
 - things   [model, x, z, yaw, metres over the ground or 0]
 - lines    [look, how wide, [m, q ...]], tarmac [from, to, q, q, look, how dark]
 - areas    rings in game metres by what lies there; houses: the ground of what we have models for (the city's plain blocks there go)
 - solids   [x, z, yaw, half along, half through, how tall]: what a car meets, the walls' bays in one line brought together
Sides are 1 right, -1 left. A wall or a thing that would stand on the tarmac is told and pushed off it.
"""
import glob
import gzip
import json
import os
import re
import struct

import numpy as np
import shapely

import frame as F

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f'{F.ROOT}/src/world/riga/bikernieki-plan.json'
# a run's kind: [metres a bay, its face to its back as a car meets it, how tall], None: nothing to meet
RUN = {
    'block': (2.5, 0, 0.42, 0.65), 'long': (4, 0, 0.42, 0.65), 'mossy': (3, 0, 0.42, 0.65), 'painted': (2.45, 0, 0.4, 0.64), 'jersey': (2.45, 0, 0.62, 0.96), 'jerseygrey': (2.45, 0, 0.62, 0.83), 'pitwall': (5, 0, 0.2, 0.9),
    'panel': (4, 0, 0.2, 0.92), 'scuffpanel': (4, 0, 0.2, 0.92), 'tallpanel': (4, 0, 0.18, 1.2), 'whitewall': (5, 0, 0.4, 0.9), 'oldwall': (5, 0, 0.3, 0.8), 'palewall': (5, 0, 0.3, 0.8), 'limewall': (4, 0, 0.42, 0.65), 'beltwall': (5, 0, 0.46, 0.98), 'beltred': (5, 0, 0.46, 0.98),
    'belttyres': (5, 0, 0.64, 1.05), 'beltlong': (5, 0, 0.64, 1.05), 'tyrestack': (0.64, -0.3, 0.3, 0.95), 'barestack': (0.64, -0.3, 0.3, 0.95), 'tyrered': (0.64, -0.3, 0.3, 0.6), 'tyreblock': (2.4, 0, 1.2, 1.0), 'gwall': (4.6, 0, 0.2, 2.0), 'gravwall': (4.1, 0, 0.18, 0.95), 'creeper': (2.5, None), 'creepred': (2.5, None),
    'pipefence': (2.5, -0.03, 0.05, 1.7), 'catch': (4, -0.05, 0.05, 3), 'trapfence': (4, -0.05, 0.05, 3), 'trapfence6': (6, -0.05, 0.05, 3), 'catchflat': (4, -0.05, 0.05, 3), 'trapflat': (4, -0.05, 0.05, 3), 'chainlink': (3, -0.03, 0.03, 1.7), 'rail2': (4, 0, 0.12, 1.0), 'rail2foot': (4, 0, 0.12, 1.1),
    'rail3': (3, 0, 0.12, 0.95), 'rail3w': (3, 0, 0.12, 0.95), 'whiterail': (5, 0, 0.12, 0.75), 'whiterailshort': (2.7, 0, 0.12, 0.85), 'maroonrail': (4.5, -0.1, 0.05, 1.0), 'crowdbar': (2.3, -0.1, 0.1, 1.05), 'cable': (7, None),
    'cablerail': (4.5, -0.05, 0.05, 1.0), 'stockfence': (2.4, -0.04, 0.04, 2.0), 'edging': (2, None), 'barepanel': (6, 0, 0.2, 1.7), 'quay': (2.5 * 2, None), 'tyrerow': (5.2, 0, 0.68, 0.97),
}
# how high its model stands (m), for the kinds whose height differs from place to place
HIGH = {'barepanel': 1.7, 'block': 0.65, 'long': 0.65, 'mossy': 0.65, 'painted': 0.64, 'jersey': 0.96, 'jerseygrey': 0.83, 'pitwall': 0.9, 'panel': 0.92, 'scuffpanel': 0.92, 'tallpanel': 1.2, 'whitewall': 0.9, 'oldwall': 0.8, 'palewall': 0.8, 'limewall': 0.65, 'pipefence': 1.73, 'catch': 3.3, 'trapfence': 3.16,
        'trapfence6': 3.16, 'catchflat': 3.2, 'trapflat': 3.2, 'chainlink': 1.78, 'rail2': 1.05, 'rail2foot': 1.05, 'rail3': 1.0, 'rail3w': 1.0, 'whiterail': 0.75, 'whiterailshort': 0.85}
# stacks bound to nothing: bodies a car sends off (src/world/riga/biktyres.js), so nothing solid here
FREE = re.compile(r'^tyre(stack|red|block|row|short)\d*$')
# a thing as a car meets it: boxes [u0, u1, v0, v1, tall]; the rest is only seen
ROOM = {
    'gantry': [(-17.7, -16.6, -0.3, 0.8, 9), (16.6, 17.7, -0.3, 0.8, 9)], 'tower': [(-1.9, 2.6, -0.4, 7.4, 9)], 'pitbuilding': [(-10, 6.9, 0, 7.4, 5)], 'mast': [(-2.5, 2.5, -1, 4, 9)],
    'kiosk': [(-2.25, 3.4, -0.2, 3.2, 3)], 'slats': [(-1.4, 1.3, -0.1, 0.7, 2.6)], 'shed': [(-3.15, 3.15, 0, 3.1, 2.6)], 'container': [(-2.7, 2.7, 0, 2.6, 3.2)], 'mastcabs': [(-1.3, 1.3, 0, 2, 2.5)], 'barepole': [(-0.13, 0.13, -0.13, 0.13, 6)], 'cabinets': [(-0.85, 0.85, 0, 0.55, 1.4)],
    'podium': [(-4.4, 2.1, 0, 2.4, 1)], 'scaffold': [(-1.3, 1.3, 0, 1.4, 4)], 'lamp': [(-0.13, 0.13, -0.13, 0.13, 9)], 'flagpole': [(-0.12, 0.12, -0.12, 0.12, 9)], 'flagpole6': [(-0.1, 0.1, -0.1, 0.1, 6)],
    'twinflood': [(-0.1, 0.1, -0.1, 0.1, 6)], 'floodmast': [(-0.3, 0.3, -0.1, 0.5, 9)], 'woodpole': [(-0.14, 0.14, -0.14, 0.14, 7)], 'speakerpole': [(-0.1, 0.1, -0.1, 0.1, 6)], 'pole': [(-0.1, 0.1, -0.1, 0.1, 9)],
    'canopy': [(-12 + 4.8 * i - 0.1, -12 + 4.8 * i + 0.1, v - 0.1, v + 0.1, 3) for i in range(6) for v in (1.25, 4.95)],
    'barrel': [(-1.2, 1.2, 0, 2.3, 2.3)], 'barreltwo': [(-1.2, 1.2, 0, 2.3, 2.3)], 'barreldark': [(-0.85, 0.85, 0, 1.45, 2.2)], 'barrelmoss': [(-1.2, 1.2, 0, 2.3, 2.3)], 'longshed': [(-4.5, 4.5, 0, 2.5, 2.4)], 'bigshed': [(-5, 5, 0, 2.6, 2.7)],
    'chequer': [(-1.1, 1.1, 0, 0.15, 4)], 'chequerred': [(-0.8, 0.8, 0, 0.15, 3)], 'campole': [(-0.9, 0.9, -0.5, 1.2, 2)], 'camdome': [(-0.9, 0.9, -0.5, 1.2, 2)], 'trestle': [(-0.5, 0.5, -0.25, 0.25, 1.1)],
    'maroonrail': [(-2.2, 2.2, -0.12, 0.05, 1)], 'crowdbar': [(-1.1, 1.1, -0.1, 0.1, 1)], 'rustgate': [(-0.6, 0.6, -0.04, 0.04, 2)], 'signal': [(-0.2, 0.2, -0.1, 0.1, 2.2)],
    'cabinet': [(-0.75, 0.75, 0, 0.55, 1.7)], 'cabinet2': [(-1.45, 1.45, 0, 0.95, 1.9)], 'postkiosk': [(-0.9, 0.9, 0, 1.7, 2.3)], 'darkhut': [(-2.7, 2.7, 0, 4.8, 2.85)], 'lowhut': [(-5, 5, 0, 5.5, 2.6)], 'tyreheap': [(-2.4, 2.4, 0.1, 2.8, 0.7)],
    'tubegate': [(-3.4, 5.3, -0.06, 0.06, 1.5)], 'meshgate': [(-2.2, 2.2, -0.05, 0.05, 2)], 'yellowgate': [(-0.5, 0.5, -0.05, 0.05, 2)], 'greengate': [(-2.1, 2.1, -0.04, 0.04, 2)], 'whitebox': [(-0.38, 0.4, -0.4, 0.3, 1.6)],
    'netpost': [(-0.3, 0.3, -0.3, 0.3, 8)], 'lamppole': [(-0.12, 0.12, -0.1, 0.1, 9)], 'tyrestack': [(-0.3, 0.3, -0.3, 0.3, 0.95)], 'tyrered': [(-0.3, 0.3, -0.3, 0.3, 0.6)], 'tyreblock': [(-1.2, 1.2, 0, 1.2, 1)],
    'cov4': [(-12, 12.1, 0.2, 7.1, 4)], 'cov4r': [(-12, 12.1, 0.2, 7.1, 4)], 'cov1': [(-3, 3.1, 0.2, 7.1, 4)], 'cova': [(-0.8, 0.9, 0.2, 7.1, 4)], 'steps': [(-0.7, 0.7, 0.1, 1.8, 1.5)], 'open2': [(-6.2, 6.2, 0.2, 6.5, 3)],
    'open4': [(-12.4, 12.4, 0.2, 6.5, 4)], 'open3': [(-9, 9, 0.2, 6.5, 4)], 'grey': [(-18.1, 18.1, 0.2, 12.3, 5)], 'red4': [(-13.3, 13.3, 0.2, 12.3, 5)], 'main1': [(-12, 13.2, 0.2, 12.3, 5)], 'main2': [(-15, 15.1, 0.2, 12.3, 5)],
    'main3': [(-16.6, 15.1, 0.2, 12.3, 5)], 'speed4': [(-12.1, 12.1, 0.2, 12.2, 5)], 'speed2': [(-6.1, 6.1, 0.2, 12.2, 5)], 'booth': [(-1, 1, 0, 1.5, 2.2)], 'booth4': [(-0.7, 0.7, 0, 1.0, 2.2)], 'boothred': [(-0.7, 0.7, 0, 1.0, 2.2)], 'store': [(-2.5, 2.5, 0, 2.2, 2.3)],
    # (back.py: the houses and sheds behind the track; more.py: small things)
    'waveshed1': [(-12.1, 12.1, -0.2, 6.2, 2.7)], 'waveshed2': [(-9.7, 9.7, -0.2, 6.2, 2.7)], 'posthut': [(-3.3, 3.3, 0, 7, 2.6)], 'garagerow': [(-3.45, 9.35, 0, 21, 3.1)], 'yardhouse': [(-6.9, 7, 0, 23.8, 3.1)],
    'yardback': [(-17.8, 17.8, 11, 18.3, 3.1)], 'platformcabin': [(-2.3, 0.5, 0.1, 1.7, 3.2)], 'netframe': [(-3.9, -3.7, -0.1, 0.1, 4), (3.7, 3.9, -0.1, 0.1, 4)], 'bluebox10': [(-1.5, 1.5, 0, 2.4, 2.6)],
    'powerpole': [(-0.2, 0.2, -0.2, 0.2, 9)], 'redtractor': [(-1.7, 1.8, 0.1, 1.9, 2.2)], 'redroofhouse': [(-3.5, 5.6, 17.6, 33.3, 5)], 'whitecube': [(-3.2, 3.2, 0, 13.3, 9)], 'officehall': [(-35.4, 0, 0, 41, 9), (0, 9.5, 30, 61, 9), (2, 9, 61, 86, 9)], 'terracehouse': [(-26.3, 26.3, 2, 7, 4.5)],
    'tunnelmouth': [(-4.6, 4.6, -0.24, 0.07, 3.1)], 'tunnelwide': [(-5.4, 5.4, -0.24, 0.07, 2.6)], 'yardlamp': [(-0.08, 0.08, -0.08, 0.08, 9)], 'tyrefield': [(-12.6, 7.4, 6.5, 28, 1)],
    'redletters': [(-0.05, 0.05, 0, 0.1, 2.1)], 'whiteboard': [(-0.7, 0.7, 0, 0.1, 2)], 'stonepile': [(-0.9, 0.9, 0, 1.1, 0.8)], 'pipegap': [(-3.05, -2.95, -0.05, 0.05, 1.9), (2.95, 3.05, -0.05, 0.05, 1.9)], 'stump1': [(-0.17, 0.17, 0, 0.3, 1.5)],
    'stump2': [(-0.3, 0.3, 0, 0.6, 1.4)], 'orangebox': [(-0.38, 0.64, 0, 0.44, 1.1)], 'tyreshort1': [(-0.3, 0.3, -0.3, 0.3, 0.6)], 'tyreshort2': [(-0.3, 0.3, -0.3, 0.3, 0.4)], 'tyreshort3': [(-0.3, 0.3, -0.3, 0.3, 0.4)],
}
HOUSES = {'waveshed1', 'waveshed2', 'posthut', 'garagerow', 'yardhouse', 'yardback', 'platformcabin', 'redroofhouse', 'whitecube', 'terracehouse', 'officehall', 'tower', 'pitbuilding', 'kiosk', 'shed', 'container', 'canopy', 'longshed', 'bigshed', 'cov4', 'cov4r', 'cov1', 'open2', 'open4', 'open3', 'grey', 'red4', 'main1', 'main2', 'main3', 'speed4', 'speed2', 'store', 'darkhut', 'lowhut', 'podium'}
FLAT = {'gravpiece1', 'gravpiece2', 'gravpiece3', 'gravpiece4', 'gravpiece5', 'greenpatch', 'redstripes', 'twostripes', 'orangepatch', 'neonmark', 'scrawl', 'scrawlgreen', 'startflake', 'gwallcap', 'gravcap'}
r1, r2, r3 = (lambda v: round(float(v), 1)), (lambda v: round(float(v), 2)), (lambda v: round(float(v), 4))


def models():
    out = {}
    for f in ('bikwalls', 'bikfences', 'bikgraffiti', 'bikpit', 'bikposts', 'bikstands', 'bikback', 'bikmore', 'bikrxwalls', 'bikrxthings'):
        r = gzip.open(f'{F.RIGA}/bake/{f}.bin').read()
        for q in json.loads(r[4:4 + struct.unpack_from('<I', r)[0]]):
            out.setdefault(q['model'], set()).add(f)
    return out


HAVE = models()
half = lambda m: np.interp(np.mod(m, F.LEN), np.arange(F.N + 1) * F.STEP, np.r_[F.W, F.W[:1]]) / 2


def xz(m, q):
    p = F.at(np.atleast_1d(np.asarray(m, float)) % F.LEN, np.atleast_1d(np.asarray(q, float)))
    return np.asarray(p)


def along(m):
    d = xz(m + 0.5, 0)[0] - xz(m - 0.5, 0)[0]
    return d / np.hypot(*d)


def kind(name):
    """a run's kind out of a model's name (block2, block, blockfar -> block)"""
    n = re.sub(r'far$', '', name)
    if n == 'beltwall2' or n == 'beltred':
        return 'beltred'
    if n == 'creeper2':
        return 'creepred'                       # (more of it red than green)
    if n in ('pipefenceb', 'pipefenceend'):
        return 'pipefence'
    return n if n in RUN else re.sub(r'\d+$', '', n)


def turned(m, yaw):
    """the survey's yaw (degrees clockwise from the driving direction to where its front looks) as the game's"""
    t, a = along(m), np.radians(yaw)
    f = np.array([t[0] * np.cos(a) - t[1] * np.sin(a), t[0] * np.sin(a) + t[1] * np.cos(a)])
    return float(np.arctan2(-f[0], -f[1]))


def dense(line, step=1.0):
    line = np.asarray(line, float)
    out = [line[:1]]
    for a, b in zip(line, line[1:]):
        k = max(1, int(np.ceil(np.hypot(*(b - a)) / step)))
        out.append(a + (b - a) * (np.arange(1, k + 1) / k)[:, None])
    return np.concatenate(out)


def astray(line, p):
    """a wall that leaves the course has its places on the map too: as lap metres again, close enough that it runs straight between them"""
    if len(p) != len(line):
        return line
    out = []
    for i in range(len(p) - 1):
        k = max(1, int(np.ceil(np.hypot(*(p[i + 1] - p[i])) / 1.5)))
        for t in np.arange(0 if not i else 1, k + 1) / k:
            w, m = p[i] + (p[i + 1] - p[i]) * t, line[i, 0] + (line[i + 1, 0] - line[i, 0]) * t
            c = np.arange(m - 6, m + 6, 0.05)
            a, u = xz(c, np.zeros(len(c))), xz(c, np.ones(len(c)))
            q = ((w - a) * (u - a)).sum(1)
            j = int(np.hypot(*(xz(c, q) - w).T).argmin())
            out.append((c[j], q[j]))
    return np.array(out)


# the walls of this circuit that give under a car, and how far: KIND in src/world/riga/bikbays.js says the same
GIVE, SOFT = {'belttyres': 0.42}, set()


def behind(q, k, back, side, room):
    """what stands firm behind a run that gives: a box behind each of its bays, on the very chords the game lays them on (baysOf in bikbays.js)"""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    n = max(1, int(np.floor(d[-1] / 5 + 0.5)))
    t = np.linspace(0, d[-1], n + 1)
    e = np.c_[np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])]
    face, out = room + 0.04, []
    way = np.unwrap(np.arctan2(*np.diff(e, axis=0).T[::-1]))
    for i in range(n):
        a, b = e[i], e[i + 1]
        l = np.hypot(*(b - a))
        u = (b - a) / l
        # (inside a bend the boxes would reach past each other's faces)
        cut = [max(0.0, side * np.tan((way[j + 1] - way[j]) / 2)) * face if 0 <= j < n - 1 else 0.0 for j in (i - 1, i)]
        a, b = a + u * cut[0], b - u * cut[1]
        o = np.array([-u[1], u[0]]) * side
        c = (a + b) / 2 + o * (face + back) / 2
        out.append([r2(c[0]), r2(c[1]), r3(np.arctan2(o[0], o[1])), r2(np.hypot(*(b - a)) / 2), r2((back - face) / 2), RUN[k][3]])
    return out


def boxes(pts, face, back, tall, side, off=0.05, long=16.0):
    """the straight pieces of a line of places as boxes, its back away from the track"""
    out, i, n = [], 0, len(pts)
    while i < n - 1:
        j = i + 1
        while j + 1 < n:
            a, b = pts[i], pts[j + 1]
            d = b - a
            l = np.hypot(*d)
            if l > long or l < 1e-6 or np.abs((pts[i:j + 2] - a) @ np.array([-d[1], d[0]]) / l).max() > off:
                break
            j += 1
        a, b = pts[i], pts[j]
        d = b - a
        l = np.hypot(*d)
        i = j
        if l < 0.05:
            continue
        o = np.array([-d[1], d[0]]) / l * side                     # (right of its way is out on the right, if it runs with the lap)
        c = (a + b) / 2 + o * (face + back) / 2
        out.append([r2(c[0]), r2(c[1]), r3(np.arctan2(o[0], o[1])), r2(l / 2 + 0.02), r2((back - face) / 2), tall])
    return out


def instead(S):
    """What a later page of the survey (sec_*.json) has a truer model for: the older entry its note names (`in place of the tyrestack3 there`) goes."""
    old = [q for f, q in zip(sorted(glob.glob(f'{HERE}/survey/sec*.json')), S) if re.search(r'sec\d', f)]
    n = 0
    for q in S:
        if any(q is o for o in old):
            continue
        for t in q.get('things', []) + q.get('runs', []):
            w = re.search(r'in place of (?:the |a )?(\w+)', t.get('note', ''))
            if not w:
                continue
            near = lambda e: abs((e['m'] - t['m'] + F.LEN / 2) % F.LEN - F.LEN / 2) + abs(e['q'] - t['q'])
            if 'line' in t:
                a, b = t['line'][0][0], t['line'][-1][0]
                for o in old:
                    for r in list(o.get('runs', [])):
                        k = [m for m, _ in r['line']]
                        side = np.interp((max(a, min(k)) + min(b, max(k))) / 2, [m for m, _ in t['line']], [q_ for _, q_ in t['line']])
                        if r['model'].startswith(w[1]) and min(b, max(k)) - max(a, min(k)) > 0.6 * (max(k) - min(k)) and abs(side - np.mean([q_ for _, q_ in r['line']])) < 3:
                            o['runs'].remove(r); n += 1
            else:
                best = sorted(((near(e), id(e), e, o) for o in old for e in o.get('things', []) if e['model'] == w[1]), key=lambda v: v[0])
                best = [v for v in best if v[0] < 14][:2] if 'both of them' in t['note'] else [v for v in best if v[0] < 6][:1]
                if best:
                    for v in best:
                        v[3]['things'].remove(v[2]); n += 1
                elif not any(near(e) < 9 for e in q['things'] if e is not t and w[1] in e.get('note', '')):
                    print(f"{t['model']} at m {t['m']}: no {w[1]} there to take away")
    return n


KEEP = {'arrowsign', 'netboard', 'signal', 'whiteplate', 'darkhut'}      # (surer in the survey than on their page)
POLES = re.compile(r'pole|lamp|twinflood|barepole|floodmast')


def settled(P):
    """The modellers set the stands, the pit's things and the posts down by the laser flight (things/*.json): where they have the same thing, their place, turn and height stand for the survey's; what the survey has not
    and the laser does is added."""
    base = lambda n: re.sub(r'^(cov4|cova)r$', r'\1', re.sub(r'\d+$', '', n) if not n.startswith(('cov', 'open', 'main', 'speed', 'red4')) else n).replace('postkiosk', 'kiosk')
    new, pairs = [], []
    for f in ('stands', 'pit', 'posts'):
        for t in json.load(open(f'{HERE}/things/{f}.json'))['things']:
            if base(t['model']) in KEEP or t.get('front') is None:
                continue
            new.append(t)
            reach = 20 if POLES.search(t['model']) else 15
            pairs += [(float(np.hypot(p[1] - t['x'], p[2] - t['z'])), len(new) - 1, i) for i, p in enumerate(P) if base(p[0]) == base(t['model']) and np.hypot(p[1] - t['x'], p[2] - t['z']) < reach]
    a, b = set(), set()
    for d, i, j in sorted(pairs):
        if i in a or j in b:
            continue
        a.add(i)
        b.add(j)
        t = new[i]
        P[j][1:] = [r2(t['x']), r2(t['z']), r3(np.arctan2(-t['front'][0], -t['front'][1])), r2(t.get('y') or 0)]
    more = 0
    for i, t in enumerate(new):
        if i in a or not (POLES.search(t['model']) or t['model'] == 'mastcabs') or not re.search('laser flight|crossed from two|read off two|shape sure|one picture', t['note']) or 'not told from the trees' in t['note']:
            continue
        if any(POLES.search(p[0]) and np.hypot(p[1] - t['x'], p[2] - t['z']) < 8 for p in P) and t['model'] != 'mastcabs':
            continue
        P.append([t['model'], r2(t['x']), r2(t['z']), r3(np.arctan2(-t['front'][0], -t['front'][1])), r2(t.get('y') or 0)])
        more += 1
    return len(b), more


OVERHEAD = {'gantry', 'lights', 'startclock', 'redmarks', 'startlights'}


BACK = 2.8          # m from the rallycross track's border to the cut end of a circuit's wall


def opened(P):
    """The rallycross track (rx/) crosses the circuit's walls in five places: there each wall, fence and thing is taken out as it is there now, its line
    cut where that track's tarmac begins. What stands there for whoever drives the circuit is that track's own business (src/world/riga/bikrxrise.js)."""
    f = f'{F.ROOT}/src/world/riga/bikrx-shape.json'
    if not os.path.exists(f):
        return []
    X, told, runs = F.Track(f), [], []
    for row in P['runs']:
        if len(row) > 5:                                           # (not there while the rallycross is driven)
            runs.append(row)
            continue
        k, s, flat, *tall = row
        d = dense(np.array(flat, float).reshape(-1, 2), 0.25)
        p = xz(d[:, 0], d[:, 1])
        m, _, past = X.of(p[:, 0], p[:, 1], 24.0)
        if k != 'rail3' and past.max() < 2.0 and F.of(p[:, 0], p[:, 1], 24.0)[2].min() > 4:
            told.append(f'{k} at m {flat[0]:.0f}: gone, the rallycross track has a wall of its own there')
            continue
        # (an end of its own that points at that track: as one cut for it)
        points = lambda e, o: k != 'rail3' and past[e] < BACK and past[e] < past[o] - 0.5
        i0 = points(0, min(10, len(d) - 1))
        i1 = points(-1, -min(11, len(d)))
        on = past < np.where((k == 'rail3') & (m > 810) & (m < 904), 2.9, 0.12)      # (a wall of tyres stands before that rail for the rallycross's hairpin)
        if not (on.any() or i0 or i1):
            runs.append(row)
            continue
        told.append(f'{k} at m {flat[0]:.0f}: {on.sum() * 0.25:.1f} m of it opened for the rallycross track')
        i, n = 0, len(d)
        while i < n:
            if on[i]:
                i += 1
                continue
            j = i
            while j + 1 < n and not on[j + 1]:
                j += 1
            after = j + 1
            # (an end that points at that track goes back behind its own row of walls: Martin, 28 Dec 2026, "some barrier ends extending too far")
            if (i or i0) and k != 'rail3':
                while i < j and past[i] < BACK:
                    i += 1
            if (j < n - 1 or i1) and k != 'rail3':
                while j > i and past[j] < BACK:
                    j -= 1
            if (j - i) * 0.25 > 1.2:
                keep = d[np.unique(np.r_[i:j:6, j])]
                runs.append([k, s, [r2(v) for v in keep.reshape(-1)], *tall])
            i = after
    P['runs'] = runs
    keep = []
    for t in P['things']:
        if len(t) < 6 and t[0] not in OVERHEAD and X.of(np.array([t[1]]), np.array([t[2]]), 24.0)[2][0] < 0.5:
            told.append(f'{t[0]} at {t[1]}, {t[2]}: gone for the rallycross track')
        else:
            keep.append(t)
    P['things'] = keep
    return told


def main():
    S = [json.load(open(f)) for f in sorted(glob.glob(f'{HERE}/survey/sec*.json'))]
    G = json.load(open(f'{HERE}/things/graffiti.json'))
    gone = instead(S)
    side = lambda s: 1 if s == 'R' else -1
    told = []
    P = {'kerbs': [], 'sets': {}, 'runs': [], 'things': [], 'lines': [], 'tarmac': [], 'tyremarks': [], 'cracks': [], 'areas': {k: [] for k in ('paved', 'gravel', 'sand', 'earth', 'dust', 'mown', 'leaves')}, 'tones': [], 'houses': [], 'free': [], 'solids': []}
    for q in S:
        for k in q.get('kerbs', []):
            if k['m1'] - k['m0'] < 0.5:
                continue
            look = k.get('style', 'redwhite')
            P['kerbs'].append([side(k['side']), r1(k['m0']), r1(k['m1']), r2(k.get('d', 0) or 0), r2(k['w']), r2(np.clip(k.get('rise', 0.06) or 0.04, 0.02, 0.12)), r2(k.get('block') or 1), look, 1 if k.get('flat') else 0])
        for a in q.get('areas', []):
            if len(a['poly']) < 3:
                continue
            d = np.array(a['poly'], float) if a.get('straight') else dense(a['poly'] + a['poly'][:1], 3.0)[:-1]      # (straight: from corner to corner over the ground, for a field no metres along the lap reach round)
            ring = shapely.Polygon(xz(d[:, 0], d[:, 1])).buffer(0).simplify(0.12)
            for g in getattr(ring, 'geoms', [ring]):
                if g.area < 1:
                    continue
                pts = [[r2(x), r2(z)] for x, z in g.exterior.coords[:-1]]
                P['areas'].setdefault(a['kind'], []).append(pts)
                if a['kind'] == 'paved':
                    P['tones'].append(a.get('tone') or 'old')
        for r in q.get('runs', []):
            k = kind(r['model'])
            if k not in RUN:
                if r['model'] in HAVE and r['model'] in ROOM:      # (a gate of several leaves: as many of it as the line is long)
                    p = xz(*np.array(r['line'], float).T)
                    a, b = p[0], p[-1]
                    u0, u1 = min(e[0] for e in ROOM[r['model']]), max(e[1] for e in ROOM[r['model']])
                    long, u = np.hypot(*(b - a)), (b - a) / np.hypot(*(b - a))
                    if u @ along(r['line'][0][0]) * side(r['side']) < 0:
                        a, u = b, -u                                # (its front to the track, u to the right as one looks at its back: x = X + u cos, z = Z - u sin)
                    n = max(1, round(long / (u1 - u0)))
                    for i in range(n):
                        o = a + u * (long * (i + 0.5) / n - (u0 + u1) / 2)
                        P['things'].append([r['model'], r2(o[0]), r2(o[1]), r3(np.arctan2(-u[1], u[0])), 0])
                elif r['model'] in HAVE:
                    told.append(f"run of {r['model']} at m {r['line'][0][0]}: not a kind that runs")
                else:
                    told.append(f"run of {r['model']} at m {r['line'][0][0]}: no such model")
                continue
            line, s = np.array(r['line'], float), side(r['side'])
            if r.get('xz'):
                line = astray(line, np.array(r['xz'], float))
            d = dense(line)
            out = d[:, 1] * s - half(d[:, 0])
            if out.min() < 0.12:
                told.append(f"{k} {r['side']} m {line[0][0]:.0f}-{line[-1][0]:.0f} stands {-out.min():.2f} m inside the border at m {d[out.argmin(), 0]:.0f}: moved to 0.12 m past it")
                d[:, 1] = np.where(out < 0.12, s * (half(d[:, 0]) + 0.12), d[:, 1])
                line = d[np.unique(np.r_[0:len(d):4, len(d) - 1])]
            row = [k, s, [r1(v) if i % 2 == 0 else r2(v) for i, v in enumerate(line.reshape(-1))]]
            tall = np.clip((r.get('h') or 0) / HIGH[k], 0.62, 1.35) if k in HIGH and r.get('h') else 1
            # (as high as the survey has that stretch: many a wall has sunk. And a wall that is there for a timed lap of the circuit alone says its set: src/world/riga/bikswitch.js)
            P['runs'].append([*row, r2(tall), 0, r['set']] if r.get('set') else row + [r2(tall)] if abs(tall - 1) > 0.05 else row)
            # (and one that gives under a car as the rallycross's do, `soft` in the survey: Martin, 2 Jan 2027, of the drift course: "soften the tire stacks"; src/world/riga/bikbays.js)
            if r.get('soft'):
                SOFT.add((k, row[2][0]))
        for t in q.get('things', []):
            n = t['model']
            if n not in HAVE:
                n2 = f'{n}1'
                if n2 not in HAVE:
                    told.append(f"{n} at m {t['m']}: no such model")
                    continue
                n = n2
            if n in FLAT:
                continue                                            # (from their own list, below)
            name = n
            if len(HAVE[n]) > 1:                                    # (a cabin by the pit wall and a small one by the posts; two wooden poles)
                pit = 'bikpit' in HAVE[n] and (t['m'] < 130 or t['m'] > 3560)
                name = n if pit or n != 'kiosk' else 'postkiosk'
            p = xz(t['m'], t['q'])[0]
            P['things'].append([name, r2(p[0]), r2(p[1]), r3(turned(t['m'], t.get('yaw', 90 if t['q'] < 0 else -90))), r2(t.get('y') or 0)] + ([t['set']] if t.get('set') else []))
        for l in q.get('lines', []):
            P['lines'].append([l['kind'], r2(l.get('w') or 0.12), [r1(v) if i % 2 == 0 else r2(v) for i, v in enumerate(np.array(l['line'], float).reshape(-1))]])
        for t in q.get('tarmac', []):
            if t['kind'] == 'cracks' and t.get('line'):              # (a sealed one whose way is known: laid as a narrow dark line)
                P['lines'].append(['tar', r2(t.get('w') or 0.07), [r1(v) if i % 2 == 0 else r2(v) for i, v in enumerate(np.array(t['line'], float).reshape(-1))]])
                continue
            if t['kind'] in ('tyremarks', 'cracks'):                # (not the road's shade: marks on it, tools/riga/bikernieki/line.py)
                P[t['kind']].append([r1(t['m0']), r1(t['m1']), r2(t['q0']), r2(t['q1']), r2(t.get('dark') or 0)])
                continue
            P['tarmac'].append([r1(t['m0']), r1(t['m1']), r2(t['q0']), r2(t['q1']), t['kind'], r2(t.get('dark') or 0)])
    set_, more = settled(P['things'])
    # ---- no tree where the laser took a mast, a tower or a lamp for one
    for t in P['things']:
        r = {'tunnelmouth': 5.0, 'tunnelwide': 5.5, 'mast': 5.0, 'gantry': 2.0, 'tower': 6.0, 'floodmast': 2.5, 'lamp': 1.8, 'lamppole': 1.8, 'flagpole': 1.5, 'flagpole6': 1.5, 'twinflood': 1.5, 'speakerpole': 1.5, 'pole': 1.5, 'barepole': 1.5, 'yardlamp': 1.8, 'powerpole': 1.8, 'leanpole': 1.5, 'woodpole': 1.2, 'scaffold': 3.0}.get(t[0])
        if r:
            for u, v in ((-17.2, 0.3), (17.2, 0.3)) if t[0] == 'gantry' else ((0, 0), (0, 6), (0, 11)) if t[0].startswith('tunnel') else ((0, 0),):
                x, z = t[1] + u * np.cos(t[3]) + v * np.sin(t[3]), t[2] - u * np.sin(t[3]) + v * np.cos(t[3])
                P['free'].append([[r1(x + r * np.cos(a)), r1(z + r * np.sin(a))] for a in np.arange(8) * np.pi / 4])
    for m, q, r in ((312.5, -23.3, 2.0), (482.6, -14.0, 2.5)):      # (young pines before the covered stands in 2016, gone in 2026)
        x, z = xz(m, q)[0]
        P['free'].append([[r1(x + r * np.cos(a)), r1(z + r * np.sin(a))] for a in np.arange(8) * np.pi / 4])
    # ---- the bushes (plants.json)
    # (none on the rallycross track or the speedway, which came later: two stood in a bend of the rallycross's; Martin, 28 Dec 2026)
    others = []
    for f in ('bikrx', 'speedway'):
        T = json.load(open(f'{F.ROOT}/src/race/{f}.json'))
        n = len(T['L'])
        others += [shapely.Polygon([T['L'][i], T['L'][(i + 1) % n], T['R'][(i + 1) % n], T['R'][i]]).buffer(0.5) for i in range(n)]
    others = shapely.union_all(others)
    P['plants'], rng = [], np.random.default_rng(7)
    for m, q, wide, high, deep, tint, _ in json.load(open(f'{F.ROOT}/tools/riga/bikernieki/plants.json'))['plants']:
        if isinstance(m, list):
            ends = xz(np.array(m, float), np.array(q, float))
            k = max(2, int(round(np.hypot(*(ends[1] - ends[0])) / (wide * 0.8))) + 1)      # (real metres: outside a bend the lap's are much shorter)
            row = [(m[0] + (m[1] - m[0]) * i / (k - 1), q[0] + (q[1] - q[0]) * i / (k - 1)) for i in range(k)]
        else:
            row = [(m, q)]
        for i, (a, b) in enumerate(row):
            e = rng.random(4) if len(row) > 1 else np.full(4, 0.5)
            p, t = xz(a + (e[0] - 0.5) * wide * 0.3, b)[0], along(a)
            if others.distance(shapely.Point(p)) < (wide + deep) / 4:
                continue
            P['plants'].append([tint, r2(p[0]), r2(p[1]), r2(wide * (0.85 + 0.3 * e[1])), r2(high * (0.82 + 0.3 * e[2])), r2(deep * (0.85 + 0.3 * e[3])), r2(np.arctan2(-t[1], t[0])), 0])
    # ---- the painted pieces on the walls that stand there now: each moved onto the face of the nearest run
    walls = [(k, s, dense(np.array(l).reshape(-1, 2), 0.25), more[2:]) for k, s, l, *more in P['runs'] if RUN[k][1] is not None and RUN[k][2] is not None and k not in ('pipefence', 'catch', 'trapfence', 'trapfence6', 'catchflat', 'trapflat', 'chainlink', 'rail2', 'rail2foot', 'rail3', 'rail3w', 'whiterail', 'whiterailshort', 'maroonrail', 'crowdbar', 'creeper', 'cable')] if P['runs'] else []
    for t in G['things']:
        s = side(t['side'])
        near = None
        if t.get('x') is not None:
            m, q, _ = F.of(np.array([t['x']]), np.array([t['z']]))
            want = (float(m[0]), float(q[0]))
        else:
            want = None
        best = 6.0
        for k, w, d, of in walls:
            if w != s:
                continue
            p = xz(d[:, 0], d[:, 1])
            if want is None:
                break
            e = np.hypot(*(p - [t['x'], t['z']]).T)
            if e.min() < best:
                best, i = e.min(), int(e.argmin())
                a, b = p[max(0, i - 2)], p[min(len(p) - 1, i + 2)]
                u = (b - a) / (np.hypot(*(b - a)) or 1)
                near = (p[i], np.array([-u[1], u[0]]) * s, of)
        if near is None:
            told.append(f"painted piece {t['model']} ({t['side']}, {t.get('note', '')[:60]}): no wall by it")
            continue
        p, o, of = near
        yaw = float(np.arctan2(o[0], o[1])) + (0 if 'cap' not in t['model'] else np.radians((t['yaw'] + 90 * s)))
        P['things'].append([t['model'], r2(p[0]), r2(p[1]), r3(yaw), r2(t.get('y') or 0)] + of)
    told += opened(P)
    # ---- what a car meets
    ring = shapely.Polygon(F.L).symmetric_difference(shapely.Polygon(F.R)).buffer(0)
    firm = []
    for i, (k, s, l, *more) in enumerate(P['runs']):
        if RUN[k][1] is None or FREE.match(k):
            continue
        d = dense(np.array(l).reshape(-1, 2), 0.5)
        if (k, l[0]) in SOFT:
            q, s = xz(d[:, 0], d[:, 1]), s if l[0] <= l[-2] else -s
            P['runs'][i] = [k, s, [r2(v) for v in q.reshape(-1)], more[0] if more else 1, 1]
            firm += behind(np.array(P['runs'][i][2]).reshape(-1, 2), k, RUN[k][2], s, GIVE[k])
            continue
        (P['sets'].setdefault(more[2], []) if len(more) > 2 else firm).extend(boxes(xz(d[:, 0], d[:, 1]), RUN[k][1], RUN[k][2], RUN[k][3], s if l[0] <= l[-2] else -s))
    for n, x, z, yaw, y, *_ in P['things']:
        if FREE.match(n):
            continue
        c, s = np.cos(yaw), np.sin(yaw)
        for u0, u1, v0, v1, tall in ROOM.get(n, ROOM.get(re.sub(r'\d+$', '', n), [])):
            u, v = (u0 + u1) / 2, (v0 + v1) / 2
            firm.append([r2(x + u * c + v * s), r2(z - u * s + v * c), yaw, r2((u1 - u0) / 2), r2((v1 - v0) / 2), tall])
        if n in HOUSES:
            for u0, u1, v0, v1, _ in ROOM[n]:
                P['houses'].append([[r1(x + u * c + v * s), r1(z - u * s + v * c)] for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
        if n == 'canopy':
            P['houses'].append([[r1(x + u * c + v * s), r1(z - u * s + v * c)] for u, v in ((-13.2, 0), (13.2, 0), (13.2, 6.1), (-13.2, 6.1))])
    for b in firm:
        c, s = np.cos(b[2]), np.sin(b[2])
        box = shapely.Polygon([(b[0] + u * c + v * s, b[1] - u * s + v * c) for u, v in ((-b[3], -b[4]), (b[3], -b[4]), (b[3], b[4]), (-b[3], b[4]))])
        over = box.intersection(ring).area
        if over > 0.02:
            told.append(f'a box at {b[0]}, {b[1]} (m {float(F.of(np.array([b[0]]), np.array([b[1]]))[0][0]):.0f}) lies {over:.2f} m2 over the tarmac')
    P['solids'] = firm
    json.dump({k: P.pop(k) for k in ('tyremarks', 'cracks', 'houses', 'free')}, open(f'{HERE}/marks.json', 'w'), separators=(',', ':'))      # (for line.py and ground.py, not for the game)
    json.dump(P, open(OUT, 'w'), separators=(',', ':'))
    print('\n'.join(told + [f'{gone} older entries gone for a truer model; {set_} things stand where their page has them, {more} more by the laser']))
    print({k: (len(v) if isinstance(v, list) else {a: len(b) for a, b in v.items()}) for k, v in P.items()}, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
