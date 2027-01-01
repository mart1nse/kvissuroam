"""What stands beside Biķernieki's rallycross track, read off Martin's three recordings frame by frame (27 Dec 2026; f1, f2, f3 at 4 pictures a second)
and off street photographs of 2024 to 2026: m = metres from the line the way it is driven, side L or R, d = metres past that side's border.
Nothing of what it says is in the build but these figures; the firms' names on the real banners are left out (rx/banners.py has ours).
rx/plan.py makes the game's list of it."""

# side, from, to, how far out it begins, how wide, how high at its back, metres a block, look, level behind it
KERBS = [
    ('L', 96, 119, 0.0, 0.85, 0.07, 1.0, 'redwhite', 0), ('R', 126, 151, 0.0, 0.8, 0.06, 1.0, 'redwhite', 0), ('L', 160, 196, 0.0, 0.7, 0.05, 1.0, 'worn', 0),
    ('L', 279, 315, 0.0, 0.85, 0.07, 1.0, 'redwhite', 0), ('R', 322, 351, 0.0, 0.7, 0.05, 1.0, 'worn', 0), ('R', 396, 436, 0.0, 0.75, 0.05, 1.0, 'worn', 0),
    ('L', 436, 481, 0.0, 0.9, 0.07, 1.0, 'redwhite', 0), ('R', 926, 959, 0.0, 0.85, 0.07, 1.0, 'redwhite', 0), ('R', 1060, 1087, 0.0, 0.85, 0.07, 1.0, 'redwhite', 0),
]

# kind, side, [m, d, m, d ...]
RUNS = [
    # ---- the first bend and the way out of it
    ('rxyellow', 'L', [88, 1.5, 100, 1.2, 116, 1.2, 126, 1.6]),
    ('rxwhite', 'R', [128, 1.3, 151, 1.3]),
    ('rxwater1', 'L', [130, 2.4, 160, 2.2, 192, 2.6]),
    ('rxcoral', 'R', [198, 3.0, 224, 2.6, 262, 2.8]), ('catch', 'R', [198, 4.4, 224, 4.0, 262, 4.2]),
    # ---- left, into the wood
    ('rxpink', 'L', [276, 1.5, 290, 1.2, 312, 1.3]),
    ('rxboard1', 'R', [302, 2.4, 318, 2.2, 334, 2.0]),
    ('rxblue', 'R', [336, 1.6, 366, 1.6]), ('rxnight', 'R', [366, 1.6, 396, 1.6]), ('rxteal', 'R', [396, 1.6, 431, 1.6]), ('catch', 'R', [336, 3.0, 431, 3.0]),
    ('rxbank', 'L', [320, 2.0, 366, 2.0]), ('rxwater2', 'L', [367, 2.0, 377, 2.0]), ('rxbank', 'L', [378, 2.0, 402, 2.0]), ('rail3', 'L', [404, 1.8, 428, 1.6]),
    # ---- the hairpin in the wood
    ('rxbank', 'L', [434, 1.4, 484, 1.3]),
    ('panel', 'R', [440, 1.4, 452, 1.0, 459, 0.6, 470, 0.6, 475, 1.1, 478.5, 1.15]), ('catch', 'R', [440, 1.72, 452, 1.32, 459, 0.9, 470, 0.9, 475, 1.42, 478.5, 1.47]),
    ('rxviolet', 'R', [479, 1.15, 500, 1.4]),
    # ---- the pale part begins: on past the gravel, up to the jump
    ('rail3', 'R', [500, 1.2, 531, 1.0]), ('rxrail', 'R', [531, 1.0, 576, 1.0]), ('rail3', 'R', [576, 1.0, 604, 1.0]),
    ('rail3', 'L', [500, 3.6, 560, 4.0, 640, 4.0]), ('catch', 'L', [500, 5.0, 560, 5.4, 640, 5.4]),
    ('rail3', 'R', [604, 1.2, 640, 1.6, 780, 1.6]), ('catch', 'R', [604, 2.7, 640, 3.0, 780, 3.0]),
    ('rail3', 'L', [640, 4.0, 690, 2.6, 780, 2.6]), ('rxscreen', 'L', [688, 6.4, 752, 6.4]),
    # ---- the hairpin by the pines
    ('rxrail', 'L', [794, 1.1, 822, 1.0, 852, 1.1]),
    ('belttyres', 'R', [782, 1.8, 822, 2.0, 870, 1.7]), ('catch', 'R', [782, 3.4, 822, 3.6, 870, 3.3]),
    # ---- the north straight, the lanes part
    ('rail3', 'L', [858, 3.0, 868, 3.8, 906, 3.8]), ('rxrail', 'R', [871, 1.4, 916, 1.3]),
    ('rxyellow', 'L', [920, 1.6, 940, 1.5, 963, 1.5]),
    ('rxwhite', 'R', [930, 1.3, 958, 1.3]),
    ('rxbluewall', 'L', [967, 1.1, 1000, 1.0, 1050, 1.0]),
    ('tyrestack', 'R', [972, 2.0, 994, 2.2]), ('tyrestack', 'R', [1014, 2.2, 1036, 2.0]),
    # ---- the right hander, the S, the last long left
    ('rxyellow', 'L', [1052, 1.4, 1072, 1.6, 1093, 1.4]), ('rxnight', 'R', [1064, 1.4, 1084, 1.3]),
    ('rxblocks', 'L', [1095, 1.3, 1136, 1.2]),
    ('rxwater1', 'L', [1138, 1.3, 1189, 1.2]), ('rxbluewall', 'L', [1190, 1.1, 1212, 1.1]),
    ('rxwater1', 'R', [1140, 5.0, 1202, 5.0]),
    # ---- the other lane is shut at both ends (Martin: "joker not needed")
    ('rxblocks', 'L', [963, 1.5, 967, 1.2]),
]

