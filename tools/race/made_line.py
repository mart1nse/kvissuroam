"""A worn racing line where no laps are logged yet: drives made up, then taken through the other laps' own bake.

  B = load_bake('ahvenisto');  used, marks, rs, cs, out = make(B, np.random.default_rng(1967), 48, room=1.25, clear=1.0, day='2026-12-22')
  ribbon = ribbons(B, marks);  write(B, path, used, marks, rs, cs, out, day)

Out of tools/fin/ahvenisto-line.py (Martin, 22 Dec 2026), which has the why; tools/hel/thunder/line.py uses it too. The line of
least bend between the road's edges, driven by cars that each keep it a little differently, brake as late as their grip allows,
sometimes with the wheels locked, and some of them sliding out of the bends (tools/race/lap-line-bake.py: the wheels' wear summed,
the slides as ribbons). When real laps have been driven there, that bake takes the city's own drives and this goes.
`room` is the metres the line keeps to each edge, `clear` the least any drive does (a road between walls wants more of both).
"""
import base64, importlib.util, json, math, os, sys
import numpy as np
from scipy.optimize import lsq_linear
from scipy.sparse import coo_matrix, vstack

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')


def load_bake(track):
    """tools/race/lap-line-bake.py as a module, set to one of its TRACKS"""
    sys.argv = ['lap-line-bake.py', track]
    spec = importlib.util.spec_from_file_location('bake', ROOT + 'tools/race/lap-line-bake.py')
    B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
    return B


