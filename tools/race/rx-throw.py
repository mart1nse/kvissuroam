"""Where the Audru rallycross's cars throw gravel out onto the grass (Martin 9 Dec 2026: "a smoother edge transition from
gravel to grass ... a few stones or gravel thrown out at the outer edges of the ideal line and then overall smoother
transition too").

The racing line's band (public/data/prn/rx-line.json, from `python3 tools/race/lap-line-bake.py rx bake`) says how far
across the course the drives reach at each metre. Where it comes near a border, or runs out past it, the wheels throw the
loose stone over that border: the nearer (or the further past), the more. Per course point and side, a share 0..1, smoothed
along the course, only on the gravel and its blends; src/world/prn/rallycross.js paints the wider, patchier fringe and lays
the stones from it.

And how far out from each border the grass is free (no paved ground, no water; up to 8 m, tools/race/audru-rx/room.json):
the fringe and the stones stop short of it.

  python3 tools/race/rx-throw.py          -> src/race/rxthrow.json   (run again after a re-bake of the line)
"""
import base64, json, math, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
NEAR = 1.2       # m: a band reaching nearer the border than this throws some...
SPAN = 2.4       # ...all of it from NEAR - SPAN (1.2 m past the border)
EDGE = 0.35      # the band reaches as far as its columns at this share of the row's strongest
SIGMA = 4.0      # points: the smoothing along the course

R = json.load(open(ROOT + 'src/race/audrurx.json'))
D = json.load(open(ROOT + 'public/data/prn/rx-line.json'))
P, N = R['pts'], len(R['pts'])
band, cols, e, od = base64.b64decode(D['band']), D['cols'], D['e'], D['od']
G0, G1 = R['gravel']
BLEND = R['blend']


def width(side, i):
    q = R[side][i]
    return math.hypot(q[0] - P[i][0], q[1] - P[i][1])


def smooth(t):
    return 0 if t <= 0 else 1 if t >= 1 else t * t * (3 - 2 * t)


def share(s):
    return smooth((s - (G0 - BLEND / 2)) / BLEND) * smooth(((G1 + BLEND / 2) - s) / BLEND)


# (the band's columns run from -e to +e metres, to the right of the way it is driven: src/race/lapline.js)
raw = {'L': [0.0] * N, 'R': [0.0] * N}
for i in range(N):
    row = band[i * cols:(i + 1) * cols]
    m = max(row)
    if m < 20:
        continue
    cs = [c for c in range(cols) if row[c] >= EDGE * m]
    reachL, reachR = -(-e + cs[0] * od), -e + cs[-1] * od
    for side, reach in (('L', reachL), ('R', reachR)):
        gap = width(side, i) - reach
        raw[side][i] = max(0.0, min(1.0, (NEAR - gap) / SPAN))

# the free grass out from each border, measured in the game (the map's own vectors paint the circuit's whole infield
# as tarmac, which the ground does not show): tools/race/audru-rx/room.mjs
ROOM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audru-rx', 'room.json')))
room = {side: [ROOM[side][i] if share(i) > 0 else 0.0 for i in range(N)] for side in ('L', 'R')}

out = {}
k = int(3 * SIGMA)
wts = [math.exp(-0.5 * (j / SIGMA) ** 2) for j in range(-k, k + 1)]
for side in ('L', 'R'):
    v = []
    for i in range(N):
        t = sum(wts[j + k] * raw[side][(i + j) % N] for j in range(-k, k + 1)) / sum(wts)
        v.append(t * share(i))
    out[side] = ''.join(str(min(9, round(t * 9))) for t in v)
    # (the room in half metres, as a letter: 'a' none, 'q' 8 m)
    out['room' + side] = ''.join(chr(97 + int(r * 2)) for r in room[side])

json.dump({'v': 1, 'note': 'L/R: gravel thrown over each border, 0-9 per course point; roomL/roomR: free grass out from it, half metres from a (tools/race/rx-throw.py)', **out},
          open(ROOT + 'src/race/rxthrow.json', 'w'))
for side in ('L', 'R'):
    s = out[side]
    print(side, 'points with any:', sum(c != '0' for c in s), 'strong (>=6):', sum(c >= '6' for c in s),
          'room under 3 m on the gravel:', sum(1 for i in range(N) if share(i) > 0 and room[side][i] < 3))
