"""What stands beside Biķernieki's rallycross track, read off Martin's three recordings frame by frame (27 Dec 2026; f1, f2, f3 at 4 pictures a second)
and off street photographs of 2024 to 2026: m = metres from the line the way it is driven, side L or R, d = metres past that side's border.
Nothing of what it says is in the build but these figures; the firms' names on the real banners are left out (rx/banners.py has ours).
rx/plan.py makes the game's list of it."""

# side, from, to, how far out it begins, how wide, how high at its back, metres a block, look, level behind it
KERBS = [
    ('L', 96, 119, 0.0, 0.85, 0.07, 1.0, 'redwhite', 0), ('R', 126, 151, 0.0, 0.8, 0.06, 1.0, 'redwhite', 0), ('L', 160, 196, 0.0, 0.7, 0.05, 1.0, 'worn', 0),
    ('L', 309, 345, 0.0, 0.85, 0.07, 1.0, 'redwhite', 0), ('R', 352, 381, 0.0, 0.7, 0.05, 1.0, 'worn', 0), ('R', 426, 466, 0.0, 0.75, 0.05, 1.0, 'worn', 0),
    ('L', 466, 511, 0.0, 0.9, 0.07, 1.0, 'redwhite', 0), ('R', 956, 989, 0.0, 0.85, 0.07, 1.0, 'redwhite', 0), ('R', 1090, 1117, 0.0, 0.85, 0.07, 1.0, 'redwhite', 0),
]

# kind, side, [m, d, m, d ...]
RUNS = [
    # ---- the first bend and the way out of it
    ('rxyellow', 'L', [88, 1.5, 100, 1.2, 116, 1.2, 126, 1.6]),
    ('rxwhite', 'R', [128, 1.3, 151, 1.3]),
    ('rxwater1', 'L', [130, 2.4, 160, 2.2, 192, 2.6]),
    ('rxcoral', 'R', [228, 3.0, 254, 2.6, 292, 2.8]), ('catch', 'R', [228, 4.4, 254, 4.0, 292, 4.2]),
    # ---- left, into the wood
    ('rxpink', 'L', [306, 1.5, 320, 1.2, 342, 1.3]),
    ('rxboard1', 'R', [332, 2.4, 348, 2.2, 364, 2.0]),
    ('rxblue', 'R', [366, 1.6, 396, 1.6]), ('rxnight', 'R', [396, 1.6, 426, 1.6]), ('rxteal', 'R', [426, 1.6, 461, 1.6]), ('catch', 'R', [366, 3.0, 461, 3.0]),
    ('rxbank', 'L', [350, 2.0, 396, 2.0]), ('rxwater2', 'L', [397, 2.0, 407, 2.0]), ('rxbank', 'L', [408, 2.0, 432, 2.0]), ('rail3', 'L', [434, 1.8, 458, 1.6]),
    # ---- the hairpin in the wood
    ('rxbank', 'L', [464, 1.4, 514, 1.3]),
    ('panel', 'R', [470, 1.4, 482, 1.0, 489, 0.6, 500, 0.6, 505, 1.1, 508.5, 1.15]), ('catch', 'R', [470, 1.72, 482, 1.32, 489, 0.9, 500, 0.9, 505, 1.42, 508.5, 1.47]),
    ('rxviolet', 'R', [509, 1.15, 530, 1.4]),
    # ---- the pale part begins: on past the gravel, up to the jump
    ('rail3', 'R', [530, 1.2, 561, 1.0]), ('rxrail', 'R', [561, 1.0, 606, 1.0]), ('rail3', 'R', [606, 1.0, 634, 1.0]),
    ('rail3', 'L', [530, 3.6, 590, 4.0, 670, 4.0]), ('catch', 'L', [530, 5.0, 590, 5.4, 670, 5.4]),
    ('rail3', 'R', [634, 1.2, 670, 1.6, 810, 1.6]), ('catch', 'R', [634, 2.7, 670, 3.0, 810, 3.0]),
    ('rail3', 'L', [670, 4.0, 720, 2.6, 810, 2.6]), ('rxscreen', 'L', [718, 6.4, 782, 6.4]),
    # ---- the hairpin by the pines
    ('rxrail', 'L', [824, 1.1, 852, 1.0, 882, 1.1]),
    ('belttyres', 'R', [812, 1.8, 852, 2.0, 900, 1.7]), ('catch', 'R', [812, 3.4, 852, 3.6, 900, 3.3]),
    # ---- the north straight, the lanes part
    ('rail3', 'L', [888, 3.0, 898, 3.8, 936, 3.8]), ('rxrail', 'R', [901, 1.4, 946, 1.3]),
    ('rxyellow', 'L', [950, 1.6, 970, 1.5, 993, 1.5]),
    ('rxwhite', 'R', [960, 1.3, 988, 1.3]),
    ('rxbluewall', 'L', [997, 1.1, 1030, 1.0, 1080, 1.0]),
    ('tyrestack', 'R', [1002, 2.0, 1024, 2.2]), ('tyrestack', 'R', [1044, 2.2, 1066, 2.0]),
    # ---- the right hander, the S, the last long left
    ('rxyellow', 'L', [1082, 1.4, 1102, 1.6, 1123, 1.4]), ('rxnight', 'R', [1094, 1.4, 1114, 1.3]),
    ('rxblocks', 'L', [1125, 1.3, 1166, 1.2]),
    ('rxwater1', 'L', [1168, 1.3, 1219, 1.2]), ('rxbluewall', 'L', [1220, 1.1, 1242, 1.1]),
    ('rxwater1', 'R', [1170, 5.0, 1232, 5.0]),
    # ---- the other lane is shut at both ends (Martin: "joker not needed")
    ('rxblocks', 'L', [993, 1.5, 997, 1.2]),
]

