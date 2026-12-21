#!/usr/bin/env python3
"""Hämeenlinna's traffic signs and signals from Digiroad (Finnish Transport Infrastructure Agency, CC BY 4.0).

Digiroad's sign and signal points lie on the road link's middle line at the link's own measure (SIJAINTI_M, along the
link as it is digitised), with the way the sign serves in LIIKSUUNTA: 4 along the digitised way, 3 against it (read off
the data: a speed sign's new limit starts on the side the 4s face away from, and a yield sign at a link's end is a 4).
Each sign is set on the right-hand verge of the traffic it serves (Finland drives on the right), half the road's
Digiroad width plus 1.2 m out, its face turned to the oncoming cars; signs within 1.5 m of each other on the same link
and way share a post (the plates stacked, the first highest). Guidance boards (F), road works (G) and the plates under
signs (I) are left out. A signal stands on the right at the end of the link it is nearest to, facing the cars that
come to the junction.

Faces are the game's sign atlas (src/world/props.js), whose prohibitory and warning signs a Hämeenlinna page paints
with the Finnish yellow field; atlas columns 14, 15 and 16 are 60, 70 and 80 km/h there.

    python3 tools/fin/signs.py /tmp/fin/dr public/data/hml   (also run by bake.py when FIN_DR is set)
"""
import json
import math
import sys

import shapefile
from shapely.geometry import LineString, Point
from shapely import STRtree

X0, N0 = 360365.0, 6765950.0
SIGN0, SIGNAL = 10, 2
FACES = ['speed', 'prohibit', 'noentry', 'mandatory', 'warning', 'yield', 'priority', 'crossing', 'info', 'stop']
SPEED = {50: 0, 40: 10, 30: 12, 20: 12, 60: 14, 70: 15, 80: 16, 100: 16}


def face_of(code, arvo):
    """The atlas column for a Digiroad sign code (the 2020 codes), or None to leave it out."""
    if code == 'C32':
        try:
            v = int(float(arvo))
        except (TypeError, ValueError):
            return None
        return SPEED.get(v, SPEED[min(SPEED, key=lambda s: abs(s - v))])
    if code == 'B5':
        return 5
    if code == 'B6':
        return 9
    if code == 'B1':
        return 6
    if code == 'C17':
        return 2                      # no entry
    if code == 'C37':
        return 18                     # no stopping
    if code in ('C38', 'C39'):
        return 19                     # no parking
    if code.startswith('C') and code not in ('C33', 'C35', 'C40'):
        return 1                      # other prohibitions (turns, weights, heights)
    if code == 'D3.1':
        return 13                     # keep right
    if code == 'D3.3':
        return 22                     # pass either side
    if code in ('D4', 'D5', 'D6', 'D7.1', 'D7.2', 'D7.3'):
        return 21                     # foot and cycle paths
    if code.startswith('D'):
        return 3                      # mandatory direction
    if code == 'E1':
        return 7                      # pedestrian crossing
    if code == 'E6':
        return 11                     # parking
    if code.startswith('A') or code in ('B3', 'B4'):
        return 4                      # warnings
    return None


def links(dr):
    """LINK_ID -> the link's line in game metres, from Digiroad's width segments (which cover nearly every link)."""
    segs, width = {}, {}
    r = shapefile.Reader(f'{dr}/DR_LEVEYS_K')
    for sr in r.iterShapeRecords():
        d = sr.record
        lid = str(d['LINK_ID']).split(':')[0]
        segs.setdefault(lid, []).append((d['ALKU_M'], [(e - X0, N0 - n) for e, n in sr.shape.points]))
        width.setdefault(lid, []).append((d['ALKU_M'], d['LOPPU_M'], (d['ARVO'] or 600) / 100.0))
    out = {}
    for lid, s in segs.items():
        pts = []
        for _, p in sorted(s, key=lambda t: t[0]):
            pts += p if not pts else p[1:]
        if len(pts) >= 2:
            out[lid] = (LineString(pts), width[lid])
    return out


