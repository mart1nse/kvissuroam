# everything that is bolted to the body: wheels, mirrors, handles, rails, the lip over the rear window, kidneys, plates, wipers, the pipe
from shell import *
from cells import CELL, place

def on(uv, d=0.): return P(uv) + Nrm(uv) * d
def both(ps): return ps + [p.mirrored() for p in ps]
def outward(p, c=None):
    """a closed piece: its normals away from its middle"""
    c = p.V.mean(0) if c is None else A(c); f = np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]])
    if (f * (p.V[p.F].mean(1) - c)).sum() < 0: p.F = p.F[:, ::-1]; p.N = -p.N
    return p
def flat(mat, X, n, uv=None):
    """a flat outline of points, filled"""
    V, F = fan(X); p = orient(Piece(mat, V, F, np.tile(unit(n), (len(V), 1)))); p.uv = uv; return p
def ringsheet(mat, X, T, B, N, sec, deg=50):
    """a strip with a section (across, out) carried round a closed line lying on the body"""
    s = A(sec, float); G = X[:, None] + B[:, None] * s[None, :, :1] + N[:, None] * s[None, :, 1:]; p = grid(mat, G, deg, wrapu=True); n = p.N
    return outward(p, X.mean(0) - N.mean(0) * .2)

def front():
    out = []; X = spline(A(KIDNEY), 34, True); uv = near(X); X, n = P(uv), Nrm(uv); T = unit(np.roll(X, -1, 0) - np.roll(X, 1, 0)); B = np.cross(n, T); B *= np.sign(((X.mean(0) - X) * B).sum(1))[:, None]      # (B looks to its middle)
    n = unit(n * [.6, .6, 1]); out.append(ringsheet('pal:chrome', X, T, B, n, [(.017, -.012), (.016, .006), (.010, .0135), (.002, .012), (-.005, .001), (-.0055, -.012)], 60))
    c = A([0, .702, -2.138]); q = near(c[None]); p = P(q)[0]; k = unit(Nrm(q)[0] * [0, 1, 1]); out2 = disc(p, k)
    # wipers, lying at the foot of the glass
    for x0, x1, y0 in ((.60, .07, 1.026), (.10, -.46, 1.045)):
        t = np.linspace(0, 1, 7); x = x0 + (x1 - x0) * t; g = near(np.c_[np.abs(x), y0 + .020 * t, np.interp(np.abs(x), [0, .3, .45, .6], [-.80, -.775, -.74, -.68])]); X = on(g, .016) * np.c_[np.sign(x), 1 + 0 * x, 1 + 0 * x]
        out2.append(outward(sweep('pal:plastic', X, A([(-.007, -.008), (-.004, .007), (.004, .007), (.007, -.008)]), deg=50)))
    # the plate on its carrier, tilted a touch to the sky
    out2 += plate(A([0, .413, -2.176]), -1, .03)
    return both([orient(p) for p in out]) + out2
def disc(p, k, r=.041):
    R = basis(k); a = np.arange(18) * 2 * np.pi / 18; X = p + k * .006 + (np.c_[np.cos(a), np.sin(a), 0 * a] * r) @ R.T; d = flat('art:roundel', X, k); l, t, s, *_ = CELL['roundel']; m = r * s; q = np.r_[np.c_[np.cos(a), np.sin(a)], [[0, 0]]] * m
    d.uv = np.c_[(l + m + q[:, 0]) / 1024, 1 - (t + m - q[:, 1]) / 512]; e = sheet(np.stack([X, X - k * .012], 1), wrapu=True); return [d, outward(join('pal:chrome', [e], 30))]