# model, m, side, d, where its front looks: road, on (to who comes), away, along; or degrees from the driving direction; note
THINGS = [
    ('rxarm', 3.0, 'L', 1.6, 'on'), ('rxfinish', -6.0, 'L', 2.4, 'road'),
    ('rxsplit', 86.0, 'L', 1.4, 'on'), ('rxwrap', 128.0, 'L', 1.6, 'on'), ('rxflex', 97, 'L', 1.0, 'on'), ('rxflex', 117.5, 'L', 1.0, 'on'),
    ('rxlight', 80, 'R', 4.0, 'on'), ('rxflag1', 150, 'L', 4.4, 'road'), ('rxflag2', 160, 'L', 4.6, 'road'), ('rxflag1', 170, 'L', 4.6, 'road'),
    ('rxtent', 178, 'L', 6.0, 'road'), ('rxtentw', 184, 'L', 6.0, 'road'),
    ('rxwrap', 304, 'L', 1.6, 'on'), ('rxwrap', 344.5, 'L', 1.5, 'on'), ('rxflex', 311, 'L', 1.05, 'on'), ('rxlight', 329, 'R', 3.0, 'on'),
    ('rxhut', 368, 'L', 5.0, 'road'), ('rxflag2', 360, 'L', 4.4, 'road'), ('rxwrap', 462.5, 'L', 1.5, 'on'), ('rxcage', 520, 'R', 3.2, 'road'), ('rxwire', 466, 'R', 2.4, 'on'),
    ('rxlight', 464, 'R', 4.0, 'on'), ('rxflex', 468, 'L', 1.1, 'on'), ('rxflex', 512, 'L', 1.1, 'on'),
    ('rxlift', 596, 'R', 5.0, 'road'), ('rxflag1', 570, 'R', 3.0, 'road'), ('rxflag2', 586, 'R', 3.0, 'road'),
    ('rxjump', 702, 'R', 3.4, 'on'), ('rxjet', 744, 'L', 3.4, 'road'), ('rxjet', 744, 'R', 2.2, 'road'), ('rxflag1', 736, 'R', 4.0, 'road'), ('rxflag2', 742, 'R', 4.0, 'road'), ('rxflag1', 748, 'R', 4.0, 'road'),
    ('rxlight', 808, 'L', 3.6, 'on'), ('rxcage', 876, 'R', 5.0, 'road'), ('rxwrap', 822, 'L', 1.2, 'on'), ('rxwrap', 884, 'L', 1.2, 'on'),
    ('rxsplit', 947, 'L', 1.7, 'on'), ('rxwrap', 958.5, 'R', 1.4, 'on'), ('rxsplit', 990, 'R', 1.4, 'on'), ('rxflex', 954, 'R', 1.1, 'on'), ('rxlight', 970, 'L', 3.0, 'on'),
    ('rxtent', 1076, 'R', 7.0, 'road'), ('rxflag2', 1068, 'R', 5.0, 'road'), ('rxflex', 1089, 'R', 1.05, 'on'), ('rxwrap', 1092, 'R', 1.5, 'on'),
    ('rxbig', 1244, 'L', 9.0, 'road'), ('rxflag1', 1226, 'L', 4.4, 'road'), ('rxflag2', 1235, 'L', 4.4, 'road'), ('rxflag1', 1254, 'L', 4.4, 'road'), ('rxlight', 1200, 'R', 6.0, 'on'),
]

# look, how wide, side, [m, d ...]: white is the border's own line (plan.py lays it where no other tarmac joins)
LINES = [('white', 0.32, 'L', [1216, -0.3, 1270, -0.3])]
# three rows of boxes before the line: [m of the box's head, q to the right of the middle]
GRID = [(-8 - 8 * r, q) for r in range(4) for q in ((-3.4, 0.0, 3.4) if r % 2 == 0 else (-1.7, 1.7))]

# where the pale mix of minerals and cement lies on the road, everything else is tarmac: [from, to], sharp seams across it; and the ground beside it
PALE = [[500, 950], [996, 1096]]
# places a car's wheels threw it about: brown strips along the borders [side, from, to, wide]
STREWN = [('L', 500, 670, 2.6), ('R', 504, 670, 1.0), ('L', 670, 820, 2.2), ('R', 670, 820, 1.4), ('R', 820, 896, 1.7), ('L', 826, 880, 0.9), ('L', 888, 950, 2.4), ('R', 896, 950, 1.2), ('R', 996, 1090, 1.8), ('L', 996, 1082, 0.9)]