def make(B, RND, drives, room=1.25, clear=1.0, day='', sides=None, real=None, near=1.0, held=(), drawn=()):
    """-> the drives, the marks picked, and the band: its places along and across the lap (m) and its wear, 0..1
    sides: the metres to the left and the right edge at each lap point, where the lap's own line is not the road's middle
    real: (wear, weight) of drives that were driven (the bake's merge), laid in as so many of the made up ones
    near: how far apart the drives run, 1 as cars that each go their own way: less is a narrower line
    held: places the line has to pass, [m along the lap, side (-1 left, 1 right), m from that edge]: the least bend between them
    drawn: a stretch of it as somebody drew it, [m along the lap, m right of the lap's line], close together and in the order driven: the line lies on it"""
    S = np.arange(0, B.LEN, 1.0); M = len(S)
    cx, cz = B.centre(S); C = np.c_[cx, cz]
    T = np.roll(C, -3, 0) - np.roll(C, 3, 0); T /= np.hypot(*T.T)[:, None]; NR = np.c_[-T[:, 1], T[:, 0]]     # (right of the way it is driven)
    hw = np.interp(S, B.SS[:-1], B.HW)
    left, right = (hw, hw) if sides is None else (np.interp(S, B.SS[:-1], e) for e in sides)

    def smooth(a, sigma):
        return B.blur1(a, sigma, 1.0, 0, True)

    def line(room):
        """the line of least bend with `room` metres kept to each edge: offsets right of the middle"""
        i = np.arange(M); D2 = coo_matrix((np.r_[np.ones(M), -2 * np.ones(M), np.ones(M)], (np.r_[i, i, i], np.r_[(i - 6) % M, i, (i + 6) % M]))).tocsr()
        A = []; b = []
        for k in range(2):
            A.append(D2 @ coo_matrix((NR[:, k], (i, i))).tocsr()); b.append(-(D2 @ C[:, k]))
        A.append(0.02 * coo_matrix((np.ones(M), (i, i))).tocsr()); b.append(np.zeros(M))
        lo, hi = -np.maximum(0.3, left - room), (np.maximum(0.3, right - room) if sides is None else right - room)
        for m, side, off in held:                                      # (7 m of it: the bend is taken over places 6 m apart)
            j = (int(round(m)) + np.arange(-3, 4)) % M; lo[j] = hi[j] = off - left[j] if side < 0 else right[j] - off
        if drawn:
            m, q = np.array(drawn, float).T; m = m + B.LEN * np.r_[0, np.cumsum(np.diff(m) < 0)]; at = np.arange(int(m[0]), int(m[-1]) + 1)
            j = at % M; lo[j] = np.interp(at, m, q) - 0.01; hi[j] = lo[j] + 0.02
        return smooth(lsq_linear(vstack(A).tocsr(), np.concatenate(b), (lo, hi), max_iter=60, lsmr_tol='auto').x, 3.0)

    def bend(x, z):
        a = np.unwrap(np.arctan2(np.roll(x, -4) - np.roll(x, 4), -(np.roll(z, -4) - np.roll(z, 4))))
        k = np.gradient(a); k[:2] = k[2]; k[-2:] = k[-3]
        return smooth(k, 3.0)

    def speeds(k, ay, ax, ab):
        v = np.minimum(62.0, np.sqrt(ay / np.maximum(np.abs(k), 1e-4)))
        for _ in range(2):
            for i in range(M): v[i] = min(v[i], math.sqrt(v[i - 1] ** 2 + 2 * ax))
            for i in range(M - 1, -1, -1): v[i] = min(v[i], math.sqrt(v[(i + 1) % M] ** 2 + 2 * ab))
        return v

    base = line(room)
    k0 = bend(C[:, 0] + NR[:, 0] * base, C[:, 1] + NR[:, 1] * base)
    turny = np.clip(smooth(np.abs(k0), 12) / 0.02, 0, 1)               # (1 in a bend, 0 on a straight)
    CARN = [c for c in B.CARS if c not in ('rocket', 'bus')]

    def drive(n):
        wob = smooth(RND.normal(0, 1, M), 28); wob /= wob.std()
        off = near * (RND.normal(0, 0.35) + 0.45 * wob) * (1.9 - 1.35 * turny)
        d = np.clip(base + off, clear - left, right - clear); d = smooth(d, 2.0)
        x = C[:, 0] + NR[:, 0] * d; z = C[:, 1] + NR[:, 1] * d
        k = bend(x, z); ay = RND.uniform(7.5, 11); v = speeds(k, ay, RND.uniform(2.5, 4.5), RND.uniform(6.5, 9))
        dv = (np.roll(v, -1) ** 2 - v ** 2) / 2
        brake = dv < -3.5
        yaw = np.unwrap(np.arctan2(np.roll(x, -2) - np.roll(x, 2), -(np.roll(z, -2) - np.roll(z, 2))))
        skid = np.zeros(M); slip = np.zeros(M)
        # the bends: where the road turns most, 30 m apart
        a = np.abs(k); tops = [i for i in range(M) if a[i] > 0.012 and a[i] == a[np.arange(i - 30, i + 31) % M].max()]
        for i in tops:
            if RND.random() < 0.16:                                     # wheels locked into it
                j = i
                while not brake[j % M] and i - j < 70: j -= 1
                if i - j < 70:
                    L = int(RND.uniform(10, 34)); at = np.arange(j - L, j) % M
                    skid[at] = np.maximum(skid[at], RND.uniform(0.5, 0.85) * np.sin(np.linspace(0, np.pi, L)) ** 0.5)
            if RND.random() < 0.34 * min(1, a[i] / 0.03 + 0.3):         # sliding out of it
                L = int(RND.uniform(16, 46)); at = np.arange(i + int(RND.uniform(-8, 8)), i + 200)[:L] % M
                w = np.sin(np.linspace(0, np.pi, L)) ** 0.7
                skid[at] = np.maximum(skid[at], RND.uniform(0.45, 0.95) * w); slip[at] += np.sign(k[i]) * math.radians(RND.uniform(4, 16)) * w
        # (every STEP metres, closed)
        q = np.arange(0, M, B.STEP); i0 = q.astype(int) % M; f = q - np.floor(q); i1 = (i0 + 1) % M
        at = lambda u: u[i0] * (1 - f) + u[i1] * f
        yw = at(np.where(True, yaw + slip, 0)); yw[i1 == 0] = yaw[-1]
        D = np.c_[at(x), at(z), yw, 0 * q, at(skid), 0 * q + 6, 0 * q + 6, brake[i0] * 1.0, 0 * q + 1, np.maximum(at(v), 10)]
        return {'id': n, 'car': CARN[int(RND.integers(len(CARN)))], 'at': day, 'D': D, 'hint': (q / 1.0)}

    # the bake's own steps with these drives: their samples as they are, and each known by how far along the lap it is (the
    # lap crosses itself, and the nearest road there is not always the one driven)
    HINT = [None]
    def redraw(D, _): return D
    def frames(r): HINT[0] = r['hint']; return r['D'], 1.0
    def to_lap(x, z, hint=None):
        i = np.clip(np.searchsorted(B.SS, np.mod(HINT[0], B.LEN), 'right') - 1, 0, B.N - 1); best = None
        for o in range(-3, 4):
            j = (i + o) % B.N; ex = x - B.P[j, 0]; ez = z - B.P[j, 1]; sx, sz, sl = B.SEG[j, 0], B.SEG[j, 1], B.SL[j]
            t = np.clip((ex * sx + ez * sz) / sl ** 2, 0, 1); ax = ex - t * sx; az = ez - t * sz; e2 = ax * ax + az * az
            got = (e2, B.SS[j] + t * sl, ax * -sz / sl + az * sx / sl, j)
            if best is None: best = [np.array(g) for g in got]
            else:
                m = e2 < best[0]
                for b, g in zip(best, got): b[m] = g[m]
        return best[1], best[2], best[3]
    B.redraw, B.frames, B.to_lap = redraw, frames, to_lap
    runs = [drive(n) for n in range(drives)]
    W, used, marks, meta, cover = B.merge(runs)
    print(f'{len(used)} drives, {len(marks)} slides')
    marks = B.pick(marks, meta, W.shape[0], cover)

    if real is not None: W = (W * drives + real[0] * real[1]) / (drives + real[1] * (real[0].sum(1) > 0))[:, None]
    band, top = B.band(W)
    rs = np.arange(0, B.LEN, B.OS); cs = np.arange(-B.E, B.E + 1e-6, B.OD); gj = (cs + B.E) / B.DD
    out = np.stack([np.interp(np.clip(rs / B.DS, 0, band.shape[0] - 1), np.arange(band.shape[0]), band[:, int(round(j))]) for j in gj], 1)
    t = np.clip((B.E - np.abs(cs)) / B.EDGE_M, 0, 1); out *= (t * t * (3 - 2 * t))[None]
    return used, marks, rs, cs, out