# model, m, side, d, where its front looks: road, on (to who comes), away, along; or degrees from the driving direction; note
THINGS = [
    ('rxarm', 3.0, 'L', 1.6, 'on'), ('rxfinish', -6.0, 'L', 2.4, 'road'),
    ('rxsplit', 86.0, 'L', 1.4, 'on'), ('rxwrap', 128.0, 'L', 1.6, 'on'), ('rxflex', 97, 'L', 1.0, 'on'), ('rxflex', 117.5, 'L', 1.0, 'on'),
    ('rxlight', 80, 'R', 4.0, 'on'), ('rxflag1', 150, 'L', 4.4, 'road'), ('rxflag2', 160, 'L', 4.6, 'road'), ('rxflag1', 170, 'L', 4.6, 'road'),
    ('rxtent', 178, 'L', 6.0, 'road'), ('rxtentw', 184, 'L', 6.0, 'road'),
    ('rxwrap', 274, 'L', 1.6, 'on'), ('rxwrap', 314.5, 'L', 1.5, 'on'), ('rxflex', 281, 'L', 1.05, 'on'), ('rxlight', 299, 'R', 3.0, 'on'),
    ('rxhut', 338, 'L', 5.0, 'road'), ('rxflag2', 330, 'L', 4.4, 'road'), ('rxwrap', 432.5, 'L', 1.5, 'on'), ('rxcage', 490, 'R', 3.2, 'road'), ('rxwire', 436, 'R', 2.4, 'on'),
    ('rxlight', 434, 'R', 4.0, 'on'), ('rxflex', 438, 'L', 1.1, 'on'), ('rxflex', 482, 'L', 1.1, 'on'),
    ('rxlift', 566, 'R', 5.0, 'road'), ('rxflag1', 540, 'R', 3.0, 'road'), ('rxflag2', 556, 'R', 3.0, 'road'),
    ('rxjump', 672, 'R', 3.4, 'on'), ('rxjet', 714, 'L', 3.4, 'road'), ('rxjet', 714, 'R', 2.2, 'road'), ('rxflag1', 706, 'R', 4.0, 'road'), ('rxflag2', 712, 'R', 4.0, 'road'), ('rxflag1', 718, 'R', 4.0, 'road'),
    ('rxlight', 778, 'L', 3.6, 'on'), ('rxcage', 846, 'R', 5.0, 'road'), ('rxwrap', 792, 'L', 1.2, 'on'), ('rxwrap', 854, 'L', 1.2, 'on'),
    ('rxsplit', 917, 'L', 1.7, 'on'), ('rxwrap', 928.5, 'R', 1.4, 'on'), ('rxsplit', 960, 'R', 1.4, 'on'), ('rxflex', 924, 'R', 1.1, 'on'), ('rxlight', 940, 'L', 3.0, 'on'),
    ('rxtent', 1046, 'R', 7.0, 'road'), ('rxflag2', 1038, 'R', 5.0, 'road'), ('rxflex', 1059, 'R', 1.05, 'on'), ('rxwrap', 1062, 'R', 1.5, 'on'),
    ('rxbig', 1214, 'L', 9.0, 'road'), ('rxflag1', 1196, 'L', 4.4, 'road'), ('rxflag2', 1205, 'L', 4.4, 'road'), ('rxflag1', 1224, 'L', 4.4, 'road'), ('rxlight', 1170, 'R', 6.0, 'on'),
]

# look, how wide, side, [m, d ...]: white is the border's own line (plan.py lays it where no other tarmac joins)
LINES = [('white', 0.32, 'L', [1186, -0.3, 1240, -0.3])]
# three rows of boxes before the line: [m of the box's head, q to the right of the middle]
GRID = [(-8 - 8 * r, q) for r in range(4) for q in ((-3.4, 0.0, 3.4) if r % 2 == 0 else (-1.7, 1.7))]

# where the pale mix of minerals and cement lies on the road, everything else is tarmac: [from, to], sharp seams across it; and the ground beside it
PALE = [[470, 920], [966, 1066]]
# places a car's wheels threw it about: brown strips along the borders [side, from, to, wide]
STREWN = [('L', 470, 640, 2.6), ('R', 474, 640, 1.0), ('L', 640, 790, 2.2), ('R', 640, 790, 1.4), ('R', 790, 866, 1.7), ('L', 796, 850, 0.9), ('L', 858, 920, 2.4), ('R', 866, 920, 1.2), ('R', 966, 1060, 1.8), ('L', 966, 1052, 0.9)]
