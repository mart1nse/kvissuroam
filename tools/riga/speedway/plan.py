"""Where everything stands round the Biķernieki speedway (tools/riga/speedway/README.md, step 5): the fence bay by bay, stands, start, masts,
the field, the yards, and the boxes a car meets.          python3 tools/riga/speedway/plan.py [look.jpg]  -> src/world/riga/speedway-plan.json

  bays     [model, x, z, yaw, how drawn out]: v = 0 of the model on the fence's line, its back away from the track
  things   [model, x, z, yaw, metres up]
  solids   [x, z, yaw, hx, hz, tall, 1 the fence]
"""
import json
import math
import sys

import numpy as np
import shapely
from shapely import affinity

import oval as O

HX = np.array([.413, .9107]); HX /= np.hypot(*HX); HY = np.array([-HX[1], HX[0]]); MID = np.array([8033.0, -1517.0])      # (the field's own way, as in blender/speedthings.py)
ALONG = math.atan2(-HX[1], HX[0])
bays, things, solids, foot = [], [], [], []
yaw_of = lambda back: math.atan2(back[0], back[1])                      # (the model's back this way)
r2 = lambda *v: [round(float(a), 3) for a in v]


def box(x, z, yaw, hx, hz):
    u, v = np.array([math.cos(yaw), -math.sin(yaw)]), np.array([math.sin(yaw), math.cos(yaw)]); c = np.array([x, z])
    return shapely.Polygon([c - u * hx - v * hz, c + u * hx - v * hz, c + u * hx + v * hz, c - u * hx + v * hz])


def put(name, x, z, yaw=0.0, up=0.0, hx=0, hz=0, tall=0, mid=(0, 0), solid=True):
    things.append([name, *r2(x, z, yaw, up)])
    if hx:
        x += math.cos(yaw) * mid[0] + math.sin(yaw) * mid[1]; z += -math.sin(yaw) * mid[0] + math.cos(yaw) * mid[1]
        if solid: solids.append([*r2(x, z, yaw, hx, hz, tall), 0])
        foot.append((name, box(x, z, yaw, hx, hz)))


field = lambda a, b: MID + HX * a + HY * b

# ---- the fence: the ring of its line cut in bays; boards on the straights, air round the bends, the riders' gate left open
F = np.array(shapely.LineString(np.r_[O.R, O.R[:1]]).segmentize(.25).coords)[:-1]
S = np.r_[0, np.cumsum(np.hypot(*(np.roll(F, -1, 0) - F).T))]; ALL = S[-1]
on = lambda s: np.array([np.interp(s % ALL, S, np.r_[F[:, k], F[:1, k]]) for k in (0, 1)])
way = lambda s, d=4: on(s + d) - on(s - d)
turn = np.array([abs(math.remainder(math.atan2(*way(s + 9)) - math.atan2(*way(s - 9)), 2 * math.pi)) / 18 for s in np.arange(0, ALL)])      # (1 / its radius, m)
bend = np.convolve(np.r_[turn[-9:], turn, turn[:9]], np.ones(19) / 19, 'valid') > .013
gate = S[np.argmin(np.hypot(*(F - np.array(O.GATE)).T))]; OPEN = 4.8      # (half the opening: two cars side by side, Martin, 1 Jan 2027: "open up the barriers so you can drive between the events more freely")
FLARE = .8                                                              # (m its two ends bend out, so whoever rides the fence over the gap is led on, not stopped dead by its end)
cut = [s for s in range(len(bend)) if bend[s] != bend[s - 1]]
runs = []
for a, b in zip(cut, cut[1:] + [cut[0] + ALL]): runs.append([a, b, bool(bend[a])])
out = []
for a, b, air in runs:                                                  # (the gate cut out of whatever lies there: it stands where the cushions end and the boards begin, and until 1 Jan 2027, cut only out of a single run, it was shut)
    left = [(a, b)]
    for g in (gate - ALL, gate, gate + ALL): left = [p for a1, b1 in left for p in ((a1, min(b1, g - OPEN)), (max(a1, g + OPEN), b1)) if p[1] - p[0] > .6]
    out += [[a1, b1, air] for a1, b1 in left]
