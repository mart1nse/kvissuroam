"""A lap's worn line and tyre marks, made from how it is really driven: Pirita-Kose (Martin 28 Nov 2026: "implement
the ideal trajectory darker part and then some tire tracks that fit in nicely and are not too aggressive. to pirita
track") and Toomemägi (Martin 28 Nov 2026: "the darker ideal trajectory slight darkening ... add also a bit of skid
marks").

Laps send their drive (src/race/laplines.js, the lap's replay: 10 samples a second of place, heading, speed, each
axle's slide and rub, the ground): every finished lap in Tallinn, and on Toomemägi a lap within 5 % of its car's
record. `node tools/race/lap-lines.mjs fetch` (Toomemägi) and `CITY=tallinn node tools/race/lap-lines.mjs fetch`
(Pirita) copy them to /mnt/project-files/toomemagi-lines/ and pirita-lines/runs.ndjson.

  python3 tools/race/lap-line-bake.py <pirita|toome|velo|audru|rapla|rx|sm|drag> bake [dir]       the JSON the game draws (public/data/...)
  python3 tools/race/lap-line-bake.py toome zones [dir]                                           only its most worn places (ZONES)
  python3 tools/race/lap-line-bake.py <pirita|toome|velo|audru|rapla|rx|sm|drag> map [dir] [out]  the worn band laid out straight, to look at

How the drives are merged. Each drive is drawn again between its samples (along the speeds at both ends, as the
replays are), every STEP metres, and its four wheel paths are put in the lap's own frame: metres along the lap and
across it (right of the way it is driven). Each wheel wears the road along its path: ROLL a metre for rolling, more
under the brakes and where it slides (as hard as the game's own tyre marks are drawn), only where the car is on
hard ground. Summed over the drives, per drive that came by, smoothed, that is the wear; the band the game draws is
1 - exp(-k wear / its 97th percentile). The marks: every stretch a rear wheel slid hard enough, a ribbon as wide as
its tyre (broader when it went sideways).
"""
import base64, gzip, json, math, os, sys
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
# per lap: its points, where the bake goes, where the drives are, how strong (Martin wants Toomemägi's "slight")
# (and the marks: at most MARKS_N, where at least MARK_SHARE of the drives slid)
# (Pirita until 2 Dec 2026 kept every mark of its 30 drives; from Tallinn's first day of players, 727 drives, the most
# and hardest where 30 % slid, spread along the lap: MARK_BIN)
TRACKS = {'pirita': ('src/race/pirita.json', 'public/data/tln/pirita-line.json', '/mnt/project-files/pirita-lines', 1.6, 0.55, 1000, 0.3),
          'toome': ('src/race/track.json', 'public/data/toome-line.json', '/mnt/project-files/toomemagi-lines', 1.6, 0.4, 260, 0.25),
          # the drag strip at Ülenurme (Martin 2 Dec 2026: "the first round of the drag strip darkened ideal line and the skid
          # marks. use also the crash and spin tyre tracks over all the track"): its runs (`DRAG=1 node tools/race/lap-lines.mjs
          # fetch`), every slide kept, launches and wheelspin too; its line is open (src/race/dragpath.json, -60 m to 520 m
          # down the strip), drawn by src/race/dragline.js
          # the Pirita velodrome (Martin 6 Dec 2026: bake its worn line and tyre marks like Pirita's from the drives logged
          # since 5 Dec, `CITY=tallinn TRACK=velo node tools/race/lap-lines.mjs fetch`): its line is the track's middle
          # round the oval (src/race/velopath.json, `node tools/race/velo-path.mjs`), drawn by src/world/tln/veloline.js
          # on the banked track's own surface
          'velo': ('src/race/velopath.json', 'public/data/tln/velo-line.json', '/mnt/project-files/velo-lines', 1.6, 0.55, 60, 0.3),
          # the Audru circuit in Pärnu (Martin 6 Dec 2026: "bake the ideal trajectory with skids ... make sure the skids go over
          # the kerbs too"): its drives logged since 5 Dec (`CITY=parnu node tools/race/lap-lines.mjs fetch`), along its lap
          # (src/race/audru.json), drawn by src/world/prn/audruline.js; marks where a fifth of the drives slid, spread along
          # (baked again 10 Dec 2026 from a day of everybody's time attacks since Pärnu opened, Martin: "bake audru circuit
          # (only curcuit) with ideal lin and tire tracks now as it has seen 24h of real timeattacking": 761 drives against
          # the first bake's 31, so the marks are fewer to a stretch, 5 in 20 m and 280 in all, or the corners read black)
          'audru': ('src/race/audru.json', 'public/data/prn/audru-line.json', '/mnt/project-files/audru-lines', 1.6, 0.55, 280, 0.2),
          # the Audru rallycross (Martin 8 Dec 2026: "start baking the first ideal line also to the gravel ... build the ideal
          # line darker patching ontop of it"): its drives logged since 7 Dec (`CITY=parnu TRACK=rx node tools/race/lap-lines.mjs
          # fetch`), along the course's middle (src/race/audrurx.json, its half width the wider side),
          # drawn by src/world/prn/rxline.js, on the gravel and on its own tarmac (not where it runs on the circuit: off_circuit); light
          # marks where 30 % slid (on gravel nearly every drive slides), on the circuit too. Also writes
          # src/race/rxruts.json: the line's middle through the gravel's corners, sunk there (src/world/prn/rallycross.js)
          'rx': ('src/race/audrurx.json', 'public/data/prn/rx-line.json', '/mnt/project-files/rx-lines', 2.2, 0.3, 70, 0.3),
          # Rapla's kart track (Martin 14 Dec 2026, of the painted lilac tarmac: "perhaps it is possible to add more character
          # there aswell"): its drives logged since 13 Dec (`CITY=rapla node tools/race/lap-lines.mjs fetch`), along its lap
          # (src/race/rapla.json), drawn by src/world/rpl/kartline.js; 71 drives at the first bake
          'rapla': ('src/race/rapla.json', 'public/data/rpl/kart-line.json', '/mnt/project-files/rapla-lines', 1.6, 0.55, 200, 0.2),
          # Rapla's SUPERMOTO gravel lap and its bridge (Martin 19 Dec 2026: "ideal line bake in supermoto ... add the line to
          # the track. also add it to the bridge gravel"): its drives logged since 14 Dec (the room's track 'rx', `CITY=rapla
          # TRACK=rx node tools/race/lap-lines.mjs fetch`), along the course's middle (src/race/raplasm.json, its half width
          # the wider side), drawn by src/world/rpl/smline.js on the gravel, the bridge's deck and the far foot's tarmac (not
          # where it crosses the KART track's tarmac, which has its own line: off_circuit); light marks as the rallycross's
          'sm': ('src/race/raplasm.json', 'public/data/rpl/sm-line.json', '/mnt/project-files/rapla-sm-lines', 2.2, 0.3, 70, 0.3),
          # Ahvenisto in Hämeenlinna (Martin 22 Dec 2026, "more life-like"): no drives logged yet, so tools/fin/ahvenisto-line.py
          # makes them up and calls this bake's steps itself; drawn by src/world/hml/ahvenisto.js. A share of 0.02: single slides count
          'ahvenisto': ('src/race/ahvenisto.json', 'public/data/hml/ahvenisto-line.json', '/mnt/project-files/ahvenisto-lines', 1.6, 0.5, 230, 0.02),
          # Ahvenisto's rallycross (Martin 26 Dec 2026: "Ahven rallycross, add ideal worn line"): eight drives of it by then, so mostly made up
          # by tools/fin/ahvenisto-rx-line.py, which lays those in (`CITY=hameenlinna TRACK=rx node tools/race/lap-lines.mjs fetch`)
          'ahvrx': ('src/race/ahvrx.json', 'public/data/hml/ahvrx-line.json', '/mnt/project-files/finland/ahvenisto-rx-lines', 2.2, 0.3, 70, 0.02),
          # Helsinki Thunder: made up at first (24 Dec 2026), from the drives players have logged since 29 Dec (Martin, asked whether to bake
          # them: "perhaps yes use it"; `CITY=helsinki node tools/race/lap-lines.mjs fetch`). Run it by tools/hel/thunder/line.py, which
          # puts the grid's launches on it; drawn by src/world/hel/thunderline.js
          'thunder': ('src/race/thunder.json', 'public/data/hel/thunder-line.json', '/mnt/project-files/thunder-lines', 1.6, 0.5, 200, 0.2),
          # Biķernieki in Riga (24 Dec 2026), made up the same way by tools/riga/bikernieki/line.py; drawn by src/world/riga/bikernieki.js
          'bikernieki': ('src/race/bikernieki.json', 'public/data/riga/bikernieki-line.json', '/mnt/project-files/bikernieki-lines', 1.6, 0.5, 230, 0.02),
          # the rallycross track inside it (27 Dec 2026), made up by tools/riga/bikernieki/rx/line.py; drawn by src/world/riga/bikernieki.js
          'bikrx': ('src/race/bikrx.json', 'public/data/riga/bikrx-line.json', '/mnt/project-files/bikernieki-rx-lines', 2.2, 0.3, 90, 0.02),
          'drag': ('src/race/dragpath.json', 'public/data/drag-line.json', '/mnt/project-files/drag-lines', 1.6, 0.55, 500, 0)}
