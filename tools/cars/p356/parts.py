# everything that is bolted to the body: bumpers, lamps, screen, handles, wheels
from shell import *

BIG = 1.
def on(uv, d=0.): return P(uv) + Nrm(uv) * d
def both(ps): return ps + [p.mirrored() for p in ps]
def ray(o, d):
    """where a straight line from outside meets the body: marched on the nearest points"""
    o = A(o, float); d = unit(A(d, float)); t = 0.
    for _ in range(40):
        X = o + d * t; q = near(X[None], 6); p = P(q)[0]; n = Nrm(q)[0]; h = (X - p) @ n
        if abs(h) < 1e-5: break
        t += np.clip(-h / min(-.2, d @ n), -.2, .2)
    return o + d * t

# ---- bumpers: a painted blade with a bright strip, two horns on it
def blade(plan, y0, dz, rear=False):
    n = 17; pl = spline(plan, n); T = unit(np.gradient(pl, axis=0)); O = np.c_[T[:, 1], -T[:, 0]] * (1 if not rear else -1)       # (outward in plan, x and z)
    if O[0, 1] * dz < 0: O = -O
    rows = []
    for (x, z), o in zip(pl, O):
        gap = [np.linalg.norm(ray((x + o[0] * .1, y, z + o[1] * .1), (-o[0], 0, -o[1])) - A([x + o[0] * .1, y, z + o[1] * .1])) - .1 for y in (y0 + .075, y0 - .075)]
        gt, gb = (max(.012, min(g, .085)) + (.012 if g < .085 else 0) for g in gap); s = min(1, gt / .05)
        sec = [(-gt, .092 if gap[0] < .085 else .078), (-gt * .5, .082), (-.026 * s, .067), (-.010 * s, .058), (-.002, .042), (0, .02), (0, -.022), (-.004 * s, -.043), (-.016 * s, -.060), (-.036 * s, -.070), (-gb, -.074)]
        rows.append([(x + o[0] * a, y0 + b, z + o[1] * a) for a, b in sec])
    x, z = pl[-1]; o = O[-1]; tt = T[-1]
    for q in np.radians((32, 62, 90)): rows.append([(x + tt[0] * .034 * np.sin(q) + o[0] * (a * np.cos(q) - gt * (1 - np.cos(q))), y0 + b * (1 - .16 * (1 - np.cos(q))), z + tt[1] * .034 * np.sin(q) + o[1] * (a * np.cos(q) - gt * (1 - np.cos(q)))) for a, b in sec])
    G = A(rows); e = G[-1]; out = [join('paint', [sheet(G, flip=not rear), fan(e, flip=not rear)], 50)]
    out[0].N *= np.sign((out[0].N[:, 2] * dz).sum()) or 1
    st = np.c_[pl[:, 0], np.full(n, y0), pl[:, 1]] + np.c_[O[:, 0], 0 * O[:, 0], O[:, 1]] * .001; m = n - 1
    out.append(sweep('pal:chrome', st[:m], A([(-.002, -.013), (.007, -.009), (.012, 0), (.007, .009), (-.002, .013)]) * [-1 if (O[0, 1] < 0) == (T[0, 0] > 0) else 1, 1], scale=lambda q: 1 if q < .97 else .55, deg=60, shut=False)); q = out[-1]; k = np.argmin(np.linalg.norm(q.V[:, None, [0, 2]] - pl[None], axis=2), 1); f = np.sign((q.N[:, [0, 2]] * O[k]).sum(1).mean()); q.N = q.N * f
    return out, pl, O
def outward(p, c=None):
    """a closed piece: its normals away from its middle"""
    c = p.V.mean(0) if c is None else A(c); f = np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]])
    if (f * (p.V[p.F].mean(1) - c)).sum() < 0: p.F = p.F[:, ::-1]; p.N = -p.N
    return p
