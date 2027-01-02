"""The corner that four tracks share at Biķernieki: where its kerbs, walls, painted lines and tarmac really are (README.md, "The shared corner").

The circuit leaves its last bend here and goes down the start straight, the rallycross comes up it, turns off into the loop and goes north, the drift course
comes in from the north and goes round the same loop the other way. Every tool that sets something down here reads it off this list, so that all of them mean
one ground (Martin, 2 Jan 2027: "have a holistic view of having all these disciplines implemented in this one location").

Map metres (x east, z south). Measured on the air photo of 2016 and on the drone's film of 2023, which was laid on that photo by its white paint (49 marks, left
over 0.2 m on average), and held against the recordings of 2026 and of three rallycross weekends: within about half a metre. All for looking at only.
"""
import numpy as np

# ---- kerbs, along their road side
TIP = [(7868.7, -1607.7), (7865.9, -1588.1)]                    # the upper green's: one straight line, north to south
LOWER = [(7864.7, -1577.9), (7861.4, -1557.7)]                  # the lower green's west side
LOWER_NE = [(7880.4, -1576.0), (7882.4, -1575.8), (7884.1, -1575.1), (7885.3, -1574.4), (7886, -1573.7), (7887.1, -1571.5), (7888, -1570.1), (7889.3, -1566.9)]      # and round its corner on the start straight
ENTRY = [(7839.6, -1662.3), (7841.9, -1657.4), (7844.2, -1652.2), (7845.8, -1647.6), (7847.2, -1643.1)]      # on the west, where the last bend lets the cars out
STRIP = [(7851.7, -1586.6), (7852.05, -1582.7), (7851.8, -1578.8), (7850.9, -1574.5), (7850.0, -1570.6), (7848.9, -1567), (7848.2, -1563.5), (7847.3, -1560), (7846.6, -1556.5), (7846.2, -1554)]       # at the foot of the loop's wall

# ---- white paint
WEST = [(7847.2, -1643.1), (7849.2, -1636.5), (7850.3, -1632.5), (7851.1, -1628.1), (7852.8, -1622.2), (7854.7, -1613.3), (7855.3, -1606), (7854.9, -1601.2), (7854.2, -1593.8)]      # from the entry kerb's end to the access road
NORTH = [(7866.1, -1637.2), (7868.4, -1631.9), (7869.3, -1626.5), (7869.7, -1619.6), (7869.4, -1615), (7868.8, -1610.8)]                       # from the stands' kerb over to the upper green's
ARC = [(7865.9, -1588.1), (7863.9, -1582.6), (7861.6, -1577.2), (7859.3, -1571.5), (7857.5, -1566), (7856.25, -1560), (7855.3, -1554), (7855, -1549.5), (7855.8, -1546.3), (7858, -1542.5), (7860.2, -1540.7), (7863, -1539.25),
       (7868, -1537.5), (7873.7, -1536.6), (7880.8, -1537.4), (7888.5, -1541), (7894, -1544), (7895.4, -1546), (7895.5, -1547.8)]                # the drift's inside, round the loop
INNER = [(7846.2, -1554), (7847.5, -1550), (7847.9, -1546), (7849, -1541.5), (7850.75, -1536.5), (7853.5, -1532), (7856.5, -1528.5), (7860, -1525.75), (7866, -1523), (7872.5, -1521.1), (7879, -1521.1), (7882, -1521.6),
         (7885.5, -1523.1), (7891, -1526.25), (7896, -1529.5), (7899.5, -1534.25), (7902.25, -1541.5), (7903.5, -1550.2)]                         # its outside, along the wall

ACCESS = [[(7834.5, -1633.6), (7838.5, -1631.6), (7842.5, -1628), (7846.5, -1621.6), (7850, -1613.5), (7851.3, -1607.5), (7851.8, -1602.2)],
          [(7832, -1626.6), (7836.3, -1620), (7840.2, -1612.4), (7843.6, -1605.4), (7845.6, -1600.6)]]       # the access road's two edges