TRACK = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in TRACKS else sys.exit(__doc__)
LAP_FILE, OUT, DIR, K, MARK_MAX, MARKS_N, MARK_SHARE = TRACKS[TRACK]
MARK_BIN = (20.0, 12) if TRACK == 'pirita' else (20.0, 5) if TRACK in ('audru', 'rapla') else (20.0, 4) if TRACK in ('velo', 'rx', 'sm', 'ahvenisto', 'ahvrx', 'thunder', 'bikernieki', 'bikrx') else None   # (metres, marks) see pick()
# (the velodrome: nearly every drive slides round both bends, a mark often 80 m long; 140 marks were a black field there,
# so at most 4 starting in 20 m, 60 in all)
LAP = json.load(open(ROOT + LAP_FILE))
if 'hw' not in LAP:                # (the rallycross: borders either side of its middle; the wider side counts)
    _P, _L, _R = (np.array(LAP[k], float) for k in ('pts', 'L', 'R'))
    LAP['hw'] = np.maximum(np.hypot(*(_L - _P).T), np.hypot(*(_R - _P).T)).tolist()
# drives left out (Martin 29 Nov 2026: "exclude all laps from tesla" on Toomemägi: the Rocket's line is not the others')
# (and on Pirita since 2 Dec 2026: the Rocket flies over the lap's corners, its line is not the others' either)
SKIP = {'rocket'}
# the ideal line alone (Martin 29 Dec 2026: "let audru have more ideal line baked in. like ahvenisto but not quite like the drift
# part"): only finished laps within this much of their car's best. Everybody's laps, slow ones and those given up, wore Audru's
# whole width a little and no groove stood out of it
QUICK = {'audru': 1.07, 'thunder': 1.1}.get(TRACK)
# (and only drives from then on: before its launch Thunder's walls could be ridden for a quicker lap, and its line went along them)
SINCE = {'thunder': '2026-12-26T21:30'}.get(TRACK, '')
TAPER_M = 45.0
QUARTER_M = 402.336
FADE_TO = 1.0
OPEN = TRACK == 'drag'          # (an open line: its last point does not join its first; nothing is near either end)
P = np.array(LAP['pts'], float); N = len(P); HW = np.array(LAP['hw'], float)
SEG = np.roll(P, -1, 0) - P; SL = np.hypot(SEG[:, 0], SEG[:, 1])
SS = np.r_[0, np.cumsum(SL)]; LEN = SS[-1]
POSE_DEC = [2, 2, 2, 3, 3, 3, 2, 2, 3, 0, 0, 2, 2, 2, 0, 1, 1, 1, 1, 1, 0]
SC = np.array([10.0 ** d for d in POSE_DEC])
# the cars' measures (src/cars/specs.js: wheelbase, share behind the front axle, track, tyre widths)
CARS = {'w201': (2.665, 0.47, 1.428, None), 'crv': (2.62, 0.42, 1.565, None), 'enyaq': (2.765, 0.51, 1.577, None),
        'rav4': (2.69, 0.42, 1.605, None), 'passat': (2.703, 0.38, 1.499, None), 'mazda6': (2.75, 0.4, 1.59, None),
        'bz4x': (2.85, 0.5, 1.605, None), 'f40': (2.45, 0.58, 1.6, (0.245, 0.335)), 'cgt': (2.73, 0.58, 1.587, (0.265, 0.335)),
        'audi200': (2.687, 0.41, 1.511, None), 'm3': (2.761, 0.5, 1.539, (0.245, 0.265)), 'impreza': (2.52, 0.43, 1.49, (0.235, 0.235)),
        'e61': (2.886, 0.49, 1.57, (0.245, 0.275)), 'focus': (2.615, 0.45, 1.55, (0.225, 0.225)), 'rocket': (2.65, 0.52, 1.64, (0.245, 0.325)), 'bus': (5.95, 0.62, 1.98, (0.275, 0.55)),
        'lfa': (2.605, 0.52, 1.57, (0.265, 0.305)), 'murcielago': (2.665, 0.58, 1.665, (0.245, 0.335)), 'gt3rs': (2.457, 0.6, 1.606, (0.275, 0.335))}

