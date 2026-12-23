#!/usr/bin/env python3
"""The street's own name for the label under the minimap and on the big map: CITY=tallinn python3 tools/bake/street_labels.py ESTONIA.osm.pbf

The Land Board's road map (ETAK) names a state road through town by its route: "Tallinna-Viimsi-Randvere tee" for
Pirita tee and Merivälja tee, "Tallinna-Narva tee" for Peterburi tee, Tartu mnt, Pronksi and Narva mnt,
"Jõhvi-Tartu-Valga tee" for Riia, Narva mnt, Puiestee and Aruküla tee in Tartu (Martin 30 Nov 2026: the label read
TALLINNA-VIIMSI-RANDVERE TEE on Pirita tee before the Rummu corner). It also numbers a street's carriageways, parts and
ramps ("Merivälja tee 1", "Paldiski maantee H11", "Pirita tee MS Marjamäe tee", "Muuseumi tänava lõik 1") and names yard
roads by district ("Mustamäe - Tee 26").
- A part of a street the road map knows by that name elsewhere shows that street ("Rävala puiestee 1" -> "Rävala puiestee").
- Otherwise the piece gets the name of the OpenStreetMap street that runs alongside it (within 22 m, the same way, over
  most of its length), written the way the road map writes that street ("Narva mnt" -> "Narva maantee", "Pronksi" ->
  "Pronksi tänav"). OpenStreetMap has the names on the street signs.
- A route outside town has no street name (OpenStreetMap names it "Tallinn — Pärnu — Ikla"): it keeps the route's name.
  A short piece of a route in a junction takes its neighbours' street.
- A yard road that OpenStreetMap does not name gets an empty label: no name shown, as on any other nameless road.
`name` is left as it is, because the road paint and the hand-built places look roads up by it. (This replaced the
hand-written rules of src/world/streetnames.js, #662, which named route 3 north of Tartu's centre Narva maantee.)

Writes `label` into the city's vectors.json, and for Tallinn into its squares' own files (sv/*.json) and svmap.json.
Run it again after any bake or split_sv.py that rewrites those files. The Estonia extract is in the project's shared
folder (estonia-261115.osm.pbf): no OpenStreetMap server answers the cloud session. Needs pyosmium and pyproj.
"""
import collections
import glob
import json
import math
import os
import re
import sys

import osmium
from pyproj import Transformer

from config import CITY, E0, N0

DATA = os.environ.get('DATA_DIR') or os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'data', *({'tallinn': ['tln'], 'parnu': ['prn'], 'rapla': ['rpl']}.get(CITY, [])))
HW = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'service',
      'motorway_link', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link', 'road', 'pedestrian'}
NEAR = 22.0        # metres from the piece's line to the OpenStreetMap street's
SAME_WAY = 0.85    # |cos| of the angle between the two
MOST = 0.6         # share of the piece's length the street must run beside it
ROUTE = re.compile(r'^[\w.]+(?: ?- ?[\w.]+)+ (?:tee|maantee)$')               # Tallinna-Viimsi-Randvere tee, Saha-Loo tee
PART = re.compile(r'(?: (?:H?\d+(?:-\s?\d+)?|\d+,.*)$| MS | - Tee \d+$|(?:lõik|haru|ühendustee|viadukt)\b)')
YARD = re.compile(r' - Tee \d+$')
BASE = re.compile(r'^(.+?) (?:ring\b.*|lõik \d+|haru \d+|MS .*|viadukt.*|H?\d+(?:-\s?\d+)?|\d+,.*)$')   # the street a part belongs to
ABBR = [(' maantee', ' mnt'), (' puiestee', ' pst'), (' tänav', ''), (' tn', ''), ('.', '')]


def norm(n):
    n = n.lower().strip()
    for a, b in ABBR:
        n = n.replace(a, b)
    return re.sub(r'\s+', ' ', n).strip()


def roads_of(path):
    return json.load(open(path))['roads']


files = [os.path.join(DATA, 'vectors.json')]
if CITY == 'tallinn':
    files += sorted(glob.glob(os.path.join(DATA, 'sv', '*.json'))) + [os.path.join(DATA, 'svmap.json')]
docs = {f: json.load(open(f)) for f in files}

# how the road map writes each street: the commonest spelling of each name, as norm() sees it
spell = collections.defaultdict(collections.Counter)
lo = [1e9, 1e9]; hi = [-1e9, -1e9]
for d in docs.values():
    for r in d['roads']:
        if r.get('name'):
            spell[norm(r['name'])][r['name']] += 1
        for x, z in r['pts']:
            lo = [min(lo[0], x), min(lo[1], z)]; hi = [max(hi[0], x), max(hi[1], z)]

tr = Transformer.from_crs(4326, 3301, always_xy=True)
back = Transformer.from_crs(3301, 4326, always_xy=True)
lon0, lat1 = back.transform(E0 + lo[0], N0 - lo[1])
lon1, lat0 = back.transform(E0 + hi[0], N0 - hi[1])
G = 50.0
grid = collections.defaultdict(list)


