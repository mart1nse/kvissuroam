"""The apron between Biķernieki's start straight and the speedway, and all that lies round it (tools/riga/between/README.md): outlines in the game's metres
(x east, z south), read off a slanted photograph laid flat on the map and the air photograph (both looked at only). `a` runs along the apron from
its north end, `c` across it towards the oval."""
import os
import sys

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.append(os.path.join(ROOT, 'tools', 'riga', 'speedway')); sys.path.append(os.path.join(ROOT, 'tools', 'riga', 'bikernieki'))
O0, ALONG = np.array([7932.0, -1543.0]), np.array([0.4397, 0.8982]); ACROSS = np.array([ALONG[1], -ALONG[0]])
def to_ac(x, z): d = np.stack([np.asarray(x, float) - O0[0], np.asarray(z, float) - O0[1]], -1); return d @ ALONG, d @ ACROSS
def at(a, c): return O0 + ALONG * np.asarray(a, float)[..., None] + ACROSS * np.asarray(c, float)[..., None]

# the apron's own two edges, north to south: along the circuit's strip of grass, and along the oval's
WEST = [(7933.6, -1541.0), (7945.0, -1522.5), (7955.6, -1503.0), (7966.0, -1480.0), (7975.2, -1462.0), (7985.0, -1443.5), (7995.0, -1423.5), (8001.6, -1408.0), (8003.2, -1402.0), (8002.6, -1398.6), (8000.4, -1397.6)]
EAST = [(7959.6, -1546.5), (7964.0, -1533.6), (7973.8, -1513.0), (7980.0, -1501.0), (7987.5, -1480.0), (7991.0, -1474.4), (7999.4, -1461.0), (8002.6, -1450.0), (8006.4, -1442.6), (8014.6, -1438.6), (8014.0, -1424.0), (8017.6, -1410.0), (8021.5, -1396.0), (8024.5, -1390.5)]
APRON = shapely.Polygon([(7925.5, -1552.5), (7921.0, -1547.0), (7927.0, -1542.6), (7930.4, -1541.6)] + WEST + [(7999.0, -1393.0), (8003.5, -1389.0), (8013.0, -1387.5)] + EAST[::-1] + [(7957.5, -1552.5), (7955.0, -1561.0), (7940.0, -1558.0)]).buffer(0)
ISLAND = shapely.Point(7933.6, -1572.0).buffer(10.2)
YARD = shapely.Polygon([(7925.0, -1552.0), (7912.5, -1577.5), (7909.5, -1589.0), (7917.0, -1589.5), (7938.0, -1599.0), (7944.0, -1597.5), (7946.5, -1589.0), (7949.0, -1578.0), (7955.6, -1560.0), (7957.6, -1551.5)]).difference(ISLAND)
TAR = shapely.unary_union([APRON.buffer(.05), YARD.buffer(.05)])
# the older strip of concrete along the oval's side, a seam between it and the rest
STRIP_W = 5.2
STRIP = shapely.Polygon([tuple(at(a, c)) for a, c in ((17, 19.9), (60, 20.9), (78, 20.6), (78, 27), (17, 27))]).intersection(APRON)
# the riders' road in through the fence: pale grit, and a bed of coarse gravel each side of it
RAMP = shapely.Polygon([(7959.0, -1546.8), (7968.0, -1547.2), (7971.6, -1546.2), (7977.0, -1534.6), (7974.4, -1533.2), (7963.4, -1533.0)])
BEDS = [shapely.Polygon([(7963.6, -1533.4), (7974.6, -1533.6), (7978.0, -1527.6), (7973.0, -1526.0), (7966.6, -1527.4)]), shapely.Polygon([(7958.6, -1551.6), (7967.0, -1553.0), (7968.8, -1547.4), (7959.4, -1547.0)])]
# bare pale concrete, sand and trodden earth in the strip of weeds before the oval's fence
PADS = [shapely.Polygon([(7975.4, -1520.6), (7982.6, -1518.6), (7985.0, -1512.4), (7979.4, -1510.4), (7974.8, -1513.4)]), shapely.Polygon([(7994.5, -1474.5), (8001.5, -1474.5), (8007.0, -1464.0), (8003.4, -1461.6), (8000.0, -1461.4)])]
SAND = shapely.Polygon([(8003.0, -1469.0), (8006.6, -1467.0), (8012.0, -1456.0), (8021.5, -1444.6), (8019.0, -1441.6), (8006.8, -1441.8), (8007.8, -1449.0)])
EASTSIDE = shapely.Polygon([tuple(p) for p in EAST[:9]] + [(8021.0, -1443.0), (8012.6, -1455.5), (8004.0, -1469.0), (7996.0, -1484.5), (7986.0, -1505.0), (7976.6, -1526.0), (7971.0, -1547.0)]).buffer(0)
WESTSIDE = shapely.Polygon([tuple(p) for p in WEST] + [(7999.0, -1398.0), (7994.5, -1402.0), (7973.5, -1443.0), (7952.5, -1487.0), (7932.0, -1529.0), (7928.6, -1539.0)]).buffer(0)
# everything this folder's tools may touch
OUTLINE = shapely.unary_union([TAR, EASTSIDE, WESTSIDE, ISLAND, RAMP, SAND] + BEDS + PADS).buffer(.6)
SQUARES = ['13_-2', '13_-1']
# the map's plain blocks that go: a shed on the apron that is no longer there, and the two containers south of the oval, which are Blender's now
GONE = shapely.unary_union([shapely.box(7952.5, -1554, 7960.2, -1545), shapely.box(8017.6, -1412.5, 8025, -1395.5)])