no = 0
ORDER = ['brd1', 'brd5', 'brd2', 'brd5', 'brd3', 'brd5', 'brd4', 'brd5']; AIR = ['air1', 'air2', 'air3']
for a, b, air in out:
    if air: ends, a0, b0 = True, a + 1, b - 1
    else: ends, a0, b0 = False, a, b
    n = max(1, round((b0 - a0) / (3 if air else 2.5)))
    cutat = [(a0 + (b0 - a0) * i / n, a0 + (b0 - a0) * (i + 1) / n, None) for i in range(n)] + ([(a, a0, 'airend'), (b0, b, 'airend')] if ends else [])
    for s0, s1, name in cutat:
        p, q = on(s0), on(s1); away = p / 2 + q / 2 - MID; away /= np.hypot(*away)
        for g in (gate, gate + ALL): p, q = p + away * FLARE * (abs(s0 - g - OPEN) < .1), q + away * FLARE * (abs(s1 - g + OPEN) < .1)
        d = q - p; w = np.hypot(*d); back = np.array([d[1], -d[0]]) / w; m = (p + q) / 2
        if (m - MID) @ back < 0: back = -back
        long = 1.0 if name else 3.0 if air else 2.5
        c = m + back * (.24 if air else .06)
        bays.append([name or (AIR if air else ORDER)[no % (3 if air else len(ORDER))], *r2(*c, yaw_of(back), w / long)]); no += 1
        c = m + back * .3; solids.append([*r2(*c, yaw_of(back), w / 2 + .04, .3, 1.3), 1]); foot.append(('fence', box(*c, yaw_of(back), w / 2, .3)))
for s, turned in ((gate - OPEN, 1), (gate + OPEN, -1)):                 # (its two leaves, folded back behind the fence)
    p = on(s); t = way(s); t /= np.hypot(*t); back = np.array([t[1], -t[0]]); back = back if (p - MID) @ back > 0 else -back
    c = p + back * 1.35 - t * turned * 2.2; put('mgate', *c, yaw_of(back), 0, 1.75, .06, 1.2)

# ---- the stands, their front edge as the air photograph has it
for k in range(8):
    a, t, back, l = O.stand(k); c = a + t * l / 2; put(f'st{k + 1}', *c, yaw_of(back), 0, l / 2, O.DEEP / 2 - .1, 9, (0, O.DEEP / 2))
# ---- the one of tubes along the far straight, for a big night
far = [s for s in np.arange(0, O.N) if O.P[int(s)] @ np.array([1, 0]) < 8020]
g_s = float(O.of(*np.array(O.GATE)[:, None])[0][0])
s0 = g_s - 13 if O.at(g_s - 13, 0)[1] > O.at(g_s, 0)[1] else g_s + 13; d = 1 if s0 > g_s else -1
MODS = 3
A, B = O.at(s0, O.WR[int(s0) % O.N] + 6), O.at(s0 + d * 45, O.WR[int(s0 + d * 45) % O.N] + 6); t = (B - A) / np.hypot(*(B - A)); back = np.array([t[1], -t[0]]); back = back if ((A + B) / 2 - MID) @ back > 0 else -back
y = yaw_of(back); u = np.array([math.cos(y), -math.sin(y)])
if u @ t < 0: A, B, t = B, A, -t
print('the stand of tubes', A, B, 'its front', [round(float(O.FENCE.exterior.distance(shapely.Point(p))), 1) for p in (A, (A + B) / 2, B)], 'm behind the fence')
for i in range(MODS): c = A + t * (7.5 + 15 * i); put('tempf' if i == 1 else 'temp', *c, y, 0, 7.5, 5.8, 6, (0, 5.9))

