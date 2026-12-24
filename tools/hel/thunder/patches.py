"""What the ground beside the Thunder course is, where the city's registers do not say (Martin, 24 Dec 2026, with a street picture of the bank by Itäväylä's
bridge: "coming out of the birdge, the side is tarmacy in the game and under the bridge too").

The city's bake takes ground nobody has a word for as paved. Here is every place round the lap where that is wrong, read by eye off the city's air photo
of 2026 (hel.fi, 5 cm a pixel, CC BY 4.0) beside his street pictures: x, z in metres of the map. Each is cut off a hand's breadth behind the course's
walls and written to src/world/hel/thunder-patches.json, which src/world/hel/thunderground.js paints into the map squares' road pictures and tells the
wheels. A place that looks wrong is mended here, never in the game.

  python3 tools/hel/thunder/patches.py
"""
import json
import os

import numpy as np
import shapely
from shapely.geometry import LineString, Polygon

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
SHAPE = json.load(open(f'{ROOT}/src/world/hel/thunder-shape.json'))
L, R = np.array(SHAPE['L'], float)[:, :2], np.array(SHAPE['R'], float)[:, :2]
OFF = 0.55                      # m past the course's edge a patch begins: under the wall

GRASS = {
    'the bank by Itavayla': [(1719, 8027), (1733, 8024), (1738.5, 8025), (1750, 8028.5), (1772, 8033), (1784, 8035.6), (1787, 8037.6), (1789.5, 8040), (1794, 8041), (1793.6, 8048), (1790.6, 8056),
                             (1789, 8061), (1783.4, 8067.6), (1780, 8070.6), (1775, 8069), (1768, 8064), (1757, 8058), (1738, 8047.4), (1719, 8038.6)],
    'the lindens by the sheds': [(1673.5, 8104), (1671, 8099), (1668.6, 8090), (1669.6, 8082), (1673, 8079), (1677.5, 8080), (1682, 8089), (1683.4, 8100), (1683, 8105.2)],
    'the birches': [(1679.6, 8063), (1686, 8062), (1692, 8066), (1697, 8072), (1703, 8080), (1706, 8087), (1710, 8096), (1714, 8103), (1717, 8108.8), (1712, 8109.8), (1700, 8108.2), (1690, 8106.6),
                    (1683, 8105.4), (1685, 8103), (1692, 8102.4), (1691.4, 8094), (1688, 8086), (1681, 8080), (1679, 8072)],
    'shrubs by the tram': [(1681, 8037), (1690, 8035), (1694.5, 8046), (1692, 8050.4), (1683, 8049)],
    'the green island': [(1655, 8127.4), (1660, 8122), (1669, 8120), (1674, 8120), (1678.4, 8126.4), (1672.4, 8133), (1668.4, 8138.6), (1660, 8131.6)],
    'verge of the car park': [(1714, 8126.4), (1740, 8128.6), (1761, 8131), (1761, 8134.8), (1740, 8133), (1714, 8130)],
    'between car park and street': [(1768, 8140), (1778.4, 8141), (1777, 8152), (1770, 8180), (1764.6, 8200), (1756, 8200), (1762, 8176), (1767, 8155)],
    'verge north of the skate park': [(1552, 8165.6), (1557, 8165.6), (1570, 8167.8), (1590, 8171.6), (1600, 8174), (1599, 8177), (1588, 8175), (1570, 8171), (1553, 8168.6)],
    'the poplars': [(1535.2, 8182), (1541, 8181.6), (1560, 8185), (1580, 8188.4), (1582.6, 8189), (1580.4, 8205), (1560, 8202.4), (1547, 8200.2), (1537, 8200)],
    'the poplars, east of the path': [(1585.2, 8189.4), (1598, 8192), (1600, 8200), (1604, 8206.6), (1583, 8205.6)],
    'behind the skate park': [(1612, 8189), (1620, 8192), (1632, 8200), (1646, 8201), (1645, 8210), (1612, 8207)],
    'inside the fence': [(1616.6, 7857), (1633.4, 7826.6), (1685.4, 7854), (1684, 7856), (1660, 7843.6), (1637, 7830.4), (1634.4, 7830.6), (1628, 7843), (1624.6, 7848), (1620, 7857)],
    'under the shrubs by the walk': [(1405, 7893.5), (1409, 7893.8), (1419, 7901), (1417.6, 7907.6), (1412, 7904)],
}
GRAVEL = {
    'foot of the bank': [(1793, 8038.6), (1798.4, 8040), (1797.6, 8048), (1794.4, 8059.6), (1788.4, 8066.4), (1782.6, 8074), (1778, 8072.4), (1780, 8070.4), (1783.4, 8067.4), (1789, 8061), (1790.6, 8056), (1793.6, 8048)],
    'below the abutment': [(1785.6, 8035.6), (1794.4, 8038), (1794, 8041.4), (1789.5, 8040.4), (1786.6, 8038.6)],
    'by the tram stop': [(1696, 8052), (1708, 8056), (1716, 8062), (1735, 8072), (1754, 8083), (1757, 8087.4), (1748, 8084), (1736, 8079), (1724, 8075.6), (1717, 8070.4), (1708, 8063.6), (1698, 8058)],
    'the yard by the fence': [(1722, 8076.6), (1736, 8080.4), (1748, 8085.4), (1758, 8094), (1760, 8108), (1756, 8112.4), (1745, 8113.6), (1722, 8109), (1716.4, 8102), (1714.2, 8092), (1716, 8083)],
    'path between the poplars': [(1582.6, 8189), (1585.2, 8189.4), (1583, 8205.6), (1580.4, 8205)],
    'field by the skate park': [(1489, 8178.4), (1500, 8176), (1520, 8179), (1535.2, 8181), (1536.8, 8200), (1515, 8198.4), (1507, 8198), (1497, 8187)],
    'field by Sornaistenkatu': [(1466, 8186), (1476, 8186.6), (1488, 8189), (1497, 8200), (1506, 8207), (1520, 8219), (1533, 8231.6), (1550, 8245), (1560, 8255), (1560, 8262), (1550, 8260), (1530, 8245), (1500, 8225), (1470, 8201), (1458, 8193)],
    'field north of the gate': [(1428, 8171), (1437, 8165), (1449, 8175), (1465, 8180), (1468, 8186), (1455, 8190.6), (1444, 8183)],
    'building plot': [(1322.4, 8141.4), (1330, 8141.4), (1345, 8151), (1357, 8159.6), (1352, 8165), (1341, 8175), (1333.4, 8180), (1328, 8175), (1327, 8168), (1322, 8160), (1326, 8148)],
    'heap inside the fence': [(1620.6, 7850), (1628, 7843.4), (1635.4, 7847.6), (1629, 7859), (1620, 7857.4)],
}
# lines and how wide (m)
GRASS_LINES = {'hedge behind the car park': ([(1619.4, 7858.4), (1659, 7880.8)], 1.7), 'by the tram on the shore': ([(1117, 8386.4), (1108, 8397), (1094, 8412.6)], 3.0)}
SETTS = {
    'noses of the slip road': [(1447.6, 7913), (1448, 7907.8), (1456, 7905.8), (1470, 7900.4), (1480, 7897.2), (1484, 7897), (1489.4, 7899.6), (1489, 7901), (1478, 7902.6), (1466, 7905.6), (1456, 7910)],
    'the strip by the lay-by': [(1449.4, 7901.4), (1451.2, 7901.4), (1460.6, 7883.4), (1458, 7881.4)],
    'the slope under Junatie': [(1414.6, 7873), (1416.4, 7865.6), (1429.4, 7870), (1431.5, 7866), (1434.5, 7859.5), (1436.5, 7855), (1441.5, 7857), (1443.6, 7861.5), (1443.8, 7867),
                               (1441.6, 7872), (1437.5, 7876.3), (1432, 7878.8), (1412, 7879.6)],
    'by the brick block': [(1421.4, 7907.6), (1423.4, 7908.6), (1418.6, 7921), (1414, 7929), (1409, 7936), (1407.4, 7935)],
}
PAVERS = {
    'corner by the bank': [(1795, 8060), (1791.4, 8076), (1783.8, 8074.2), (1789.4, 8066.2)],
    'bays, north': [(1646, 8147.4), (1744, 8161), (1743.6, 8164.6), (1645.6, 8151)],
    'bays, south': [(1650, 8168), (1744, 8181.4), (1743.6, 8184.6), (1649.6, 8171.4)],
}
PALE = {'the concrete rink': shapely.affinity.rotate(LineString([(1546, 8133.4), (1564, 8143.6)]).buffer(12.4), 0)}
# strips of setts along the kerb: side, stations, metres behind the edge (his pictures 25 to 28, 43)
STRIPS = [('R', 862, 884, 1.4, 2.8), ('L', 903, 930, 1.4, 2.8), ('R', 962, 1003, 1.4, 2.8), ('L', 962, 1003, 1.4, 2.8), ('R', 1074, 1088, 1.6, 2.6), ('R', 1043, 1057, 0.6, 2.1)]
# and of pavers, the same way: under Itäväylä
PAVED = [('R', 1057, 1074, 0.6, 2.8)]
# the walks' own tarmac where the map had left ground bare: before the station and the yellow wall
WALKS = [('R', 1040, 1074, 0.3, 6.3)]