def plate(c, way, tilt, w=.52, h=.11):
    n = unit(A([0, tilt, way])); r = A([-way, 0, 0]) * -1 if way > 0 else A([-1., 0, 0]); r = A([1., 0, 0]) if way > 0 else A([-1., 0, 0]); up = unit(np.cross(n, r)); at = lambda a, b, d: c + r * a + up * b + n * d
    X = A([at(a * w / 2, b * h / 2, .0095) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); l, t, s, *_ = CELL['plate']; V = A([l, 512 - t - h * s]); uv = (V + A([(0, 0), (w * s, 0), (w * s, h * s), (0, h * s)])) / A([1024, 512])
    q = Piece('art:plate', X, [(0, 1, 2), (0, 2, 3)], np.tile(n, (4, 1))); q.uv = uv; b = block('pal:plastic', (w + .016, h + .016, .016), c, np.stack([r, up, n], 1), e=14, n=1); return [orient(q), outward(b)]

def handles():
    out = []
    for z0, z1, y0, y1 in ((.030, .272, .831, .842), (.996, 1.238, .873, .887)):
        t = A([0, .06, .2, .45, .7, .9, 1]); g = fromside(np.c_[y0 + (y1 - y0) * t, z0 + (z1 - z0) * t]); h = A([.004, .016, .026, .029, .027, .019, .004]); w = A([.45, .8, 1, 1, 1, .85, .5]); X = P(g) + unit(Nrm(g) * [1, .25, 1]) * h[:, None]
        T, S_, U = frames(X, (1, .1, 0)); sec = A([(-.013, -.004), (-.012, .004), (-.005, .009), (.005, .009), (.012, .004), (.013, -.004), (.006, -.008), (-.006, -.008)]); G = X[:, None] + S_[:, None] * (sec[None, :, :1] * w[:, None, None]) + U[:, None] * (sec[None, :, 1:] * w[:, None, None])
        out.append(outward(join('paint', [sheet(G, wrapv=True), fan(G[0]), fan(G[-1], flip=True)], 60)))
        if z0 < .5: k = P(g)[-2] + A([.028, .002, .004]); out.append(turned('pal:chrome', [(.007, 0), (0, .001)], 8, at=k, axis=(1, .2, 0)))
    return both([orient(p) for p in out])
def rails():
    m = 13; t = np.r_[0, .02, .05, np.linspace(.12, .88, 7), .95, .98, 1]; z = -.13 + 1.83 * t; x = np.interp(z, [-.13, .3, 1.2, 1.7], [.545, .556, .543, .494]); g = near(np.c_[x, np.interp(z, [-.13, .4, 1.2, 1.7], [1.32, 1.385, 1.385, 1.355]), z]); h = np.interp(t, [0, .02, .05, .12, .88, .95, .98, 1], [.002, .012, .024, .030, .030, .024, .012, .002])
    X = P(g) + A([0, 1., 0]) * h[:, None]; sec = A([(-.013, -.012), (-.0135, .002), (-.007, .009), (.007, .009), (.0135, .002), (.013, -.012)]); a = outward(sweep('pal:gloss', X, sec, deg=50))
    low = [P(g) + A([d, .001, 0]) for d in (-.006, .006)]; b = [sheet(np.stack([l, X + A([d, -.008, 0])], 1)) for l, d in zip(low, (-.006, .006))]; return both([a] + [orient(outward(join('pal:plastic', [q], 30))) for q in b])
def fin():
    out = []; S_ = [(-.082, .0, .004), (-.05, .022, .012), (0, .046, .016), (.040, .062, .013), (.064, .066, .008), (.074, .060, .005), (.078, .0, .012)]; G = []; c = P(near(A([[0, 1.41, 1.60]])))[0]
    for z, h, w in S_: p = P(near(A([[0, 1.41, 1.60 + z]])))[0] * [0, 1, 1]; G.append([p + A([a * w * 1.5, -.003, 0]) for a in (-1,)] + [p + A([-w, h * .45, 0]), p + A([-w * .4, h * .93, 0]), p + A([0, h, 0]), p + A([w * .4, h * .93, 0]), p + A([w, h * .45, 0]), p + A([w * 1.5, -.003, 0])])
    return [outward(grid('paint', A(G), 65))]
def tail():
    out = []
    # the lip over the rear window: the roof drawn out past the glass, black under it with the third lamp
    x = A([0, .08, .16, .24, .32, .39, .45, .50, .535, .556]); yt = np.interp(x, [0, .174, .232, .399, .529, .559], [1.350, 1.349, 1.345, 1.337, 1.326, 1.316]); zt = np.interp(x, [0, .174, .232, .399, .50, .559], [2.016, 2.011, 2.006, 1.972, 1.915, 1.842]); run = np.interp(x, [0, .3, .45, .556], [.20, .19, .15, .04])
    s = lambda f, d: on(near(np.c_[x, yt + .012 + .02 * f, zt - .03 - run * f]), d); rows = [s(1, -.001), s(.8, .003), s(.5, .007), s(.2, .010)]; tip = np.c_[x, yt, zt]; low = tip - A([0, .016, .004]); root = on(near(np.c_[x, yt - .075, zt + .02]), .001)
    for k in (*rows, tip, low, root): k[:, 0] = x * (1 if k is not root else .995)
    p = grid('paint', np.stack([*rows, tip, low], 1), 40); p.N *= np.sign(p.N[:, 1].sum()); q = grid('pal:gloss', np.stack([low, root], 1), 40); q.N *= np.sign(q.N[:, 2].sum() - q.N[:, 1].sum()); out += [orient(p), orient(q)]
    out.append(flat('paint', A([r[-1] for r in (*rows, tip, low, root)]), (1, .1, .3)))
    m = A([0, .06, .115, .15]); d = np.stack([np.interp(m, x, low[:, k]) for k in range(3)], 1); r = np.stack([np.interp(m, x, root[:, k]) for k in range(3)], 1); g = np.stack([d * (1 - f) + r * f + A([0, -.003, .004]) for f in (.05, .42)], 1); l = grid('chmsl', g, 40); l.N = l.N * np.sign(l.N[:, 2].sum()); out.append(orient(l))
    one = both(out)
    g = near(A([[0, 1.075, 2.20], [.10, 1.083, 2.19], [.20, 1.080, 2.185], [.28, 1.072, 2.18], [.33, 1.068, 2.17]])); X = on(g, .020) * [-1, 1, 1]; one += [outward(sweep('pal:plastic', X, A([(-.009, -.010), (-.006, .008), (.006, .008), (.009, -.010)]), scale=lambda q: 1.15 - .5 * q, deg=50)), turned('pal:plastic', [(.026, -.02), (.024, .012), (.014, .022), (0, .024)], 12, at=on(near(A([[0, 1.075, 2.20]])))[0] * [0, 1, 1], axis=(0, .5, 1))]
    q = near(A([[0, .942, 2.383]])); one += disc(P(q)[0] * [0, 1, 1], unit(Nrm(q)[0] * [0, 1, 1])); one += plate(A([0, .806, 2.366]), 1, .06)
    # its type, on the right of the tail
    w, h = .165, .036; x0, y0 = .365, .925; U = np.linspace(0, 1, 5); g = near(A([[x0 + w * u, y0 + h * v, 2.32] for u in U for v in (0, 1)])); X = on(g, .003); X[:, 0] = A([x0 + w * u for u in U for v in (0, 1)]); l, t, s, *_ = CELL['badge']; V, F = sheet(X.reshape(5, 2, 3)); b = Piece('art:badge', V, F, Nrm(g)); b.uv = A([((l + w * s * u) / 1024, 1 - (t + h * s * (1 - v)) / 512) for u in U for v in (0, 1)]); one.append(orient(b))
    pipe = A([-.485, .262, 2.385]); ax = unit(A([0, -.06, 1])); one += [turned('pal:steel', [(.036, -.24), (.043, -.10), (.044, .0), (.041, .003), (.039, -.002), (.038, -.05)], 18, at=pipe, axis=ax, deg=50), turned('pal:well', [(.0385, -.045), (0, -.05)], 14, at=pipe, axis=ax)]
    return one
def mirror():
    c = A([.918, 1.022, -.405]); b = block('paint', (.212, .148, .150), e=2.9, n=3, deg=70); V = b.V.copy(); x = (V[:, 0] + .106) / .212; V[:, 1] *= .80 + .20 * np.clip(x * 1.6, 0, 1); V[:, 1] += .006 * x; V[:, 2] = np.where(V[:, 2] > 0, V[:, 2] * .35, V[:, 2] * (1 - .35 * x)) + .045 * (x - .3); b = shaded('paint', V + c, b.F, 70)
    m = b.V[b.F].mean(1)[:, 1] < c[1] - .045; k = b.V[b.F].mean(1)[:, 2] > c[2] + .05 * 0 + .012 + .045 * ((b.V[b.F].mean(1)[:, 0] - c[0] + .106) / .212 - .3); out = [outward(p, c) for p in (Piece('paint', b.V, b.F[~m & ~k], b.N), Piece('pal:plastic', b.V, b.F[m | k], b.N))]
    f = lambda a, h: c + A([a * .088, h * .052 + .002, .032 + .045 * (a * .42 + .2)]); t = np.arange(16) * 2 * np.pi / 16; e = lambda q: np.sign(q) * np.abs(q) ** .6; out.append(flat('pal:chrome', A([f(e(np.cos(q)), e(np.sin(q))) for q in t]), (-.2, 0, 1)))
    s = np.linspace(0, 1, 6); q = A([(c[0] - .02 + .122 * a, c[1] - .040, c[2] - .078 + .02 * a + .075 * max(0, a - .72) / .28) for a in s]); out.append(outward(sweep('pal:lens', q, A([(-.0055, -.004), (-.004, .004), (.004, .004), (.0055, -.004)]), deg=50), c))
    foot = [A([.842, .938, -.475]), A([.866, .955, -.455]), A([.895, .972, -.425])]; out.append(outward(sweep('pal:plastic', foot, A([(-.045, -.012), (-.04, .012), (.04, .012), (.045, -.012)]), up=(0, 1, 0), scale=lambda q: 1.1 - .2 * q)))
    return both([orient(p) for p in out])

def wheel():
    """seventeen inches, five spokes each split in two, on a 225/50 tyre"""
    R, r, n = .328, .2165, 26; ax = (1, 0, 0)
    out = [turned('pal:rubber', [(r - .002, -.104), (R - .034, -.1125), (R - .008, -.094), (R, -.05), (R, .05), (R - .008, .094), (R - .034, .1125), (r + .025, .1125), (r + .003, .104)], n, axis=ax, deg=34),
        turned('pal:alloy', [(r + .004, .104), (r - .002, .108), (r - .008, .102), (r - .020, -.02)], n, axis=ax, deg=40), turned('pal:well', [(r - .020, -.02), (.0, -.03)], 14, axis=ax), turned('pal:disc', [(.150, .010), (.150, .022), (.080, .022)], 20, axis=ax, deg=30)]
    q = A([0, .25, .6, 1]); rr = .036 + (r - .010 - .036) * q; w = np.interp(q, [0, .25, .6, 1], [.030, .0305, .040, .060]); top = np.interp(q, [0, .2, .5, .8, 1], [.070, .073, .074, .079, .088]); dip = np.interp(q, [0, .15, .4, 1], [0, .004, .013, .020])
    for i in range(5):
        a = i * 2 * np.pi / 5; G = []
        for k in range(4): G.append([(top[k] - d, rr[k], s * w[k]) for s, d in ((-1, .032), (-.94, .001), (-.32, 0), (-.10, dip[k]), (.10, dip[k]), (.32, 0), (.94, .001), (1, .032))])
        p = grid('pal:alloy', A(G), 34); p = p.moved(rotx(a)); f = np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]])
        if f[:, 0].sum() < 0: p.F = p.F[:, ::-1]; p.N = -p.N
        out.append(p)
        b = turned('pal:well', [(.0085, .0), (0, -.001)], 5, at=rotx(a + np.pi / 5) @ A([.066, .056, 0]), axis=ax); out.append(b)
    out += [turned('pal:alloy', [(.082, .030), (.072, .058), (.058, .066), (.033, .069), (.031, .078)], 14, axis=ax, deg=40), turned('pal:gloss', [(.031, .078), (0, .082)], 14, axis=ax, deg=60)]
    cal = block('pal:gunmetal', (.050, .125, .062), (.004, .0, .128), e=8, n=1); res = []; out = [orient(p) for p in out]
    for z in (-1.405, 1.405):
        w = both([p.moved(None, (.78, R, z)) for p in out]); res += w
        for p in w: p.wheel = (.78, R, z)
        c = both([cal.moved(rotx(0 if z < 0 else np.pi), (.78, R, z))]); res += c
        for p in c: p.wheel = (.78, R, z); p.fixed = True
    return res
def under():
    """the floor, dark, so that nobody looks into the body from beside it"""
    m = 45; a = P(np.c_[np.linspace(0, NU, m), np.zeros(m)]); k = np.minimum(np.abs(a[:, 2] + 1.402), np.abs(a[:, 2] - 1.396)) < .40; a[k, 0] = np.minimum(a[k, 0], .52); p = orient(shaded('pal:well', *sheet(np.stack([a + A([0, .004, 0]), a * [0, 1, 1] + A([0, .004, 0])], 1)), 60))
    if p.N[:, 1].sum() > 0: p.F = p.F[:, ::-1]; p.N = -p.N
    return both([p])
def parts(): return front() + handles() + rails() + fin() + tail() + mirror() + wheel() + under()
if __name__ == '__main__':
    b = parts(); print('parts', sum(len(p.F) for p in b), 'a wheel', sum(len(p.F) for p in b if hasattr(p, 'wheel')) // 4, [(f.__name__, sum(len(p.F) for p in f())) for f in (front, handles, rails, fin, tail, mirror, under)]); pickle.dump(b, open('parts.pkl', 'wb'))
