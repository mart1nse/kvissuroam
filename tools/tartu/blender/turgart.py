"""What lies on the stalls of Tartu's market hall and hangs over its ways (Martin, 27 Dec 2026: "do a realism update to all the insides you are building or
alreaedy built, use whatever tools needed to get photos or layouts"): heaps of fruit and roots, crates and cartons, shelves of jars and pumpkins, what is under the
counters' glass, and the large pictures of plates that hang down the middle of the hall. Painted by code after photographs of the hall (visitestonia.com,
"Tartu Market Hall"), which were looked at only: nothing of a photograph is in it.
`python3 tools/tartu/blender/turgart.py` writes public/data/tartu/bake/halls/turgart.webp; turg.py reads where the pieces lie (R)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tln', 'blender'))
import numpy as np
from artkit import ROOT, Sheet, dark, mix

HEAPS = dict(apples=(0xb8402f, 0xc9603a, 0xb03a34, 0xc8a24a), tomatoes=(0xc23a26, 0xd04a30), greens=(0x4f7a35, 0x6d9445, 0x3d6630), cabbage=(0xb9cc92, 0xa3bd78, 0xcfdcae), carrots=(0xd87a34, 0xe08a40), potatoes=(0xb59868, 0xa88a5c, 0xc2a679), citrus=(0xe59a2c, 0xecb545, 0xdd8a28),
             onions=(0xb87a3c, 0xc78c48, 0xa56a34), beets=(0x6e2a40, 0x83364c, 0x5b2436), berries=(0x33324f, 0x42406a, 0x8f2436), pumpkins=(0xd77a2a, 0xc96c24, 0xe08e3c), cucumbers=(0x3f6b34, 0x4f7f3e))
R = {n: (8 + 126 * (i % 8), 8 + 126 * (i // 8), 116, 116) for i, n in enumerate(HEAPS)}
R |= dict(crate=(512, 134, 116, 64), crate2=(638, 134, 116, 64), carton=(764, 134, 116, 64), carton2=(890, 134, 116, 64), carton3=(512, 208, 116, 42), wood=(638, 208, 368, 42))
R |= {f'plate{i}': (8 + 253 * i, 262, 243, 158) for i in range(4)}
R |= dict(jars=(8, 430, 500, 180), pumps=(518, 430, 498, 180), meat=(8, 620, 330, 84), smoke=(348, 620, 330, 84), cheese=(688, 620, 328, 84), fish=(8, 714, 330, 84), bread=(348, 714, 330, 84), honey=(688, 714, 328, 84), pigsheet=(8, 808, 112, 150), sheet=(130, 808, 112, 150))
rnd = np.random.default_rng(8); U = rnd.uniform


def ball(S, x, y, r, c, long=1.0, turn=0.0):
    """One round thing with its shade and its light."""
    P = lambda k, dx=0, dy=0: [(x + dx * r + r * k * (long * math.cos(t) * math.cos(turn) - math.sin(t) * math.sin(turn)), y + dy * r + r * k * (long * math.cos(t) * math.sin(turn) + math.sin(t) * math.cos(turn))) for t in np.linspace(0, 6.28, 15)[:-1]]
    S.poly(P(1.12, 0.06, 0.14), dark(c, 0.3)); S.poly(P(1.0), dark(c, 0.72)); S.poly(P(0.8, -0.08, -0.12), c); S.poly(P(0.42, -0.2, -0.34), dark(c, 1.22)); S.poly(P(0.14, -0.28, -0.46), mix(c, 0xffffff, 0.55))


def heap(S, n):
    W, H = S.at(R[n]); C = HEAPS[n]; S.rect(0, 0, W, H, dark(C[0], 0.28)); r, L = dict(cabbage=(17, 1), pumpkins=(20, 1.15), carrots=(5, 3.6), cucumbers=(5.5, 3.4), berries=(4.2, 1), greens=(8, 2.0), citrus=(11, 1), potatoes=(9, 1.35)).get(n, (10, 1))
    if n == 'greens':
        for _ in range(260):
            x, y, a = U(0, W), U(0, H), U(0, 6.28); c = dark(C[int(U(0, 3))], U(0.55, 1.35)); S.poly([(x, y), (x + 9 * math.cos(a) + 4 * math.sin(a), y + 9 * math.sin(a) - 4 * math.cos(a)), (x + 15 * math.cos(a), y + 15 * math.sin(a)), (x + 9 * math.cos(a) - 4 * math.sin(a), y + 9 * math.sin(a) + 4 * math.cos(a))], c); S.line([(x, y), (x + 13 * math.cos(a), y + 13 * math.sin(a))], 0.8, dark(c, 1.35))
        return
    s = r * 1.55; way = U(-0.3, 0.3)
    for j in range(int(H / s) + 3):
        for i in range(int(W / (s * max(1, L * 0.62))) + 3):
            x, y = (i + 0.5 * (j % 2) - 0.5) * s * max(1, L * 0.62) + U(-2, 2), (j - 0.5) * s + U(-1.5, 1.5); c = dark(C[int(U(0, len(C)))], U(0.85, 1.12)); ball(S, x, y, r * U(0.88, 1.1), c, L, way + U(-0.25, 0.25) if L > 1.2 else 0)
            if n == 'pumpkins': [S.line([(x + g * r * 0.55, y - r * 0.7), (x + g * r * 0.8, y), (x + g * r * 0.55, y + r * 0.75)], 1.3, dark(c, 0.7)) for g in (-1, -0.3, 0.35, 1)]; S.rect(x - 2, y - r * 0.8, x + 2, y - r * 0.45, 0x5d5a34)
            if n == 'cabbage': [S.line([(x, y + r * 0.7), (x + r * 0.7 * math.sin(t), y - r * 0.6 * math.cos(t))], 0.9, mix(c, 0xffffff, 0.4)) for t in (-0.9, -0.3, 0.3, 0.9)]
            if n in ('apples', 'tomatoes'): S.ell(x + 1, y - r * 0.5, 1.6, 1.2, 0x4d5a2c)
    if n in ('apples', 'tomatoes', 'potatoes', 'citrus', 'beets', 'carrots', 'cucumbers'): x, y = U(20, 70), U(18, 60); S.poly([(x, y), (x + 30, y - 4), (x + 33, y + 15), (x + 3, y + 19)], 0xf3f1ea); [S.line([(x + 5, y + 5 + 4 * i), (x + 26 - 5 * i, y + 2 + 4 * i)], 1.3, 0x3c3a38) for i in range(3)]


def crates(S):
    for n, c in (('crate', 0x24252a), ('crate2', 0x3a6b46)):
        W, H = S.at(R[n]); S.rect(0, 0, W, H, c); S.rect(0, 0, W, 7, dark(c, 1.7)); S.rect(0, H - 6, W, H, dark(c, 1.4)); [S.rect(4 + 9 * i, 12 + 14 * j, 9 + 9 * i, 22 + 14 * j, dark(c, 0.35)) for i in range(12) for j in range(3)]; S.rect(42, 10, 74, 22, dark(c, 1.5)); S.rect(45, 12, 71, 20, dark(c, 0.3))
    for n, c, b in (('carton', 0xb48a58, 0x7d3a2c), ('carton2', 0xb8925f, 0x3b7a48), ('carton3', 0xa87f4f, 0xc9a03a)):
        W, H = S.at(R[n]); S.grade(0, 0, W, H, dark(c, 1.06), dark(c, 0.86)); S.rect(0, H * 0.3, W, H * 0.72, b); S.ell(W * 0.24, H * 0.5, H * 0.16, None, mix(b, 0xffffff, 0.6)); [S.rect(W * 0.42, H * (0.38 + 0.13 * i), W * (0.86 - 0.12 * i), H * (0.44 + 0.13 * i), mix(b, 0xffffff, 0.75)) for i in range(2)]; S.line([(0, 1), (W, 1)], 2, dark(c, 0.6))
    W, H = S.at(R['wood']); S.rect(0, 0, W, H, 0xb98f60); [S.line([(U(0, W), y), (U(0, W), y + U(-1, 1))], U(0.5, 1.2), dark(0xb98f60, U(0.78, 1.12))) for y in U(0, H, 90)]


def plates(S):
    for i in range(4):
        W, H = S.at(R[f'plate{i}']); back = (0x2c2734, 0x3a2c2a, 0x26302c, 0x2e2a2c)[i]; S.grade(0, 0, W, H, dark(back, 1.15), dark(back, 0.7)); x, y = W * 0.5, H * 0.53; S.ell(x, y + 5, 104, 68, dark(back, 0.45)); pl = (0xb7b2ae, 0x6d5a5c, 0xc4beb4, 0x8b8f93)[i]
        S.ell(x, y, 102, 66, dark(pl, 0.82)); S.ell(x, y - 1, 99, 63, pl); S.ell(x, y, 72, 43, dark(pl, 0.9)); S.ell(x, y + 1, 70, 41, dark(pl, 1.04))
        if i == 0:
            ball(S, x + 12, y - 4, 22, 0x3b2430, 1.15); ball(S, x + 58, y - 14, 20, 0x5a4048, 1.1); [ball(S, x + U(-70, 60), y + U(-10, 34), U(3, 6), 0x241f2c) for _ in range(15)]; [S.ell(x - 46 + U(-24, 24), y + 14 + U(-9, 9), U(2, 5), U(1.5, 3.5), dark(0x6a4a70, U(0.6, 1.3))) for _ in range(90)]
            for t in range(5): S.ell(x - 50 + 8 * math.cos(t * 1.26), y - 12 + 7 * math.sin(t * 1.26), 7, 5, 0xc2447a)
            S.ell(x - 50, y - 12, 3, None, 0xe8c04a)
        if i == 1:
            for k in range(26): a = U(0, 6.28); r = U(0, 1) ** 0.5; ball(S, x - 6 + 50 * r * math.cos(a), y + 4 + 26 * r * math.sin(a), U(7, 11), (0xd98a3a, 0xc9702c, 0xe0a24c)[k % 3], 1.5, U(0, 3))
            for k in range(11): a = -1.3 + 0.17 * k; S.poly([(x + 34, y - 8), (x + 34 + 62 * math.cos(a - 0.05), y - 8 + 40 * math.sin(a - 0.05)), (x + 40, y - 2)], dark(0x5a7a40, U(0.7, 1.3)))
        if i == 2:
            for _ in range(420): a = U(0, 6.28); r = U(0, 1) ** 0.5; S.ell(x + 60 * r * math.cos(a), y + 34 * r * math.sin(a), U(1.6, 3.4), U(1.2, 2.4), dark((0xc79a5c, 0x8f5a34, 0xd9bb84, 0x6d7a3c)[int(U(0, 4))], U(0.7, 1.2)))
            for k in range(6): ball(S, x - 30 + 12 * k, y + U(-14, 14), 6, 0xa93240)
        if i == 3:
            for k in range(4): S.poly([(x - 56 + 26 * k, y + 22), (x - 34 + 26 * k, y - 26), (x - 14 + 26 * k, y - 20), (x - 34 + 26 * k, y + 28)], dark(0xd8785a, 0.9 + 0.1 * (k % 2))); [S.line([(x - 50 + 26 * k + 6 * m, y + 21), (x - 30 + 26 * k + 5 * m, y - 22)], 1, 0xeeb49c) for m in range(3)]
            for _ in range(40): a, b = x + U(-64, 64), y + U(-30, 30); S.line([(a, b), (a + U(-9, 9), b - U(3, 10))], 1.4, dark(0x5f8a44, U(0.7, 1.4)))
            S.ell(x + 60, y + 14, 14, 10, 0xe6c94c); S.ell(x + 60, y + 13, 10, 7, 0xf2e08a)


def shelves(S):
    for n in ('jars', 'pumps'):
        W, H = S.at(R[n]); S.rect(0, 0, W, H, 0x2a2523)
        for j in range(3):
            y = 57 + 60 * j; S.grade(0, y - 54, W, y, 0x1f1b1a, 0x3a322c); S.rect(0, y, W, y + 6, 0x6f553a); S.rect(0, y, W, y + 1.5, 0x94754f); x = 6
            while x < W - 20:
                if n == 'jars' or U(0, 1) < 0.25:
                    w, h = U(12, 18), U(22, 34); c = (0xb5542c, 0xc9862c, 0x7a3a2a, 0xb9a04a, 0x8f2f34, 0x5f6a34, 0xd0a24a)[int(U(0, 7))]; S.rect(x, y - h, x + w, y, dark(c, 0.72)); S.rect(x + 2, y - h + 1, x + w * 0.55, y - 1, c); S.rect(x + 2.5, y - h + 3, x + 4.5, y - 4, mix(c, 0xffffff, 0.45)); S.rect(x - 0.5, y - h - 5, x + w + 0.5, y - h, (0xd8d4c8, 0xb03a34, 0x4a6f48, 0xc9a24a)[int(U(0, 4))]); S.rect(x + 3, y - h * 0.62, x + w - 3, y - h * 0.25, 0xeee8d8); x += w + U(1.5, 6)
                else: r = U(13, 22); c = (0xd2742a, 0xc8842e, 0x7a8a4c, 0xc96a28)[int(U(0, 4))]; ball(S, x + r, y - r * 0.78, r * 0.82, c, 1.18); [S.line([(x + r + g * r * 0.45, y - r * 1.35), (x + r + g * r * 0.7, y - r * 0.8), (x + r + g * r * 0.45, y - 2)], 1.2, dark(c, 0.7)) for g in (-1, -0.3, 0.35, 1)]; x += 2 * r + U(2, 9)
        [S.rect(x, 0, x + 5, H, 0x5a4530) for x in (0, W / 2 - 2, W - 5)]


def glass(S):
    """What is under the counters' glass, seen from above and before it: trays in a row, a little ice."""
    for n, C in dict(meat=(0xa8383c, 0xc4605a, 0x8f2c34, 0xd99a8c), smoke=(0x7a3a28, 0x94502f, 0x5f2f26, 0xa8623a), cheese=(0xe6bf5a, 0xf0dca0, 0xd9a23c, 0xf3ead2), fish=(0xb9c4c9, 0x8b99a3, 0xd98a6a, 0xc9b27a), bread=(0xa8703c, 0x7d4c2a, 0xc48f52, 0x5f3c26), honey=(0xc98a24, 0xe0a838, 0x9a5c1c, 0xeac46a)).items():
        W, H = S.at(R[n]); S.rect(0, 0, W, H, 0xdfe6ea if n == 'fish' else 0x4a4c50); m = 6; w = W / m
        if n == 'fish': [S.poly([(x, y), (x + 4, y - 3), (x + 7, y + 1), (x + 3, y + 4)], dark(0xe8f0f5, U(0.75, 1.1))) for x, y in zip(U(0, W, 420), U(0, H, 420))]
        for i in range(m):
            x = w * i; c = C[int(U(0, 4))]
            if n != 'fish': S.rect(x + 2, 3, x + w - 2, H - 3, 0xd9dadb); S.rect(x + 4, 5, x + w - 4, H - 5, 0xf0efec)
            for j in range(4):
                y = 12 + 19 * j
                if n == 'fish': ln = U(20, 25); a = U(-0.2, 0.2); cx = x + w / 2; S.poly([(cx + ln * math.cos(t) - (0 if math.cos(t) > -0.85 else 5), y + 7 * math.sin(t) + a * 12 * math.cos(t)) for t in np.linspace(0, 6.28, 17)], dark(c, 0.62)); S.poly([(cx + ln * 0.92 * math.cos(t), y - 1.5 + 4.6 * math.sin(t) + a * 12 * math.cos(t)) for t in np.linspace(0, 6.28, 17)], c); S.poly([(cx - ln, y), (cx - ln - 7, y - 6), (cx - ln - 6, y + 6)], dark(c, 0.7)); S.ell(cx + ln * 0.75, y - 2, 1.4, None, 0x22242a); S.line([(cx - ln * 0.7, y - 2.5), (cx + ln * 0.5, y - 3.5)], 1.4, mix(c, 0xffffff, 0.6))
                elif n == 'honey': [ball(S, x + 11 + 11.5 * k, y, 5.4, dark(c, U(0.85, 1.15))) for k in range(4)]
                else:
                    for k in range(2 if n in ('cheese', 'bread') else 3): q = 2 if n in ('cheese', 'bread') else 3; u = x + 6 + (w - 12) * k / q; v = (w - 12) / q - 2; e = dark(c, U(0.82, 1.15)); S.poly([(u, y - 7), (u + v * 0.9, y - 8), (u + v, y + 6), (u + 2, y + 7)], dark(e, 0.6)); S.poly([(u + 0.5, y - 7.5), (u + v * 0.88, y - 8.5), (u + v * 0.95, y + 3), (u + 2, y + 4)], e); S.line([(u + 3, y - 4), (u + v * 0.8, y - 3)], 1.4, mix(e, 0xffffff, 0.55 if n == 'meat' else 0.3))
            S.rect(x + w / 2 - 9, H - 15, x + w / 2 + 9, H - 5, 0xf6f4ec); S.rect(x + w / 2 - 6, H - 12, x + w / 2 + 6, H - 10, 0x3a3836)


