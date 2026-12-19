#!/usr/bin/env python3
"""The Rapla SUPERMOTO lap's course and its bridge (Martin 14 Dec 2026, on an air picture with the gravel loop's edges
drawn orange and a bridge pink: "there is a nice gravel loop that i think is used for supermoto ... an opportunity to
create a timed gravel loop. lets call the main circuit just KART and the gravel one SUPERMOTO ... please create a bridge
- the part in pink - to make it as a logical lap. the surface of the bridge is then gravel. the bridge should just about
clear the bus on the ideal line (right hand side of the start finish side and it can start coming lower on the track
after the ideal trajectory line)").

The last tabletop stands 1.5 to 3 m over everything east of it (its top is 68.0 m, the paddock 65.0, the track 64.9). The
bridge first started from its top; since the same evening the course comes down its far face and the deck begins on the
paddock's ground (DECK_START), climbing over the pit lane.

The real loop leaves the kart track's tarmac on the outside of its north hairpin, runs west over a tabletop into the
wood, south through it over a second jump, round a berm and a third jump to the wood's south-west corner, back east
over two more tabletops and out onto the paddock's west edge. There the real course joins the pit lane; ours climbs a
bridge instead: up along the last of the gravel, round to the left over the paddock's corner, over the pit lane and the
start straight (the kart lap's ideal line is its right-hand, west side there: the deck's underside stands CLEAR m over
the tarmac to that line and falls from there), down over the hairpin's infield onto the grass at the tarmac's inner
edge. From there the course runs with the kart track round the hairpin's first half and leaves it on its outside.

WAY is the course's middle line, read off the Land Board's lidar ground (the banks and tabletops show in its relief) and
its air photo, metres in the map's frame (x east of E 548400, z south of N 6543000). The bridge's line is worked out here:
straight from DECK_FROM along the gravel, an arc of DECK_R, straight on DECK_BEARING to the tarmac's edge. The file
(src/race/raplasm.json, the shape of src/race/audrurx.json) has the middle line 1 m a point from the tarmac's edge, the
borders beside each point, the gravel's stretch, and the bridge: its points with their heights (over the map's own
ground, read from public/data/rpl/sec, so run again after a new bake or tools/race/rapla-ground.py) and its trestles.

  python3 tools/race/rapla-supermoto.py [--look picture.jpg]      writes src/race/raplasm.json
After a change: node tools/rapla-sm-test.mjs and node tools/rapla-sm-board-test.mjs (dev server), and the route rplsm of
tools/freeze-routes.cjs from the new points.
Needs numpy and scipy (Pillow and curl for --look).
"""
import gzip, json, math, os, sys
import numpy as np
from scipy.interpolate import splprep, splev

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'public/data/rpl')
FILE = os.path.join(ROOT, 'src/race/raplasm.json')
args = sys.argv[1:]
LOOK = args[args.index('--look') + 1] if '--look' in args else None