# ---- the start
F0 = json.load(open(f'{O.ROOT}/src/race/speedway.json'))['finish']
U = O.U[F0]; wl, wr = O.WL[F0], O.WR[F0]; y = yaw_of(U); T = np.array([U[1], -U[0]])
pi, po = O.at(F0, -wl - .7), O.at(F0, wr + .95)
put('gate', *pi, y + math.pi / 2, 0, .2, .2, 3.7)
put('gateout', *po, y + math.pi / 2, 0, .15, .15, 3.7)
yo = y + math.pi / 2; hut = po + np.array([math.cos(yo), -math.sin(yo)]) * -1.4 + np.array([math.sin(yo), math.cos(yo)]) * 1.2       # (the starter's cabin behind the fence, gate(out) in speedthings.py)
solids.append([*r2(*hut, yo, .7, .6, 2.6), 0]); foot.append(('hut', box(*hut, yo, .7, .6)))
START = {'x': float((pi + po)[0] / 2), 'z': float((pi + po)[1] / 2), 'yaw': y + math.pi / 2, 'wide': float(np.hypot(*(po - pi)))}
p = O.at(F0 + 9, -wl - 2.2); put('clock', *p, yaw_of(-U), 0, 1.2, .3, 2)
p = O.at(F0 - 9, wr + 3.4); put('cabins', *p, yaw_of(U), 0, 1.3, .4, 1.3)
for s in range(0, O.N, 12): p = O.at(s, -O.WL[s] - .35); put('cone', *p)

# ---- the masts
for x, z in ((8033, -1601.2), (8063.6, -1567.2), (8088.6, -1513.9), (8097.0, -1463.0), (8047, -1424), (7985.5, -1500), (7971.5, -1580), (8011.0, -1435.1)):
    s, q = O.of(np.array([x]), np.array([z])); back = O.at(s[0], 5) - O.at(s[0], 0); d = O.FENCE.exterior.distance(shapely.Point(x, z))
    if d < 2.2 or any(n[:2] in ('st', 'te') and a.distance(shapely.Point(x, z)) < 1.3 for n, a in foot): c = O.at(s[0], O.WR[int(s[0])] + 2.2); x, z = c
    put('mast', x, z, yaw_of(back), 0, .8, .8, 19)

# ---- the field: its net, the stage, rows of lamps, air walls, cloths
NETS = json.load(open(f'{O.HERE}/nets.json'))
STAGE = field(0, 1); put('stage', *STAGE, ALONG, 0, 9, 3.6, .6)
for sgn in (-1, 1): c = STAGE + HX * sgn * 10.3; solids.append([*r2(*c, ALONG, 1.3, 1.8, .6), 0])
for b in (-10.5, 11.5):
    for a in (-32, -19, -6, 7, 20, 33): put('leds', *field(a, b), ALONG + (math.pi if b > 0 else 0))
for a in (-20, 20): put('leds', *field(a, 1), ALONG + math.pi / 2)
for a, b, n in ((-16, -15.2, 'blowy'), (6, -15.2, 'blowr'), (24, -14.4, 'blowy'), (-6, 15.6, 'blowr'), (18, 15.6, 'blowy')): put(n, *field(a, b), ALONG, .0, 4.0, .42, 1.25)
for a, b, n, t in ((-28, 0, 'flat1', math.pi / 2), (29, 1, 'flat1', -math.pi / 2), (-38, -8, 'flat2', math.pi / 2), (40, 1, 'flat2', math.pi / 2), (-5, -8, 'flat2', 0), (8, 9, 'flat2', math.pi)): put(n, *field(a, b), ALONG + t, .03, 4.5, 2.6, solid=False)
for a, b in ((-14.5, -5), (14.5, -5), (-14.5, 7), (14.5, 7)): put('boxes', *field(a, b), ALONG + (0 if b < 0 else math.pi), 0, 1.7, .4, 1)

# ---- the pits by the riders' gate, and what stands round the fence
g = np.array(O.GATE); outw = g - O.at(g_s, 0); outw /= np.hypot(*outw); side = np.array([outw[1], -outw[0]]); side = side if side[1] > 0 else -side
for a, b, n, t, hx, hz, tall in ((6.3, -12.6, 'van', 0, 2.9, 1.0, 2.6), (9.6, -12.6, 'vanopen', math.pi, 3.25, 1.0, 2.6), (6.5, -19.5, 'tractor', .06, 2.9, 1.6, 2.6)): c = g + outw * a + side * b; put(n, *c, yaw_of(outw) + t, 0, hx, hz, tall, {'tractor': (-.7, 0), 'vanopen': (-.37, 0)}.get(n) if n in ('tractor', 'vanopen') else (0, 0))
c = g + outw * 9 - side * 27; put('tent', *c, yaw_of(outw)); foot.append(('tent', box(*c, yaw_of(outw), 3, 3)))
for i in range(4): p = c - side * (2.1 - i * 1.4); put(f'bike{i + 1}', *p, yaw_of(outw) + math.pi / 2 + .15, 0, 1.0, .3, 1)
for i in range(5): p = g + outw * 4 - side * (22.8 + i * 2.05); put('barrier', *p, yaw_of(outw), 0, 1.0, .24, .8)
for i, (x, z) in enumerate(((7993.3, -1483.9), (7996.1, -1478.2), (8006.0, -1457.8))): put('feather', x, z, yaw_of(outw))
s = 0
for want, name, off, hx, hz, tall in (((7984, -1597), 'stairs', 3.2, .95, .95, 4), ):
    s = float(O.of(*np.array(want, float)[:, None])[0][0]); c = O.at(s, O.WR[int(s)] + off); put(name, *c, yaw_of(O.U[int(s)]), 0, hx, hz, tall)