def build(dr, inside=lambda x, z: True):
    L = links(dr)
    ids = list(L)
    tree = STRtree([L[k][0] for k in ids])

    def width_at(lid, m):
        for a, b, w in L[lid][1]:
            if a - 0.5 <= m <= b + 0.5:
                return w
        return 6.0

    def clear(x, z, own):
        """No other link's carriageway under the post."""
        p = Point(x, z)
        for j in tree.query(p.buffer(10.0)):
            lid = ids[j]
            if lid == own:
                continue
            g = L[lid][0]
            if g.distance(p) < width_at(lid, g.project(p)) / 2 + 0.6:
                return False
        return True

    def post(lid, m, along, out_):
        """A place on the right verge of the traffic going `along` (+1 with the link's digitised way) at measure m."""
        g = L[lid][0]
        for back in (0.0, 2.0, 4.0, 6.0, 9.0):
            mm = min(max(m - along * back, 0.0), g.length)
            q = g.interpolate(mm)
            a, b = g.interpolate(max(mm - 1.5, 0.0)), g.interpolate(min(mm + 1.5, g.length))
            tx, tz = (b.x - a.x) * along, (b.y - a.y) * along
            ln = math.hypot(tx, tz)
            if ln < 1e-6:
                return None
            tx, tz = tx / ln, tz / ln
            rx, rz = -tz, tx                     # the driver's right in the game's frame (x east, z south)
            off = width_at(lid, mm) / 2 + out_
            x, z = q.x + rx * off, q.y + rz * off
            if clear(x, z, lid):
                # the face looks back at the oncoming car: bearing of -t (0 = north = -z)
                yaw = math.degrees(math.atan2(-tx, tz)) % 360
                return x, z, yaw
        return None

    groups = {}
    r = shapefile.Reader(f'{dr}/DR_LIIKENNEMERKIT')
    n_in = 0
    for sr in r.iterShapeRecords():
        d = sr.record
        e, n = sr.shape.points[0]
        if not inside(e - X0, N0 - n) or d['TILA'] not in (None, 3):
            continue
        lid = str(d['LINK_ID']).split(':')[0]
        f = face_of(str(d['TYYPPI']), d['ARVO'])
        if f is None or lid not in L:
            continue
        n_in += 1
        along = 1 if d['LIIKSUUNTA'] == 4 else -1
        key = (lid, along, round(d['SIJAINTI_M'] / 1.5))
        groups.setdefault(key, []).append((d['SIJAINTI_M'], f))
    sectors, n_sign, n_post = {}, 0, 0

    def put(kind, x, z, yaw, extra):
        k = f'{math.floor((x + 800) / 640)}_{math.floor((z + 800) / 640)}'
        sectors.setdefault(k, []).extend([kind, round(x, 2), round(z, 2), round(yaw), extra])

    for (lid, along, _), fs in groups.items():
        m = sum(s for s, _ in fs) / len(fs)
        p = post(lid, m, along, 1.2)
        if not p:
            continue
        x, z, yaw = p
        faces = []
        for _, f in fs:                          # one of each face a post, two at most (the first, the most important, on top)
            if f not in faces:
                faces.append(f)
        faces = sorted(faces, key=lambda f: [5, 9, 6, 2, 0, 10, 12, 14, 15, 16].index(f) if f in (5, 9, 6, 2, 0, 10, 12, 14, 15, 16) else 20)[:2]
        for i, f in enumerate(faces):
            put(SIGN0 + f, x, z, yaw, 8 * (len(faces) - 1 - i))
            n_sign += 1
        n_post += 1
    r = shapefile.Reader(f'{dr}/DR_LIIKENNEVALO')
    n_sig = 0
    for sr in r.iterShapeRecords():
        d = sr.record
        e, n = sr.shape.points[0]
        if not inside(e - X0, N0 - n):
            continue
        lid = str(d['LINK_ID']).split(':')[0]
        if lid not in L:
            continue
        g = L[lid][0]
        along = 1 if d['SIJAINTI_M'] > g.length / 2 else -1    # the cars come to the junction at the end it is nearest
        p = post(lid, d['SIJAINTI_M'], along, 0.9)
        if p:
            put(SIGNAL, *p, 0)
            n_sig += 1
    print(' signs %d on %d posts (of %d Digiroad signs drawn), signals %d (Digiroad)' % (n_sign, n_post, n_in, n_sig))
    return sectors


def crossings(dr, inside=lambda x, z: True):
    """Digiroad's crossings (SUOJATIE) and crossing signs (E1) as points on the road's middle line, game metres."""
    out = []
    r = shapefile.Reader(f'{dr}/DR_SUOJATIE')
    for sr in r.iterShapeRecords():
        e, n = sr.shape.points[0]
        if inside(e - X0, N0 - n):
            out.append((e - X0, N0 - n))
    r = shapefile.Reader(f'{dr}/DR_LIIKENNEMERKIT')
    for sr in r.iterShapeRecords():
        e, n = sr.shape.points[0]
        if sr.record['TYYPPI'] == 'E1' and inside(e - X0, N0 - n):
            out.append((e - X0, N0 - n))
    one = []                                     # a crossing's sign on each side and its own point are one crossing
    for p in out:
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 8.0 for q in one):
            one.append(p)
    return one


def write(dr, out_dir, inside=lambda x, z: True):
    json.dump({'faces': FACES, 'stride': 5, 'sectors': build(dr, inside)}, open(f'{out_dir}/props.json', 'w'), separators=(',', ':'))


if __name__ == '__main__':
    meta = json.load(open(f'{sys.argv[2]}/meta.json'))
    have = {(a, b) for a, b, _ in meta['sector']['list']}
    write(sys.argv[1], sys.argv[2], lambda x, z: (math.floor((x + 800) / 640), math.floor((z + 800) / 640)) in have)
