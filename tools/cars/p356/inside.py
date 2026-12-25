# the open cockpit: its padded edge and cards, dash, wheel, seats, floor, and the hood folded behind the seats
from parts import *

LEN = lambda u: P(np.c_[u, np.full(len(np.atleast_1d(u)), NV)])
def rimline(n, u0=0., u1=NU):
    """the opening's edge by even steps, with the way in across it"""
    u = np.linspace(u0, u1, 500); X = LEN(u); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; v = np.interp(np.linspace(0, l[-1], n), l, u); X = LEN(v); T = np.gradient(X, axis=0); T[:, 1] = 0; T = unit(T)
    I = np.c_[T[:, 2], 0 * T[:, 0], -T[:, 0]]; c = A([0, 0, .35]); I *= np.sign(((c - X) * I).sum(1))[:, None]; return v, X, I
def u_at(z): uu = np.linspace(0, NU, 2000); X = LEN(uu); m = X[:, 0] > .5; return uu[m][np.argmin(np.abs(X[m][:, 2] - z))]
def tub():
    v, X, I = rimline(22, u_at(-.20)); out = []; fy = .27
    roll = [(.000, .000), (.006, .010), (.020, .015), (.034, .012), (.044, .000), (.046, -.016)]; G = A([[x + i * a + A([0, b, 0]) for a, b in roll] for x, i in zip(X, I)]); out.append(grid('trim:leather', G, 60))
    z = X[:, 2]; low = lambda x, i, a, y: A([x[0] + i[0] * a, y, x[2] + i[2] * a])
    G = A([[x + i * .046 + A([0, -.016, 0]), low(x, i, .052, .70), low(x, i, .050, .50)] for x, i in zip(X, I)]); out.append(grid('trim:card', G, 40)); G = A([[low(x, i, .050, .50), low(x, i, .055, .36), low(x, i, .075, fy)] for x, i in zip(X, I)]); out.append(grid('trim:carpet', G, 40))
    # (a pull on each door, the winder)
    out2 = []
    for q in out:
        if (np.cross(q.V[q.F[:, 1]] - q.V[q.F[:, 0]], q.V[q.F[:, 2]] - q.V[q.F[:, 0]]) * q.N[q.F].mean(1)).sum() < 0: q.F = q.F[:, ::-1]
        c = A([0, 1.2 if q is out[0] else .55, .4]); f = ((c - q.V) * q.N).sum()
        if f < 0: q.N = -q.N; q.F = q.F[:, ::-1]
        out2.append(q)
    x0 = .628; out2 += [tube('pal:chrome', [(x0, .60, -.10), (x0 - .03, .60, -.09), (x0 - .03, .60, .0), (x0, .60, .01)], .006, 5), block('trim:leather', (.05, .035, .28), (.612, .655, .20), e=4, n=1)]
    q = grid('trim:carpet', A([[(.615, y, z) for y in (.27, .55, .835)] for z in (-.53, -.29, -.165)]), 40); q.N = np.tile([-1., 0, 0], (len(q.N), 1)); out2.append(orient(q)); out = both(out2)      # (before the doors, beside one's feet)
    fl = A([(x, z) for z in (-.62, -.3, .1, .6, 1.12) for x in (-.62, -.3, -.09, .09, .3, .62)]).reshape(5, 6, 2); G = np.stack([fl[..., 0], np.full(fl.shape[:2], fy), fl[..., 1]], -1); g = grid('trim:carpet', G, 40); g.N = np.abs(g.N); out.append(orient(g))
    out.append(outward(block('trim:carpet', (.20, .26, 1.4), (0, .275, .0), e=6, n=1))); out.append(outward(block('trim:carpet', (1.12, .46, .70), (0, .30, 1.02), e=12, n=1)))
    k = grid('pal:well', A([[(x, y, -.40 - .1 * (y < .5)) for y in (.825, .5, .27)] for x in (-.62, .62)]), 60); k.N = np.tile([0, 0, 1.], (len(k.N), 1)); out.append(orient(k))
    # the lever, the hand brake
    out += [tube('pal:chrome', [(0, .38, -.12), (.0, .52, -.05), (.0, .60, .0)], .0055, 5), block('pal:gloss', (.036, .036, .036), (0, .615, .004), e=2, n=2)]
    return out