TIGHT = TRACK == 'thunder'   # (its hairpins are driven at the wall: to_band, squeeze)
TURN_M = 8.0                 # metres either side the band's frame is smoothed over
STEP = 0.35                  # metres between the points a drive is drawn at again
E = 20.0 if TRACK == 'drag' else 9.0 if TRACK in ('rx', 'sm', 'ahvrx') else 12.0   # the band (the drag strip: its spins and crashes off the lanes, the runway is 31 m wide)
                             # the band: metres either side of the lap's line (the fast laps use the pavements, tiles and cuts past
                             # the kerbs: Toomemägi 29 Nov; Pirita 1 Dec 2026, Martin: "make sure to check that they go on sidewalks,
                             # any painted other structures / parts of the tracks and small cutting areas"; it was 7 m there)
DS, DD = 1.0, 0.25           # the wear grid: a row a metre along, a column every 0.25 m across
OS, OD = 1.0, 0.5            # what the game gets: a row a metre along, a column every half metre across
ROLL, BRAKE, SLIDE = 1.0, 0.6, 2.0
BLUR_S, BLUR_D = 3.0, 0.75    # the wear smoothed over this along and across (one broad band, not each car's wheels)
TOP_PCT = 97                 # the wear the band is measured against: this percentile of it
if TRACK == 'drag':
    # (Martin 2 Dec 2026, the first round: "might there be something wrong with the tire marks / dark patch?": one broad band
    # over each lane, as dark all the way down as at the launch. A drag lane is worn as two tyre lines, darkest where the
    # cars pull away: the wheels' own paths, half as wide a grid, measured against the launch, not the lane's middle)
    # (3 Dec 2026, #1352 took the band off: "still looks heavy"; then, the same morning: "make the track a bit darker from
    # the middle ... like a wider line that has seen many starts, it can fade out a bit to the end": one wide soft band
    # a lane again, light (src/race/dragline.js), its wear thinning down the strip, FADE_TO of the launch's at the finish)
    BLUR_S, BLUR_D = 5.0, 0.8
    TOP_PCT = 99.0
    FADE_TO = 0.35
# The velodrome's whole track is driven on (472 drives over a track 10 to 13 m wide), so its band was the whole track made
# a little darker, a see-through layer over half the picture of a phone, with the line in it; Martin 6 Dec 2026 on his
# Xiaomi: hitches "on the new skid mark baked velodrome", the frame rate uneven. Only the wear over this percentile of the
# worn grid is drawn there: the line as a band, about half the track's area.
# (Audru from 10 Dec 2026, 761 drives: the whole track and its run-offs faintly worn, 67 % of the band's grid; over the
# 30th percentile, 22 %: the line itself, unbroken round the lap, and less than half the old band's quads for a phone)
FLOOR_PCT = float(os.environ.get('FLOOR', 45 if TRACK == 'velo' else 30)) if TRACK in ('velo', 'audru', 'rapla', 'ahvenisto', 'thunder') else 0
OFF = 4.0                    # a drive is off the lap where its middle is this far past the lap's half width (Pirita 2.5 until 1 Dec)
# wear counted only where the car's middle was on hard ground (replay flag 4)? Not on Pirita since 1 Dec 2026: its kerbs'
# footways and its cuts are grass to the map's grid, so the footways and cut corners got none; the game draws worn soil
# where the ground is grass, gravel or dirt (src/world/tln/piritaline.js)
HARD_ONLY = TRACK == 'toome'
# a lap given up (a drive with 'part', src/race/laplines.js PART_S): kept if this much of it is on the lap (its end
# is often where it left it); a finished lap's drive needs ON_FULL
ON_FULL, ON_PART = (0.5, 0.5) if TRACK == 'drag' else (0.9, 0.7)   # (the drag strip: a run that left the runway counts too)
EDGE_M = 2.0                 # the band fades out over this at its sides
MARK_MIN, MARK_SHOW, MARK_M = 0.1, 0.6, 5.0   # a mark is kept where the slide is over MARK_MIN, if it reaches MARK_SHOW
                             # and is MARK_M metres long; its ends fade in and out
LEAD_M, LEAD_SL = 6.0, 0.5   # a mark reaches back up to LEAD_M before its slide (as LEAD_SL of its hardest), fading in
FADE_IN, FADE_OUT = 12.0, 5.0   # metres a mark grows over from its start, and dies over before its end
# pulling away from standing (after a crash, a reset, a stop): no slide counted, no marks (launches(); Pirita only)
LAUNCH_V0, LAUNCH_V1, LAUNCH_M = 4.0, 70 / 3.6, 90.0
LAUNCHES = TRACK in ('pirita', 'velo', 'audru', 'rapla', 'rx', 'sm', 'ahvrx', 'thunder')   # (not the drag strip: there the launches are the point; the velodrome's
                                  # race starts from its grid and pulling away after a spin leave none, as on Pirita)
COARSE, CAND = 8, 3          # to_lap: every COARSE-th lap point looked at first, the CAND nearest of them searched round
PATCH = 0.15                 # a tyre's contact patch: a mark's width when it is dragged sideways (src/skidmarks.js)


def load(d):
    p = os.path.join(d, 'runs.ndjson')
    runs = [json.loads(l) for l in open(p)] if os.path.exists(p) else []
    runs = [r for r in runs if r['at'] >= SINCE]
    return quick(runs) if QUICK else runs


def frames(r):
    """a drive's samples as an (n, 21) array of values, and its time in seconds; None when it is not what it says"""
    try:
        a = np.array(gzip.decompress(base64.b64decode(r['z'])).decode().split(','), dtype=np.float64)
    except Exception:
        return None
    v, f, ms, n = a[:4].astype(int)
    if v != 1 or f != 21 or a.size != 4 + n * 21: return None
    return np.cumsum(a[4:].reshape(n, 21), axis=0) / SC, ms / 1000


def wrap(a):
    return np.arctan2(np.sin(a), np.cos(a))


def redraw(fr, dur):
    """the drive every STEP metres: x, z, yaw, skidF, skidR, rubF, rubR, brake, hard ground (the place along the speeds at both
    ends of each tenth of a second, as src/race/replay.js replayAt draws it)"""
    n = len(fr); out = []
    for i in range(n - 1):
        A, B = fr[i], fr[i + 1]
        span = min(0.1, dur - i * 0.1) if i == n - 2 else 0.1
        span = max(span, 1e-3)
        d = math.hypot(B[0] - A[0], B[1] - A[1])
        if d > 12: continue                                        # (moved: R, a reset)
        k = max(1, int(math.ceil(d / STEP)))
        f = np.arange(k) / k
        f2 = f * f; f3 = f2 * f
        h10 = f3 - 2 * f2 + f; h11 = f3 - f2; h01 = 3 * f2 - 2 * f3; h00 = 1 - h01
        x = h00 * A[0] + h10 * span * A[6] + h01 * B[0] + h11 * span * B[6]
        z = h00 * A[1] + h10 * span * A[7] + h01 * B[1] + h11 * span * B[7]
        yaw = A[3] + wrap(B[3] - A[3]) * f
        rest = A[[16, 17, 18, 19, 9]][None] + (B[[16, 17, 18, 19, 9]] - A[[16, 17, 18, 19, 9]])[None] * f[:, None]
        hard = np.where(f < 0.5, int(A[20]) & 4, int(B[20]) & 4) > 0          # (flag 4: the car on paving, multiplayer.js poseNow)
        v = math.hypot(A[6], A[7]) + (math.hypot(B[6], B[7]) - math.hypot(A[6], A[7])) * f
        out.append(np.c_[x, z, yaw, rest, hard, v])
    return np.vstack(out) if out else np.zeros((0, 10))


