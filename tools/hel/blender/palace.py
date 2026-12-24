"""A palace's street fronts, as Helsinki's Empire centre and the stone houses after it have them (for the landmark recipes of this folder).

A front is a row of stretches, each its own metres before the wall, its own windows and pillars; its storeys are a list from the ground up. The map's own
wall behind it is left out of the drawing up to the eaves (`S.off`, src/world/hel/marks.js), its roof and its other sides stay the house's recipe.
"""
import math

from fronts import arc
from hel import GRANITE, IRON, M, STONE, WHITE, dim

ROUND = dict(head='round')


def storey(y, sill, head, w=1.3, **o):
    """One storey: its floor line y, its windows from sill to head, w wide. arch: round heads; hood, case, panes; stone: courses of cut stone in the wall's own
    colour; string: the moulding at its foot, (height, how far out); apron: a band under its sills; field: the wall from y to y in another colour,
    [(y0, y1, colour)..] (the brick between a row of arches)."""
    return dict(dict(y=y, sill=sill, head=head, w=w, arch=False, hood=None, case=0.16, panes=(2, 3), stone=False, string=(0.28, 0.16), apron=False, depth=0.26, rise=None, cp=0.06, field=()), **o)


def palace(S, k, f, a, b, base, eave, col, secs, floors, trim=WHITE, gran=GRANITE, seed=1, pr=0.3, ent=1.9, out=0.7, frame=0xf1eee6, blocks=True, foot=None, bare=True, roofed=0x4b4f55, quoins=False, grain='plaster', sill=None, pipes=(), door=0x6b4a3a):
    """The front from a to b (map x, z; a on the left of who looks at it). base: where the granite foot ends and the wall begins; eave: the cornice's top.
    secs: [(s0, s1, p, n, {..})]: from s0 to s1 m, p m before the wall, n windows a storey; its own: m (bare wall at its ends), pil (order of the flat pillars
    between its windows from the first floor up) and at ('ends': only its corners, two each), doors {window: ('arc'|None, width, height)}, up (its
    top over the eaves: an attic), skip {storey: windows left out}, hood {storey: kind}, col; lo, hi: only its storeys from lo, below hi (a ground floor that
    stands out under a portico, and the wall behind the columns); base: its own foot; cellar: (y0, y1, w) small windows under the ground floor."""
    T = S.turn(k, S.o, 0, f); L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1], d[0]); sill = trim if sill is None else sill
    at = lambda s, e=0.0: (a[0] + d[0] * s + n[0] * e, a[1] + d[1] * s + n[1] * e); foot = foot or (lambda x, z: M.ground(x, z)); fr = []
    for j, (s0, s1, p, m, *o) in enumerate(secs):
        o = o[0] if o else {}; yg = lambda s, s0=s0, p=p: foot(*at(s0 + s, p + pr + 0.7)); W = s1 - s0; low = min(yg(W * i / 6) for i in range(7)); up = o.get('up', 0); c = o.get('col', col); mg = o.get('m', 0.0); bas = o.get('base', base); lo, hi = o.get('lo', 0), o.get('hi'); top = floors[hi]['y'] if hi else eave + up; full = not hi; low = low if not lo else floors[lo]['y'] + 0.45
        yg = yg if not lo else (lambda s, low=low: low)
        F = T.front(S.uv(at(s0)), S.uv(at(s1)), top - 0.05, low - (0.7 if not lo else 0.5), c, part=grain, proud=pr + p, yg=yg, foot=0.9, seed=seed * 31 + j); F.at = at; fr.append(F)
        if not lo: F.zone(low - 1, bas, gran, 'ashlar'); F.mould(0, W, bas - 0.02, [(0.0, -0.14), (0.09, -0.1), (0.09, 0.02), (0.0, 0.1)], dim(gran, 1.05), 'stone')
        Fs = T.small().front(S.uv(at(s0)), S.uv(at(s1)), top, low, c, proud=pr + p)
        bay = (W - 2 * mg) / max(1, m); X = [mg + bay * (i + 0.5) for i in range(m)]; X = o.get('at_s', X)
        for q, fl in enumerate(floors):
            if q < lo or hi and q >= hi: continue
            y1 = floors[q + 1]['y'] if q + 1 < len(floors) else eave - ent
            if fl['stone']: F.zone(bas if q == 0 else fl['y'], y1, c if fl['stone'] is True else fl['stone'], 'ashlar')
            for z0, z1, zc in fl['field']: F.zone(z0, z1, zc)
            if q > lo and fl['string']: h, e = fl['string']; F.mould(0, W, fl['y'] - h, [(0.0, 0), (e * 0.35, 0.02), (e * 0.45, h * 0.45), (e, h * 0.6), (e, h * 0.86), (0.0, h)], trim)
            if fl['apron']: F.box('plaster', 0, W, 0, 0.03, fl['sill'] - 0.42, fl['sill'] - 0.06, trim if fl['apron'] is True else fl['apron'], 'b')
            for i, s in enumerate(X):
                if i in o.get('skip', {}).get(q, ()): continue
                D = o.get('doors', {}).get(i) if q == 0 else None; w = o.get('w', {}).get(q, fl['w']); hood = o.get('hood', {}).get(q, fl['hood']); arch = o.get('arch', {}).get(q, fl['arch'])
                if D:
                    head, dw, y = D[:3]; yb = max(bas if len(D) < 4 else D[3], yg(s) + 0.02); F.door(s, dw, yb, y, head='round' if head else None, rise=dw / 2 if head else 0, col=door, light=0.34 if head else 0.24, depth=0.4, case=0.2, cc=trim, cp=0.08, kind='panel')
                else:
                    F.win(s, w, fl['sill'], fl['head'], panes=fl['panes'], head='round' if arch else None, rise=(fl['rise'] or w / 2) if arch else 0, frame=frame, depth=fl['depth'], case=fl['case'], cc=trim, cp=fl['cp'], sill=sill, trans=0.66 if fl['panes'][1] == 3 and not arch else None, hood=hood if hood != 'fan' else None, bar=0.035)
                    if hood == 'fan': fan(F, s, w, fl['head'], fl['case'], trim)
        if o.get('cellar'):
            for s in X:
                if yg(s) + 0.15 < o['cellar'][0]: F.win(s, o['cellar'][2], o['cellar'][0], o['cellar'][1], panes=(2, 1), frame=frame, depth=0.3, sill=None, curtain=False, lit=False)
        y0 = floors[1]['y'] if len(floors) > 1 else base
        if o.get('pil'):
            r = o.get('pw', 0.8); ps = [mg + bay * i for i in range(m + 1)]; ps = [min(max(q, r / 2 + 0.12), W - r / 2 - 0.12) for q in ps]
            for s in o.get('pil_s', ps): pillar(F, Fs, s, r, y0 + 0.04, eave - ent, trim, o['pil'])
        if quoins or o.get('quoins'):
            for s, g in ((0, 1), (W, -1)): F.quoins(s, g, base, floors[1]['y'] - 0.3 if len(floors) > 1 else eave - ent, c, 0.6, 0.42, 0.04)
        if not full:                                                                # (a balcony's floor on it)
            h = 0.5; F.mould(0, W, top - h, [(0.0, 0), (0.06, 0.04), (0.1, h * 0.5), (0.34, h * 0.62), (0.34, h), (0.0, h)], trim); F.done(ends='lr', cap=True); continue
        # the great cornice: a flat band, the frieze, blocks, the top; over an attic it goes on as a parapet
        F.mould(0, W, eave - ent, [(0.0, 0), (0.05, 0), (0.05, ent * 0.16), (0.09, ent * 0.18), (0.09, ent * 0.24), (0.02, ent * 0.3)], trim); F.zone(eave - ent, eave, dim(trim, 0.98), 'plaster')
        F.mould(0, W, eave, [(0.0, -ent * 0.38), (0.1, -ent * 0.34), (0.14, -ent * 0.24), (out * 0.8, -ent * 0.2), (out * 0.82, -ent * 0.1), (out, -ent * 0.03), (out, 0.0), (-0.1, 0.12)], trim)
        if blocks: Fs.dentils(0.05, W - 0.05, eave - ent * 0.3, trim, ent * 0.09, 0.2, 0.26, out * 0.55)
        if up: F.mould(0, W, top, [(0.0, -0.36), (0.1, -0.3), (0.16, -0.12), (0.16, 0.0), (-0.1, 0.05)], trim)
        F.done(ends='lr', cap=bool(up))
        k.face('metal', [(*S.uv(at(s0, pr + p + out)), eave + 0.02), (*S.uv(at(s1, pr + p + out)), eave + 0.02), (*S.uv(at(s1, -0.7)), eave + 0.32), (*S.uv(at(s0, -0.7)), eave + 0.32)], roofed, (0, 0, 1)) if not up else k.box('plaster', *BB(S, at, s0, s1, -0.8, pr + p), eave - 0.1, top - 0.05, dim(c, 0.97)) if abs(d[0]) > 0.999 or abs(d[1]) > 0.999 else None
    for s in pipes:
        F = next(F for F, q in zip(fr, secs) if q[0] <= s <= q[1]); s0 = next(q[0] for q in secs if q[0] <= s <= q[1]); F.pipe(s - s0, F.yg(s - s0) + 0.1, eave - 0.5, 0x5f6468)
    q = [at(s, e) for s in (0, L) for e in (-1.5, 2.0)]; S.bare(min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q))
    if bare: S.off(at(0), at(L), eave + (0.3 if bare is True else bare))
    T.fronts = fr; return T, at, n


