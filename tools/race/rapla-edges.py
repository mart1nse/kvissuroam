#!/usr/bin/env python3
"""The Rapla kart track's lap, its edges on the painted white lines (Martin, 13 Dec 2026, on the track's first
picture: "review all the edges. make sure that flasg are not on track. and make the halo edges follow the asphalt
edges", "or white lines").

The first lap file was traced off a mask of "asphalt-coloured" pixels with a brightness cut, and that follows a tree's
shadow as readily as the asphalt's edge: on the east straight, which lies in the shade of the wood beside it, the
right edge ran down the middle of the tarmac (the track is 11 m wide there, the file said 6), and elsewhere both edges
wandered up to a metre off the lines. This tool finds the two white edge lines themselves, which show in sun and in
shade alike, and writes the lap as their middle line with half the width between them at each point: the game's
glowing edges (src/race/race.js, the lap's points +- hw across) then lie on the paint.

How:
 1. The Land Board's air photo at 6.25 cm a pixel. Its WMS stamps the Board's name at fixed places of every
    request, so the photo is fetched five times with different request windows and each pixel is the median of the
    five (kept in --cache; a re-run fetches nothing).
 2. The photo is straightened along the present lap (a row for each 3 cm across, a column each 25 cm along). A white
    line is a ridge there: brighter than the ground 22 cm either side of it. Each edge is the best path through the
    ridge picture, one row a column, that does not jump: found from wide windows first, then three more times along
    the middle of the last result with narrow ones. A kerb's blocks and the grid's box lines are ridges too, so a
    path loses for the whiteness lying 0.3 to 1 m inside it (the edge line is the innermost one beside a kerb, which
    lies outside it), except along the grid's straight (GRID), where the edge is the outermost line and the path
    gains for grass outside it instead.
 3. Where the paint is broken (BRIDGES: the pit exit's merge) the edge runs straight on between two points.
 4. The lap: 512 points along the line whose own normal meets both edges at the same distance, point 0 on the
    photo's start line, the half width at each. Name, checkpoints and spawn stay as the file has them.

The kerbs (src/world/rpl/kerbs.json) are measured on --look's strips, the photo straightened along each kerb with lap
points and a metre scale, the ends and the width checked on the whiteness across the strip: each run's side, then
[lap position, metres out from the edge line where the kerb begins, where it ends] at its two ends and wherever the
kerb's distance from the line changes between them (the red and white kerb of the first bend's exit stands a metre off
the line at its south end and on it at its north end). They lie outside the white line everywhere. --look draws the
file's runs on the strips to check.

  python3 tools/race/rapla-edges.py                 trace, say how far the file's lap is from it
  python3 tools/race/rapla-edges.py --write         ... and write src/race/rapla.json
  python3 tools/race/rapla-edges.py --look DIR      pictures from above: the file's edges on the photo, the kerb strips
  --cache DIR   where the clean photo is kept (default /tmp/rapla-edges)

After --write: node tools/race/pace-geometric.mjs rapla (the room's course, worker/pace-rapla.json) and LAP_MIN.rapla
in worker/index.js (1.3 x the pace it prints); the kerb runs are lap positions, so read them again off --look.
A second run from its own result moves the lines by a few centimetres (0.12 m at one widened bit of paint).
Needs numpy, scipy, Pillow and curl.
"""
import io, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, maximum_filter1d, uniform_filter1d

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
LAP = os.path.join(ROOT, 'src', 'race', 'rapla.json')
KERBS = os.path.join(ROOT, 'src', 'world', 'rpl', 'kerbs.json')
args = sys.argv[1:]
def opt(name, default=None):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default
CACHE = opt('--cache', '/tmp/rapla-edges')
LOOK = opt('--look')
WRITE = '--write' in args

# ---- the photo: game metres, x = E - 548400, z = 6543000 - N (public/data/rpl/meta.json), z grows south
WMS = 'https://kaart.maaamet.ee/wms/fotokaart?service=WMS&version=1.1.1&request=GetMap&layers=EESTIFOTO&styles=&srs=EPSG:3301&format=image/png'
RES = 0.0625
X0, Z0, X1, Z1 = -60.0, -180.0, 160.0, 135.0
TILINGS = ((1600, 0), (1360, 517), (1840, 293), (1488, 911), (1712, 1201))     # request size and offset, px