s = float(O.of(np.array([8012.]), np.array([-1436.]))[0][0])
for i in range(6): c = O.at(s + i * 4 - 10, O.WR[int(s + i * 4 - 10) % O.N] + 4.2); put(f'pole{i % 3 + 1}', *c, .6, 0, .08, .08, 9)
for x, z, t in ((8033, -1424.5, .42), (8021, -1421.5, .1)): put('benches', x, z, t, 0, 5.6, .85, .8)
# (the yellow poles across the walk under the stands)
for at_ in ((8056, -1573), (8085, -1509)):
    s = float(O.of(*np.array(at_, float)[:, None])[0][0]); c = O.at(s, O.WR[int(s)] + 3.4); put('boom', *c, yaw_of(O.U[int(s)]) + math.pi / 2, 0, 1.9, .06, 1)

# ---- does anything stand in anything
bad = 0
tr = shapely.Polygon(O.R).buffer(-.02).difference(shapely.Polygon(O.L).buffer(-.05))
for i, (n, a) in enumerate(foot):
    if a.intersection(tr).area > .05: print('on the track:', n, np.round(a.centroid.coords[0], 1)); bad += 1
    if not O.EDGE.buffer(3.5).contains(a): print('past the outline:', n, np.round(a.centroid.coords[0], 1)); bad += 1
    for m, b in foot[i + 1:]:
        if n == 'fence' == m or {n, m} <= {'mgate', 'fence'} or n.startswith('flat') or m.startswith('flat'): continue
        if (n.startswith('st') and m.startswith('st') and n != 'stage' and m != 'stage') and a.intersection(b).area < 6: continue
        if (n.startswith('temp') and m.startswith('temp')) or (n == 'tent' and m.startswith('bike')): continue
        if a.intersects(b): print(n, 'in', m, np.round(a.centroid.coords[0], 1)); bad += 1
json.dump({'start': START, 'nets': [[n, *v] for n, v in NETS.items()], 'bays': bays, 'things': things, 'solids': solids}, open(f'{O.ROOT}/src/world/riga/speedway-plan.json', 'w'), separators=(',', ':'))
print(len(bays), 'bays', len(things), 'things', len(solids), 'solids;', 'nothing stands in anything' if not bad else f'{bad} to mend')
if len(sys.argv) > 1:
    from PIL import Image, ImageDraw
    K = 7; X0, Z0 = 7930, -1620; I = Image.new('RGB', (190 * K, 212 * K), (90, 100, 90)); D = ImageDraw.Draw(I); f = lambda q: [((x - X0) * K, (z - Z0) * K) for x, z in q]
    D.polygon(f(O.OUTLINE), outline=(255, 255, 0)); D.polygon(f(O.R), fill=(150, 130, 95)); D.polygon(f(O.L), fill=(120, 150, 125))
    for n, a in foot: D.polygon(f(a.exterior.coords), outline=(255, 255, 255), fill=(200, 60, 60) if n == 'fence' else (70, 90, 150))
    for n, x, z, y_, _ in things: D.text(((x - X0) * K, (z - Z0) * K), '' if n == 'cone' else n, fill=(255, 255, 255))
    D.ellipse([*(np.array([8014 - 3.4 - X0, -1553 - 3.4 - Z0]) * K), *(np.array([8014 + 3.4 - X0, -1553 + 3.4 - Z0]) * K)], outline=(0, 90, 0)); I.save(sys.argv[1])