def strip(side, a, b, m0, m1):
    e, o = (L, R) if side == 'L' else (R, L)
    d = e[a:b + 1] - o[a:b + 1]
    d /= np.hypot(*d.T)[:, None]
    return Polygon(np.r_[e[a:b + 1] + d * m0, (e[a:b + 1] + d * m1)[::-1]])


def way(p):
    c = np.asarray(p.minimum_rotated_rectangle.exterior.coords)
    e = c[1:3] - c[:2]
    e = e[np.argmax(np.hypot(*e.T))]
    return int(round((np.arctan2(e[1], e[0]) / np.pi + 1) % 1 * 255))


def main():
    course = Polygon(L).symmetric_difference(Polygon(R)) if not Polygon(L).is_valid else Polygon(L, [R]) if Polygon(L).contains(Polygon(R)) else Polygon(R, [L])
    n = len(L)
    cells = [Polygon([L[i], L[(i + 1) % n], R[(i + 1) % n], R[i]]).buffer(0) for i in range(n)]
    course = shapely.union_all(cells).buffer(OFF, join_style='mitre')
    out, area = {}, {}
    kinds = {
        'tarmac': [strip(*s) for s in WALKS],
        'gravel': [Polygon(p) for p in GRAVEL.values()],
        'grass': [Polygon(p) for p in GRASS.values()] + [LineString(p).buffer(w / 2, cap_style='flat') for p, w in GRASS_LINES.values()],
        'setts': [Polygon(p) for p in SETTS.values()] + [strip(*s) for s in STRIPS],
        'pavers': [Polygon(p) for p in PAVERS.values()] + [strip(*s) for s in PAVED],
        'pale': list(PALE.values()),
    }
    for k, ps in kinds.items():
        out[k] = []
        for p in ps:
            q = p.buffer(0).difference(course)
            for g in getattr(q, 'geoms', [q]):
                g = g.simplify(0.05)
                if g.area < 2:
                    continue
                assert not g.interiors, k
                area[k] = area.get(k, 0) + g.area
                ring = [[round(x, 1), round(z, 1)] for x, z in list(g.exterior.coords)[:-1]]
                out[k].append({'way': way(g), 'ring': ring} if k in ('setts', 'pavers') else {'ring': ring})
    open(f'{ROOT}/src/world/hel/thunder-patches.json', 'w').write('{\n' + ',\n'.join(f'"{k}": [\n' + ',\n'.join('  ' + json.dumps(p, separators=(',', ':')) for p in v) + '\n]' for k, v in out.items()) + '\n}\n')
    print({k: (len(out[k]), round(a)) for k, a in area.items()})


if __name__ == '__main__':
    main()