ease = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
def ribbons(B, marks):
    """-> ribbon(x, z, width, strong, fin, fout): a mark put in by hand"""
    def ribbon(x, z, width, strong, fin=8.0, fout=5.0):
        """a mark through these points (every 0.5 to 1 m), its ends fading over fin and fout metres"""
        x = np.asarray(x); z = np.asarray(z); s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]
        a = np.broadcast_to(strong, x.shape) * ease(s / fin) * ease((s[-1] - s) / fout + 0.25)
        i = int(np.argmin((B.P[:, 0] - x[0]) ** 2 + (B.P[:, 1] - z[0]) ** 2)); m = [i]
        for q in range(len(x)): m += [int(round((x[q] - B.P[0, 0]) * 100)), int(round((z[q] - B.P[0, 1]) * 100)), int(round(width * 100)), int(round(float(a[q]) * 100))]
        marks.append(m)
    return ribbon


def write(B, path, used, marks, rs, cs, out, day):
    o = {'v': 1, 'runs': len(used), 'until': day, 'os': B.OS, 'od': B.OD, 'e': B.E, 'rows': len(rs), 'cols': len(cs),
         'band': base64.b64encode(np.round(np.clip(out, 0, 1) * 255).astype(np.uint8).tobytes()).decode(), 'marks': marks}
    json.dump(o, open(path, 'w'), separators=(',', ':'))
    print(f'{len(marks)} marks of {sum((len(m) - 1) // 4 for m in marks)} points, band on {(out > 0.015).mean() * 100:.0f} % of its grid, {os.path.getsize(path) // 1024} KB')