def launches(D):
    """where the car is pulling away from (almost) standing: from below LAUNCH_V0 until it is past LAUNCH_V1 or has gone
    LAUNCH_M metres (Pirita, Martin 1 Dec 2026: "when player has crashed and joins the track or starts from almost
    standstill then do not log the acceleration / burnout tire marks")"""
    v = D[:, 9]; st = np.r_[np.hypot(np.diff(D[:, 0]), np.diff(D[:, 1])), 0]
    out = np.zeros(len(D), bool); on = False; run = 0.0
    for j in range(len(D)):
        if v[j] < LAUNCH_V0: on = True; run = 0.0
        elif on and (v[j] > LAUNCH_V1 or run > LAUNCH_M): on = False
        out[j] = on; run += st[j] if st[j] < 3 else 0
    return out


def centre(s):
    """the lap's line at s metres (along its points, as the game reads it)"""
    s = np.mod(s, LEN)
    i = np.clip(np.searchsorted(SS, s, 'right') - 1, 0, N - 1); t = (s - SS[i]) / SL[i]
    return P[i, 0] + SEG[i, 0] * t, P[i, 1] + SEG[i, 1] * t


def frame(s):
    """the band's own frame at s: its way along, smoothed over TURN_M metres either side (so it does not fold inside
    the tight corners), as (tx, tz); right of it is (-tz, tx) (src/world/tln/piritaline.js does the same)"""
    ax, az = centre(s - TURN_M); bx, bz = centre(s + TURN_M)
    l = np.hypot(bx - ax, bz - az)
    return (bx - ax) / l, (bz - az) / l


def to_band(x, z):
    """points into the band's frame: (s, d, i the lap point before)"""
    s, _, i = to_lap(x, z)
    cx, cz = centre(s); tx, tz = frame(s)
    ex, ez = x - cx, z - cz
    if TIGHT:
        # (on till the place lies straight across the frame there: on the inside of a hairpin the nearest piece of the lap
        # jumps from one side of the bend to the other, and one step left a hole in the line at its apex)
        for _ in range(12):
            s = np.mod(s + np.clip(0.6 * (ex * tx + ez * tz), -2, 2), LEN)
            cx, cz = centre(s); tx, tz = frame(s); ex, ez = x - cx, z - cz
        return s, ex * -tz + ez * tx, i
    return np.mod(s + ex * tx + ez * tz, LEN), ex * -tz + ez * tx, i


def squeeze(s, d):
    """how long a metre of the lap is d metres right of its line: under 1 on the inside of a bend, where as much rubber lies on less road"""
    (ax, az), (bx, bz) = frame(s - 1), frame(s + 1)
    return np.clip(1 - d * wrap(np.arctan2(bz, bx) - np.arctan2(az, ax)) / 2, 0.3, 2)


def to_lap(x, z, hint=None):
    """points into the lap's frame: (s metres along, d metres right of the line, i the lap point before): the nearest of
    the lap's pieces, looked for near the COARSE nearest of every 8th lap point (a drive of 10 000 points against 3000
    pieces at once was 9 s a drive; 2 Dec 2026, 762 drives)"""
    s = np.empty(len(x)); dd = np.empty(len(x)); ii = np.empty(len(x), int)
    cpts = P[::COARSE]; win = np.arange(-2 * COARSE, 2 * COARSE + 1)
    for c in range(0, len(x), 4000):
        q = slice(c, c + 4000); qx = x[q]; qz = z[q]; m = len(qx)
        g2 = (qx[:, None] - cpts[None, :, 0]) ** 2 + (qz[:, None] - cpts[None, :, 1]) ** 2
        top = np.argsort(g2, 1)[:, :CAND] * COARSE
        cand = np.mod(top[:, :, None] + win[None, None, :], N).reshape(m, -1)
        px = qx[:, None] - P[cand, 0]; pz = qz[:, None] - P[cand, 1]
        sx = SEG[cand, 0]; sz = SEG[cand, 1]; sl = SL[cand]
        t = np.clip((px * sx + pz * sz) / (sl ** 2), 0, 1)
        ex = px - t * sx; ez = pz - t * sz
        e2 = ex * ex + ez * ez
        if OPEN: e2[cand == N - 1] = np.inf            # (the open line's last piece back to its first is no piece)
        k = np.argmin(e2, 1); r = np.arange(m)
        i = cand[r, k]; tt = t[r, k]
        s[q] = SS[i] + tt * SL[i]
        # right of the way it is driven: (-tz, tx)
        tx = SEG[i, 0] / SL[i]; tz = SEG[i, 1] / SL[i]
        dd[q] = ex[r, k] * -tz + ez[r, k] * tx
        ii[q] = i
    return s, dd, ii


def to_lap_all(x, z):
    """(to_lap against every piece: what the coarse look must agree with, for a check)"""
    s = np.empty(len(x)); dd = np.empty(len(x)); ii = np.empty(len(x), int)
    for c in range(0, len(x), 4000):
        q = slice(c, c + 4000)
        px = x[q, None] - P[None, :, 0]; pz = z[q, None] - P[None, :, 1]
        t = np.clip((px * SEG[None, :, 0] + pz * SEG[None, :, 1]) / (SL[None] ** 2), 0, 1)
        ex = px - t * SEG[None, :, 0]; ez = pz - t * SEG[None, :, 1]
        e2 = ex * ex + ez * ez
        i = np.argmin(e2, 1); tt = t[np.arange(len(i)), i]
        s[q] = SS[i] + tt * SL[i]
        tx = SEG[i, 0] / SL[i]; tz = SEG[i, 1] / SL[i]
        dd[q] = ex[np.arange(len(i)), i] * -tz + ez[np.arange(len(i)), i] * tx
        ii[q] = i
    return s, dd, ii


def wheels(D, car):
    wb, cg, tr, ty = CARS.get(car, (2.65, 0.45, 1.55, None))
    a = wb * cg; b = wb - a; ht = tr / 2; ty = ty or (0.205, 0.205)
    x, z, yaw = D[:, 0], D[:, 1], D[:, 2]
    fx = np.sin(yaw); fz = -np.cos(yaw); sx = np.cos(yaw); sz = np.sin(yaw)
    out = []
    for front in (True, False):
        k = D[:, 3 if front else 4]; rub = D[:, 5 if front else 6]
        k1 = np.clip((k - 0.08) / 0.55, 0, 1)
        sl = k1 * k1 * (3 - 2 * k1) * (0.5 + 0.5 * np.minimum(1, rub / 7))     # (as src/skidmarks.js lays a mark)
        al = a if front else -b
        for sd in (-ht, ht):
            out.append((x + fx * al + sx * sd, z + fz * al + sz * sd, sl, ty[0 if front else 1]))
    return out


