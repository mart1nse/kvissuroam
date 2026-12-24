"""A town's lamps, posts, signs and benches where they really stand. The survey (Mapillary's map features) puts them down from dash camera pictures:
two to ten metres off, often on the tarmac, and twice where two drives went by. A low laser flight has every post itself, to a few centimetres.

    python3 tools/attach/street.py rongu [poles.json]

poles.json: the flight's thin upright things, [{x, z, h, arm: [reach, bearing]}] (once: tools/<town>/posts.json keeps x, z, height and arm).
tools/<town>/street.json is written by hand: `parts`, each a ring on the map and all that stands in it ([kind, x, z, yaw, extra], the kinds of
src/world/props.js; a sign of the survey's stays there only at a post of the flight's within 4 m that the list has not), and `not`, zebra
crossings of the road register that are not on the road, and `zebras`, those it lacks ([x, z]; zebras.py reads both), and `stone`: yards laid with
paving blocks where the map says tarmac ([x, z, [r, g, b]], a place in the yard and its blocks' colour). Elsewhere:
  - a sign goes to the nearest post of 1.7 to 4.3 m within 6 m, a lamp or a pole to the nearest one of 5 to 12.5 m within 8; two signs of a kind
    never share a post, nor do two lamps, and a second one of the same kind within 5 m of a set one goes
  - what found no post and stands on a carriageway goes out to its edge, half a metre behind the kerb.
The survey's own list is kept in tools/<town>/survey.json, so a second run starts from the same one. Zebras after it: zebras.py."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
town = sys.argv[1]
T = json.load(open(f'{HERE}/{town}.json'))
OWN = f'{HERE}/../{town}'
CITY = os.path.join(HERE, '..', '..', 'public/data', {'tallinn': 'tln', 'tartu': ''}[T['city']])
S, G = 640, -800
LAMP, POLE, ZEBRA, ROADLAMP, SIGN = 0, 1, 7, 43, range(10, 43)
STREET = {'Tänav', 'Põhimaantee', 'Tugimaantee', 'Kõrvalmaantee', 'Ramp või ühenduste'}


def read(f, other=None):
    return json.load(open(f)) if os.path.exists(f) else other


def write(f, v):
    with open(f, 'w') as h:
        json.dump(v, h, separators=(',', ':'), ensure_ascii=False)


def inside(ring, x, z):
    o = False
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
            o = not o
    return o


if len(sys.argv) > 2:
    write(f'{OWN}/posts.json', [[round(p['x'], 2), round(p['z'], 2), round(p['h'], 1), *(p['arm'][:2] if p.get('arm') and 0.8 < p['arm'][0] < 4.2 else [])]
                                for p in json.load(open(sys.argv[2])) if 1.7 <= p['h'] <= 4.3 or 5 <= p['h'] <= 12.5])
posts = read(f'{OWN}/posts.json', [])
hand = read(f'{OWN}/street.json', {'parts': [], 'not': []})
squares = {tuple(s): read(f'{CITY}/sv/{s[0]}_{s[1]}.json') for s in T['new'] if os.path.exists(f'{CITY}/sv/{s[0]}_{s[1]}.json')}
survey = read(f'{OWN}/survey.json')
if survey is None:
    survey = {f'{sx}_{sz}': q['props'] for (sx, sz), q in squares.items() if q.get('props')}
    write(f'{OWN}/survey.json', survey)
roads = {tuple(map(tuple, r['pts'])): r for q in squares.values() for r in q['roads'] if r['type'] in STREET and r['w'] >= 4 and not r.get('e')}.values()
cells = {}
for r in roads:
    for a, b in zip(r['pts'], r['pts'][1:]):
        for cx in range(int(min(a[0], b[0]) - 20) // 40, int(max(a[0], b[0]) + 20) // 40 + 1):
            for cz in range(int(min(a[1], b[1]) - 20) // 40, int(max(a[1], b[1]) + 20) // 40 + 1):
                cells.setdefault((cx, cz), []).append((a, b, r['w'] / 2))


def kerb(x, z):
    """The nearest street's edge: how far outside it (x, z) stands (under 0 on the tarmac), and the way out from its middle."""
    best = (99, 0, 0)
    for (ax, az), (bx, bz), half in cells.get((int(x) // 40, int(z) // 40), []):
        dx, dz = bx - ax, bz - az
        f = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz or 1)))
        ex, ez = x - ax - dx * f, z - az - dz * f
        d = math.hypot(ex, ez)
        if d - half < best[0]:
            best = (d - half, *((ex / d, ez / d) if d > 0.05 else (0, 0)))
    return best