def fan(F, s, w, y, case, col, p=0.12):
    """A blind half round over a flat window's head, on a small moulding: an Empire window's crown."""
    e = w / 2 + case + 0.12; F.mould(s - e, s + e, y + case, [(0.0, 0), (p * 0.6, 0.03), (p, 0.12), (p, 0.2), (0.0, 0.24)], col); r = w / 2 + 0.05; yb = y + case + 0.22
    F.casing(dict(s=s, w=2 * r, s0=s - r, s1=s + r, y0=yb, sp=yb, y1=yb + r, arc=[(s + a, yb + b) for a, b in arc(2 * r, r, 'round')]), 0.26, col, p)
    q = [(s + a * 0.55, yb + 0.12 + b * 0.5) for a, b in arc(2 * r, r, 'round')]
    for u, v in zip(q, q[1:]): F.quad('plaster', [(s, 0.045, yb + 0.12), (u[0], 0.03, u[1]), (v[0], 0.03, v[1])], dim(col, 0.92), F.dirs()[0])


def BB(S, at, s0, s1, e0, e1):
    P = [S.uv(at(s, e)) for s in (s0, s1) for e in (e0, e1)]; return min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)


def pillar(F, Fs, s, w, y0, y1, col, order='corinthian', p=0.16):
    """A flat pillar on a wall: foot, shaft, capital."""
    c = w * {'corinthian': 1.25, 'ionic': 0.62, 'doric': 0.42}[order]; h = w * 0.5
    F.box('plaster', s - w / 2 - 0.07, s + w / 2 + 0.07, 0, p + 0.07, y0, y0 + h, col, 'b'); F.box('plaster', s - w / 2, s + w / 2, 0, p, y0 + h, y1 - c, col, 'bt')
    prof = {'corinthian': [(p, 0), (p + 0.05, 0.02), (p + 0.05, 0.08), (p + 0.02, 0.1), (p + 0.05, 0.45 * c), (p + 0.18, 0.84 * c), (p + 0.2, 0.86 * c), (p + 0.2, c)], 'ionic': [(p, 0), (p + 0.05, 0.03), (p + 0.05, 0.1), (p + 0.16, 0.45 * c), (p + 0.16, c)], 'doric': [(p, 0), (p + 0.03, 0.02), (p + 0.03, 0.1), (p + 0.12, 0.6 * c), (p + 0.14, 0.62 * c), (p + 0.14, c)]}[order]
    F.mould(s - w / 2 - 0.03, s + w / 2 + 0.03, y1 - c, prof, col)
    if order == 'corinthian':
        for r in range(2):
            for i in range(3 - r): x = s + w * (i - (2 - r) / 2) * 0.33; Fs.box('plaster', x - w * 0.11, x + w * 0.11, p, p + 0.1 + 0.04 * r, y1 - c * (0.9 - 0.32 * r), y1 - c * (0.5 - 0.3 * r), dim(col, 0.94), 'b')
    elif order == 'ionic':
        for g in (-1, 1): Fs.box('plaster', s + g * w * 0.5 - w * 0.17, s + g * w * 0.5 + w * 0.17, p, p + 0.17, y1 - c * 0.72, y1 - c * 0.2, dim(col, 0.96), '')