def blur1(a, sigma, step, axis, circular):
    r = max(1, int(math.ceil(3 * sigma / step)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) * step / sigma) ** 2); k /= k.sum()
    out = np.zeros_like(a)
    for j, kv in enumerate(k):
        o = j - r
        if circular: out += kv * np.roll(a, o, axis)
        else:
            sh = np.roll(a, o, axis)
            if o > 0: sh[(slice(None),) * axis + (slice(0, o),)] = 0
            elif o < 0: sh[(slice(None),) * axis + (slice(o, None),)] = 0
            out += kv * sh
    return out


def merge(runs):
    rows = int(math.ceil(LEN / DS)); cols = int(round(2 * E / DD)) + 1
    wear = np.zeros((rows, cols)); cover = np.zeros(rows); used = []; marks = []; meta = []
    for r in runs:
        if r['car'] in SKIP: continue
        got = frames(r)
        if got is None: continue
        D = redraw(*got)
        if len(D) < (20 if TRACK == 'drag' else 200): continue
        s, d, i = to_lap(D[:, 0], D[:, 1])
        on = np.abs(d) < HW[i] + OFF
        if on.mean() < (ON_PART if r.get('part') else ON_FULL): print(f"  drive {r['id']} ({r['car']}) left out: {100 * (1 - on.mean()):.0f} % of it off the lap"); continue
        used.append(r)
        if LAUNCHES:
            lz = launches(D); D[lz, 3] = 0; D[lz, 4] = 0                    # (no slide: wheelspin pulling away leaves nothing)
        # which metres of the lap it drove (on the lap)
        cov = np.zeros(rows, bool); cov[np.clip((s[on] / DS).astype(int), 0, rows - 1)] = True
        if TIGHT:
            # (nor is the metre of a hairpin's apex it was never nearest to one it did not drive)
            for a, b in zip(s[:-1][on[1:] & on[:-1]], s[1:][on[1:] & on[:-1]]):
                if 1 < b - a < 25: cov[int(a / DS):int(b / DS) + 1] = True
        cover += blur1(cov.astype(float), 3.0, DS, 0, True) > 0.3
        brake = D[:, 7] > 0.5; hard = D[:, 8] > 0.5
        for wn, (wx, wz, sl, tyre) in enumerate(wheels(D, r['car'])):
            ws, wd, wi = to_band(wx, wz)
            step = np.r_[np.hypot(np.diff(wx), np.diff(wz)), 0]
            ok = on & (hard if HARD_ONLY else True) & (step < 3) & (np.abs(wd) < E)
            w = step * (ROLL + BRAKE * brake + SLIDE * sl)
            if TIGHT: w = w / squeeze(ws, wd)
            ri = np.clip((ws / DS).astype(int), 0, rows - 1); ci = np.clip(np.round((wd + E) / DD).astype(int), 0, cols - 1)
            np.add.at(wear, (ri[ok], ci[ok]), w[ok])
            # its marks: where it slid, a ribbon of [i, x, z, width, strength] points
            live = ok & (sl > MARK_MIN) & (wn >= 2)                       # (the rear wheels' only: what a slide leaves)
            yaw = D[:, 2]; hx = np.sin(yaw); hz = -np.cos(yaw)
            dx = np.gradient(wx); dz = np.gradient(wz); l = np.hypot(dx, dz)
            cb = np.where(l > 0.02, np.abs(dx * hx + dz * hz) / np.maximum(l, 1e-6), 1.0)
            wdt = tyre * cb + PATCH * np.sqrt(np.clip(1 - cb * cb, 0, 1))
            j = 0; n = len(sl)
            while j < n:
                if not live[j]: j += 1; continue
                k = j
                while k + 1 < n and live[k + 1] and step[k] < 3: k += 1
                peak = sl[j:k + 1].max()
                if peak >= MARK_SHOW and step[j:k].sum() >= MARK_M:
                    # (a mark comes in gradually, Martin 2 Dec 2026 before the first Pirita bridge corner: "should perhaps the
                    # brake lines start earlier? currently a bit abrupt": it starts up to LEAD_M before the slide, faint, and
                    # grows over FADE_IN metres; it goes out over FADE_OUT. Before, both ends faded over one metre)
                    jb = j; run = 0.0
                    while jb > 0 and run < LEAD_M and ok[jb - 1] and not live[jb - 1] and step[jb - 1] < 3: jb -= 1; run += step[jb]
                    pts = list(range(jb, k, 3)) + [k]
                    cd = np.r_[0, np.cumsum(step[jb:k])][np.array(pts) - jb]; tot = cd[-1]
                    def ease(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)
                    strength = [MARK_MAX * min(1, max(sl[q], LEAD_SL * peak) / 0.8) * ease(c / FADE_IN) * ease((tot - c) / FADE_OUT) for q, c in zip(pts, cd)]
                    marks.append([int(wi[jb])] + [v for q, a in zip(pts, strength) for v in (int(round((wx[q] - P[0, 0]) * 100)), int(round((wz[q] - P[0, 1]) * 100)),
                                                                                             int(round(wdt[q] * 100)), int(round(a * 100)))])
                    meta.append((len(used) - 1, int(ws[jb] / DS) % rows, int(ws[k] / DS) % rows, float((sl[j:k + 1] * step[j:k + 1]).sum())))
                j = k + 1
    # per drive that came by, smoothed a little along and across
    W = blur1(blur1(wear, BLUR_S, DS, 0, True), BLUR_D, DD, 1, False)
    if OPEN:
        # (an open line's drives all end at its ends: the count smoothed as the wear is, or the last metres read black)
        W = W / np.maximum(0.5, blur1(cover, BLUR_S, DS, 0, False))[:, None] / DS
        # the drag runs' drives end at the finish: the band thins out over the last TAPER_M before the last one does
        reach = np.nonzero(cover > 0)[0]
        if len(reach):
            t = np.clip((reach[-1] - np.arange(len(cover))) * DS / TAPER_M, 0, 1)
            W *= (t * t * (3 - 2 * t))[:, None]
            # (and thinning from the start line to the finish: the start line is lap metre 60, the finish 462)
            f = np.clip((np.arange(len(cover)) * DS - 60) / QUARTER_M, 0, 1)
            W *= (1 - (1 - FADE_TO) * f)[:, None]
    else: W = W / np.maximum(1, cover)[:, None] / DS
    return W, used, marks, meta, cover