def fetch(c0, r0, w, h):
    x0, z0 = X0 + c0 * RES, Z0 + r0 * RES
    e0, e1, n1, n0 = 548400 + x0, 548400 + x0 + w * RES, 6543000 - z0, 6543000 - z0 - h * RES
    url = f'{WMS}&bbox={e0},{n0},{e1},{n1}&width={w}&height={h}'
    for k in range(4):
        b = subprocess.run(['curl', '-s', '-f', '--max-time', '180', url], capture_output=True).stdout
        try:
            return np.asarray(Image.open(io.BytesIO(b)).convert('RGB'))
        except Exception as err:
            print('  fetch again', k, len(b), err, flush=True)
    raise SystemExit('the photo could not be fetched')

def photo():
    path = os.path.join(CACHE, 'clean.npy')
    if os.path.exists(path):
        return np.load(path).astype(np.float32)
    os.makedirs(CACHE, exist_ok=True)
    W, H = int((X1 - X0) / RES), int((Z1 - Z0) / RES)
    takes = []
    for size, off in TILINGS:
        pic = np.zeros((H, W, 3), np.uint8)
        for r0 in range(-off, H, size):
            for c0 in range(-off, W, size):
                a = fetch(c0, r0, size, size)
                ra, rb, ca, cb = max(r0, 0), min(r0 + size, H), max(c0, 0), min(c0 + size, W)
                pic[ra:rb, ca:cb] = a[ra - r0:rb - r0, ca - c0:cb - c0]
        takes.append(pic)
        print('  photo, request window', size, 'offset', off, flush=True)
    med = np.median(np.stack(takes), 0).astype(np.uint8)
    np.save(path, med)
    return med.astype(np.float32)

PIC = None
def sample(x, z):
    """The photo's colours at world points (arrays of one shape) -> (..., 3)."""
    rows, cols = (z - Z0) / RES - 0.5, (x - X0) / RES - 0.5
    return np.stack([map_coordinates(PIC[..., c], [rows, cols], order=1, mode='nearest') for c in range(3)], -1)

# ---- closed lines
def closed_len(P):
    seg = np.hypot(*(np.roll(P, -1, 0) - P).T)
    return seg, np.r_[0, np.cumsum(seg)]
def resample(P, n=None, step=None, start=0.0):
    """A closed line's points at even spacing from `start` metres along it: n of them, or one every `step` metres."""
    seg, S = closed_len(P)
    L = S[-1]
    if n is None:
        n = int(round(L / step))
    t = (start + np.arange(n) * L / n) % L
    Q = np.vstack([P, P[:1]])
    return np.c_[np.interp(t, S, Q[:, 0]), np.interp(t, S, Q[:, 1])], L
def smooth(P, sigma):
    return np.c_[gaussian_filter1d(P[:, 0], sigma, mode='wrap'), gaussian_filter1d(P[:, 1], sigma, mode='wrap')]
def frame(P):
    """Direction and RIGHT normal at each point of a closed line, as the game takes them (createTrack in race.js)."""
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    T /= np.hypot(*T.T)[:, None]
    return T, np.c_[-T[:, 1], T[:, 0]]

# ---- the search
DD, DS = 0.03125, 0.25                 # metres a row across, a column along
GRID = ((-24.5, 29.0), (8.5, 76.5))    # the grid's straight: within 3 m of this line the edge is the outermost white line
# The pit exit's mouth: the right edge straight from the grass strip's tip (the grid's line ends there) to the asphalt's
# border beyond the mouth. The strip's line itself runs on as the pit exit's lane line, 1.5 m inside the border round the
# outside of the first bend, and a path left alone follows it for 9 m and then hops out to the border. [side, from, to],
# points on the edge.
BRIDGES = [('R', (8.3, 85.6), (16.9, 100.0))]

def unwrap(Q, half):
    T, R = frame(Q)
    d = np.arange(-half, half + 1e-9, DD)
    X = Q[:, 0][None, :] + R[:, 0][None, :] * d[:, None]
    Z = Q[:, 1][None, :] + R[:, 1][None, :] * d[:, None]
    return sample(X, Z), d

