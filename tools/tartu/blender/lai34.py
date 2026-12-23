"""The pink house on Lai beside Tüümian, across the way to the yards (Lai 34), in Blender (Martin, 23 Dec 2026: "i think the next house
got teh tüümian look?": it had), for the page with TOOME_PREVIEW alone (?city=tartu&fin=1), set down by
src/world/tartu/landmarks.js. What stands out from its walls is made here: the portico of four half columns under its pediment, the
flat ones by the side street, cornices with their teeth, the belt between the floors, rusticated corners. The walls themselves, their windows
and what is painted on them are `lai34` in src/world/laifronts.js, and both take their heights from one list.

    /path/to/python-with-bpy tools/tartu/blender/lai34.py [--samples 48]

Measured: eaves, gables and corners from the map's walls and the low laser flight of 2024; the rest after Martin's street views of June
2026 and street photographs. Frame: u along Lai from the low garden wall (its corner at (1312.7, 2456.45)) to the side street, 0 in the
front's middle, y 0 at world 3.3, v out to the street. What a car meets is the map's wall: nothing under 1.1 m stands out by more than a hand.
"""
import math

import street as S
from street import shade, turned

from landmarks import PIECES, Face, coping, dentils, mould, plain, quad, rnd

CREAM, WHITE, PLINTH, STONE = 0xf0e4d2, 0xf3ede2, 0xaaa298, 0xe9dfd2
L, SIDE, EAVES = 19.68, 34.5, 8.7
PLINTH_Y, SILL, BELT = 1.15, 2.0, 4.6                             # (HOUSE34 in laifronts.js has the same)
O = 0.075                                                         # the painted front stands so far out from the map's wall
FRONT = (5.4, 9.98, 14.3, 10.7)                                   # the pediment on Lai: from, peak, to, the peak's height
GABLES = ((6.75, 10.95, 14.65, 11.1), (21.25, 25.15, 28.45, 11.1))
H = L / 2
FLOOR = [[(-22, -2, 0.0), (24, -2, 0.2), (24, 14, 0.2), (-22, 14, 0.0)], [(H - 1, -40, 0.6), (H + 14, -40, 0.6), (H + 14, 2, 0.1), (H - 1, 2, 0.1)]]


def quoins(k, f, s, way, y0, y1, seed):
    """Smooth blocks up a corner, long and short by turns, a groove between."""
    n = round((y1 - y0) / 0.4); h = (y1 - y0) / n
    for i in range(n):
        w = 0.74 if i % 2 else 0.52
        c = s - way * (O + 0.045)                                 # (round the corner's own edge)
        f.block(k, 'wall', min(c, s + way * w), max(c, s + way * w), 0, O + 0.045, y0 + i * h + 0.012, y0 + (i + 1) * h - 0.012, shade(WHITE, 0.96 + 0.07 * rnd(seed, i)), 0.014, True)


def pediment(k, f, a, m, b, peak, out=0.34):
    """Its floor's cornice, the two that rise to the peak, and the teeth under all three."""
    y = EAVES
    for (p, q) in (((a - 0.3, y - 0.02), (m, peak)), ((m, peak), (b + 0.3, y - 0.02))):
        d = ((q[0] - p[0]), (q[1] - p[1])); r = math.hypot(*d); t = (d[0] / r, d[1] / r); n = (-t[1], t[0])
        def at(s, up, v): return (*f.at(p[0] + t[0] * s + n[0] * up, v, 0)[:2], p[1] + t[1] * s + n[1] * up)
        prof = [(O, -0.3), (O + 0.08, -0.3), (O + 0.08, -0.2), (out * 0.62, -0.17), (out * 0.62, -0.08), (out, -0.03), (out, 0.05), (O - 0.2, 0.06)]
        cut = [0.0, 0.3, *[0.3 + (r - 0.6) * i / 3 for i in range(1, 3)], r - 0.3, r]
        for (v0, u0), (v1, u1) in zip(prof, prof[1:]):
            for s0, s1 in zip(cut, cut[1:]):
                o = f.out(0, u1 - u0, 0); quad(k, 'wall', [at(s0, u0, v0), at(s1, u0, v0), at(s1, u1, v1), at(s0, u1, v1)], STONE, (o[0], o[1], -(v1 - v0)) if abs(u1 - u0) > 1e-6 else (0, 0, -1 if u0 < 0 else 1))
        N = round(r / 0.42)
        for i in range(1, N):
            s = r * i / N
            q = [at(s - 0.09, -0.29, O + 0.13), at(s + 0.09, -0.29, O + 0.13), at(s + 0.09, -0.17, O + 0.13), at(s - 0.09, -0.17, O + 0.13)]; quad(k, 'wall', q, WHITE, f.out(0, 1, 0))
            w = [at(s - 0.09, -0.29, O), at(s + 0.09, -0.29, O), at(s + 0.09, -0.29, O + 0.13), at(s - 0.09, -0.29, O + 0.13)]; quad(k, 'wall', w, shade(WHITE, 0.8), (0, 0, -1))


