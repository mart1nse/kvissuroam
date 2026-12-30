"""The doors that stand in the wide openings of old houses until a car comes near (Martin, 30 Dec 2026, of the town hall's: "review the list of houses that will get the door
back"): fourteen houses in seven cities, where a hole had been broken into a wall for the cars. Where the opening is the house's own arch or portal it stays open.
src/world/closedfront.js draws them; the town hall has a recipe of its own (raekodafront.py).

    /tmp/bv/bin/python tools/tartu/blender/closedfronts.py [house ...]       (some seconds; no house: all)

`shut<n>` stands in the doorway n of the house's plan, in that plan's own frame (u, v from its `o`, the map's heights), so nothing here is a place on the map. It fills the
opening from behind the wall's face: a wall or a timber case with the door as wide as it is in life, or a window like its neighbours, and the steps that lead up to it
where the car's ramp lies (which comes with the opening door). It goes 25 cm past the opening on every side, inside the wall, so an arched opening needs no arch here.
After a new bake: node --import ./tools/draw-nothing.mjs tools/same-place.mjs city=<city> <house> mend
"""
import json
import os
import sys

from tartu import Kit, ROOT, dim
import parts
from fronts import Front

parts.hold(0)                                                     # (the colours here are the ones measured on the walls round each opening)


def srgb(r, g, b):
    def f(x): return max(0, min(255, round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055))))
    return f(r) << 16 | f(g) << 8 | f(b)


WHITE, OAK, GREEN, IRON = 0xe4ddd2, 0x7a5a48, 0x5d7668, 0x4c4f58
RED = 0x7d4640
HMLB, GRANB, RAPB, OLDB = srgb(.55, .13, .07), srgb(.5, .13, .07), srgb(.54, .27, .225), srgb(.45, .16, .1)

# t: how far before the plan's line its face stands (m; under 0: in the opening); h: how high the opening is; wall, brick: what fills it round the door; w, dh: the door's
# width and height; steps: how many lead up to it; win: (its foot, its head, panes) a window and no door
D = {
    'tartu': dict(
        ulikoolhall={i: dict(t=0.12, h=3.35, wall=WHITE, w=1.9, dh=3.1, col=OAK, light=0.24, side=0.5) for i in (0, 1, 2)},
        vaksalhall={i: dict(t=0.1, h=3.3, wall=srgb(.87, .82, .67), w=w, dh=3.05, col=OAK, light=0.26, kind='glass', side=0.45) for i, w in ((0, 1.9), (1, 1.9), (2, 1.3), (3, 1.3))},
        tahetorn={i: dict(t=-0.02, h=3.2, wall=srgb(.92, .85, .71), w=1.9, win=(0.75, 2.95, (4, 5)), frame=RED) for i in (1, 2)}),
    'tln': dict(kadriorg={0: dict(t=-0.45, h=4.6, wall=srgb(.88, .84, .76), w=2.0, dh=2.9, col=OAK, light=0.2, side=0.9),
                          1: dict(t=-0.25, h=4.2, wall=srgb(.88, .84, .76), w=1.9, dh=3.3, col=OAK, light=0.25, kind='glass', side=0.9)}),
    'prn': dict(
        kuur={i: dict(t=0.0, h=3.4, wall=WHITE, w=1.6, dh=2.45, col=OAK, light=0.0, kind='glass', side=0.42, steps=3) for i in (0, 1, 2)},
        muus={0: dict(t=0.0, h=3.2, wall=WHITE, w=1.5, dh=2.6, col=IRON, light=0.2, kind='glass', side=0.6, steps=4), 1: dict(t=0.0, h=3.0, wall=WHITE, w=1.2, dh=2.3, col=IRON, leaves=1, side=0.6)},
        elis={1: dict(t=-0.12, h=3.0, wall=srgb(.48, .26, .22), w=1.3, dh=2.35, col=OAK, light=0.0, steps=2)},
        mudin={0: dict(t=-0.45, h=5.6, wall=WHITE, w=1.5, dh=3.4, col=OAK, light=0.3, kind='glass', side=0.42)}),
    'rpl': dict(jaam={0: dict(t=-0.0, h=3.2, wall=RAPB, brick=True, w=1.3, dh=2.7, col=OAK, light=0.24, steps=1), 1: dict(t=-0.0, h=3.2, wall=RAPB, brick=True, w=1.25, dh=2.7, col=OAK, light=0.24, steps=1),
                      2: dict(t=-0.0, h=3.2, wall=RAPB, brick=True, w=1.25, dh=2.7, col=OAK, light=0.24, steps=1)}),
    'hml': dict(
        hmlasema={i: dict(t=-0.02, h=3.3, wall=HMLB, brick=True, w=1.9, dh=2.85, col=GREEN, light=0.25, kind='glass') for i in (0, 1)},
        lohrmann={0: dict(t=-0.02, h=3.3, wall=GRANB, brick=True, w=1.8, dh=2.6, col=GREEN, kind='plank')},
        vankila={0: dict(t=0.0, h=3.2, wall=OLDB, brick=True, w=1.5, dh=2.5, col=IRON, light=0.2, steps=7), 1: dict(t=0.0, h=3.2, wall=OLDB, brick=True, w=1.4, dh=2.4, col=IRON, kind='plank'),
                 2: dict(t=0.0, h=3.4, wall=OLDB, brick=True, w=1.5, dh=2.5, col=IRON, light=0.2, steps=2)}),
    'hel': dict(museo={1: dict(t=-0.1, h=3.4, wall=srgb(.68, .56, .37), w=1.7, dh=2.5, col=OAK, kind='plank')}),
    'riga': dict(melngalvji={1: dict(t=0.05, h=3.1, wall=srgb(.71, .68, .64), w=1.4, dh=2.6, col=IRON, light=0.2, kind='glass')}),
}