BOX5 = [(7868.5, -1609), (7867.4, -1601.2), (7865.2, -1601.5), (7866.3, -1609.3)]                 # the white box beside the upper green's kerb, a zone of the drift event

# ---- the upper green: a point of bare sandy earth in the north, lawn south of it, its south side along the mouth of the old paddock road
UPPER = [(7869.3, -1608.9), (7868.7, -1607.7), (7865.95, -1588.4), (7866.1, -1587.0), (7867.0, -1586.1), (7868.6, -1585.7), (7881.5, -1584.5)]

# ---- walls and tyres, each along its foot on the road's side. (In the drone's film their tops lean up to two metres away from the camera: the foot is where the dark line is.)
HEAD = [(7848.1, -1598.8), (7850, -1593.8), (7851.1, -1590.6), (7851.45, -1587.2)]               # concrete too: the way the loop's wall goes back along the access road from its corner
WALL = [(7851.3, -1587.2), (7851.35, -1582.7), (7851.1, -1578.7), (7850.2, -1574.5), (7849.3, -1570.6), (7848.3, -1567), (7847.4, -1564), (7846.6, -1561), (7845.9, -1557.5), (7845.6, -1553.5), (7845.65, -1550), (7846.1, -1546.5),
        (7847, -1542), (7848, -1539), (7849.25, -1536), (7850.75, -1533.25), (7852.5, -1530.75), (7854.5, -1528.75), (7856.5, -1526.9), (7858.8, -1525.2), (7861.5, -1523.7), (7864.5, -1522.4), (7868, -1521), (7872, -1520.1),
        (7876, -1519.8), (7880, -1519.8), (7883, -1520.2), (7886, -1521.1), (7889.5, -1523), (7892.5, -1524.9), (7895.3, -1527), (7897.8, -1529.5), (7899.8, -1532.2), (7901.6, -1535.2), (7903, -1538.6), (7904, -1542.4),
        (7904.6, -1546.5), (7904.8, -1550.5), (7904.6, -1554.5), (7904.1, -1558.6)]                 # the loop's, concrete, the last of it out over the start straight for the drift cars alone