# ---- the gravel's middle line, from the kart tarmac's outer edge round to where the bridge begins
WAY = [
    (4.6, -19.8), (-0.4, -26.4), (-7.8, -31.8), (-16.6, -34.8), (-28.0, -35.4),       # the banked left-hander, the first tabletop
    (-38.0, -35.8), (-46.0, -35.4), (-54.0, -32.8), (-60.0, -27.0), (-62.5, -19.0),   # into the wood, left
    (-61.6, -11.0), (-60.2, -4.0), (-59.6, 4.0), (-60.0, 12.0), (-61.6, 19.0),        # south over the second jump
    (-65.2, 25.4), (-72.0, 30.4), (-81.0, 35.6), (-89.0, 40.6), (-94.1, 46.1),        # right, south-west to the third jump (over the middle of its hump: the lidar has it 6.5 m wide)
    (-99.6, 51.2), (-103.4, 59.0), (-105.4, 67.0), (-104.0, 75.0), (-98.6, 80.2),     # the long left-hander at the corner
    (-90.0, 80.2), (-80.0, 75.4), (-70.0, 70.6), (-60.0, 69.6), (-50.0, 70.0),        # east over two tabletops
]
TARMAC = [(10.4, 2.4), (10.1, -3.6), (7.7, -9.6)]      # with the kart track round the hairpin's first half, out over its outer edge
HW_GRAVEL, HW_TARMAC, HW_DECK = 3.0, 3.4, 3.0          # m, half the course's width
# the third jump is 5 m across its top and 8 m from foot to foot (the lidar's ground across it, 14 Dec 2026: Martin of its
# picture, "should this be wider perhaps? check the data"): its top, m more to the left and to the right, m each way along
WIDE = [((-94.2, 46.0), 2.0, 1.7, 5), ((-59.9, -0.5), 1.0, 2.0, 4), ((-53.4, 69.7), 0, 1.5, 3), ((-52.4, -32.7), 3.2, 0, 9), ((-79.8, 76.2), 1.2, 1.2, 4)]
# (Martin 16 Dec 2026, of three jumps, two in the wood and one before the paddock: "make the three pictured gravel jumps
# borader, the aim is to have a more flat upper surfes, which rounds a bit less to the sides": the jumps at points 126,
# 191 and 252 a metre or two wider, and tools/race/rapla-sm-jumps.py makes their tops level across to that width)
# (the last of them: the second bend's apex, the ground inside it that he drew a line round on a screenshot, "add the initial
# apex pack": 3.2 m more gravel on the inside from the tabletop's foot round to the bend's end)
# ...and the line itself moved onto a jump's middle, m to the left, m each way along (the same review, of all six jumps:
# the first tabletop's gravel lies 1 m to the left of the line first drawn, the low second jump 1.5 m, the fifth 1 m
# to the right; the last tabletop, 8 m across, keeps the line the bridge leaves it by and is widened to its right)
SHIFT = [((-62.3, -20.3), 1.5, 3), ((-81.2, 75.8), -1.0, 3), ((-58.0, -29.8), 2.0, 6)]
# (the last: the second bend's middle line 2 m in, since its outside is rounded, Martin 19 Dec 2026, EDGES below)
# ...and a longer stretch moved by knots (a place on the line, m to the left there; straight between them, rounded): from
# the first bend's end over the first tabletop into the second bend the real track's sand lies 2.5 to 3.5 m to the left
# of the line first drawn, clear in the air photo out in the open (Martin, of the plain gravel's patches showing beside the
# course: "these werenot correct? whatis the correct lin ether"), and the tabletop's top in the lidar with it
SLIDE = [[((-4.3, -29.7), 0.0), ((-17.1, -34.8), 2.6), ((-31.1, -34.5), 2.8), ((-36.1, -35.3), 3.6), ((-43.1, -35.8), 3.2), ((-55.3, -31.9), 0.0)]]
# ...and the second bend's inside as he drew it (Martin 15 Dec 2026, a red line on a picture from over the bend: "the left
# bend. make the grass/gravel line as specified in red"): the gravel's edge as it is seen, from the first tabletop's foot
# in a wider arc through where the bend's last tyres lay and on along the way out. The border is that line less the
# paint's fade (EDGE_SOFT), laid evenly along the course's points from the one nearest its first point to its last: in
# so tight a bend the points' ways to the left meet, so a width a point cannot say it.
EDGE_LINE = [(-34.2, -28.9), (-40.0, -28.2), (-45.4, -25.7), (-48.9, -24.5), (-50.6, -22.9), (-54.0, -19.3), (-56.3, -14.5), (-57.7, -9.0)]
EDGE_SOFT = 0.6
# ...and the gravel's edges as he drew them in green on the in-game picture of the track limits from above (Martin 19 Dec
# 2026: "modified the gravel edge lines in some places, i painted them in green. replace them"): each a side of the course
# ('L' or 'R') and the border itself (no fade taken off: he drew over the white border lines), one place a course point,
# read off his picture through the shot's own camera and the map's ground, laid along the course as EDGE_LINE is. A line
# that begins with 'deck' starts where the deck's own border ends, straight on from it (his "straighten the kink", the
# same morning: eased in over three points it jogged out a metre and back as it left the bridge's foot)
EDGES = [
    ('L', ['deck', (2.9, 3.6), (3.0, 2.8), (3.0, 1.8), (3.0, 1.0), (2.9, 0.3), (3.1, -0.1), (2.9, -0.6), (2.9, -1.1), (3.1, -1.7), (2.7, -1.7), (2.7, -2.6), (2.7, -3.4), (2.7, -4.2), (2.7, -5.3), (2.5, -6.4), (2.5, -7.7), (2.5, -9.1), (2.5, -10.2), (2.5, -11.5), (2.5, -12.7), (2.5, -13.4)]),
    ('R', [(13.6, 1.9), (13.5, 1.1), (13.4, -0.2), (13.4, -1.5), (13.3, -2.8), (13.2, -4.0), (13.0, -5.4), (12.8, -6.8), (12.9, -8.0), (12.9, -9.1), (12.8, -10.2), (12.8, -11.2), (12.7, -11.9), (12.7, -12.6), (12.4, -13.5), (12.3, -14.3), (12.1, -15.2), (11.8, -16.2), (11.4, -17.2), (11.0, -18.1), (10.5, -19.3), (10.0, -20.4), (9.5, -21.5), (8.8, -22.5), (8.3, -23.6), (7.8, -24.8), (7.2, -25.7), (6.5, -26.8), (5.8, -27.9), (5.1, -28.7), (4.3, -29.8), (3.4, -30.9), (2.6, -31.7), (1.6, -32.6), (0.4, -33.4), (-0.7, -34.0), (-1.9, -34.6), (-3.1, -35.1), (-4.4, -35.6), (-5.7, -35.9), (-6.9, -35.8), (-8.0, -35.8), (-9.4, -35.8), (-10.7, -35.8), (-11.7, -36.0), (-12.8, -35.9), (-13.8, -36.0)]),
    ('L', [(-43.1, -27.9), (-44.1, -27.9), (-45.3, -27.6), (-46.0, -27.4), (-46.9, -26.9), (-47.9, -26.4), (-48.6, -25.8), (-49.4, -25.3), (-50.0, -24.7), (-50.4, -24.0), (-50.7, -23.7), (-51.3, -23.0), (-52.1, -21.9), (-52.9, -20.8), (-53.4, -20.1), (-53.6, -19.6), (-54.0, -19.0), (-54.4, -18.5), (-54.4, -17.8), (-54.9, -17.1), (-55.0, -15.7), (-55.2, -14.5), (-55.5, -13.3), (-55.4, -12.3), (-55.6, -11.6), (-55.6, -10.9), (-55.6, -10.0), (-55.6, -9.3), (-55.8, -8.4), (-55.8, -7.3), (-55.8, -6.1), (-56.0, -5.1), (-56.0, -4.0)]),
    # ...and the second bend's outside rounded (Martin, an hour on, a pink line over a picture from the drone view: "round
    # the outer side of this corner out"): a smooth curve from point 82 to 114 in place of the elbow, 1.8 m in at most
    ('R', [(-42.9, -35.68), (-44.25, -35.72), (-45.53, -35.71), (-46.77, -35.67), (-47.95, -35.58), (-49.07, -35.46), (-50.15, -35.29), (-51.17, -35.07), (-52.15, -34.82), (-53.07, -34.52), (-53.95, -34.18), (-54.79, -33.8), (-55.58, -33.37), (-56.33, -32.9), (-57.03, -32.39), (-57.7, -31.83), (-58.32, -31.23), (-58.91, -30.58), (-59.46, -29.89), (-59.98, -29.16), (-60.46, -28.38), (-60.91, -27.55), (-61.33, -26.68), (-61.71, -25.76), (-62.07, -24.79), (-62.4, -23.78), (-62.7, -22.73), (-62.98, -21.62), (-63.23, -20.47), (-63.46, -19.27), (-63.67, -18.03), (-63.85, -16.73), (-64.02, -15.39)]),
    ('L', [(-62.0, 25.7), (-62.5, 26.7), (-63.1, 27.5), (-63.9, 28.4), (-64.7, 29.3), (-65.4, 30.4), (-66.2, 31.1), (-67.1, 31.8), (-68.2, 32.4), (-69.1, 33.0), (-70.1, 33.5), (-70.9, 34.0), (-71.8, 34.6), (-72.4, 35.1), (-73.4, 35.8), (-74.1, 36.4), (-74.9, 37.1), (-75.8, 37.9), (-76.7, 38.4), (-77.5, 38.9), (-78.3, 39.3), (-79.0, 40.1), (-79.8, 40.6), (-80.5, 40.9), (-81.3, 41.4), (-82.2, 41.8), (-82.9, 42.3), (-83.8, 42.8), (-84.3, 43.3), (-84.9, 43.8), (-85.5, 44.6), (-86.0, 45.4), (-86.5, 46.0), (-87.1, 46.6), (-87.8, 47.2), (-88.7, 47.7)]),
    ('R', [(-101.5, 47.0), (-102.1, 47.7), (-103.0, 48.4), (-103.8, 49.5), (-104.4, 50.6), (-104.9, 51.6), (-105.6, 52.7), (-106.1, 53.8), (-106.4, 54.9), (-106.8, 55.9), (-107.1, 57.0), (-107.5, 57.9), (-108.0, 58.8), (-108.3, 59.8), (-108.6, 60.9), (-108.9, 61.9), (-109.2, 63.1), (-109.4, 64.2), (-109.7, 65.3), (-109.8, 66.4), (-109.9, 67.7), (-110.2, 69.1), (-110.3, 70.4), (-110.0, 71.6), (-109.7, 73.1), (-109.1, 74.3), (-108.4, 75.6), (-107.9, 76.9), (-107.4, 78.2), (-106.6, 79.2), (-105.6, 80.2), (-104.7, 81.1), (-103.8, 82.0), (-102.9, 83.0), (-101.8, 83.8), (-100.4, 84.4), (-98.9, 84.8), (-97.3, 84.9), (-96.0, 85.0), (-94.6, 85.0), (-93.2, 85.0), (-91.8, 84.9), (-90.5, 84.8), (-89.8, 84.3), (-88.8, 84.2), (-87.7, 84.0), (-86.6, 83.7), (-85.6, 83.4), (-84.6, 83.1)]),
]
DECK_FROM = (-47.5, 70.1)                              # where the bridge's line begins: the last tabletop's top, at its far (east) brow
# ...and how far along that line the deck itself begins (Martin, a red line drawn on a picture from the paddock's ground up
# to the deck over the pit lane: "is it possible to start the bridge later (following the red line)? so there would be more
# jumps"): the course comes down the tabletop's far face to the paddock first, and the deck climbs from the ground there
# ...and since 16 Dec 2026 (Martin, with a line drawn from further out on the gravel round to the jump: "move the entry of
# the bridge a bit further out and the birdge itself will bend a bit and come at a new angle to the jump? jump still shoudl
# land fairly straight ... (end poihnt still the same)", OK'd on supermoto_bridge_draft.jpg): the deck begins 8.5 m
# earlier, on the gravel, and bends on itself (a wider arc), and its long straight turns 4.5 degrees to end where it did
DECK_START = 11.0
RAMP_TOP = 3.5                                         # m before the track's west edge the climb to CLEAR is done
DECK_END = (6.70, 10.03)                               # where the deck ends (it ended here before: kept)
DECK_BEARING = 25.0                                    # degrees east of north: the long straight over the track
DECK_R = 24.0                                          # m, the arc between them
# its crest (Martin, the same evening, a pink line over a picture of it: "it should reach a little bit higher than it does
# now and then round down fairly quickly - to indoce a nice straight jump"): it climbs on past the track to CREST m more
# than CLEAR's top CREST_PAST m past the track's east edge, rounds over within ROUND m and drops to the ground at the end
CREST, CREST_PAST, ROUND = 1.2, 7.0, 2.0
DECK_SHORT = 2.5                                       # m short of the tarmac's inner edge the bridge ended (DECK_END now)
CLEAR = 3.5                                            # m, the underside over the tarmac to the ideal line (the bus is 3.3 m tall)
SLAB = 0.35                                            # m, the deck's depth
LOW = 2.6                                              # m, the underside over the track's far (east) edge
FINISH_PAST = 34                                       # points past the tarmac's outer edge the timing line lies: 13 m before the first tabletop (Martin 16 Dec 2026, "Move Supermoto start here, before the jump like 20m"; 17 Dec, 7 m further on, "move the supermoto around 7cm further")
SPAWN_BACK = 7.0                                       # m before the track's west edge the spawn is, on the bridge's top over the pit lane
BLEND = 6.0