TURN = 0.45                                                       # (what runs along the front goes so far round the corner)


def along(f, s0, s1, turn): return [f.at(s0, 0, 0)[:2], f.at(s1, 0, 0)[:2], *([f.at(s1, -TURN, 0)[:2]] if turn else [])]


def eaves(k, f, s0, s1, turn=False):
    """The cornice under the roof's edge, with its teeth."""
    y = EAVES
    mould(k, along(f, s0, s1, turn), [(O, y - 0.62), (O + 0.07, y - 0.62), (O + 0.07, y - 0.5), (O + 0.03, y - 0.48), (O + 0.03, y - 0.3), (0.26, y - 0.24), (0.26, y - 0.13), (0.4, y - 0.05), (0.4, y + 0.02), (0, y + 0.06)], STONE, tone=0.03)
    dentils(k, f, s0 + 0.05, s1 - 0.05, y - 0.44, y - 0.29, O + 0.03, 0.22, WHITE, 0.36, 0.19)


def bands(k, f, s0, s1, turn=False):
    """The belt between the floors, the line of sills, the plinth's edge."""
    P = along(f, s0, s1, turn)
    mould(k, P, [(O, BELT - 0.24), (O + 0.05, BELT - 0.22), (O + 0.05, BELT - 0.08), (O + 0.13, BELT - 0.02), (O + 0.13, BELT + 0.05), (O, BELT + 0.1)], STONE, tone=0.03)
    mould(k, P, [(O, SILL - 0.16), (O + 0.07, SILL - 0.12), (O + 0.07, SILL - 0.05), (O, SILL - 0.01)], STONE)
    mould(k, P, [(0, -0.9), (O + 0.055, -0.9), (O + 0.055, -0.3), (O + 0.055, PLINTH_Y - 0.3), (O + 0.055, PLINTH_Y - 0.04), (O, PLINTH_Y + 0.02)], PLINTH, tone=0.05)


def leaf(k, f, s, d, y, w, h, out, col):
    """A leaf of a capital: it leans out and its tip turns over."""
    f.quad(k, 'wall', [(s - w / 2, d, y), (s + w / 2, d, y), (s + w * 0.42, d + out * 0.6, y + h * 0.8), (s - w * 0.42, d + out * 0.6, y + h * 0.8)], shade(col, 0.93), (0, 1, 0.1))
    f.quad(k, 'wall', [(s - w * 0.42, d + out * 0.6, y + h * 0.8), (s + w * 0.42, d + out * 0.6, y + h * 0.8), (s + w * 0.2, d + out, y + h), (s - w * 0.2, d + out, y + h)], shade(col, 1.04), (0, 0.6, 0.8))
    f.quad(k, 'wall', [(s - w * 0.2, d + out, y + h), (s + w * 0.2, d + out, y + h), (s + w * 0.14, d + out * 1.05, y + h * 0.8), (s - w * 0.14, d + out * 1.05, y + h * 0.8)], shade(col, 0.78), (0, 1, -0.3))


def capital(k, f, s, d, y0, y1, r, col):
    """Two rows of leaves, the corners' scrolls, a slab on top."""
    h = y1 - y0
    for j, (y, n, q) in enumerate(((y0, 5, 0.42), (y0 + h * 0.3, 4, 0.44))):
        for i in range(n):
            a = math.pi * (0.1 + 0.8 * (i + 0.5) / n); du, dv = -math.cos(a), math.sin(a); g = Face(f.at(s + du * r * 0.98, d + dv * r * 0.98, 0)[:2], f.at(s + du * r * 0.98 + dv, d + dv * r * 0.98 - du, 0)[:2])
            leaf(k, g, 0, 0, y, r * 0.72, h * q, 0.11 + 0.04 * j, col)
    for e in (-1, 1):
        u, v, _ = f.at(s + e * (r + 0.05), d + r * 0.72, 0); turned(k, [(0.0001, -0.05), (0.1, -0.05), (0.1, 0.05), (0.0001, 0.05)], 8, shade(col, 1.0), u, y1 - 0.19, 0.0, 'wall', 'v') if abs(f.n[1]) > 0.9 else None
    f.block(k, 'wall', s - r - 0.13, s + r + 0.13, 0, d + r + 0.12, y1 - 0.09, y1, col, 0.02)