NEAR = [(7888.4, -1556.4), (7886, -1554.75), (7882.5, -1552.9), (7879.5, -1551.75), (7876, -1550.1), (7872.5, -1546.9), (7869, -1545.1), (7866, -1544.75), (7863, -1545), (7860.9, -1546.4)]                  # between the lower green and the loop
SOUTH = [(7873.5, -1543.5), (7878.5, -1543.42), (7891, -1544.2)]                                   # the other two sides of the place where the crowd of a drift weekend stands
EAST = [(7888.8, -1556.4), (7893.4, -1549.6), (7891.2, -1544.3)]
TYRES = [(7837.3, -1660.2), (7842.0, -1650.2), (7846.5, -1641.0), (7848.85, -1636.4), (7849.95, -1632.4), (7850.75, -1628.0), (7852.45, -1622.1), (7853.95, -1615.3)]         # the west side's, from the entry kerb on
BLOCK = [(7854.55, -1611), (7854.95, -1606), (7854.95, -1604.7)]                                  # its thick end, a white board round its corner
END = [(7855.0, -1604.3), (7854.9, -1601.7)]                                                       # and a small block before that at the access road's mouth, its foot on the white line
NOSE = [(7825.3, -1655.5), (7826, -1657), (7829, -1662), (7832.5, -1663.6), (7835.6, -1662.6), (7837.2, -1660.5)]      # the way round the wall's north end, to the old concrete wall behind it
FAR = [(7898.2, -1579), (7901.4, -1572.9), (7904.3, -1567.5)]                                       # across the start straight, beside the drift's finish
# the rallycross's black wall: along before the pit wall's last stretch from the building on and straight on past its end, at the back of the inside kerb all the way, a metre off
# the white line, its end beside the kerb's tip (Martin, 2 Jan 2027, with four pictures: "there is a longish gap between wall Nd inside kerb. Check which one needs moving": it was the
# wall, which had turned away five metres early; measured on his last picture from the camera's own height over the road). With the border moved it moves too
BLACK = [(7914.8, -1506.7), (7912.8, -1510.6), (7911.09, -1514.29), (7909.22, -1517.74), (7907.73, -1520.31), (7905.96, -1523.78), (7904.8, -1526.37), (7903.67, -1528.74), (7903.01, -1529.91)]
# and how near the loop's printed wall comes to it there: between the two it is open tarmac, back to the lane behind the pits
OPEN = 7880.5
# the rallycross's own wall at the apex of its first S, off eight pictures of May 2026 (the camera of the widest solved off the white lines and the lower green's corners: to a metre; its end half a metre back along itself, clear of the kerb): dead straight
# from over the start straight to the apex, where it ends in a block of its own; before its face old tarmac, on behind it a second wall, and barriers of white plastic on the verge
STRAIGHT = [(7896.5, -1564.0), (7860.94, -1546.86)]
SECOND = [(7905.5, -1570.6), (7893.5, -1568.2)]
WATER = [(7909.5, -1569.0), (7912.7, -1562.6), (7917.3, -1555.9)]
TAIL = [(7860.0, -1549.2), (7861.4, -1557.7)]                                                       # the white line from behind that block to the lower green's corner
PAINT = [(7892.5, -1551.9), (7864.8, -1543.9)]                                                     # the edge of that old tarmac: one dead straight white line down to the kerb round the apex (he, the same day: "make this white line and kerb fully straight"; off that same picture)
FLAT = [(7889.4, -1551.21), (7869.4, -1545.43)]                                                     # and the red and white blocks level with the road behind it, as straight: 0.2 m back from the line
# the rallycross's alone, off three recordings of May 2026: where the loop's road turns north its wall does not turn with it but goes on over the lawn in the west, printed cloth
# on it from end to end, and of the long tyres on the west side there is only one short block on the point of the grass beside the access road, its face to the north
RXWALL = [(7831, -1541), (7837.2, -1538.7), (7843, -1536), (7847.7, -1533.2), (7852, -1530.5), (7856.8, -1526.9), (7861.5, -1523.7)]      # its last point is one of WALL's: from there on the two are one
TONGUE = [(7851.45, -1606.5), (7855.0, -1606.35)]
CROWD_W = [(7823.3, -1642.8), (7837.2, -1616.1), (7842.2, -1604.4), (7842.2, -1598.9), (7840.3, -1574.4), (7837.8, -1551.1), (7832.2, -1541.1)]       # the crowd's fences: along the access road
CROWD_S = [(7850, -1515.6), (7858, -1513.2), (7870, -1510.6), (7883, -1509.5)]                      # and behind the loop

# ---- the tarmac between all of it, which the tools even as one: from the start straight's far side over the mouth and the loop to its wall
# an old road of the map that ran west out of the loop: lawn since the wall stands across it (only the picture and the wheels' ground; the map keeps its line)
GONE = [(7825.2, -1540.4), (7840.3, -1529.3), (7845.3, -1527.2), (7861, -1534.2), (7859, -1527.8), (7845, -1520.9), (7839, -1523.3), (7823, -1536)]
FLOOR = [(7868.8, -1611), (7866, -1588), (7868, -1585.5), (7881.5, -1584.5), (7890, -1567), (7888, -1556.5), (7897, -1538), (7909, -1514), (7921, -1519), (7904.9, -1550)] + WALL[-3:10:-1] + STRIP[::-1] + [(7852.7, -1594.2), (7854.9, -1601.2), (7855.3, -1606), (7854.7, -1613.3), (7852.8, -1622.2), (7851.1, -1628.1), (7848.9, -1636.5), (7857, -1641), (7864, -1629)]


