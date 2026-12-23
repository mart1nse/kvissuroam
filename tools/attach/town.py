"""A town attached to a city's map: which one, how far it is moved, where it is joined.

A town that lies further off than the map reaches is set down at the end of the city's own real highway (Rõngu on Tartu's
map, 23 Dec 2026, Martin: "it can essentially just be dropped in the tartu map right next to tartu ... the jump can just
also be visual if the map is possible to attach right next to tartu"). The town is moved by whole metres and never turned:
the join is where the city's highway and the town's have the same way by the compass, so one drives straight over it.
`<name>.json` holds it all, in L-EST97:
  shift     what is added to the town's real E, N and H
  join      x: the line of the join in the city's frame, on a map square's edge; side: which side of it the town lies
            (west unless it says east), between z0 and z1 (none: no end); blend: how many metres each side the two grounds run into one another;
            road, town_road: the highway's name on the city's side and on the town's (the same if it says nothing); merge: a highway of
            two carriageways (tee: its number) brought together into one road w metres wide between x0 and x1 (Tapa: Narva maantee)
  new       the map squares it adds, `touched`: old ones the old map's edge ran through
  way       the outline round the highway from the old edge to the join (the city's real coordinates)
  town      the town's outline (its own real coordinates)
  coarse    the far ground's rectangle with the town on it, overview: its picture's pixels
  photo     the summer flight its ground photo is of, in the city's colours (none: the Land Board's own newest picture as it is)
  files     the municipalities whose houses and trees are the town's (the Land Board's file names)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FRAME = {'tartu': (657800.0, 6477150.0, 34.0), 'tallinn': (548000.0, 6592000.0, 0.0)}      # the cities' own (tools/bake/config.py)
E0, N0, H0 = FRAME[os.environ.get('CITY', 'tartu')]
SECTOR, GRID0 = 640.0, -800.0


def load(name=None):
    t = json.load(open(os.path.join(HERE, f'{name or os.environ["ATTACH"]}.json')))
    assert t['city'] == os.environ.get('CITY', 'tartu'), f'CITY={t["city"]} for {t["name"]}'
    s = t['shift']
    t['E0'], t['N0'], t['H0'] = E0 - s['dE'], N0 - s['dN'], H0 - s['dH']      # the town's own frame: its real E, N, H to the game's x, z, y
    return t


def is_town(t, x, z):
    """Whether a point of the city's frame (x, z; arrays too) lies on the town's side of the join."""
    j = t['join']
    return ((x > j['x']) if j.get('side') == 'east' else (x < j['x'])) & (z > j['z0']) & (z < j.get('z1', 1e9))


def square_is_town(t, sx, sz):
    return bool(is_town(t, GRID0 + (sx + 0.5) * SECTOR, GRID0 + (sz + 0.5) * SECTOR))