# ---- the map's ground (square 1_1 has all of it)
meta = json.load(open(f'{OUT}/meta.json'))
HN, Q, OFF = meta['height']['n'], meta['height']['scale'], meta['height']['offset']
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
HRES = SIZE / (HN - 1)
SX, SZ = 1, 1
SX0, SZ0 = G0 + SX * SIZE, G0 + SZ * SIZE
H = np.frombuffer(gzip.open(f'{OUT}/sec/{SX}_{SZ}.kvs').read(), '<u2', HN * HN, 32).reshape(HN, HN) * Q + OFF
def ground(x, z):
    fx, fz = (np.asarray(x, float) - SX0) / HRES, (np.asarray(z, float) - SZ0) / HRES
    c, r = np.clip(np.floor(fx).astype(int), 0, HN - 2), np.clip(np.floor(fz).astype(int), 0, HN - 2)
    u, v = fx - c, fz - r
    return (H[r, c] * (1 - u) + H[r, c + 1] * u) * (1 - v) + (H[r + 1, c] * (1 - u) + H[r + 1, c + 1] * u) * v

lap = json.load(open(os.path.join(ROOT, 'src/race/rapla.json')))
KP, KHW = np.array(lap['pts'], float), np.array(lap['hw'], float)
def kart(x, z):
    """the kart lap's nearest point, metres to the right of its middle line, and its half width there"""
    i = int(np.argmin((KP[:, 0] - x) ** 2 + (KP[:, 1] - z) ** 2))
    a, b = KP[i - 1], KP[(i + 1) % len(KP)]
    t = (b - a) / np.hypot(*(b - a))
    return i, float((x - KP[i, 0]) * -t[1] + (z - KP[i, 1]) * t[0]), float(KHW[i])

