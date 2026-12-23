"""The fronts of Tartu's new houses, for tools/tartu/houses.py (23 Dec 2026, Martin, of Kvissentali: "the architecture for
instance in kvissentali, tartu is more funk style. can you check perhaps detailplaneerings ofr tartu areas and let that guide
the architecture?"). The plans (plans.txt) ask for contemporary houses there: light plaster, a second material, flat or
one-slope roofs. Such a front has no even row of windows, so each wall gets its own list of plates, the figures a wall of
src/world/tartu/houses.js draws over itself: windows, glass doors, stair slits, panels of the second material, a garage door,
the front door.

Where the Land Board's slanted air photographs show a wall (slant.py -> slant.json.gz) its plates are the real openings;
elsewhere they are composed here by a few rules, in the house's own manner: its windows ribbons, squares or tall ones, big
glass to the sun, few and small ones to the street, a slit by the stairs, panels between the windows.

A plate: u0, u1 along the wall from its left end as seen from outside, y0, y1 over the floor (m), a code:"""

import math

WINDOW, GLASS, PANEL, GARAGE, DOOR, SLIT = range(6)
FRAMED, CANOPY, RAIL, SCREEN = 16, 32, 64, 128  # flags: a box of a frame round it, a slab over the door, a railing before it, slats before it


def clean(p, top, foot):
    """A plate kept under the wall's own top line and over its foot; None where nothing is left of it."""
    u0, u1, y0, y1, c = p
    high = y1 - y0
    y1 = min(y1, min(top(u0), top((u0 + u1) / 2), top(u1)) - (0.1 if c & 15 == PANEL else 0.22))
    y0 = max(y0, foot)
    return (u0, u1, y0, y1, c) if y1 - y0 > (0.4 if c & 15 == PANEL else max(0.4, high * 0.65)) and u1 - u0 > 0.3 else None


def off(a, b, gap=0.12):
    return a[1] + gap <= b[0] or b[1] + gap <= a[0] or a[3] + gap <= b[2] or b[3] + gap <= a[2]


def from_photo(seen, w, y0, sh, nf, street, garage):
    """What the air photograph shows of a wall, put in order: heads of one storey at one height, sizes in tens of centimetres,
    what reaches the ground a door, a glass door or a garage's, what runs through two storeys a slit or panels."""
    out, L = [], w['L']
    ops = [[a, b, lo - y0, hi - y0] for a, b, lo, hi in seen['ops']]
    for j in range(nf + 1):
        rows = [o for o in ops if j * sh + 1.5 <= o[3] < (j + 1) * sh + 1.5 and o[3] - o[2] < sh]
        heads = [o[3] for o in rows]
        for o, y in zip(rows, heads):  # (heads within a hand's width of each other are one line)
            near = [q for q in heads if abs(q - y) < 0.28]
            o[3] = sum(near) / len(near)
    for a, b, lo, hi in ops:
        a, b = max(0.15, round(a, 1)), min(L - 0.15, round(b, 1))
        wide, high = b - a, hi - lo
        if wide < 0.4 or high < 0.4:
            continue
        if lo < 0.45:
            if 2.2 <= wide <= 6 and 1.8 < hi < 2.9 and street and not garage[0] and nf == 1:
                out.append((a, b, 0, min(hi, 2.4), GARAGE))
                garage[0] = True
            elif hi > sh + 1.1:
                if wide > 1.7:
                    out.append((a, b, -0.3, hi, PANEL))
                    m = min(wide - 0.7, 2.6) / 2
                    for j in range(int((hi + 0.4) / sh)):
                        out.append(((a + b) / 2 - m, (a + b) / 2 + m, j * sh + (0.05 if j == 0 else 0.7), j * sh + 2.3, GLASS if j == 0 else WINDOW))
                else:
                    out.append((a, b, 0.05, hi, SLIT))
            elif hi > 1.6:
                out.append((a, b, 0.05, min(max(hi, 2.05), sh - 0.25), GLASS))
            elif high > 0.5:
                out.append((a, b, max(lo, 0.3), hi, WINDOW))
        elif high > sh * 0.98:
            if wide > 1.7:
                out.append((a, b, lo, hi, PANEL))
                m = min(wide - 0.6, 2.4) / 2
                for j in range(1, nf + 1):
                    if lo < j * sh + 0.8 and hi > j * sh + 1.9:
                        out.append(((a + b) / 2 - m, (a + b) / 2 + m, j * sh + 0.8, j * sh + 2.2, WINDOW))
            else:
                out.append((a, b, lo, hi, SLIT))
        else:
            j = round(lo / sh)
            out.append((a, b, lo, hi, GLASS if j > 0 and abs(lo - j * sh) < 0.3 and high > 1.7 else WINDOW))
    kept = []
    for p in sorted(out, key=lambda p: -(p[1] - p[0]) * (p[3] - p[2])):
        if p[4] == PANEL or all(q[4] == PANEL or off(p, q, 0.08) for q in kept):
            kept.append(p)
    return [(a, b, lo - y0, hi - y0, PANEL) for a, b, lo, hi in seen['pan'] if (b - a) * (hi - lo) > 1.5] + kept