def best_path(score, lo, hi, lam, step):
    """The best closed path through score[rows, cols]: one row a column within [lo, hi), at most `step` rows a column, a
    move costing lam * move^2."""
    R, C = score.shape
    lo = np.broadcast_to(np.asarray(lo, int), (C,)).copy()
    hi = np.broadcast_to(np.asarray(hi, int), (C,)).copy()
    NEG = -1e9
    S = np.full((R, C), NEG, np.float32)
    for c in range(C):
        S[lo[c]:hi[c], c] = score[lo[c]:hi[c], c]
    moves = np.arange(-step, step + 1)
    def run(start):
        acc = np.full(R, NEG, np.float32)
        acc[start] = S[start, 0]
        back = np.zeros((R, C), np.int8)
        for c in range(1, C):
            best = np.full(R, NEG, np.float32)
            arg = np.zeros(R, np.int8)
            for m in moves:                     # came from row r - m
                prev = np.roll(acc, m) - lam * m * m
                if m > 0:
                    prev[:m] = NEG
                elif m < 0:
                    prev[m:] = NEG
                better = prev > best
                best[better] = prev[better]
                arg[better] = m
            acc = best + S[:, c]
            back[:, c] = arg
        return acc, back
    # closed: start anywhere, then start where the best open path ended and run again
    acc, back = run(np.arange(R))
    end = int(np.argmax(acc))
    for _ in range(3):
        acc, back = run(np.array([end]))
        e2 = int(np.argmax(acc - 1e3 * (np.abs(np.arange(R) - end) > step)))
        if e2 == end:
            break
        end = e2
    rows = np.zeros(C, int)
    r = e2
    for c in range(C - 1, 0, -1):
        rows[c] = r
        r = r - int(back[r, c])
    rows[0] = r
    return rows

def ridges(U):
    V = U.min(2)
    w = int(round(0.22 / DD))
    side = 0.5 * (np.roll(V, w, 0) + np.roll(V, -w, 0))
    return uniform_filter1d((V - side) / (gaussian_filter(V, (64, 16)) + 20), 5, axis=1, mode='wrap')