def dash():
    xs = np.linspace(-1, 1, 17) * .585; rows = []; f = lambda x: A([np.interp(abs(x), SF[:, 0], SF[:, 1]), np.interp(abs(x), SF[:, 0], SF[:, 2])])
    pad, face = [], []
    for x in xs:
        y0, z0 = f(x); q = (abs(x) / .585) ** 5; zd = -.268 + .10 * q; bulge = .016 * np.exp(-((x + .335) / .20) ** 4); y1 = .888 - .022 * q; z0 = min(z0 + .012, zd - .02); pad.append([(x, y0 - .012, z0), (x, y1 + .004 + bulge, (z0 + zd) / 2 - .02), (x, y1 + bulge, zd - .012), (x, y1 - .010 + bulge, zd + .004), (x, y1 - .028 + bulge, zd + .004), (x, y1 - .036 + bulge * .8, zd - .008)])
        face.append([(x, y1 - .036 + bulge * .8, zd - .008), (x, .80, zd - .016), (x, .735, zd - .030), (x, .712, zd - .040), (x, .705, zd - .065), (x, .70, zd - .13)])
    out = [grid('trim:pad', A(pad), 50), grid('trim:dash', A(face), 50)]
    for q in out:
        if q.N[:, 2].sum() + q.N[:, 1].sum() < 0: q.N = -q.N; q.F = q.F[:, ::-1]
    for x, r in ((-.335, .052), (-.225, .046), (-.445, .046)):
        ax = unit(A([0, .16, 1])); p = A([x, .806, -.277 + .10 * (abs(x) / .585) ** 5]); out += [turned('art:dial', [(0, .004), (r, .004)], 14, at=p, axis=ax), turned('pal:chrome', [(r - .001, .002), (r + .001, .008), (r + .005, .004), (r + .006, -.004)], 14, at=p, axis=ax, deg=60)]
    out += [block('pal:chrome', (.20, .010, .010), (.30, .795, -.276), e=4, n=1), block('pal:gloss', (.13, .045, .02), (0, .79, -.284), e=8, n=1)]
    # the wheel on its column
    c = A([-.335, .800, -.055]); ax = unit(A([0, .42, .91])); R = basis(ax); a = np.arange(28) * 2 * np.pi / 28; rim = c + (np.c_[np.cos(a), np.sin(a), 0 * a] * .205) @ R.T; out.append(sweep('pal:gloss', rim, ring(5, .0115), up=ax, closed=True)); d = c - ax * .045
    for t in (np.radians(8), np.radians(172), np.radians(270)): e = c + R @ A([np.cos(t) * .200, np.sin(t) * .200, 0]); m = (d + e) / 2 - ax * .012; out.append(sweep('pal:chrome', [d, m, e], A([(-.010, -.002), (-.010, .002), (.010, .002), (.010, -.002)]), up=ax))
    out += [turned('pal:gloss', [(.034, -.012), (.036, .004), (.028, .016), (.012, .021), (0, .022)], 16, at=d, axis=ax), tube('pal:plastic', [d, d - ax * .20], .022, 8)]; return [orient(p) for p in out]