# ---- the bridge's line: straight, arc, straight
br = math.radians(DECK_BEARING)
d1 = np.array([math.sin(br), -math.cos(br)])                         # the long straight's way
A = np.array(DECK_FROM)
d0 = np.array((-27.8, 71.0)) - A; d0 /= np.hypot(*d0)               # (along the last of the gravel, as it was)
I = A + d0 * np.linalg.solve(np.array([d0, d1]).T, np.array(DECK_END) - A)[0]      # (where the two straights meet)
turn = math.acos(float(np.clip(d0 @ d1, -1, 1)))                     # (to the left)
T = DECK_R * math.tan(turn / 2)
a0, a1 = I - d0 * T, I + d1 * T
left0 = np.array([d0[1], -d0[0]])                                    # x east, z south: the left of travel
centre = a0 + left0 * DECK_R
# the far end: DECK_SHORT m before the kart tarmac's inner (left) edge at the hairpin (the start straight comes first: past it)
t = 45.0
while True:
    p = a1 + d1 * t
    i, s, hw = kart(*p)
    if abs(s) < hw + 0.15: break
    t += 0.05
EDGE_T = t
end = np.array(DECK_END)
print(f'the deck ends {EDGE_T - np.hypot(*(end - a1)):.2f} m short of the tarmac along its line')
assert abs(np.hypot(*(end - a1)) - (EDGE_T - DECK_SHORT)) < 1.2
line = [A + d0 * u for u in np.arange(0, np.hypot(*(a0 - A)), 0.5)]
ang0 = math.atan2(a0[1] - centre[1], a0[0] - centre[0])
for k in range(int(DECK_R * turn / 0.5) + 1):
    a = ang0 - k * 0.5 / DECK_R                                      # (a left turn with z south: the angle falls)
    line.append(centre + DECK_R * np.array([math.cos(a), math.sin(a)]))