def sheets(S):
    W, H = S.at(R['pigsheet']); S.rect(0, 0, W, H, 0xefe9da); S.line([(3, 3), (W - 3, 3), (W - 3, H - 3), (3, H - 3), (3, 3)], 1, 0xb9b0a0); S.text(22, 24, 'Sealiha', 13, 0x3f3a36); [S.rect(14, 34 + 6 * i, 14 + U(46, 82), 36 + 6 * i, 0x9a9184) for i in range(7)]
    S.ell(54, 112, 32, 17, 0xa87850); S.ell(86, 106, 11, 10, 0xa87850); [S.rect(x, 122, x + 7, 138, 0xa87850) for x in (30, 40, 66, 75)]; [S.line([(x, 97), (x + 2, 128)], 1.6, 0xefe9da) for x in (38, 52, 66, 78)]; S.line([(26, 112), (82, 112)], 1.6, 0xefe9da)
    W, H = S.at(R['sheet']); S.rect(0, 0, W, H, 0xf2eee4); S.text(14, 24, 'TARTU', 11, 0x3f3a36); S.text(14, 40, 'TURG', 11, 0x3f3a36); [S.rect(14, 56 + 9 * i, 14 + U(40, 84), 59 + 9 * i, 0xa39a8c) for i in range(9)]


if __name__ == '__main__':
    S = Sheet(1024, 1024, 0x6a6058)
    for n in HEAPS: heap(S, n)
    for f in (crates, plates, shelves, glass, sheets): f(S)
    S.done(os.path.join(ROOT, 'public', 'data', 'tartu', 'bake', 'halls', 'turgart.webp'), relief=0.0, noise=1.8)