def seat(x):
    """a cushion and a back leaning from it, both with a raised rounded edge"""
    def pad(w, l, h, na=11, nb=9, top=0.):
        a = np.linspace(-1, 1, na); b = np.linspace(-1, 1, nb); a = np.sign(a) * np.abs(a) ** .8; b = np.sign(b) * np.abs(b) ** .8; U, W = np.meshgrid(a, b, indexing='ij'); r = np.maximum(np.abs(U) ** 5 + np.abs(W) ** 5, 1e-9) ** .2; edge = np.maximum(np.abs(U), np.abs(W)) / r; sx, sy = U * edge, W * edge; e = np.maximum(np.abs(U), np.abs(W))
        z = h * (1 - np.clip((e - .60) / .40, 0, 1) ** 2.6) - h * .17 * np.clip(1 - (e / .72) ** 4, 0, 1) ; wx = w / 2 * (1 - top * (sy + 1) / 2); return np.stack([sx * wx, sy * l / 2, z], -1), sx, sy
    out = []; G, _, _ = pad(.50, .52, .15); k = np.stack([G[..., 0], G[..., 2], -G[..., 1]], -1); q = grid('trim:seat', k, 55); q = q if q.N[:, 1].sum() > 0 else Piece(q.mat, q.V, q.F[:, ::-1], -q.N); out.append(q.moved(rotx(-.10), (x, .405, .19)))
    ed = np.concatenate([G[:, 0], G[-1, 1:], G[-2::-1, -1], G[0, -2:0:-1]]); ed = np.stack([ed[:, 0], ed[:, 2], -ed[:, 1]], 1); s = A([ed, ed * [.96, 0, .96] + A([0, -.09, 0])]); q = outward(grid('trim:leather', s, 60, wrapv=True)); out.append(q.moved(rotx(-.10), (x, .405, .19)))
    G, _, _ = pad(.50, .60, .085, top=.16); R = rotx(-.30); at = A([x, .69, .50]); k = np.stack([G[..., 0], G[..., 1], -G[..., 2]], -1); q = grid('trim:seat', k, 55); q = q if q.N[:, 2].sum() < 0 else Piece(q.mat, q.V, q.F[:, ::-1], -q.N); out.append(q.moved(R, at)); b = k * [1, 1, -.45]; q = grid('trim:leather', b, 55); q = q if q.N[:, 2].sum() > 0 else Piece(q.mat, q.V, q.F[:, ::-1], -q.N); out.append(q.moved(R, at)); return out
def hood():
    """the folded hood under its loose cover: high along the sides, lower over the engine lid, creased"""
    n = 23; v, X, I = rimline(n, u_at(.60)); t = np.linspace(0, 1, n); w = np.interp(t, [0, .06, .35, .65, 1], [.07, .15, .235, .27, .285]); h = np.interp(t, [0, .04, .2, .45, .7, 1], [.03, .100, .165, .150, .125, .118]); rng = np.random.default_rng(5); ph = rng.uniform(0, 6.28, 6)
    sec = A([(-.045, -.012), (-.058, .10), (-.040, .42), (.06, .78), (.22, .97), (.42, 1.0), (.62, .93), (.80, .72), (.93, .36), (.97, -.05), (.93, -.8)]); G = []
    for i in range(n):
        r = []
        for j, (a, b) in enumerate(sec):
            k = min(1, 3 * b * (1.1 - a)) if b > 0 else 0; f = .010 * k * (np.sin(t[i] * 21 + a * 5 + ph[0]) + .7 * np.sin(t[i] * 33 - a * 9 + ph[1]) + .5 * np.sin(a * 16 + t[i] * 7 + ph[2])); r.append(X[i] + I[i] * (a * (w[i] if a > 0 else min(1, .25 + 6 * t[i])) + f * .5) + A([0, b * h[i] + f, 0]))
        G.append(r)
    G = A(G); G[-1, :, 0] = 0; q = join('trim:cloth', [sheet(G), fan(G[0])], 55); q = outward(q, (.30, .80, .95)); m = np.abs(q.V[:, 0]) < 1e-6; q.N[m, 0] = 0; q.N = unit(q.N); return both([q])
def studs():
    v, X, I = rimline(7, u_at(.66)); return both([orient(turned('pal:chrome', [(.008, -.003), (.007, .004), (0, .006)], 6, at=x - i * .066 + A([0, -.022, 0]), axis=unit(-i + A([0, .9, 0])))) for x, i in zip(X[:-1], I)])
def allin(): return {'tub': tub(), 'dash': dash(), 'seats': both(seat(.335)), 'hood': hood(), 'studs': studs()}
if __name__ == '__main__':
    d = allin(); print({k: sum(len(p.F) for p in v) for k, v in d.items()}, 'all', sum(len(p.F) for v in d.values() for p in v)); pickle.dump([p for v in d.values() for p in v], open('inside.pkl', 'wb'))