line += [a1 + d1 * u for u in np.arange(0.25, np.hypot(*(end - a1)) - 0.1, 0.5)] + [end]
full_line = np.array(line)
deck_line = full_line[int(round(DECK_START / 0.5)):]

# ---- the whole middle line: tarmac, gravel, bridge; a smooth closed curve through them, 1 m a point
edge_in = a1 + d1 * EDGE_T
ctrl = [tuple(edge_in + d1 * 0.0)] + TARMAC + WAY
free = np.array(ctrl)
# (the bridge's own line is kept as it is: the curve is fitted through its points too, thinned to 2 m)
thin = full_line[::4] if np.hypot(*(full_line[::4][-1] - full_line[-1])) > 0.5 else full_line[::4][:-1]
allp = np.vstack([free, thin, full_line[-1:]])
w = np.r_[np.ones(len(free)), np.full(len(thin) + 1, 30.0)]
tck, _ = splprep([np.r_[allp[:, 0], allp[0, 0]], np.r_[allp[:, 1], allp[0, 1]]], w=np.r_[w, w[0]], s=len(allp) * 0.02, per=True, k=3)
uu = np.linspace(0, 1, 20001)
fx, fz = splev(uu, tck)
cum = np.r_[0, np.cumsum(np.hypot(np.diff(fx), np.diff(fz)))]
LEN = cum[-1]
N = int(round(LEN))
sd = np.arange(N) * LEN / N
P = np.stack([np.interp(sd, cum, fx), np.interp(sd, cum, fz)], 1)
# point 0: where the bridge's line meets the tarmac's inner edge
k0 = int(np.argmin(np.hypot(*(P - edge_in).T)))
P = np.roll(P, -k0, 0)
near = lambda q: int(np.argmin(np.hypot(*(P - np.array(q)).T)))
tan = np.roll(P, -1, 0) - np.roll(P, 1, 0)
tan /= np.hypot(tan[:, 0], tan[:, 1])[:, None]
LEFT = np.stack([tan[:, 1], -tan[:, 0]], 1)