class H(osmium.SimpleHandler):
    def way(self, w):
        if w.tags.get('highway') not in HW:
            return
        try:
            ll = [(n.lon, n.lat) for n in w.nodes]
        except osmium.InvalidLocationError:
            return
        if not any(lon0 < a < lon1 and lat0 < b < lat1 for a, b in ll):
            return
        nm = w.tags.get('name')
        p = [(e - E0, N0 - n) for e, n in (tr.transform(a, b) for a, b in ll)]
        for a, b in zip(p, p[1:]):
            for gx in range(int(min(a[0], b[0]) // G), int(max(a[0], b[0]) // G) + 1):
                for gz in range(int(min(a[1], b[1]) // G), int(max(a[1], b[1]) // G) + 1):
                    grid[(gx, gz)].append((a, b, nm))


H().apply_file(sys.argv[1], locations=True)


def beside(m, dx, dz):
    bd, bn = NEAR, False                       # False: nothing alongside; None: an unnamed street alongside
    gx, gz = int(m[0] // G), int(m[1] // G)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for a, b, nm in grid.get((gx + i, gz + j), ()):
                vx, vz = b[0] - a[0], b[1] - a[1]
                L = math.hypot(vx, vz)
                if L < 0.5 or abs((vx * dx + vz * dz) / L) < SAME_WAY:
                    continue
                t = max(0.0, min(1.0, ((m[0] - a[0]) * vx + (m[1] - a[1]) * vz) / (L * L)))
                dd = math.dist(m, (a[0] + vx * t, a[1] + vz * t))
                if dd < bd:
                    bd, bn = dd, nm
    return bn


def osm_name(pts, most=MOST):
    votes, tot = collections.Counter(), 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        if L < 0.5:
            continue
        k = max(1, int(L / 10))
        for s in range(k):
            t = (s + 0.5) / k
            votes[beside((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), (b[0] - a[0]) / L, (b[1] - a[1]) / L)] += L / k
            tot += L / k
    if not tot:
        return False
    nm, c = votes.most_common(1)[0]
    return nm if c >= most * tot else False


def written(osm):
    """The OpenStreetMap name as the road map writes that street."""
    s = spell.get(norm(osm))
    if s:
        return s.most_common(1)[0][0]
    n = re.sub(r' mnt$', ' maantee', re.sub(r' pst$', ' puiestee', osm))
    return n if re.search(r'(?:tee|tänav|põik|väljak|allee|plats|tõus|park|sild|rada|viadukt|ring|turg|ülesõit|kaar|käik|tanum)$', n) \
        else n + ' tänav'


count = collections.Counter()
done = {}
for f, d in docs.items():
    for r in d['roads']:
        n = r.get('name')
        r.pop('label', None)
        if not n or len(r['pts']) < 2:
            continue
        if not (ROUTE.match(n) or PART.search(n)):
            continue
        key = (n, tuple(map(tuple, r['pts'])))
        if key not in done:
            o = osm_name(r['pts'])
            lab = None
            base = BASE.match(n)
            base = base and not ROUTE.match(n) and not YARD.search(n) and re.sub(r' tänava\b', ' tänav', base.group(1))
            if base and norm(base) in spell:   # a part of a street the road map knows: that street ("Rävala puiestee 1")
                lab = spell[norm(base)].most_common(1)[0][0]
            elif o and '—' not in o and norm(o) != norm(n):
                lab = written(o)
            elif base:                         # "Merivälja tee 1" where nothing runs beside it: "Merivälja tee"
                lab = written(base)
            elif YARD.search(n):               # a yard road OpenStreetMap does not name
                lab = ''
            done[key] = lab
        lab = done[key]
        if lab is not None:
            r['label'] = lab
            count[(n, lab)] += 1

# a piece of a route that OpenStreetMap could not name on its own (a short piece in a junction) takes the street of
# the pieces of the same route it joins, when they agree
ends = collections.defaultdict(list)
for d in docs.values():
    for r in d['roads']:
        if r.get('name') and ROUTE.match(r['name']) and len(r['pts']) > 1:
            for p in (r['pts'][0], r['pts'][-1]):
                ends[(r['name'], round(p[0]), round(p[1]))].append(r)
for _ in range(3):
    for d in docs.values():
        for r in d['roads']:
            n = r.get('name')
            if not n or 'label' in r or not ROUTE.match(n) or len(r['pts']) < 2:
                continue
            got = {o['label'] for p in (r['pts'][0], r['pts'][-1]) for o in ends[(n, round(p[0]), round(p[1]))]
                   if o is not r and o.get('label')}
            if len(got) == 1:
                r['label'] = got.pop()
                count[(n, r['label'])] += 1

# and one whose neighbours disagree (where one street becomes the next) takes the street beside most of it, or with
# nothing beside it at all (a junction rebuilt since the road map's drawing) the first of its neighbours' streets
had = {id(r) for d in docs.values() for r in d['roads'] if r.get('label')}
for d in docs.values():
    for r in d['roads']:
        n = r.get('name')
        if n and 'label' not in r and ROUTE.match(n) and len(r['pts']) > 1:
            o = osm_name(r['pts'], 0.3)
            if o and '—' not in o and norm(o) != norm(n):
                r['label'] = written(o)
            elif not o:                        # (nothing, or only an unnamed link road)
                got = sorted({o['label'] for p in (r['pts'][0], r['pts'][-1]) for o in ends[(n, round(p[0]), round(p[1]))]
                              if id(o) in had})
                if not got:
                    continue
                r['label'] = got[0]
            else:
                continue
            count[(n, r['label'])] += 1

for f, d in docs.items():
    sv = os.sep + 'sv' in f or f.endswith('svmap.json')
    with open(f, 'w') as fh:
        json.dump(d, fh, ensure_ascii=sv, separators=(',', ':'))
for (n, lab), k in sorted(count.items(), key=lambda kv: -kv[1]):
    print(f'{k:5d}  {n}  ->  {lab or "(no name)"}')
print(sum(count.values()), 'pieces labelled in', len(files), 'files')