def portico(S, k, f, at, n, s0, s1, e0, e1, y0, y1, count, r, order='corinthian', gable=3.2, ent=1.9, col=WHITE, field=None, out=0.7, roof=0x4b4f55, inset=0.9, back=6.0, rail=True, blocks=True):
    """Columns before a front, count of them from s0 to s1 along it, their beam and gable; e0: the wall's face, e1: the columns' floor's edge, both m before the map's wall."""
    m = (s0 + s1) / 2; deg = math.degrees(math.atan2(-n[0], n[1])); t = S.turn(k, at(m, 0), deg, f); h = (s1 - s0) / 2                  # (u along the front as at's s, +v out)
    X = [-h + inset + (2 * h - 2 * inset) * i / (count - 1) for i in range(count)]; v = e1 - inset
    for u in X: t.column(u, v, y0, y1, r, col, order, 14)
    P = [(-h, e0 - 0.1), (-h, e1), (h, e1), (h, e0 - 0.1)]
    t.entablature(P, y1, y1 + ent, col, p=out, closed=False, blocks=blocks)
    t.face('plaster', [(-h, e0, y1), (h, e0, y1), (h, e1, y1), (-h, e1, y1)], dim(col, 0.9), (0, 0, -1))
    if gable: t.gable(-h, h, e1, y1 + ent, y1 + ent + gable, col, p=out, t=0.5, back=0.3, field=field, roof=roof, blocks=blocks)
    top = y1 + ent + (gable or 0)
    for g in (-1, 1):
        t.face('metal', [(0, -back, top + 0.42), (0, e1 + 0.2, top + 0.42), (g * (h + out), e1 + 0.2, y1 + ent + 0.3), (g * (h + out), -back, y1 + ent + 0.3)], roof, (g * (gable or 0.1), 0, h))
        t.face('plaster', [(g * h, -back, y1 + ent - 0.4), (g * h, e1, y1 + ent - 0.4), (g * h, e1, y1 + ent + 0.32), (g * h, -back, y1 + ent + 0.32)], col, (g, 0, 0))
    if rail:                                                                      # (a balcony's iron between the columns)
        q = t.small()
        for a, b in zip(X, X[1:]):
            for y in (0.12, 0.95): q.bar('metal', (a + r, v, y0 + y), (b - r, v, y0 + y), 0.05, 0.05, IRON)
            c = max(2, round((b - a - 2 * r) / 0.16))
            for i in range(1, c): u = a + r + (b - a - 2 * r) * i / c; q.bar('metal', (u, v, y0 + 0.12), (u, v, y0 + 0.95), 0.022, 0.022, IRON, 'be')
    return t