def merge_parts(runs):
    """merge(runs) a part a processor, the parts' wear put together again: the same figures"""
    from multiprocessing import Pool
    k = min(os.cpu_count() or 1, 8); size = math.ceil(len(runs) / k)
    with Pool(k) as pool: got = pool.map(merge, [runs[a:a + size] for a in range(0, len(runs), size)])
    cover = sum(g[4] for g in got); used = []; marks = []; meta = []
    W = sum(g[0] * np.maximum(1, g[4])[:, None] for g in got) / np.maximum(1, cover)[:, None]
    for g in got:
        meta += [(m[0] + len(used), *m[1:]) for m in g[3]]
        used += g[1]; marks += g[2]
    return W, used, marks, meta, cover


def quick(runs):
    """the finished laps within QUICK of their car's best among these"""
    best = {}
    for r in runs:
        if not r.get('part') and r['car'] not in SKIP: best[r['car']] = min(best.get(r['car'], 1e9), r['ms'])
    return [r for r in runs if not r.get('part') and r['car'] in best and r['ms'] <= best[r['car']] * QUICK]


def merged(runs):
    """merge(runs), kept beside the drives while neither they nor merge's code change (a bake of 50 drives is minutes)"""
    import hashlib, inspect, pickle
    key = hashlib.sha1((inspect.getsource(merge) + inspect.getsource(wheels) + inspect.getsource(redraw) + inspect.getsource(launches) + inspect.getsource(to_band) + repr(CARS) +
                        repr([FADE_TO, TOP_PCT, OD, OPEN, LEAD_M, LEAD_SL, FADE_IN, FADE_OUT, STEP, E, DS, DD, ROLL, BRAKE, SLIDE, BLUR_S, BLUR_D, OFF, MARK_MIN, MARK_SHOW, MARK_M, MARK_MAX, PATCH, TURN_M, HARD_ONLY, ON_FULL, ON_PART, LAUNCH_V0, LAUNCH_V1, LAUNCH_M, LAUNCHES]) +
                        ','.join(str(r['id']) for r in runs)).encode()).hexdigest()[:12]
    p = os.path.join('/tmp', f'lap-line-{TRACK}-{key}.pkl')
    if os.path.exists(p): got = pickle.load(open(p, 'rb'))
    else: got = merge(runs) if OPEN or len(runs) < 40 else merge_parts(runs); pickle.dump(got, open(p, 'wb'))
    W, used, marks, meta, cover = got
    return W, used, pick(marks, meta, W.shape[0], cover)


def pick(marks, meta, rows, cover):
    """the marks to keep: at most MARKS_N, where many of the drives that came by slid (the main places: Martin's
    "a bit of skid marks"), the longest and hardest slides first"""
    if MARKS_N is None: return marks
    # per metre of the lap: the share of the drives that came by with a slide over it
    slid = np.zeros((len(cover), 1 + max((m[0] for m in meta), default=0)), bool)
    def rows_of(a, b):
        if (b - a) % rows > rows // 2: a, b = b, a                    # (a spin: the slide went back along the lap)
        return np.arange(a, a + (b - a) % rows + 1) % rows
    for d, a, b, _ in meta: slid[rows_of(a, b), d] = True
    share = blur1(slid.sum(1).astype(float), 4.0, DS, 0, True) / np.maximum(1, cover)
    score = [(share[rows_of(a, b)].mean(), w) for (_, a, b, w) in meta]
    keep = [i for i, (sh, w) in enumerate(score) if sh >= MARK_SHARE]
    keep.sort(key=lambda i: -score[i][1])
    if MARK_BIN:
        # (spread along the lap: at most MARK_BIN[1] marks starting in each MARK_BIN[0] metres, so a corner where hundreds
        # of drives slid does not take them all; Pirita 2 Dec 2026, 727 drives, 8894 slides)
        per = {}; spread = []
        for i in keep:
            b = meta[i][1] * DS // MARK_BIN[0]
            if per.get(b, 0) < MARK_BIN[1]: per[b] = per.get(b, 0) + 1; spread.append(i)
        keep = spread
    keep = sorted(keep[:MARKS_N])
    print(f"  marks: {len(marks)} slides, {sum(1 for sh, _ in score if sh >= MARK_SHARE)} where {MARK_SHARE * 100:.0f} % of the drives slid, kept {len(keep)}")
    return [marks[i] for i in keep]


# (and no stretch of it so faint that the groove breaks off: where cars spread out, on a straight, its darkest is lifted to
# EVEN[0] + EVEN[1] of itself, over EVEN_M metres along; Ahvenisto's stands at 0.5 to 0.8 all round)
EVEN = {'audru': (0.5, 0.42), 'thunder': (0.5, 0.42)}.get(TRACK)
EVEN_M = 12.0


def even(B):
    if not EVEN: return B
    top = np.maximum(0.05, blur1(B.max(1), EVEN_M, DS, 0, True))
    return np.minimum(1, B * np.maximum(1, (EVEN[0] + EVEN[1] * top) / top)[:, None])


def band(W):
    top = float(np.percentile(W[W > 0.05], TOP_PCT)) if (W > 0.05).any() else 1.0
    if FLOOR_PCT:
        # (only the wear over the track's ordinary level: the line itself, the rest of the track left clean)
        floor = float(np.percentile(W[W > 0.05], FLOOR_PCT))
        # (where the cars spread out over a wide road there is less of it everywhere: the floor goes down with it, or the line breaks off)
        if TIGHT: floor = np.minimum(floor, 0.6 * blur1(W.max(1), EVEN_M, DS, 0, True))[:, None]
        return even(1 - np.exp(-K * np.maximum(0, W - floor) / (top - floor))), top
    return 1 - np.exp(-K * W / top), top


def bake(d):
    runs = load(d)
    W, used, marks = merged(runs)
    if not used: sys.exit('no drives')
    B, top = band(W)
    # rows every OS metres, columns every OD across
    rs = np.arange(0, LEN, OS); cs = np.arange(-E, E + 1e-6, OD)
    gi = np.clip(rs / DS, 0, B.shape[0] - 1); gj = (cs + E) / DD
    out = np.empty((len(rs), len(cs)))
    for a, j in enumerate(gj): out[:, a] = np.interp(gi, np.arange(B.shape[0]), B[:, int(round(j))])
    # (faded out over the band's last EDGE_M either side: no edge where a corner's cut reaches past it)
    t = np.clip((E - np.abs(cs)) / EDGE_M, 0, 1)
    out *= (t * t * (3 - 2 * t))[None]
    if TRACK in ('rx', 'sm'): out *= off_circuit(rs)[:, None]
    b8 = np.round(np.clip(out, 0, 1) * 255).astype(np.uint8)
    when = max(r['at'] for r in used)
    o = {'v': 1, 'runs': len(used), 'until': when, 'os': OS, 'od': OD, 'e': E, 'rows': len(rs), 'cols': len(cs),
         'band': base64.b64encode(b8.tobytes()).decode(), 'marks': marks}
    p = ROOT + OUT
    json.dump(o, open(p, 'w'), separators=(',', ':'))
    if TRACK == 'rx': ruts(W)
    z = len(gzip.compress(open(p, 'rb').read()))
    print(f"{len(used)} drives of {len(runs)} (the last at {when}); full wear {top:.2f} a drive; band {len(rs)}x{len(cs)}, "
          f"{(b8 > 3).mean() * 100:.0f} % of it on; {len(marks)} marks of {sum((len(m) - 1) // 4 for m in marks)} points; "
          f"{os.path.getsize(p) // 1024} KB, {z // 1024} KB gzipped")