for q, left, half in SHIFT:
    f = np.clip((half + 8 - np.abs((np.arange(N) - near(q) + N // 2) % N - N // 2)) / 8, 0, 1)
    P = P + LEFT * (left * f * f * (3 - 2 * f))[:, None]
for knots in SLIDE:
    ki = [near(q) for q, _ in knots]
    mv = np.interp(np.arange(N), ki, [v for _, v in knots], left=0, right=0)
    mv = np.convolve(np.r_[mv[-4:], mv, mv[:4]], np.ones(9) / 9, 'valid')
    P = P + LEFT * mv[:, None]
tan = np.roll(P, -1, 0) - np.roll(P, 1, 0)
tan /= np.hypot(tan[:, 0], tan[:, 1])[:, None]
LEFT = np.stack([tan[:, 1], -tan[:, 0]], 1)

# the bridge's stretch of the course, the gravel's, the widths
D0, D1 = near(deck_line[0]), near(deck_line[-1])
G_FROM = float(next(i for i in range(5, 60) if abs(kart(*P[i])[1]) > kart(*P[i])[2] + 0.15))      # the first point past the kart tarmac's outer edge
smooth = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
idx = np.arange(N)
hw = HW_TARMAC + (HW_GRAVEL - HW_TARMAC) * smooth((idx - (G_FROM - 4)) / 8)
hw = np.where(idx >= D0, HW_DECK, hw)
hw = np.where(idx > D1, HW_DECK + (HW_TARMAC - HW_DECK) * smooth((idx - D1) / max(1, N - D1)), hw)
# (on the kart track's tarmac the course is as wide as the tarmac: its borders are the kart track's white lines there,
# easing to the gravel's own width as it leaves)
wl, wr = hw.copy(), hw.copy()
# (a jump built wider than the course: the gravel covers it from foot to foot, each side by what the lidar has)
for q, more_l, more_r, half in WIDE:
    f = smooth((half + 6 - np.abs((idx - near(q) + N // 2) % N - N // 2)) / 6)
    wl, wr = wl + more_l * f * (idx < D0), wr + more_r * f * (idx < D0)
for i in range(int(G_FROM) + 1):
    _, off, khw = kart(*P[i])
    f = smooth((i - (G_FROM - 7)) / 6)
    wl[i] = (khw + off) * (1 - f) + hw[i] * f
    wr[i] = (khw - off) * (1 - f) + hw[i] * f
L, R = P + LEFT * wl[:, None], P - LEFT * wr[:, None]
if EDGE_LINE:
    e = np.array(EDGE_LINE)
    tk_, _ = splprep([e[:, 0], e[:, 1]], s=len(e) * 0.05, k=3)
    ex, ez = splev(np.linspace(0, 1, 400), tk_)
    el = np.stack([ex, ez], 1)
    et = np.gradient(el, axis=0); et /= np.hypot(et[:, 0], et[:, 1])[:, None]
    el = el - np.stack([et[:, 1], -et[:, 0]], 1) * EDGE_SOFT          # (towards the road: the line's right)
    ec = np.r_[0, np.cumsum(np.hypot(*np.diff(el, axis=0).T))]
    ia, ib = near(EDGE_LINE[0]), near(EDGE_LINE[-1])
    for i in range(ia, ib + 1):
        u = (i - ia) / (ib - ia) * ec[-1]
        q = np.array([np.interp(u, ec, el[:, 0]), np.interp(u, ec, el[:, 1])])
        f = min(1.0, (i - ia) / 3.0, (ib - i) / 3.0)                  # (eased into the border at each end)
        L[i] = L[i] * (1 - f) + q * f
    print(f'the second bend\'s inside along the drawn line, points {ia}..{ib}')
for side, line in EDGES:
    B = L if side == 'L' else R
    deck = line[0] == 'deck'
    if deck: line = [tuple(B[D1])] + line[1:]
    e = np.array(line)
    ec = np.r_[0, np.cumsum(np.hypot(*np.diff(e, axis=0).T))]
    ia, ib = (D1 if deck else near(line[0])), near(line[-1])
    if ib < ia: ib += N                                               # (across point 0)
    for k in range(ia, ib + 1):
        i = k % N
        if D0 <= i <= D1: continue                                    # (the deck keeps its own width)
        u = (k - ia) / (ib - ia) * ec[-1]
        q = np.array([np.interp(u, ec, e[:, 0]), np.interp(u, ec, e[:, 1])])
        f = min(1.0, 3.0 if deck else (k - ia) / 3.0, (ib - k) / 3.0)
        B[i] = B[i] * (1 - f) + q * f
    print(f'the {side} edge as drawn, points {ia % N}..{ib % N}')

# ---- the bridge's heights: over the map's ground at its ends, its underside CLEAR over the pit lane's far side and the
# track's west half, LOW over the track's east edge
ds = np.arange(D0, D1 + 1)
DP = P[ds]
dcum = np.r_[0, np.cumsum(np.hypot(*np.diff(DP, axis=0).T))]
g = ground(DP[:, 0], DP[:, 1])
on = np.array([kart(*p) for p in DP])                     # (kart point, metres right of its line, half width)
over = np.abs(on[:, 1]) < on[:, 2]                        # over the start straight's tarmac (between its white lines)
tk = np.nonzero(over & (dcum > 12))[0]
s_w, s_e = dcum[tk[0]], dcum[tk[-1]]                      # the track's west (right-hand) and east edges along the bridge
g_track = float(g[tk].max())
s_mid = (s_w + s_e) / 2
top, low = g_track + CLEAR + SLAB, g_track + LOW + SLAB
# knots: station, height; straight grades between them, rounded by a running mean (the vertical curves)
PIT = s_w - 9.0                                           # the pit lane's west side, about (its tyre row)
FOOT = 2.5                                                # m of the deck lying on the ground before it climbs (its rounding's room)
g_foot = float(np.interp(FOOT, dcum, g))
s_c = s_e + CREST_PAST
g_c = float(np.interp(s_c, dcum, g))
knots = [(-30, g[0]), (0, g[0]), (FOOT, g_foot), (s_w - RAMP_TOP, top), (s_c, top + CREST), (s_c + ROUND, top + CREST - 0.1 * ROUND), (dcum[-1] - 3, g[-1] + 0.04), (dcum[-1], g[-1]), (dcum[-1] + 30, g[-1])]
fine = np.arange(-30, dcum[-1] + 30, 0.25)
y = np.interp(fine, [k[0] for k in knots], [k[1] for k in knots])
def run(v, m):
    k = np.ones(int(m / 0.25)) / int(m / 0.25)
    return np.convolve(np.pad(v, len(k), mode='edge'), k, mode='same')[len(k):-len(k)]
# (the climb's foot is rounded over 5 m only, so that the deck leaves the ground where it begins; the climb over 12; the
# crest over 4, so that it rounds down quickly; the landing's foot over 5 again)
f_ = np.clip((fine - 8) / 6, 0, 1); f_ = f_ * f_ * (3 - 2 * f_)
c_ = np.clip(1 - np.abs(fine - s_c) / 6, 0, 1) + np.clip((fine - (dcum[-1] - 8)) / 4, 0, 1); c_ = np.clip(c_, 0, 1); c_ = c_ * c_ * (3 - 2 * c_)
y = run(run(y, 3.0), 2.0) * (1 - f_) + (run(run(y, 7.0), 5.0) * (1 - c_) + run(run(y, 2.5), 1.5) * c_) * f_
DY = np.interp(dcum, fine, y)
DY[0], DY[-1] = g[0], g[-1]
grade = np.gradient(DY, dcum)
print(f'the course: {LEN:.1f} m, {N} points; the bridge points {D0}..{D1} ({dcum[-1]:.1f} m), the gravel from point {G_FROM:.0f}')
print(f'the bridge: ground {g[0]:.2f} m at its foot, {g_track:.2f} on the track, {g[-1]:.2f} at its far end; the track under it from {s_w:.1f} to {s_e:.1f} m along')
for name, s in (('pit lane west', PIT), ('pit lane east', PIT + 5), ('track west edge', s_w), ('track middle', s_mid), ('track east edge', s_e), ('crest', s_c), ('crest + 6', s_c + 6), ('crest + 12', s_c + 12)):
    k = int(np.argmin(np.abs(dcum - s)))
    print(f'  {name:16s} {s:5.1f} m: top {DY[k] - g[k]:.2f} m over the ground, underside {DY[k] - g[k] - SLAB:.2f}')
print(f'  steepest {grade.max() * 100:.1f} % up, {-grade.min() * 100:.1f} % down')

# trestles: one on the grass west of the pit lane and one east of the track, both lying along the track (the bridge crosses
# it 35 degrees off square) so that neither reaches over the tarmac, and nothing between them: one span over the pit lane,
# the grid's strip with its wrapped bundles and the track. Square ones every 11 m or so over the infield and 9 m over the
# paddock. Each: x, z, the unit vector across its thin side, its half length
def trestles():
    out = []
    kp = on[int(np.argmin(np.abs(dcum - s_mid)))]
    i = int(kp[0]); t = KP[(i + 1) % len(KP)] - KP[i - 1]; t = t / np.hypot(*t)
    skew = np.array([t[1], -t[0]])                        # across the track
    main = [PIT - 1.2, s_e + 1.7]
    want = list(main)
    k = main[1]
    while k + 8 < dcum[-1] - 4: k += 8; want.append(k)
    k = main[0]
    while k - 8 > 3: k -= 8; want.append(k)
    for s in sorted(want):
        j = int(np.argmin(np.abs(dcum - s)))
        if DY[j] - g[j] < 0.9: continue
        d = DP[min(j + 1, len(DP) - 1)] - DP[max(j - 1, 0)]; d = d / np.hypot(*d)
        a = skew if s in main else d
        if a @ d < 0: a = -a
        out.append([round(float(DP[j][0]), 2), round(float(DP[j][1]), 2), round(float(a[0]), 3), round(float(a[1]), 3), round(float((HW_DECK + 0.3) / (a @ d)), 2), round(float(dcum[j]), 1)])
    return out
PIERS = trestles()

fin = int(round(G_FROM)) + FINISH_PAST
ks = int(np.argmin(np.abs(dcum - (s_w - SPAWN_BACK))))
spawn = int(ds[ks])
edge = min(abs(kart(*q)[1]) - kart(*q)[2] for q in (L[fin], R[fin], P[fin]))
print(f'the timing line at point {fin}: {edge:.1f} m at least past the kart tarmac\'s edge; the spawn {dcum[ks]:.1f} m along the bridge, {DY[ks] - g[ks]:.2f} m up')
r2 = lambda a: [[round(float(x), 2), round(float(z), 2)] for x, z in a]
course = {
    'name': 'RAPLA SUPERMOTO', 'step': 1, 'length': round(float(LEN), 1), 'pts': r2(P), 'L': r2(L), 'R': r2(R),
    'gravel': [round(float(G_FROM), 1), N + 20], 'blend': BLEND, 'finish': fin, 'spawn': spawn, 'spawnY': round(float(DY[ks]), 2),
    'checkpoints': [near((-60.0, 12.0)), near((-80.0, 75.4))],
    'walls': [],
    'deck': {'from': int(D0), 'to': int(D1), 'hw': HW_DECK + 0.3, 'slab': SLAB, 'piers': PIERS,
             'pts': [[round(float(p[0]), 2), round(float(p[1]), 2), round(float(yy), 3)] for p, yy in zip(DP, DY)],
             'track': [round(float(s_w), 1), round(float(s_e), 1)],
             'ground': [round(float(v), 2) for v in g]},
}
open(FILE, 'w').write(json.dumps(course, separators=(',', ':')) + '\n')
print('finish at point', fin, 'spawn', spawn, 'checkpoints', course['checkpoints'], 'trestles at', PIERS)

if LOOK:
    import io, subprocess
    from PIL import Image, ImageDraw
    x0, z0, x1, z1, res = -125.0, -55.0, 30.0, 100.0, 0.1
    url = ('https://kaart.maaamet.ee/wms/fotokaart?service=WMS&version=1.1.1&request=GetMap&layers=EESTIFOTO&styles=&srs=EPSG:3301&format=image/png'
           f'&bbox={548400 + x0},{6543000 - z1},{548400 + x1},{6543000 - z0}&width={int((x1 - x0) / res)}&height={int((z1 - z0) / res)}')
    im = Image.open(io.BytesIO(subprocess.run(['curl', '-s', '-f', '--max-time', '180', url], capture_output=True).stdout)).convert('RGB')
    d = ImageDraw.Draw(im)
    px = lambda a: [((x - x0) / res, (z - z0) / res) for x, z in a]
    for a, c in ((L, (255, 140, 0)), (R, (255, 140, 0)), (P, (0, 255, 255))):
        d.line(px(a) + px(a[:1]), fill=c, width=2)
    d.line(px(DP), fill=(255, 0, 255), width=3)
    for i in range(0, N, 20): d.text(px(P[i:i + 1])[0], str(i), fill=(255, 255, 255))
    for s in PIERS:
        j = int(np.argmin(np.abs(dcum - s))); q = px(DP[j:j + 1])[0]; d.ellipse([q[0] - 6, q[1] - 6, q[0] + 6, q[1] + 6], outline=(255, 255, 0), width=2)
    for i, c in ((fin, (255, 0, 0)), (spawn, (0, 255, 0))):
        d.line(px([L[i], R[i]]), fill=c, width=4)
    im.save(LOOK, quality=88)