def plan(city, name): return json.load(open(os.path.join(ROOT, 'src', 'world', *(('tartu', f'{name}plan.json') if city == 'tartu' else (city, 'halls', f'{name}.json')))))


def door(d, q):
    k = Kit(0.0); X = 0.25; y0 = d['y']; L = d['w'] + 2 * X
    at = lambda s: (d['a'][0] + d['d'][0] * s, d['a'][1] + d['d'][1] * s)
    F = Front(k, at(-X), at(d['w'] + X), y0 + q['h'] + X, y0 - 0.45, q['wall'], part='brick' if q.get('brick') else 'plaster', proud=q['t'], yg=lambda s: y0 - 0.3)
    s = L / 2; light = q.get('light', 0.0); wh = 0xe4ddd2
    if 'win' in q:
        a, b, n = q['win']; F.win(s, q['w'], y0 + a, y0 + b, panes=n, frame=q['frame'], fw=0.07, mull=0.08, depth=0.1, sill=0xb9b3a8, bar=0.035, lit=False, curtain=False)
    else:
        F.door(s, q['w'], y0, y0 + q['dh'], col=q['col'], leaves=q.get('leaves', 2), light=light, frame=q['col'] if q.get('kind') == 'glass' else wh, depth=0.14, case=0.13, cc=q.get('cc', wh), cp=0.045, kind=q.get('kind', 'panel'), steps=q.get('steps', 0))
    if q.get('side'):                                             # (the case's own fields to both sides of the door and over it)
        w, h, top = q['side'], q['dh'], q['h']; a, b = s - q['w'] / 2 - 0.13, s + q['w'] / 2 + 0.13; c = dim(q['wall'], 0.9)
        for c0, c1 in ((a - w, a - 0.06), (b + 0.06, b + w)):
            for f0, f1 in ((0.06, 0.32), (0.37, 0.97)): F.box('plaster', c0 + 0.05, c1 - 0.05, 0, 0.03, y0 + h * f0, y0 + h * f1, c, '')
        if top - h > 0.7: F.box('plaster', a - w, b + w, 0, 0.09, y0 + h + 0.16, y0 + h + 0.28, wh, '')
    F.done(ends='', cap=False)
    k.shade(1.6, 24, 0.62, ground=y0 - 0.45)
    for f in k.f:
        if f.part != 'brick': f.part = 'plaster'                  # (one drawing, or two where there is brick)
    return k


for city, H in D.items():
    for name, doors in H.items():
        if sys.argv[1:] and name not in sys.argv[1:]: continue
        P = plan(city, name)
        parts.OUT = os.path.join(ROOT, 'public', 'data', city, 'bake', *([] if city == 'tartu' else ['halls']))
        parts.write(f'{name}front', {f'shut{i}': door(P['doors'][i], q) for i, q in doors.items()})