FP = [(0, -1.802), (.2, -1.797), (.4, -1.777), (.56, -1.735), (.68, -1.672), (.76, -1.592), (.798, -1.50), (.806, -1.43)]
RP = [(0, 1.935), (.2, 1.930), (.4, 1.905), (.56, 1.853), (.672, 1.780), (.745, 1.685), (.780, 1.575), (.788, 1.475)]
def horn(x, z, y0, d):
    path = [(-.075, .125), (-.045, .150), (-.008, .152), (.022, .128), (.034, .085), (.037, .02), (.034, -.06), (.024, -.13), (.006, -.178)]
    p = spline(path, 11); w = np.interp(np.linspace(0, 1, 11), [0, .2, .5, .85, 1], [.036, .046, .054, .066, .056]); t = np.interp(np.linspace(0, 1, 11), [0, .2, .8, 1], [.014, .018, .022, .014]); X = A([[x, y0 + b, z + d * a] for a, b in p]); T = unit(np.gradient(X, axis=0)); N = np.cross(T, [1, 0, 0]); N *= np.sign((N[5, 2] * d)) or 1
    sec = A([(-1, -1), (-1, .15), (-.72, .75), (0, 1), (.72, .75), (1, .15), (1, -1)])
    G = A([[X[i] + A([w[i] / 2, 0, 0]) * s + N[i] * t[i] * h for s, h in sec] for i in range(11)]); return outward(join('pal:chrome', [sheet(G, wrapv=True), fan(G[0]), fan(G[-1], flip=True)], 72))
def bumpers():
    f, pf, of = blade(FP, .385, -1); r, pr_, or_ = blade(RP, .372, 1, True); out = [orient(p) for p in f + r]
    out += [horn(.382, -1.782, .385, -1), horn(.382, 1.910, .372, 1)]
    out.append(turned('pal:chrome', [(.018, -.09), (.0195, .035), (.016, .037), (.015, .0)], 10, at=(.384, .232, 1.955)));
    out.append(turned('pal:well', [(.0155, .034), (0, .034)], 12, at=(.384, .232, 1.955)))
    out.append(block('pal:chrome', (.085, .034, .05), (.125, .467, 1.865), e=3, n=2)); return both([orient(p) for p in out])

# ---- lamps
def lamps():
    out = [turned('pal:chrome', [(.100, .002), (.104, .0135), (.112, .0165), (.120, .009), (.1235, -.008), (.121, -.03)], 26, at=LAMP, axis=LAX, deg=60), turned('art:lamp', [(.0, .004), (.101, .004)], 26, at=LAMP, axis=LAX),
        turned('glass', [(.0, .026), (.045, .0222), (.08, .0135), (.101, .003)], 26, at=LAMP, axis=LAX, deg=60)]
    q = near([[.632, .474, -1.64]]); c = P(q)[0]; ax = unit(A([.16, .02, -1])); out += [turned('pal:chrome', [(.036, -.05), (.036, .018), (.032, .028), (.026, .030)], 14, at=c, axis=ax), turned('pal:lens', [(.028, .028), (.0275, .045), (.019, .068), (0, .080)], 12, at=c, axis=ax, deg=70)]
    for y, x0, x1 in ((.4635, .432, .600), (.480, .434, .601)):
        l = fromfront([(x, y) for x in np.linspace(x0, x1, 7)], -1.64); out.append(sweep('pal:chrome', on(l, .003), A([(-.004, -.002), (-.004, .002), (.004, .002), (.004, -.002)])))
    e = slot(HORN, .015, -1.64); out.append(tube('pal:chrome', on(e, .001), .0032, 3, closed=True))
    for y, x0, x1 in ((.274, .352, .558), (.292, .360, .565)):
        l = fromfront([(x, y) for x in np.linspace(x0, x1, 7)], -1.63); out.append(sweep('pal:chrome', on(l, .003), A([(-.004, -.002), (-.004, .002), (.004, .002), (.004, -.002)])))
    # the tail: a red drop in a bright frame, a square reflector over it
    c = near([[.487, .487, 1.83]]); p = P(c)[0]; n = Nrm(c)[0]; n = unit(n + A([0, .02, .25])); ax = unit(np.cross([0, 1, 0], n)); up = np.cross(n, ax)
    def drop(L, H, D, mat, off=0., rows=5, m=16):
        t = np.arange(m) * 2 * np.pi / m; r = []
        for k in np.linspace(0, 1, rows + 1)[:-1]:
            f = np.cos(k * np.pi / 2); h = np.sin(k * np.pi / 2); cx = np.cos(t); w = np.where(cx < 0, 1 - .42 * np.abs(cx) ** 1.5, 1.); r.append([p + ax * (cx_ * L * f * s + .008) + up * (sn * H * f * w_) + n * (D * h + off) for cx_, sn, w_, s in zip(cx, np.sin(t), w, np.where(cx < 0, 1.12, .92))])
        G = A(r); return outward(join(mat, [sheet(G, wrapv=True), fan(G[-1], flip=True)], 75), p - n * .1)
    out += [drop(.086, .042, .022, 'pal:chrome', -.012, 3), drop(.070, .028, .038, 'pal:reflector', -.010, 4)]
    c = near([[.486, .562, 1.80]]); p = P(c)[0]; R = basis(unit(A([.12, 0, 1]))); out += [block('pal:chrome', (.064, .046, .05), p + A([0, 0, .004]), R, e=8, n=1, deg=40), block('pal:reflector', (.054, .036, .02), p + A([.003, 0, .025]), R, e=6, n=1, deg=40)]
    return both([orient(q) for q in out])