def off_circuit(rs):
    """the rallycross's rows off the Audru circuit's own lap (Martin 8 Dec 2026: "log the ideal line and skid marks perhaps for
    the tarmac section aswell"): 1 on its gravel and its own tarmac (the diagonal, the hook, the link), 0 where it runs on the
    circuit, which has its line from the circuit's laps (public/data/prn/audru-line.json; both there would be twice as
    dark), easing over CIRCUIT_FADE m. The slide marks stay everywhere"""
    from scipy.spatial import cKDTree
    au = json.load(open(ROOT + ('src/race/rapla.json' if TRACK == 'sm' else 'src/race/audru.json'))); A = np.array(au['pts']); ahw = np.array(au['hw'])
    cx, cz = centre(rs); d, i = cKDTree(A).query(np.c_[cx, cz])
    on = (d < ahw[i] + 0.5).astype(float)
    if TRACK == 'sm':
        # (SUPERMOTO: where it crosses the KART track's tarmac on the ground; over it on the bridge's deck the band stays)
        dk = LAP['deck']; on[(rs >= dk['from'] - 1) & (rs <= dk['to'] + 1)] = 0
        f = blur1(on, CIRCUIT_FADE / 2, OS, 0, True)
        return 1 - np.clip(np.maximum(on, f * 1.6), 0, 1)
    # (but from CIRCUIT_OWN on, the braking for the diagonal's mouth, the band is laid on the circuit's tarmac too: Martin
    # 8 Dec 2026 17:24, his green ring, "you can start the tarmac trajectory daerkening already from this hreen area. it is
    # the braking point of the asphalt section")
    on[(rs >= CIRCUIT_OWN[0]) & (rs <= CIRCUIT_OWN[1])] = 0
    f = blur1(on, CIRCUIT_FADE / 2, OS, 0, True)
    return 1 - np.clip(np.maximum(on, f * 1.6), 0, 1)


CIRCUIT_FADE = 8.0
CIRCUIT_OWN = (1000.0, 1040.0)       # course metres (from point 0's 1 m points) where it leaves the circuit for the diagonal
RUT_TURN = 0.028                 # rad a metre (smoothed over RUT_SMOOTH m): a corner where the course turns this hard
RUT_SMOOTH, RUT_PAD, RUT_MIN = 6.0, 6, 14


def ruts(W):
    """the rallycross's corners on its gravel, where the line has been worn into the ground (Martin 8 Dec 2026: "check in
    some corners where the ideal line has gone and make the idel line a bit lower form elevation perspective as it has had
    cars going over and scraping into the ground a bit and throwing the gravel aside"): each corner's run of course metres,
    for each the line's middle (where the wear across is centred) and how deep it is worn (the corner's turn and how many
    of the drives kept to it), to src/race/rxruts.json; src/world/prn/rallycross.js sinks the line there"""
    g0, g1 = LAP['gravel']; bl = LAP['blend']
    rows = W.shape[0]; cs = np.arange(W.shape[1]) * DD - E
    # the line across each row: the wear's weighted middle, how wide (its spread), and how much it stands out
    tot = W.sum(1) + 1e-9; mid = (W * cs[None]).sum(1) / tot
    spread = np.sqrt((W * (cs[None] - mid[:, None]) ** 2).sum(1) / tot)
    mid = blur1(mid, 3.0, DS, 0, True)
    keep = W.max(1) / (W.max(1).max() + 1e-9)
    # how hard the course turns, per metre
    t = np.roll(P, -2, 0) - np.roll(P, 2, 0); a = np.unwrap(np.arctan2(t[:, 1], t[:, 0]))
    turn = np.abs(blur1(np.gradient(a), RUT_SMOOTH, 1.0, 0, True))
    out = []
    i = int(math.ceil(g0 + bl + 4))
    while i < g1 - bl - 4:
        if turn[i] < RUT_TURN: i += 1; continue
        j = i
        while j < g1 - bl - 4 and turn[j] >= RUT_TURN * 0.7: j += 1
        a0, a1 = max(int(g0 + bl + 2), i - RUT_PAD), min(int(g1 - bl - 2), j + RUT_PAD)
        if a1 - a0 >= RUT_MIN:
            pts = []
            for r in range(a0, a1 + 1):
                cx, cz = centre(r); tx, tz = frame(r); d = mid[r % rows]
                k = min(1.0, turn[r] / (2.2 * RUT_TURN)) * min(1.0, 0.4 + keep[r % rows])
                pts.append([round(float(cx - tz * d), 2), round(float(cz + tx * d), 2), round(float(k), 2), round(float(np.clip(spread[r % rows], 0.8, 2.2)), 2)])
            out.append({'s0': a0, 'pts': pts})
        i = j + 1
    p = ROOT + 'src/race/rxruts.json'
    json.dump({'v': 1, 'runs': out}, open(p, 'w'), separators=(',', ':'))
    spans = ', '.join('%d-%d' % (r['s0'], r['s0'] + len(r['pts']) - 1) for r in out)
    print(f"  ruts: {len(out)} corners, {sum(len(r['pts']) for r in out)} m, {spans}; {os.path.getsize(p) // 1024} KB")


def draw_map(d, out):
    from PIL import Image
    W, used, marks = merged(load(d))
    B, top = band(W)
    # the lap laid out straight, in strips of 600 m one under the other (each row a metre, each column 0.25 m)
    L = 600; strips = int(math.ceil(B.shape[0] / L)); h = B.shape[1]
    img = np.full((strips * (h + 6), L), 255.0)
    for k in range(strips):
        part = B[k * L:(k + 1) * L].T
        img[k * (h + 6):k * (h + 6) + h, :part.shape[1]] = 200 - 170 * part
    Image.fromarray(img.astype(np.uint8)).resize((L * 2, strips * (h + 6) * 2), Image.NEAREST).save(out)
    print(f'{len(used)} drives, {out}')


