"""Where the Rock Church's parts lie, for its outside (temppeli.py) and its inside (in_temppeli.py): read off the city's 5 cm air photo of 2023 (kartta.hel.fi) and
the laser scan; metres east and south of the dome's middle C."""
import math

C = (-1108.1, 9513.6)
FRONT = ((8.7, 32.6), (18.1, 28.6))                                                       # (the concrete front at the street, its left and right end)
STREET = 23.8                                                                            # (its floor and the street before it: the dome's top is 13 m over it, as it is said to be)
GLASS = [(16.2, -1.6), (16.1, 2.4), (14.6, 8.4), (11.6, 13.4), (7.1, 16.4), (2.1, 17.8), (-2.9, 17.9), (-6.9, 16.4), (-8.9, 12.9), (-11.9, 9.9), (-12.9, 7.1), (-16.4, 5.9), (-17.4, -0.6),
         (-16.9, -6.6), (-15.8, -9.1), (-17.5, -12.6), (-11.9, -17.1), (-4.9, -20.1), (2.1, -20.3), (8.1, -17.6), (12.1, -13.1), (15.1, -7.6)]          # (the outer edge of the ring of glass)
dx, dz = FRONT[1][0] - FRONT[0][0], FRONT[1][1] - FRONT[0][1]; WIDE = math.hypot(dx, dz); WAY = math.atan2(dz, dx)          # (the front's length and its direction)


def glass(a):
    """How far out that edge is in the direction a (radians, 0 east, a quarter turn south)."""
    c, s = math.cos(a), math.sin(a)
    for (x0, z0), (x1, z1) in zip(GLASS, GLASS[1:] + GLASS[:1]):
        ex, ez = x1 - x0, z1 - z0; det = ex * s - ez * c
        if abs(det) < 1e-9: continue
        r = (ex * z0 - ez * x0) / det; t = ((r * c - x0) * ex + (r * s - z0) * ez) / (ex * ex + ez * ez)
        if r > 0 and -1e-6 <= t <= 1 + 1e-6: return r
    return 17.0