# ---- the engine lid's grilles, the vent before the screen, the bonnet's handle
def grilles():
    out = [tube('pal:chrome', on(grille(.004), .002), .0052, 4, closed=True)]; c = A(GRILLE); at = lambda a, b: (c[0] * (1 - a) + c[1] * a) * (1 - b) + (c[3] * (1 - a) + c[2] * a) * b
    bar = lambda q, w, h: sweep('pal:chrome', on(near(q), h), A([(-w, -.002), (-w * .7, .002), (w * .7, .002), (w, -.002)]), up=(0, 1, .2), shut=False, caps=False)
    for a in (np.arange(11) + .5) / 11: out.append(bar([at(a, b) for b in np.linspace(.015, .985, 5)], .0032, .004))
    for b in (.13, .47, .86): out.append(tube('pal:chrome', on(near([at(a, b) for a in np.linspace(.01, .99, 5)]), -.0005), .003, 3))
    return both([orient(p) for p in out])
def handle():
    m = 13; z = np.linspace(0, 1, m); mid = near(spline([(0, .796, -1.225), (0, .742, -1.42), (0, .665, -1.565), (0, .60, -1.64), (0, .558, -1.674)], m)); X = on(mid); n = Nrm(mid); w = np.interp(z, [0, .15, .5, .8, .93, 1], [.003, .008, .014, .024, .040, .048]); h = np.interp(z, [0, .2, .7, .93, 1], [.004, .013, .020, .024, .016]); sec = A([(-1, -.4), (-.85, .35), (-.5, .82), (0, 1), (.5, .82), (.85, .35), (1, -.4)])
    G = A([[X[i] + A([w[i] * a, 0, 0]) + n[i] * h[i] * b for a, b in sec] for i in range(m)]); out = [outward(join('pal:chrome', [sheet(G), fan(G[-1])], 45), (0, .4, -1.2))]
    # (the vent's slots, the washers)
    for x in np.linspace(-.145, .145, 25):
        q = near([[abs(x), .888, -.541], [abs(x), .884, -.575]]); a, b = on(q, .0014); s = np.sign(x) or 1; a, b = a * [s, 1, 1], b * [s, 1, 1]; d = A([.0028, 0, 0]); V = A([a - d, a + d, b + d, b - d]); out.append(Piece('pal:line', V, [(0, 2, 1), (0, 3, 2)], np.tile(Nrm(q[:1])[0] * [s, 1, 1], (4, 1))))
    for x in (.36, -.02): p = on(near([[abs(x), .89, -.45]]), .0)[0] * [np.sign(x), 1, 1]; out.append(turned('pal:chrome', [(.012, -.004), (.010, .012), (.004, .016), (0, .016)], 8, at=p, axis=(0, 1, -.3)))
    return [orient(p) for p in out]