def storeys_alike(v, L, nf, sh):
    """A block of flats read off a photograph: its bays go through all storeys, so a window seen on some of them is on every
    one (behind a tree, in a shade, it was not read). None where too little was read to go by."""
    wins = [p for p in v if p[4] & 15 in (WINDOW, GLASS) and p[3] - p[2] < sh]
    bays = []
    for p in sorted(wins, key=lambda p: p[0] + p[1]):
        if bays and abs(sum(q[0] + q[1] for q in bays[-1]) / len(bays[-1]) - p[0] - p[1]) < 1.6:
            bays[-1].append(p)
        else:
            bays.append([p])
    med = lambda l: sorted(l)[len(l) // 2]
    out = [p for p in v if p[4] & 15 not in (WINDOW, GLASS)]
    end = 0
    for b in bays:
        if len(b) < max(2, nf * 0.4):
            continue
        a, e, lo, hi = med([p[0] for p in b]), med([p[1] for p in b]), med([p[2] % sh for p in b]), med([(p[3] - 0.7) % sh + 0.7 for p in b])
        if a < end + 0.15 or hi - lo < 0.5:
            continue
        end = e
        for j in range(nf):
            here = [p for p in b if j * sh <= (p[2] + p[3]) / 2 < (j + 1) * sh]
            p = (a, e, j * sh + lo, j * sh + hi, GLASS if lo < 0.3 else WINDOW) if not here or abs(here[0][1] - here[0][0] - e + a) < 0.6 else here[0]
            if all(q[4] & 15 == PANEL or off(p, q, 0.08) for q in out):
                out.append(p)
    area = sum((p[1] - p[0]) * (p[3] - p[2]) for p in out if p[4] & 15 != PANEL)
    return out if area > 0.13 * L * nf * sh else None


def compose(h, walls, sh, r, seen, flats, pitched):
    """The plates of all of a house's walls. walls: [dict(w, nf, front, sun (1 it looks at the sun, -1 away), top(u), foot, gable, low
    (a wing under the main roof), main (the wall of the front door), odd)]; seen: {wall's number: its photograph}."""
    manner = 'ribbon' if r('manner') < 0.36 else 'square' if r('manner') < 0.68 else 'tall'
    trick = r('panels')
    trick = 'link' if trick < 0.34 else 'storey' if trick < 0.5 else 'section' if trick < 0.68 else 'wing' if trick < 0.82 else 'none'
    if h.get('reg') and len(finishes(h['reg'][3])) == 1 and trick != 'link' and r('one') < 0.55:  # (the register knows of one stuff only)
        trick = 'none'
    frames = r('frames') < 0.3
    garage = [False]
    out = {}
    for i, q in enumerate(walls):  # (what the photographs say first: whether there is a garage)
        if i in seen:
            out[i] = from_photo(seen[i], q['w'], q['y0'], sh, q['nf'], q['front'], garage)
            if q['nf'] > 2 and q['w']['L'] > 7:
                v = storeys_alike(out[i], q['w']['L'], q['nf'], sh)
                if v is not None:
                    out[i] = v
                elif q['w']['L'] > 13:  # (a long side of flats has windows, read or not)
                    out.pop(i)
    for i, q in enumerate(walls):
        if i not in out:
            out[i] = (row_of_flats if flats else front)(q, sh, r, manner, trick, frames, garage, pitched)
    # ---- a way in
    main = next((i for i, q in enumerate(walls) if q['main']), None)
    if main is not None and not any(p[4] & 15 == DOOR for v in out.values() for p in v):
        q, L = walls[main], walls[main]['w']['L']
        have = sorted([p for p in out[main] if p[4] & 15 == GLASS and p[1] - p[0] < 1.5 and p[2] < 0.3], key=lambda p: p[1] - p[0])
        if have and main in seen:
            out[main] = [p if p is not have[0] else (p[0], p[1], 0, 2.15, DOOR | CANOPY) for p in out[main]]
        else:
            lows = [p for p in out[main] if p[2] < 2.4 and p[4] & 15 != PANEL]
            spots = [0.8 + (L - 2.4) * ((k * 0.382 + r('door')) % 1) for k in range(24)] if L > 2.6 else []
            u = next((u for u in spots if all(off((u, u + 1.1, 0, 2.2), p, 0.3) for p in lows)), None)
            if u is None and lows and L > 2.6:  # (no room: the smallest of what is there makes way)
                p = min(lows, key=lambda p: (p[1] - p[0]) * (p[3] - p[2]))
                out[main].remove(p)
                u = max(0.3, min(L - 1.4, (p[0] + p[1]) / 2 - 0.55))
            if u is not None:
                out[main].append((u, u + 1.1, 0, 2.15, DOOR | CANOPY))
                if trick in ('section', 'link') and main not in seen and not flats and L > 6:
                    a, b = max(0, u - 0.9), min(L, u + 2.3)
                    out[main].insert(0, (a, b, -0.4, sh * q['nf'] + 0.5 if trick == 'section' else sh - 0.15, PANEL))
    res = {}
    for i, q in enumerate(walls):
        v = [clean(p, q['top'], q['foot']) for p in out[i]]
        v = [p for p in v if p]
        res[i] = sorted(v, key=lambda p: p[4] & 15 != PANEL)
    return res


def front(q, sh, r, manner, trick, frames, garage, pitched):
    """One wall of a private house."""
    w, nf, L = q['w'], q['nf'], q['w']['L']
    k = lambda *a: r(round(w['x']), round(w['z']), *a)
    P = []
    if q['party'] or L < 1.9 or q['top'](L / 2) - q['foot'] < 1.7:
        return P
    if nf == 1 and q['front'] and not garage[0] and 3.2 < L < 13 and (q['low'] or L < 7.5) and k('gar') < 0.75:
        gw = 2.5 if L < 6.2 or k('gw') < 0.5 else 5.0
        a = (L - gw) / 2 if L < gw + 2.4 else 0.6 + (L - gw - 1.2) * (k('gs') > 0.5)
        garage[0] = True
        P.append((a, a + gw, 0, 2.2, GARAGE))
        if L - gw > 3.4:
            b = a + gw + 0.7 if a < L / 2 - gw / 2 else 0.7
            P.append((b, b + 0.9, 1.4, 2.2, WINDOW))
        return [(0, L, -0.4, sh + 1, PANEL)] + P if trick == 'wing' and q['low'] else P
    if q['low'] and nf == 1 and trick == 'wing':
        P.append((0, L, -0.4, sh + 1, PANEL))
    sun = q['sun']
    pitch = {'ribbon': 5.2, 'square': 3.5, 'tall': 2.9}[manner]
    n = max(1, int((L - 1.0) / pitch + 0.5))
    cw = (L - 1.0) / n
    rows = {}
    for j in range(nf):
        base, got = j * sh, []
        if base + 1.2 > q['top'](L / 2) or base + 2 < q['foot']:
            continue
        for c in range(n):
            mid = 0.5 + (c + 0.5) * cw
            x = k('w', c, j if k('same', c) < 0.45 else 9)
            if x < (0.42 if sun < 0 else 0.22 if sun < 1 else 0.06):
                continue
            head = 2.3
            if j == 0 and sun > 0 and k('big', c) < 0.55 and cw > 2.7:
                ww, lo, code = min(cw - 0.7, 2.6 + k('bw', c) * 1.2), 0.05, GLASS
            elif manner == 'ribbon' and (sun < 1 or j > 0):
                ww, lo, code = min(cw - 0.7, 2.2 + k('bw', c, j) * 1.8), head - (0.6 + 0.2 * (k('hh') > 0.5)) if sun < 1 else head - 1.1, WINDOW
            elif manner == 'tall':
                ww, lo, code = min(cw - 0.7, 1.0 if k('bw', c, j) < 0.7 else 1.9), 0.05 if sun > 0 or k('lo', c) < 0.5 else 0.8, WINDOW
                if j == 0 and lo < 0.1:
                    code = GLASS
                elif lo < 0.1:
                    code = GLASS | RAIL if sun > 0 else GLASS
            else:
                ww = min(cw - 0.7, 1.4 + 0.4 * (k('bw', c, j) > 0.6))
                lo, code = head - ww * (0.85 if sun >= 0 else 0.6), WINDOW
            if ww < 0.5:
                continue
            got.append((mid - ww / 2, mid + ww / 2, base + lo, base + head, code | (FRAMED if frames and j == nf - 1 and ww > 1.6 and code == WINDOW else 0)))
        rows[j] = got
    if nf > 1 and sun < 1 and L > 5 and k('slit') < 0.4 and not q['main']:  # (the stairs)
        a = 0.9 + (L - 2.5) * k('sl')
        for j in rows:
            rows[j] = [p for p in rows[j] if off(p, (a, a + 0.7, 0, 99), 0.4)]
        P.append((a, a + 0.7, 0.9, sh + 2.3, SLIT))
    if trick == 'link':
        for j, got in rows.items():
            for a, b in zip(got[:-1], got[1:]):
                if b[0] - a[1] < 3.2 and abs(a[3] - b[3]) < 0.1 and k('ln', j) < 0.7:
                    P.append((a[1], b[0], max(a[2], b[2]), a[3], PANEL))
    elif trick == 'storey' and nf > 1 and not pitched:
        P.append((0, L, -0.4, sh - 0.2, PANEL) if r('which') < 0.6 else (0, L, sh - 0.2, nf * sh + 1, PANEL))
    elif trick == 'section' and nf > 1 and not q['main'] and L > 7 and k('sec') < 0.5:
        a = 0 if k('ss') < 0.5 else L * 0.62
        P.append((a, a + L * 0.38, -0.4, nf * sh + 1, PANEL))
    return P + [p for g in rows.values() for p in g]


def row_of_flats(q, sh, r, manner, trick, frames, garage, pitched):
    """One wall of a block of flats or a row of houses: the same bays on every floor, a glass door with its railing in every other one."""
    w, nf, L = q['w'], q['nf'], q['w']['L']
    k = lambda *a: r(round(w['x']), round(w['z']), *a)
    if q['party'] or L < 2.4 or q['top'](L / 2) - q['foot'] < 1.7:
        return []
    P, ends = [], L < 13 and not q['main']
    if ends and q['sun'] < 1 and r('blank') < 0.35:
        return P
    pitch = 3.3 if not ends else 3.9
    n = max(1, int((L - 1.0) / pitch + 0.5))
    cw = (L - 1.0) / n
    every = 2 if r('bays') < 0.6 else 3
    stair = max(4, int(15 / cw + 0.5))
    rail = q['sun'] > 0 or not q['front']
    for c in range(n):
        mid, tall = 0.5 + (c + 0.5) * cw, (c % every == 1) and L > 9
        way = q['main'] and c % stair == stair // 2 and L > 9
        for j in range(nf):
            base = j * sh
            if base + 1.2 > q['top'](mid) or base + 2 < q['foot']:
                continue
            if way:
                if j == 0:
                    P.append((mid - 0.75, mid + 0.75, 0, 2.2, DOOR | CANOPY))
                else:
                    P.append((mid - 0.45, mid + 0.45, base - 0.4, base + 1.3, WINDOW))
            elif tall:
                ww = min(cw - 0.6, 1.9 if rail else 1.0)
                P.append((mid - ww / 2, mid + ww / 2, base + 0.05, base + 2.25, GLASS | (RAIL if j else 0)))
            else:
                ww = min(cw - 0.8, 1.7 if manner != 'tall' else 1.2)
                P.append((mid - ww / 2, mid + ww / 2, base + (0.75 if manner != 'tall' else 0.35), base + 2.25, WINDOW))
        if trick in ('link', 'section') and not way and c % every == 0 and c + 1 < n and L > 9:
            for j in range(nf):
                a, b = mid + 0.85, mid + cw - (0.95 if rail else 0.5)
                if b - a > 0.3 and j * sh + 2 < q['top'](mid):
                    P.append((a, b, j * sh + 0.75 if manner != 'tall' else j * sh + 0.35, j * sh + 2.25, PANEL))
    if trick == 'storey':
        P.append((0, L, -0.4, sh - 0.2, PANEL))
    elif trick == 'wing' and nf > 2:
        P.append((0, L, (nf - 1) * sh - 0.2, nf * sh + 2, PANEL))
    return P


# ---------------------------------------------------------------------- the stuffs and colours
PLASTER, BOARDS, LAID, SHEETS, BRICK = range(5)  # (upright boards, level ones)
LIGHT = [(238, 236, 230), (240, 238, 234), (236, 232, 222), (228, 226, 220), (232, 224, 206), (214, 212, 206)]
DARK = [(74, 76, 80), (92, 93, 95), (58, 58, 60), (112, 112, 112)]
WOODS = [(142, 98, 64), (120, 80, 54), (164, 122, 84), (96, 72, 56), (150, 140, 126)]


def stuff(rgb, second=False):
    """What a colour read off a photograph is most likely made of there."""
    r, g, b = rgb
    hi, lo = max(rgb), min(rgb)
    lum, sat = (r + g + b) / 3, (hi - lo) / max(1, hi)
    if lum > 178:
        return SHEETS if second else PLASTER
    if r >= g >= b - 4 and sat > 0.16:
        return BRICK if r > 1.45 * g and lum > 80 else BOARDS if lum < 150 else LAID
    if lum < 70:
        return BOARDS
    return SHEETS if second or sat < 0.12 else PLASTER


def warm(c):
    """A colour for the game's light: a wood's or a brick's red a little to the yellow side, or it burns under the pink evening sun."""
    r, g, b = c
    if r > g * 1.2:
        g, b = g + (r - g) * 0.3, b + (r - g) * 0.1
    lum = (r + g + b) / 3
    k = (62 + 0.42 * lum) / lum if 0 < lum < 107 else 1  # (and a graphite wall no black hole in its shade)
    return [int(r * k), int(g * k), int(b * k)]


def out_of_shade(c):
    """The colour of a wall on an air photograph without the sky's blue that lies on it in the shade: a dark wall is graphite there, not
    navy, and what is pale blue is a tin roof the wall slipped onto on the photograph (none). A real blue is stronger than either."""
    if not c:
        return None
    r, g, b = (int(v) for v in c)
    if b <= max(r, g) * 1.15 or b > 90 and r < b * 0.4:
        return [r, g, b]
    if b > 170:
        return None
    lum = (r + g + b) / 3
    return [int(lum * 1.05), int(lum), int(lum * 0.97)]


# the building register's words for the outside of a wall (ehr.py), as the stuffs here: plaster, wood, brick, sheets
FINISH = (('P', ('krohv', 'krov', 'fassaadikangas', 'plokk')), ('W', ('puit', 'laud', 'palk', 'sindel', 'sõrestik')), ('B', ('tellis', 'silikaat', 'marmoro', 'columbia')), ('S', ('plaat', 'plekk', 'metall', 'plast', 'pvc', 'paneel', 'sandwich', 'betoon')))
BRICKS = [(158, 98, 78), (176, 150, 118), (120, 84, 72), (96, 94, 94), (206, 196, 178)]


def finishes(words):
    """The letters of what the register says a house's walls are finished with, '' where it says nothing of use."""
    of = lambda w: next((k for k, q in FINISH if any(s in w for s in q)), '')
    return ''.join(k for k, _ in FINISH if k in {of(w) for w in words or ()})


def by_register(fin, wall, second, r):
    """The stuffs of a house's walls and panels as the register has them (right for three houses of four by street photographs, and an
    air photograph cannot tell white boards from white plaster). wall, second: their colours off a photograph, None where none was
    read. Returns wall, m1, second, m2."""
    boards = lambda q: LAID if r(q) < 0.6 else BOARDS
    of = {'P': lambda q: PLASTER, 'W': boards, 'B': lambda q: BRICK, 'S': lambda q: SHEETS}
    lum = lambda c: sum(c) / 3
    brown = lambda c: c[0] > c[2] * 1.22 and lum(c) < 170
    first = fin[0]
    if fin == 'P' and wall and brown(wall):  # (a wall in a wood's own brown is one, whatever was written down)
        first = 'W'
    elif len(fin) > 1 and wall and 'W' in fin and first != 'W' and (brown(wall) or lum(wall) < 90):  # (the wall read is the boarded one)
        first = 'W'
    elif len(fin) > 1 and not wall and first == 'P' and r('swap') < 0.12:
        first = fin[1]
    rest = [q for q in fin if q != first]
    if not wall:
        own = {'P': LIGHT, 'W': WOODS + DARK[:3] + LIGHT[4:], 'B': BRICKS, 'S': DARK + LIGHT[4:]}[first]
        wall = own[int(r('own') * len(own))]
    then = rest[int(r('then') * len(rest))] if rest else first
    if not second:
        if then == first:  # (one stuff all over: its panels are the same in another tone)
            c = [min(255, v * (0.52 if lum(wall) > 150 else 1.5)) for v in wall]
            own = [c, *(DARK if lum(wall) > 150 else LIGHT[2:])] if then != 'W' else WOODS + DARK[:3] if lum(wall) > 150 or not brown(wall) else DARK[:3] + LIGHT[3:5]
        else:
            own = {'P': LIGHT if lum(wall) < 150 else DARK[1:], 'W': WOODS + DARK[:2], 'B': BRICKS, 'S': DARK}[then]
        second = own[int(r('own2') * len(own))]
        return [int(v) for v in wall], of[first]('laid'), [int(v) for v in second], of[then]('laid2')
    return [int(v) for v in wall], of[first]('laid'), second, stuff(second, True) if then == first else of[then]('laid2')


def colours(seen, r, wood=False, flats=False):
    """wall rgb, its stuff, second rgb, its stuff, the frames' rgb. wood: the plan of its street asks for boards. seen:
    what a photograph shows of it (wall, second) and what the building register says (said)."""
    if wood and not (seen and seen.get('wall')):
        wall, m1 = list((WOODS + DARK[:3] + LIGHT[4:])[int(r('wood') * 10)]), LAID if r('laid') < 0.6 else BOARDS
    elif seen and seen.get('wall'):
        wall = [int(v) for v in seen['wall']]
        hi = max(wall)
        if hi > 215 and (hi - min(wall)) / hi < 0.13:  # (white plaster in the evening's or a shade's light)
            wall = [int(v * 0.35 + w * 0.65) for v, w in zip(wall, (237, 234, 227))]
        m1 = stuff(wall)
    else:
        x = r('wall')
        wall, m1 = (
            (LIGHT[int(r('light') * len(LIGHT))], PLASTER)
            if x < (0.94 if flats else 0.8)
            else (WOODS[int(r('wood') * len(WOODS))], BOARDS) if x < 0.9 else (DARK[int(r('dark') * len(DARK))], BOARDS if r('db') < 0.5 else SHEETS)
        )
        wall = list(wall)
    if seen and seen.get('second'):
        second = [int(v) for v in seen['second']]
        m2 = stuff(second, True)
        if max(second) < 48:  # (a deep shade's black)
            second = [v + 34 for v in second]
        if second[2] > second[0] * 1.15:  # (and its blue)
            second = [int(sum(second) / 3)] * 3
    else:
        dark = sum(wall) > 480
        x = r('second')
        second, m2 = (
            (DARK[int(r('d2') * 3)], SHEETS if r('s2') < 0.6 else BOARDS)
            if dark and x < 0.55
            else (WOODS[int(r('w2') * len(WOODS))], BOARDS if r('s2') < 0.6 else LAID) if x < 0.95 or not dark else ((152, 92, 74), BRICK)
        )
        second = list(second)
    fin = finishes(seen and seen.get('said'))
    if fin:
        wall, m1, second, m2 = by_register(fin, wall if seen.get('wall') else None, second if seen.get('second') else None, r)
    x = r('frame')
    frame = [80, 82, 86] if x < 0.62 else [60, 61, 64] if x < 0.78 else [226, 226, 222] if x < 0.92 else [112, 78, 52]
    if sum(wall) < 330 and frame[0] < 90 and x > 0.3:  # (light frames on a dark house, as most have there)
        frame = [214, 214, 210]
    return warm(wall), m1, warm(second), m2, frame