# Where Toomemägi is worn most (Martin 30 Dec 2026, of Baeri, Jakobi, Veski, Pepleri and Küüni: "a bit of darkness wear to some
# braking zones and corners", "the tire marks are ok, but the line should be more worn", "these two corners should actually get a
# bit of more tire marks ... not quite ahvenisto drift, but half of it", "coming down the vanemuine tänav, then let the brake marks
# start quite a bit earlier"). (from, to: metres along the lap; more: how much more worn the line is DRAWN there, eased in and out;
# brake: from, to, drives: that many drives' front wheels while they brake there; slide: from, to, marks: the hardest slides there;
# hard: a braking tyre's strength in place of ZONE_BRAKE, on dark tarmac; early: over 1, more of the drives that brake early.)
# The band itself stays as it was baked: the shine's picture (toome-gloss.py) and the loose rubber (src/world/ee/lapbits.js) read it.
ZONES = [
    dict(name='Baeri', at=(1235, 1350), more=2.2, hard=0.62, brake=(1240, 1310, 8), slide=(1285, 1350, 8)),
    dict(name='Jakobi', at=(2850, 2985), more=1.6, brake=(2855, 2925, 6), slide=(2900, 2980, 10)),
    dict(name='Veski', at=(3590, 3775), more=1.6, hard=0.5, brake=(3600, 3735, 9), slide=(3700, 3770, 10)),
    dict(name='Pepleri', at=(4140, 4300), more=1.5, brake=(4150, 4225, 8), slide=(4200, 4300, 26)),
    dict(name='Vanemuise', at=(4600, 4835), more=1.8, hard=0.5, early=2.0, brake=(4615, 4780, 16), slide=(4740, 4840, 26)),
    dict(name='Küüni', at=(4800, 4965), more=3.5, brake=None, slide=(20, 110, 10)),        # (over the line: the lap is 4,883 m)
]
ZONE_MAX, ZONE_BRAKE = 0.5, 0.34     # the hardest slide's and a braking tyre's strength (the lap's other marks: MARK_MAX)


def zone_drive(r):
    """one drive's braking and slides in each of ZONES: [zone, kind, how much, where it begins, the mark]"""
    got = frames(r)
    if got is None: return []
    D = redraw(*got)
    if len(D) < 200: return []
    s, d, i = to_lap(D[:, 0], D[:, 1])
    ok = (np.abs(d) < HW[i] + 1.0) & (D[:, 8] > 0.5); W = wheels(D, r['car']); out = []
    yaw = D[:, 2]; hx, hz = np.sin(yaw), -np.cos(yaw)
    def ease(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)
    def runs(on):
        e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
        return zip(e[::2], e[1::2] - 1)
    def ribbon(w, a, b, strong, every, fin, fout):
        wx, wz, _, tyre = W[w]; pts = list(range(a, b, every)) + [b]
        step = np.r_[0, np.cumsum(np.hypot(np.diff(wx[a:b + 1]), np.diff(wz[a:b + 1])))]
        if step[-1] < 6 or step[-1] > 170: return None
        m = [int(i[a])]
        for q in pts:
            g0, g1 = max(a, q - 1), min(b, q + 1); dx, dz = wx[g1] - wx[g0], wz[g1] - wz[g0]; l = math.hypot(dx, dz)
            cb = min(1.0, abs(dx * hx[q] + dz * hz[q]) / l) if l > 0.02 else 1.0
            c = step[q - a]; v = strong(q) * ease(c / fin) * ease((step[-1] - c) / fout)
            m += [int(round((wx[q] - P[0, 0]) * 100)), int(round((wz[q] - P[0, 1]) * 100)), int(round((tyre * cb + PATCH * math.sqrt(1 - cb * cb)) * 100)), int(round(v * 100))]
        return m
    for zi, z in enumerate(ZONES):
        if z['brake']:
            a, b, _ = z['brake']
            for j, k in runs(ok & (D[:, 7] > 0.5) & (s >= a) & (s < b)):
                if s[k] - s[j] < 0.25 * (b - a): continue
                for w in (0, 1):
                    m = ribbon(w, j, k, lambda q: z.get('hard', ZONE_BRAKE) * (0.7 + 0.3 * math.sin(s[q] * 0.21 + w + r['id'])), 6, 16.0, 10.0)
                    if m: out.append((zi, 'brake', r['id'], float(s[j]), m))
        a, b, _ = z['slide']
        for w in (2, 3):
            sl = W[w][2]
            for j, k in runs(ok & (sl > MARK_MIN) & (s >= a) & (s < b)):
                if sl[j:k + 1].max() < MARK_SHOW: continue
                m = ribbon(w, j, k, lambda q: ZONE_MAX * min(1.0, sl[q] / 0.8), 4, 10.0, 6.0)
                if m: out.append((zi, 'slide', float(sl[j:k + 1].sum()), float(s[j]), m))
    return out


def zones(d):
    """the wear and the marks of ZONES put into the baked file (again: in the place of those it has)"""
    from multiprocessing import Pool
    runs = [r for r in load(d) if r['car'] not in SKIP]
    with Pool() as pool: got = [x for g in pool.imap(zone_drive, runs, 8) for x in g]
    o = json.load(open(ROOT + OUT)); marks = o['marks'][:len(o['marks']) - o.get('zoned', 0)]; new = []
    for zi, z in enumerate(ZONES):
        n = [0, 0]; first = 0
        if z['brake']:
            # (drives spread evenly from the earliest braking to the latest, so the marks thicken towards the corner)
            by = {}
            for _, _, rid, s0, m in (x for x in got if x[0] == zi and x[1] == 'brake'): by.setdefault(rid, [s0, []])[1].append(m)
            by = sorted(v for v in by.values() if len(v[1]) == 2); k = z['brake'][2]
            for q in 0.01 + 0.79 * np.linspace(0, 1, k) ** z.get('early', 1.0): new += by[int(q * (len(by) - 1))][1]; n[0] += 2
            first = by[int(0.01 * (len(by) - 1))][0]
        # (the hardest, but no two that begin within half a metre of each other: spread over the corner)
        kept = []
        for x in sorted((x for x in got if x[0] == zi and x[1] == 'slide'), key=lambda x: -x[2]):
            if len(kept) >= z['slide'][2]: break
            if all(math.hypot(x[4][1] - y[1], x[4][2] - y[2]) > 50 for y in kept): kept.append(x[4])
        new += kept; n[1] = len(kept)
        print(f"  {z['name']}: {n[0]} braking marks (from {first:.0f} m), {n[1]} slides")
    o['marks'] = marks + new; o['zoned'] = len(new); o['more'] = [[*z['at'], z['more']] for z in ZONES]
    json.dump(o, open(ROOT + OUT, 'w'), separators=(',', ':'))
    print(f"{len(runs)} drives; {len(marks)} marks and {len(new)} of the zones, {sum((len(m) - 1) // 4 for m in marks)} and {sum((len(m) - 1) // 4 for m in new)} points; {os.path.getsize(ROOT + OUT) // 1024} KB")


if __name__ == '__main__':
    cmd = sys.argv[2] if len(sys.argv) > 2 else ''
    a = sys.argv[3:]
    d = a[0] if a else DIR
    if cmd == 'bake':
        bake(d)
        if TRACK == 'toome': zones(d)
    elif cmd == 'zones' and TRACK == 'toome': zones(d)      # (only the places worn most, the line itself as it is)
    elif cmd == 'map': draw_map(d, a[1] if len(a) > 1 else os.path.join(d, 'band.png'))
    else: sys.exit(__doc__)