# ---- the screen in its painted frame
SF = A([(0, .905, -.478), (.2, .904, -.470), (.4, .896, -.418), (.54, .883, -.328), (.612, .874, -.245)]); ST = A([(0, 1.166, -.190), (.25, 1.162, -.176), (.42, 1.151, -.145), (.537, 1.134, -.098)])
_f, _t = spline(SF, 60), spline(ST, 60); _q = np.linspace(0, 1, 60)
def screen(s, t):
    """the glass: s -1..1 across, t 0..1 up"""
    a = np.abs(s); f = np.stack([np.interp(a, _q, _f[:, k]) for k in range(3)], -1); u = np.stack([np.interp(a, _q, _t[:, k]) for k in range(3)], -1); X = f * (1 - np.asarray(t)[..., None]) + u * np.asarray(t)[..., None]
    X[..., 2] -= .018 * 4 * t * (1 - t) * (1 - a ** 2); X[..., 0] += .012 * 4 * t * (1 - t) * a ** 3; X[..., 0] *= np.sign(s) + (s == 0); return X
def frame():
    # (a rounded oblong in the screen's own measure, 1.2 by .33 m, its corners in steps of their own)
    w, h, r = .60, .165, .058; st = []
    for (cx, cy), a0 in zip(((w - r, h - r), (r - w, h - r), (r - w, r - h), (w - r, r - h)), (0, 90, 180, 270)): st += [(cx + r * np.cos(q), cy + r * np.sin(q)) for q in np.radians(np.linspace(a0, a0 + 90, 5))]
    st = A(st); st = np.concatenate([line(np.r_[[p], [q]], .1)[:-1] for p, q in zip(st, np.roll(st, -1, 0))]); x, y = st[:, 0] / w, st[:, 1] / h; X = screen(x, (y + 1) / 2)
    m = len(X); T = unit(np.roll(X, -1, 0) - np.roll(X, 1, 0)); eps = 1e-3; Sx = screen(np.clip(x * .98, -1, 1), (y * .98 + 1) / 2); inn = unit(Sx - X); n = unit(np.cross(T, inn)); n *= np.sign((n[:, 2] * -1).sum()); inn = unit(np.cross(n, T)); inn *= np.sign(((X.mean(0) - X) * inn).sum(1))[:, None]
    sw = lambda mat, sec, deg=50: grid(mat, X[:, None] + inn[:, None] * A(sec, float)[None, :, :1] + n[:, None] * A(sec, float)[None, :, 1:], deg, wrapu=True, wrapv=True)
    foot = np.clip((.10 - (y + 1) / 2) / .1, 0, 1)      # (at the foot the body is the frame)
    sec = A([(.006, -.016), (.005, .005), (-.010, .010), (-.025, .005), (-.028, -.010), (-.020, -.017)]); G = X[:, None] + inn[:, None] * (sec[None, :, :1] * np.where(sec[None, :, :1] < 0, (1 - .85 * foot)[:, None, None], 1)) + n[:, None] * sec[None, :, 1:]
    out = [outward(grid('paint', G, 50, wrapu=True, wrapv=True)), outward(sw('pal:chrome', [(.013, .001), (.011, .010), (.002, .0125), (-.004, .004)])), outward(sw('pal:line', [(.018, .000), (.011, .005), (.013, -.004)]))]
    rings = [X + inn * .012]; k = [.7, .35]; rings += [screen(x * q, (y * q + 1) / 2) for q in k]; V, F = sheet(A(rings), wrapv=True); V2, F2 = fan(rings[-1], screen(A([0.]), A([.5]))[0]); g = join('glass', [(V, F), (V2, F2)], 60); f = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    if f[:, 2].sum() > 0: g.F = g.F[:, ::-1]; g.N = -g.N
    out.append(g)
    a, b = screen(A([0., 0.]), A([.0, 1.])) + A([0, 0, .012]); out.append(tube('pal:chrome', [a, (a + b) / 2, b], .0035, 5)); p = a * .32 + b * .68 + A([0, 0, .02]); out.append(block('pal:gloss', (.185, .052, .022), p, rotx(.12), e=5, n=1)); out.append(Piece('pal:chrome', p + A([(-.085, -.02, .0125), (.085, -.02, .0125), (.085, .02, .0125), (-.085, .02, .0125)]) @ np.eye(3), [(0, 1, 2), (0, 2, 3)], np.tile([0, .12, .99], (4, 1))))
    # wipers
    for x0, x1 in ((.285, -.02), (-.075, -.39)):
        t = np.linspace(0, 1, 5); sx = (x0 + (x1 - x0) * t) / .612; g = screen(sx, .02 + .13 * t) + A([0, .008, -.016]); g[0] = on(near([[abs(x0), .89, -.46]]), .02)[0] * [np.sign(x0), 1, 1]
        out += [tube('pal:chrome', g[:4], .0045, 5), turned('pal:chrome', [(.013, -.02), (.012, .006), (.006, .010), (0, .010)], 10, at=g[0], axis=(0, .9, -.4)), sweep('pal:rubber', screen((x0 + (x1 - x0) * np.linspace(.42, 1.28, 6)) / .612, .02 + .13 * np.linspace(.42, 1.28, 6)) + A([0, .005, -.011]), A([(-.003, -.006), (-.003, .006), (.003, .006), (.003, -.006)]))]
    return [orient(p) for p in out]