def half_column(k, f, s, r=0.31, d=0.06):
    """A smooth shaft that thins upwards on a round base, half of it in the wall."""
    y0, y1 = PLINTH_Y, EAVES - 0.62; cy = y1 - 0.62
    f.block(k, 'wall', s - r - 0.1, s + r + 0.1, 0, d + r + 0.09, y0, y0 + 0.16, STONE, 0.012)
    ring = [(r + 0.08, y0 + 0.16), (r + 0.1, y0 + 0.22), (r + 0.07, y0 + 0.29), (r + 0.025, y0 + 0.32), (r + 0.06, y0 + 0.38), (r + 0.03, y0 + 0.43), (r, y0 + 0.46), (r, y0 + 0.75), (r * 0.985, y0 + 2.6), (r * 0.93, y0 + 4.4), (r * 0.87, cy - 0.35), (r * 0.87, cy - 0.06), (r * 0.98, cy - 0.04), (r * 0.98, cy), (r * 0.87, cy + 0.02), (r * 0.87, y1 - 0.05)]
    turned(k, ring, 16, WHITE, *f.at(s, d, 0)[:2], to='wall')
    capital(k, f, s, d, cy + 0.02, y1, r * 0.87, WHITE)


def flat_column(k, f, s, w=0.62):
    """One of the flat ones on the side street, plain at its head."""
    y0, y1 = PLINTH_Y, EAVES - 0.62
    f.block(k, 'wall', s - w / 2, s + w / 2, 0, O + 0.09, y0 + 0.3, y1 - 0.34, WHITE, 0.012); f.block(k, 'wall', s - w / 2 - 0.06, s + w / 2 + 0.06, 0, O + 0.13, y0, y0 + 0.3, STONE, 0.03)
    f.block(k, 'wall', s - w / 2 - 0.03, s + w / 2 + 0.03, 0, O + 0.12, y1 - 0.34, y1 - 0.12, WHITE, 0.02); f.block(k, 'wall', s - w / 2 - 0.08, s + w / 2 + 0.08, 0, O + 0.17, y1 - 0.12, y1, STONE, 0.02)


def lai(k):
    """The front on Lai."""
    k.at, k.low, k.floor = (0.0, 4.5, 0.0), -0.9, FLOOR
    f = Face((-H, 0), (H, 0)); a, m, b, peak = FRONT
    bands(k, f, 0.0, L, True); eaves(k, f, 0.0, a + 0.02); eaves(k, f, b - 0.02, L, True)
    quoins(k, f, 0.0, 1, PLINTH_Y + 0.05, BELT - 0.26, 'q0'); quoins(k, f, L, -1, PLINTH_Y + 0.05, BELT - 0.26, 'q1'); quoins(k, f, 0.0, 1, BELT + 0.12, EAVES - 0.64, 'q2'); quoins(k, f, L, -1, BELT + 0.12, EAVES - 0.64, 'q3')
    f.block(k, 'wall', a + 0.15, b - 0.15, 0, 0.17, -0.9, PLINTH_Y, PLINTH, 0.02)                             # (the columns' foot: a hand out, no more, for a car goes along the wall)
    for s in (6.2, 8.7, 11.26, 13.76): half_column(k, f, s)
    f.block(k, 'wall', a, b, 0, 0.3, EAVES - 0.62, EAVES - 0.42, STONE, 0.015); f.block(k, 'wall', a + 0.03, b - 0.03, 0, 0.26, EAVES - 0.42, EAVES - 0.16, WHITE, 0.01)
    f.block(k, 'wall', a - 0.1, b + 0.1, 0, 0.5, EAVES - 0.14, EAVES + 0.02, STONE, 0.03); dentils(k, f, a + 0.05, b - 0.05, EAVES - 0.3, EAVES - 0.14, 0.26, 0.42, WHITE, 0.36, 0.19)
    pediment(k, f, a, m, b, peak, 0.5)
    for s in (a - 0.12, b + 0.12): turned(k, [(0.055, 0.25), (0.055, EAVES - 0.7)], 8, 0x9ca3a4, *f.at(s, 0.2, 0)[:2], to='wall')


def side(k, half):
    """Down the side street: two pediments over flat columns."""
    f = Face((H, 0), (H, -SIDE)); C = 17.9; s0, s1 = (0.0, C) if half == 0 else (C, SIDE)
    m = f.at((s0 + s1) / 2, 0, 0); k.at, k.low, k.floor = (m[0], 4.5, m[1]), -0.9, FLOOR
    a, p, b, peak = GABLES[half]
    t = TURN if half == 0 else s0; bands(k, f, t, s1); eaves(k, f, t, a + 0.02); eaves(k, f, b - 0.02, s1); eaves(k, f, a, b); pediment(k, f, a, p, b, peak, 0.42)
    way = 1 if half == 0 else -1; e = 0.0 if half == 0 else SIDE
    quoins(k, f, e, way, PLINTH_Y + 0.05, BELT - 0.26, 'q4'); quoins(k, f, e, way, BELT + 0.12, EAVES - 0.64, 'q5')
    for i in range(4): flat_column(k, f, a + 0.45 + (b - a - 0.9) * i / 3)


UNITS = [('lai', ['lai'], lai, PIECES), ('side0', ['side0'], lambda k: side(k, 0), PIECES), ('side1', ['side1'], lambda k: side(k, 1), PIECES)]
if __name__ == '__main__': S.main(UNITS, 'lm-lai34')