def white_inside(r, sign):
    rp = uniform_filter1d(np.clip(r, 0, 0.3), 13, axis=1, mode='wrap')
    a, b = int(0.3 / DD), int(1.0 / DD)
    return np.roll(maximum_filter1d(rp, b - a + 1, axis=0, mode='nearest'), sign * ((a + b) // 2), 0)
def on_grid(Q):
    a, b = np.array(GRID[0]), np.array(GRID[1])
    ab = b - a
    t = np.clip(((Q - a) @ ab) / (ab @ ab), 0, 1)
    return np.hypot(*(Q - (a + t[:, None] * ab)).T) < 3.0

def search(Q, half, win, lam, step, bias):
    """Both edges' offsets (m along the right normal) at each station of the line Q."""
    U, d = unwrap(Q, half)
    r = ridges(U)
    row = lambda x: int(round((x + half) / DD))
    yel = (U[..., 0] + U[..., 1] - 2 * U[..., 2]) / (U.sum(2) + 1)
    yel = uniform_filter1d(uniform_filter1d(yel, 13, axis=0), 5, axis=1, mode='wrap')
    k = int(0.45 / DD)
    grid = on_grid(Q)[None, :]
    out = []
    for (lo, hi), sg in zip(win, (-1, 1)):
        lo = np.vectorize(row)(lo) if np.ndim(lo) else row(lo)
        hi = np.vectorize(row)(hi) if np.ndim(hi) else row(hi)
        grass_out = np.clip(np.roll(yel, -sg * k, 0) - np.roll(yel, sg * k, 0), -0.05, 0.25)       # greener outside than inside
        sc = np.clip(r, -0.05, 0.25) - bias * np.abs(d)[:, None] + np.where(grid, 1.2 * grass_out, -1.2 * white_inside(r, sg))
        rows = best_path(sc, lo, hi, lam, step)
        # between rows: the top of a parabola through the ridge at the row and its neighbours
        c = np.arange(len(rows))
        y0, y1, y2 = r[rows - 1, c], r[rows, c], r[rows + 1, c]
        den = y0 - 2 * y1 + y2
        sub = np.where(np.abs(den) > 1e-6, 0.5 * (y0 - y2) / den, 0).clip(-0.5, 0.5)
        out.append((rows + sub) * DD - half)
    return out

def trace(P0):
    """The two edge lines, [EL, ER], a point every 25 cm, from a lap's points to start from."""
    Q, L = resample(P0, step=DS)
    Q, L = resample(smooth(Q, 8), step=DS)
    dl, dr = search(Q, 13.0, ((-10.5, -1.5), (1.5, 11.5)), 0.004, 3, 0.002)
    for it in (2, 3, 4):
        n0 = len(Q)
        T, R = frame(Q)
        M, _ = resample(Q + R * ((dl + dr) / 2)[:, None], step=DS)
        Q, L = resample(smooth(M, 1.0 / DS), step=DS)
        # the widths carried over to the new line's stations (by share of the lap)
        f = np.arange(len(Q)) / len(Q) * n0
        w = gaussian_filter1d(np.interp(f, np.arange(n0 + 1), np.r_[dr - dl, (dr - dl)[:1]]) / 2, 8, mode='wrap')
        m = 1.2 if it == 2 else 0.6
        dl, dr = search(Q, 9.0, ((-w - m, -w + m), (w - m, w + m)), 0.008 if it == 2 else 0.02, 2 if it == 2 else 1, 0)
        print(f'  pass {it}: width {(dr - dl).min():.2f} {np.median(dr - dl):.2f} {(dr - dl).max():.2f}, line off the middle by at most {np.abs(dl + dr).max() / 2:.2f} m, {L:.1f} m round')
    T, R = frame(Q)
    d = {'L': dl, 'R': dr}
    for side, a, b in BRIDGES:
        e = d[side]
        near = lambda pt: int(np.argmin(np.hypot(*(Q + R * e[:, None] - np.array(pt)).T)))
        i0, i1 = near(a), near(b)
        A, B = Q[i0] + R[i0] * e[i0], Q[i1] + R[i1] * e[i1]
        for i in range(i0, i1 + 1):             # the straight line A-B, met by each station's normal
            ab = B - A
            e[i] = np.linalg.solve(np.array([[R[i][0], -ab[0]], [R[i][1], -ab[1]]]), A - Q[i])[0]
    sm = 1.0 / DS                               # (the paint's own wobble, a metre along)
    dls, drs = gaussian_filter1d(d['L'], sm, mode='wrap'), gaussian_filter1d(d['R'], sm, mode='wrap')
    return Q + R * dls[:, None], Q + R * drs[:, None]

def cross_dist(P, Nrm, E):
    """Along each point's normal line, the signed distance to the closed line E (the crossing nearest the point)."""
    out = np.zeros(len(P))
    A, B = E, np.roll(E, -1, 0)
    AB = B - A
    for i in range(len(P)):
        p, nv = P[i], Nrm[i]
        den = nv[0] * AB[:, 1] - nv[1] * AB[:, 0]
        den = np.where(np.abs(den) < 1e-12, 1e-12, den)
        ap = A - p
        t = (ap[:, 0] * AB[:, 1] - ap[:, 1] * AB[:, 0]) / den
        u = (ap[:, 0] * nv[1] - ap[:, 1] * nv[0]) / den
        ok = (u >= -1e-9) & (u <= 1 + 1e-9) & (np.abs(t) < 14)
        out[i] = t[ok][np.argmin(np.abs(t[ok]))] if ok.any() else np.nan
    return out

def start_line(C, near):
    """Metres along the closed line C of the photo's start line: the whitest band across the track near a point."""
    Q, L = resample(C, step=0.05)
    T, R = frame(Q)
    i0 = int(np.argmin(np.hypot(*(Q - near).T)))
    st = (i0 + np.arange(-240, 241)) % len(Q)                  # 12 m either way
    d = np.arange(-2.6, 2.61, 0.1)
    X = Q[st, 0][None] + R[st, 0][None] * d[:, None]
    Z = Q[st, 1][None] + R[st, 1][None] * d[:, None]
    prof = sample(X, Z).min(-1).mean(0)
    top = prof > prof.max() - (prof.max() - np.median(prof)) * 0.5
    k = np.arange(-240, 241)
    kk = (k[top] * (prof[top] - np.median(prof))).sum() / (prof[top] - np.median(prof)).sum()
    return ((i0 + kk) * 0.05) % L

def lap_of(EL, ER, old, N=512):
    """The lap's points and half widths: the line whose own normal meets both edges at the same distance."""
    C = (EL + ER) / 2
    s0 = start_line(C, old[0])
    P, L = resample(C, n=N, start=s0)
    for it in range(14):
        T, R = frame(P)
        off = (cross_dist(P, R, EL) + cross_dist(P, R, ER)) / 2
        P = P + R * off[:, None] * 0.9
        # (evenly spaced again, from the start line: the point of the new line nearest it)
        s0 = start_line(P, P[0]) if it % 4 == 3 else 0.0
        P, L = resample(P, n=N, start=s0)
        if np.abs(off).max() < 0.004 and it % 4 != 3:
            break
    T, R = frame(P)
    a, b = cross_dist(P, R, EL), cross_dist(P, R, ER)
    return P, (b - a) / 2, L

def dist_to(E, pts):
    A, B = E, np.roll(E, -1, 0)
    AB = B - A
    out = []
    for p in pts:
        t = np.clip(((p - A) * AB).sum(1) / (AB * AB).sum(1), 0, 1)
        out.append(np.hypot(*(A + AB * t[:, None] - p).T).min())
    return np.array(out)

def game_edges(P, HW):
    T, R = frame(P)
    return P - R * HW[:, None], P + R * HW[:, None]

# ---- pictures
def top_view(out, x0, z0, x1, z1, scale, P, HW):
    c0, c1, r0, r1 = int((x0 - X0) / RES), int((x1 - X0) / RES), int((z0 - Z0) / RES), int((z1 - Z0) / RES)
    im = Image.fromarray(PIC[r0:r1, c0:c1].astype(np.uint8)).resize((int((c1 - c0) * scale), int((r1 - r0) * scale)), Image.LANCZOS)
    dr = ImageDraw.Draw(im)
    f = lambda x, z: ((x - x0) / RES * scale, (z - z0) / RES * scale)
    N = len(P)
    for E, col in zip(game_edges(P, HW), ((255, 0, 255), (0, 255, 255))):
        for i in range(N):
            a, b = np.array(f(*E[i])), np.array(f(*E[(i + 1) % N]))
            if not (-50 < a[0] < im.size[0] + 50 and -50 < a[1] < im.size[1] + 50):
                continue
            k = max(1, int(np.hypot(*(b - a)) / 9))
            for j in range(k):                  # dashes, so the paint shows between them
                dr.line([tuple(a + (b - a) * (j / k)), tuple(a + (b - a) * ((j + 0.34) / k))], fill=col, width=1)
    for i in range(0, N, 4):
        a = f(*P[i])
        if 0 <= a[0] < im.size[0] and 0 <= a[1] < im.size[1]:
            dr.ellipse([a[0] - 2, a[1] - 2, a[0] + 2, a[1] + 2], fill=(255, 255, 0))
            dr.text((a[0] + 4, a[1] - 5), str(i), fill=(255, 255, 0))
    im.save(out, quality=90)

SUB = 20                                   # strip samples a lap step along (about 10 cm)
ACROSS = np.arange(-0.5, 3.5 + 1e-9, 0.0625)
def strip(P, HW, sgn, a, b):
    """The photo straightened along one edge from lap position a to b, from 0.5 m inside it to 3.5 m outside."""
    N = len(P)
    T, R = frame(P)
    t = np.arange(int(np.floor(a * SUB)), int(np.ceil(b * SUB)) + 1) / SUB
    i = np.floor(t).astype(int)
    f = (t - i)[:, None]
    E, O = P + sgn * R * HW[:, None], sgn * R
    q = E[i % N] * (1 - f) + E[(i + 1) % N] * f
    o = O[i % N] * (1 - f) + O[(i + 1) % N] * f
    o /= np.hypot(*o.T)[:, None]
    X = q[:, 0][None] + o[:, 0][None] * ACROSS[:, None]
    Z = q[:, 1][None] + o[:, 1][None] * ACROSS[:, None]
    return sample(X, Z), t

def kerb_strips(out, P, HW, runs):
    tiles = []
    for sgn, *knots in runs:
        a, b = knots[0][0], knots[-1][0]
        U, t = strip(P, HW, sgn, a - 3, b + 3)
        im = Image.fromarray(U.astype(np.uint8)).resize((U.shape[1] * 2, U.shape[0] * 2), Image.LANCZOS)
        cv = Image.new('RGB', (1400, im.size[1] + 16), (0, 0, 0))
        cv.paste(im.crop((0, 0, 1400, im.size[1])), (0, 16))
        dr = ImageDraw.Draw(cv)
        px = lambda q: (q - t[0]) * SUB * 2
        py = lambda d: 16 + (d - ACROSS[0]) / 0.0625 * 2
        for i in range(int(np.ceil(t[0])), int(t[-1]) + 1):
            dr.line([px(i), 6, px(i), 15], fill=(255, 255, 0))
            dr.text((px(i) + 2, 0), ('L' if sgn < 0 else 'R') + str(i), fill=(255, 255, 0))
        for d in (0, 1, 2, 3):
            dr.line([0, py(d), 8, py(d)], fill=(255, 0, 0))
            dr.text((10, py(d) - 5), str(d), fill=(255, 80, 80))
        box = [(px(q), py(din)) for q, din, dout in knots] + [(px(q), py(dout)) for q, din, dout in knots[::-1]]
        dr.line(box + box[:1], fill=(0, 255, 255))
        tiles.append(cv)
    for k in range(0, len(tiles), 9):
        g = tiles[k:k + 9]
        sheet = Image.new('RGB', (1400, sum(i.size[1] + 4 for i in g)), (60, 60, 60))
        y = 0
        for i in g:
            sheet.paste(i, (0, y))
            y += i.size[1] + 4
        sheet.save(os.path.join(out, f'kerbs_{k // 9}.jpg'), quality=90)

# ---- run
lap = json.load(open(LAP))
P_old, HW_old = np.array(lap['pts'], float), np.array(lap['hw'], float)
print('the photo')
PIC = photo()
if LOOK and not WRITE:
    P, HW = P_old, HW_old
else:
    print('the white lines')
    EL, ER = trace(P_old)
    P, HW, L = lap_of(EL, ER, P_old)
    P, HW = P.round(2), HW.round(2)
    seg, S = closed_len(P)
    GL, GR = game_edges(P, HW)
    mid = lambda G: (G + np.roll(G, -1, 0)) / 2
    print(f'the lap: {S[-1]:.1f} m, half width {HW.min():.2f} to {HW.max():.2f} m (median {np.median(HW):.2f})')
    for nm, G, E in (('left', GL, EL), ('right', GR, ER)):
        print(f'  the game\'s {nm} edge off the traced line: {dist_to(E, G).max():.3f} m at its points, {dist_to(E, mid(G)).max():.3f} m between them')
    OL, OR = game_edges(P_old, HW_old)
    dl, dr = dist_to(EL, OL), dist_to(ER, OR)
    print(f'the file\'s lap off the traced lines: left {np.median(dl):.2f} m (median) {dl.max():.2f} (most, at point {int(np.argmax(dl))}), right {np.median(dr):.2f} {dr.max():.2f} (point {int(np.argmax(dr))})')
    print(f'  its points from the new ones: at most {np.hypot(*(P - P_old).T).max():.2f} m; half widths by at most {np.abs(HW - HW_old).max():.2f} m')
    if WRITE:
        lap['length'] = round(float(S[-1]), 1)
        lap['pts'] = [[float(x), float(z)] for x, z in P]
        lap['hw'] = [float(v) for v in HW]
        with open(LAP, 'w') as fh:
            fh.write(json.dumps(lap, separators=(',', ':')) + '\n')
        print('wrote', os.path.relpath(LAP, ROOT))
if LOOK:
    os.makedirs(LOOK, exist_ok=True)
    for x in (-32, 32, 96):
        for z in (-176, -112, -48, 16, 71):
            if ((P[:, 0] > x - 4) & (P[:, 0] < x + 68) & (P[:, 1] > z - 4) & (P[:, 1] < z + 68)).any():
                top_view(os.path.join(LOOK, f'edges_{x}_{z}.jpg'), x, z, x + 64, z + 64, 1.25, P, HW)
    if os.path.exists(KERBS):
        kerb_strips(LOOK, P, HW, json.load(open(KERBS))['runs'])
    print('pictures in', LOOK)