def sideglass():
    a, b, c, d = A([.640, .872, -.205]), A([.563, 1.090, -.070]), A([.577, 1.092, .020]), A([.672, .846, .032]); L = A(rounded([a, b, c, d], .022, 2)); e = line(np.r_[L, L[:1]], .09)[:-1]
    out = [sweep('pal:chrome', e, A([(-.007, -.006), (-.007, .005), (.007, .005), (.007, -.006)]), up=(1, .35, 0), closed=True), sweep('pal:chrome', [c * .02 + d * .98, d * .02 + c * .98], A([(-.009, -.008), (-.009, .007), (.009, .007), (.009, -.008)]), up=(1, .35, 0))]
    V, F = fan(e); n = unit(np.cross(b - a, d - a)); n = n * np.sign(n[0]); g = Piece('glass', V, F, np.tile(n, (len(V), 1))); out.append(g); return both([orient(p) for p in out])

# ---- along the flank
def flank():
    out = []; uv = fromside([(.248, z) for z in np.linspace(-.629, .612, 11)]); out.append(sweep('pal:chrome', on(uv, .001), A([(-.004, -.011), (.006, -.009), (.009, 0), (.006, .009), (-.004, .011)]) * [-1, 1], scale=lambda q: 1 if .02 < q < .98 else .5, deg=50))
    e = near(spline([(.664, .853, -.175), (.676, .841, .05), (.673, .834, .3), (.661, .828, .53)], 10)); e[:, 1] = NV; out.append(tube('pal:chrome', P(e) + A([.001, .002, 0]), .0055, 5))
    h = on(near(spline([(.755, .673, .362), (.752, .673, .45), (.749, .673, .535)], 7)), 0); o = A([0, .030, .034, .034, .034, .030, .012]); w = [.007, .009, .0095, .0095, .010, .013, .012]; h = h + A([1, .15, 0]) * o[:, None]; out.append(sweep('pal:chrome', h, ring(8), up=(1, 0, 0), scale=lambda q: np.interp(q, np.linspace(0, 1, 7), w) * A([1, .8])))
    b = on(near([[.751, .673, .528]]), .003)[0]; out.append(turned('pal:chrome', [(.019, -.004), (.017, .010), (.012, .016), (0, .018)], 14, at=b, axis=(1, .25, 0)))
    return both([orient(outward(p) if p.mat != 'x' else p) for p in out])
def mirror():
    c = on(near([[.735, .795, -.30]]), 0)[0] * [-1, 1, 1]; h = c + A([-.075, .075, .03]); out = [outward(block('pal:chrome', (.05, .035, .11), c + A([-.012, .006, 0]), e=2.4, n=3)), tube('pal:chrome', [c + A([-.02, .015, 0]), c + A([-.055, .04, .012]), h], .010, 7), turned('pal:chrome', [(0, -.042), (.030, -.036), (.050, -.018), (.056, 0), (.052, .008), (0, .007)], 18, at=h, axis=unit(A([-.12, .04, 1])), deg=40)]
    return [orient(p) for p in out]

