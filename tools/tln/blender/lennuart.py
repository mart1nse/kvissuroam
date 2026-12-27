"""The painted things inside the seaplane harbour's hangar as one picture (Martin, 27 Dec 2026: "do a realism update to all the insides ... use whatever tools
needed to get photos or layouts"), after the architects' own photographs: the shells' dark concrete with the pale streaks the lime left running down from
their lanterns, the polished blue floor, the old submarine's grey side, the linen of a seaplane's wings.

  python3 tools/tln/blender/lennuart.py      # public/data/tln/bake/halls/lennusadamart.webp (then lennusadamin.py)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artkit import *                                                     # noqa: F401,F403,E402

# the pieces: x, y, wide, high in the picture's pixels
R = dict(dome=(0, 0, 512, 512), sea=(520, 0, 256, 256), wing=(784, 0, 240, 128), wreck=(784, 136, 240, 120), hull=(0, 520, 1024, 176), chart=(520, 264, 300, 248), show0=(828, 264, 92, 120), show1=(928, 264, 92, 120), show2=(828, 392, 92, 120), show3=(928, 392, 92, 120))
tone = lambda a, b, t: np.array(rgb(a), np.float32) + (np.array(rgb(b), np.float32) - np.array(rgb(a), np.float32)) * t[..., None]


def dome(s):
    """A quarter of a shell: its lantern above, its foot below. The streaks run out from the lantern, wider and fewer as they go."""
    W, H = s.at(R['dome']); r = np.linspace(0, 1, H)[:, None]
    long = cloud(W, H, [(46, 3, 1.0), (92, 5, 0.7), (23, 2, 0.8)], 1); fine = cloud(W, H, [(150, 7, 1.0), (240, 16, 0.6)], 2); blot = cloud(W, H, [(7, 6, 1.0), (15, 13, 0.7), (40, 36, 0.4)], 3)
    k = np.clip((long * 0.72 + fine * 0.28 - 0.5 + 0.16 * (blot - 0.5)) * 6.5, 0, 1) * (0.55 + 0.45 * np.clip(1.25 - r, 0, 1)); a = tone(0x47474b, 0xb4b1ac, k * 0.92); a *= (0.8 + 0.4 * blot)[..., None] * (1 + 0.07 * (cloud(W, H, [(90, 128, 1.0)], 4) - 0.5))[..., None]
    a[:14] = a[:14] * 0.55 + 90; s.field(a)
    for i in range(1, 8): y = H * i / 8 + 3; s.line([(0, y), (W, y)], 0.6, dark(0x47474b, 0.92))                                                  # (the boards' joints the concrete was cast on)


def sea(s):
    W, H = s.at(R['sea']); c = cloud(W, H, [(3, 3, 1.0), (7, 7, 0.7), (17, 17, 0.35), (45, 45, 0.2)], 6); s.field(tone(0x18244c, 0x3b568f, np.clip((c - 0.28) * 2.2, 0, 1)))


def wing(s):
    W, H = s.at(R['wing']); s.rect(0, 0, W, H, 0xd6c08c); c = cloud(W, H, [(6, 4, 1), (17, 9, 0.6)], 7); s.field(tone(0xc3a86f, 0xe2cf9f, c))
    for i in range(17): x = W * i / 16; s.line([(x, 0), (x, H)], 1.6, 0xb0925a, 175)
    for y, w in ((8, 3), (H * 0.36, 2), (H * 0.7, 2), (H - 6, 3)): s.line([(0, y), (W, y)], w, 0xa8864f, 180)


def wreck(s):
    W, H = s.at(R['wreck']); s.field(tone(0x2f2119, 0x6d4d35, cloud(W, H, [(4, 30, 1.0), (9, 60, 0.8), (40, 90, 0.3)], 8)))
    for i in range(1, 7): y = H * i / 7; s.line([(0, y + 2 * math.sin(i)), (W, y - 2 * math.cos(i))], 1.5, 0x17100c, 60); [s.ell(x + 7 * (i % 2), y - 5, 1.1, None, 0x120c08) for x in range(8, W, 24)]


def hull(s):
    """Lembit's side, 58 m of her, her bow to the left: grey plates, rust running down from the openings along her deck, dark under the water line."""
    W, H = s.at(R['hull']); c = cloud(W, H, [(60, 5, 1.0), (140, 9, 0.7)], 9); b = cloud(W, H, [(24, 7, 1.0), (60, 20, 0.5)], 10); y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None]
    a = tone(0x7f8486, 0xa9acaa, b); low = np.clip((y - 0.53) * 26, 0, 1); a = a * (1 - low[..., None]) + tone(0x282626, 0x573b30, np.clip((b - 0.35) * 2 + (x - 0.25) * 1.2, 0, 1)) * low[..., None]
    rust = np.clip((c - 0.56) * 5, 0, 1) * np.clip(1.15 - y * 1.6, 0, 1); a = a * (1 - 0.5 * rust[..., None]) + np.array(rgb(0x7a5038), np.float32) * 0.5 * rust[..., None]; s.field(a)
    for i in range(1, 30): X = W * i / 30 + 3 * (i % 3); s.line([(X, 0), (X, H)], 0.7, 0x5b5f61, 105)
    for q in (0.2, 0.4, 0.53, 0.72): s.line([(0, H * q), (W, H * q)], 0.8, 0x565a5c, 110)
    for i in range(58): X = 30 + i * 16.9; s.rect(X, 9, X + 8, 14, 0x24282b, 60); s.rect(X, 24, X + 5, 27, 0x2b2f32, 70) if i % 2 else None
    for i in range(6): s.text(16 + 3 * i, H * 0.5 - 14 * i + 40, str(4 - i // 2), 6, 0xe6e6e0) if i % 2 == 0 else None
    s.rect(0, 0, W, 3, 0xb9bcba, 190)


def chart(s):
    W, H = s.at(R['chart']); s.rect(0, 0, W, H, 0x12274e); r = np.random.default_rng(3)
    for k, col in ((92, 0x1d3d72), (70, 0x2b5590), (48, 0x4b7fae), (26, 0xcdbb8a)): s.poly([(W * 0.6 + k * 1.3 * (1 + 0.24 * math.sin(3 * t + k) + 0.1 * math.sin(7 * t)) * math.cos(t), H * 0.62 + k * (1 + 0.2 * math.cos(2 * t + k)) * math.sin(t)) for t in np.linspace(0, 6.28, 60)], col)
    for i in range(1, 6): s.line([(W * i / 6, 0), (W * i / 6, H)], 0.6, 0x3b5f92); s.line([(0, H * i / 6), (W, H * i / 6)], 0.6, 0x3b5f92)
    for i in range(46): s.text(8 + r.random() * (W - 30), 14 + r.random() * (H - 24), str(int(4 + 60 * r.random())), 5, 0x9fc0dd)
    s.rect(0, 0, W, 4, 0xe9e2cf); s.rect(0, H - 4, W, H, 0xe9e2cf); s.rect(0, 0, 4, H, 0xe9e2cf); s.rect(W - 4, 0, W, H, 0xe9e2cf)


def shows(s):
    """Four lit cases: a chart and a sounding, a ship's profile, lines of words, a round lens."""
    for i, (a, b) in enumerate(((0x2a4f86, 0x7fb2d6), (0x3a2a6a, 0x9a86d8), (0x1d5a66, 0x7fd0cc), (0x4a2f5a, 0xd08fb4))):
        W, H = s.at(R[f'show{i}']); s.grade(0, 0, W, H, b, a); s.rect(7, 8, W - 7, 20, mix(b, 0xffffff, 0.55)); [s.rect(7, 26 + 7 * j, W - 12 - 17 * ((j * 7 + i) % 4), 29 + 7 * j, mix(b, 0xffffff, 0.35)) for j in range(4)]
        if i == 3: [s.ring(W / 2, 84, r, 3, mix(b, 0xffffff, 0.5)) for r in (10, 19, 27)]
        elif i == 0: [s.line([(6 + 4 * x, 84 + q + 9 * math.sin(x * 0.55 + i + q)) for x in range(22)], 1.4, mix(b, 0xffffff, 0.6)) for q in (-12, 0, 14)]
        else: s.poly([(8, 86), (W - 6, 82), (W - 16, 98), (17, 99)], mix(a, 0x000000, 0.45)); s.rect(W * 0.42, 70, W * 0.62, 86, mix(a, 0x000000, 0.35)); s.line([(W * 0.5, 54), (W * 0.5, 72)], 1.5, mix(a, 0x000000, 0.4))


if __name__ == '__main__':
    s = Sheet(col=0x2b2b30); dome(s); sea(s); wing(s); wreck(s); hull(s); chart(s); shows(s)
    s.done(os.environ.get('ART') or os.path.join(ROOT, 'public', 'data', 'tln', 'bake', 'halls', 'lennusadamart.webp'))