def dense(line, step=0.5):
    """A point every `step` metres of a line."""
    p = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    a = np.linspace(0, s[-1], max(1, round(s[-1] / step)) + 1)
    return np.c_[np.interp(a, s, p[:, 0]), np.interp(a, s, p[:, 1])]


def soft(line, step=0.5, times=6):
    """The same line with its corners eased, its ends where they are."""
    p = dense(line, step)
    for _ in range(times):
        p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    return p


def beside(line, d):
    """The line `d` metres to the left of the way it runs (seen on the map, z south)."""
    p = soft(line, 0.5, 4); t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None]
    return p + np.c_[t[:, 1], -t[:, 0]] * d


# ---- the drift course's own, off the stills of 2026 Martin sent of the loop's wall (a drone's laid on the map by the wall, its fence and the white arc: 0.1 to 0.2 m)
# its right border from the last bend over the access road's mouth and on along the loop: one even curve, a hand's breadth off the kerb. WEST, the kerb and INNER each end by themselves, and
# joined as they are they made a kink (Martin, 2 Jan 2027: "right hand side yellow kink is not needed")
RIGHT = WEST[:-1] + [(7854.2, -1593.8), (7853.5, -1589), (7852.8, -1584), (7852.05, -1579), (7851.25, -1574.5), (7850.35, -1570.6), (7849.4, -1567), (7848.6, -1563.5), (7847.9, -1560), (7847.4, -1556.5), (7847.2, -1553),
                     (7847.35, -1549.5), (7847.9, -1546), (7849, -1541.5)] + INNER[4:]
STRIP_END = [(7848.2, -1563.5), (7847.63, -1561.3)]                                                # the kerb at the wall's foot ends here, where the zone begins
EDGE = [q for q in RIGHT if q[1] < -1562] + [(7848.2, -1561.6)]                                    # the white line painted along it from the entry kerb's end to the kerb's; none of it round the loop
LOOP = np.vstack([np.array(HEAD[:-1], float), soft(WALL)])                                         # the loop's concrete in one, from its corner on the access road: "m" below are metres along it (drift/plan.py's too)
ZONE_OFF = [(39.7, 2.8), (42.5, 2.74), (45, 2.63), (47.8, 2.51), (50.2, 2.29), (56, 2.25), (90, 2.25), (106, 2.18), (114, 2.13), (117, 2.04), (119.9, 1.9)]      # m, and how far off the wall the clipping zone's white line lies there


def along(line, m, off=0.0):
    """The places `m` metres along a line and `off` metres to the left of its way (the road's side of the loop's wall)."""
    p = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    at = lambda v: np.c_[np.interp(v, s, p[:, 0]), np.interp(v, s, p[:, 1])]
    m = np.atleast_1d(np.asarray(m, float)); t = at(m + 0.9) - at(m - 0.9); t /= np.hypot(*t.T)[:, None]
    return at(m) + np.c_[t[:, 1], -t[:, 0]] * np.broadcast_to(off, m.shape)[:, None]


zone_off = lambda m: np.interp(m, *zip(*ZONE_OFF))
_m = np.r_[np.arange(ZONE_OFF[0][0], ZONE_OFF[-1][0], 1.0), ZONE_OFF[-1][0]]
ZONE = along(LOOP, _m, zone_off(_m))                                                               # that line, sprayed anew for the event, whole from end to end
ZONE_ENDS = [along(LOOP, [m, m], [0.3, zone_off(m)]) for m in (ZONE_OFF[0][0], ZONE_OFF[-1][0])]   # and the two that close it across to the wall
LOWER_LINE = beside(LOWER, -0.28)                                                                  # along the lower green's kerb
ACROSS = [(7857.6, -1574.65), (7862.8, -1572.25)]                                                  # an old one between it and the arc