def towards(x, z):
    _, ox, oz = kerb(x, z)
    return round(math.degrees(math.atan2(-ox, oz))) % 360


things = [p[i:i + 5] for p in survey.values() for i in range(0, len(p), 5)]
out, n = [], {'hand': 0, 'post': 0, 'edge': 0, 'gone': 0, 'kept': 0}
free = []
own = [p for q in hand['parts'] for p in q['things']]
for x, z, h, *arm in posts:
    if not any(math.hypot(p[1] - x, p[2] - z) < 0.7 for p in own):
        free.append((x, z, h, arm, []))
pairs = []
for i, (kind, x, z, yaw, extra) in enumerate(things):
    listed = any(inside(q['ring'], x, z) for q in hand['parts'])
    if not (kind in SIGN or kind in (LAMP, POLE) and not listed):
        continue
    for j, (px, pz, h, arm, on) in enumerate(free):
        d = math.hypot(px - x, pz - z)
        if (d < (4 if listed else 6) and h <= 4.3) if kind in SIGN else (d < 8 and h >= 5):
            pairs.append((d + (0 if kind in SIGN or (kind == LAMP) == bool(arm) else 3), i, j))
set_ = {}
for d, i, j in sorted(pairs):
    kind, on = things[i][0], free[j][4]
    if i in set_ or kind in on or (on and kind not in SIGN) or len(on) > 1:
        continue
    set_[i] = j
    on.append(kind)
for i, (kind, x, z, yaw, extra) in enumerate(things):
    if i in set_:
        px, pz, h, arm, on = free[set_[i]]
        if kind == LAMP and h > 8.4:
            kind = ROADLAMP
        if kind in (LAMP, ROADLAMP):
            yaw = round(arm[1]) if arm else towards(px, pz)
        out.append([kind, px, pz, yaw, extra])
        n['post'] += 1
    elif any(math.hypot(a - x, b - z) < 4 for a, b in hand['not']) if kind == ZEBRA else any(inside(q['ring'], x, z) for q in hand['parts']):
        n['gone'] += 1
    else:
        out.append([kind, x, z, yaw, extra])
        n['kept'] += 1
fixed = {(x, z) for x, z, *_ in posts}
keep = []
for q in sorted(out, key=lambda q: (q[1], q[2]) not in fixed):          # (what stands at a post first: a double of it goes)
    kind, x, z, yaw, extra = q
    if kind != ZEBRA and (x, z) not in fixed:
        alike = (LAMP, ROADLAMP) if kind in (LAMP, ROADLAMP) else (kind,)
        if any(o[0] in alike and math.hypot(o[1] - x, o[2] - z) < (12 if kind == LAMP else 5) for o in keep):
            n['gone'] += 1
            continue
        d, ox, oz = kerb(x, z)
        if d < 0.3 and kind != 8:
            if not (ox or oz):
                n['gone'] += 1
                continue
            q = [kind, round(x + ox * (0.6 - d), 2), round(z + oz * (0.6 - d), 2), yaw, extra]
            if kerb(q[1], q[2])[0] < 0.2:
                n['gone'] += 1
                continue
            n['edge'] += 1
    keep.append(q)
for q in hand['parts']:
    keep += [(p + [0])[:5] for p in q['things']]
    n['hand'] += len(q['things'])
for (sx, sz), q in squares.items():
    was = q.get('props')
    now = [v for p in keep if (int((p[1] - G) // S), int((p[2] - G) // S)) == (sx, sz) for v in p]
    if now:
        q['props'] = now
    else:
        q.pop('props', None)
    laid = [(a, c) for a in q.get('areas', []) for x, z, c in hand.get('stone', []) if inside(a['outer'], x, z) and (a['t'], a.get('c')) != (2, c)]
    for a, c in laid:
        a.update(t=2, c=c)
    if now != (was or []) or laid:
        f = f'{CITY}/sv/{sx}_{sz}.json'
        end = '\n' if open(f).read().endswith('\n') else ''
        write(f, q)
        if end:
            open(f, 'a').write(end)
print(town, len(things), 'things of the survey:', ', '.join(f'{v} {k}' for k, v in n.items()), '->', len(keep))