# ---- wheels: chrome steel rims with slots round them and a plain bright cap
def wheel():
    R, r = .320, .203; ax = (1, 0, 0); o = (0, 0, 0); n = 26
    out = [turned('pal:rubber', [(r + .01, -.074), (R - .035, -.080), (R - .008, -.064), (R, -.03), (R, .03), (R - .008, .064), (R - .035, .080), (R - .066, .0815), (R - .072, .077), (r + .002, .068)], n, axis=ax, deg=28),
        turned('pal:chrome', [(r - .009, .035), (r - .008, .056), (r + .003, .068), (r + .011, .064)], n, axis=ax, deg=60), turned('pal:chrome', [(.112, .048), (.135, .030), (.160, .021), (.180, .021), (r - .009, .035)], n, axis=ax, deg=50),
        turned('pal:chrome', [(.119, .042), (.121, .054), (.108, .068), (.072, .083), (.036, .0905), (0, .0925)], 24, axis=ax, deg=50)]
    for i in range(16):      # (the slots)
        a = (i + .5) * np.pi / 8; q = [(da, rr) for da, rr in ((-.12, .163), (.12, .163), (.11, .180), (-.11, .180))]; V = A([[np.interp(rr, [.160, .178, .188], [.021, .020, .026]) + .0022, rr * np.sin(a + d), rr * np.cos(a + d)] for d, rr in q]); v, f = V, A([(0, 1, 2), (0, 2, 3)]); out.append(Piece('pal:well', v, f, np.tile([1., 0, 0], (len(v), 1))))
    out.append(turned('pal:well', [(r - .01, -.05), (0, -.05)], 16, axis=ax)); out = [orient(p) for p in out]; res = []
    for z in (-1.05, 1.05):
        x = .663 if z < 0 else .650
        w = both([p.moved(None, (x, .318, z)) for p in out]); res += w
        for p in w: p.wheel = (x, .318, z)      # (the game has one, set down four times: pack.py)
    return res
def under():
    m = 41; a = P(np.c_[np.linspace(0, NU, m), np.zeros(m)]); a[np.abs(np.abs(a[:, 2]) - 1.05) < .44, 0] = np.minimum(a[np.abs(np.abs(a[:, 2]) - 1.05) < .44, 0], .50); b = a * [0, 1, 1] ; V, F = sheet(A([a + A([-.0, .004, 0]), b + A([0, .0, 0])])); p = shaded('pal:plastic', V, F, 60); p = orient(p)
    if p.N[:, 1].sum() > 0: p = Piece(p.mat, p.V, p.F[:, ::-1], -p.N)
    return both([p])
def plates():
    """a plate before the bumper and one on the tail"""
    out = []
    for c, n in ((A([0, .318, -1.826]), A([0, .03, -1])), (A([0, .535, 1.893]), A([0, .22, 1]))):
        n = unit(n); r = unit(np.cross([0, 1, 0], n)); u = np.cross(n, r); q = A([(-1, -1), (1, -1), (1, 1), (-1, 1)]); R = np.stack([r, u, n], 1); V = c + q[:, :1] * r * .235 + q[:, 1:] * u * .0515; out += [Piece('art:plate', V + n * .0045, [(0, 1, 2), (0, 2, 3)], np.tile(n, (4, 1)), (q + 1) / 2), block('pal:gloss', (.474, .107, .008), c, R, e=30, n=1)]
    return [orient(p) for p in out]
def allparts():
    return {'bumpers': bumpers(), 'lamps': lamps(), 'grilles': grilles(), 'handle': handle(), 'frame': frame(), 'sideglass': sideglass(), 'flank': flank(), 'mirror': mirror(), 'wheel': wheel(), 'under': under(), 'plates': plates()}
if __name__ == '__main__':
    d = allparts(); print({k: sum(len(p.F) for p in v) for k, v in d.items()}, 'all', sum(len(p.F) for v in d.values() for p in v)); pickle.dump([p for v in d.values() for p in v], open('parts.pkl', 'wb'))
