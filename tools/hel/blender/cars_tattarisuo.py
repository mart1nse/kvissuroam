"""Tattarisuo, where Helsinki's cars are mended, taken apart and slid about (24 Dec 2026): the youth's motor hall with its doors lit and the mopeds before it, the
practice yard beside it, black with circles in the city's air photo too, and the first of the breakers' yards on Tattarisuontie with its shells piled up.
    <Blender python> tools/hel/blender/cars_tattarisuo.py"""
from carlife import AMBER, COOL, CYAN, LIME, Life, M, PINK, WARM

L = Life('cars_tattarisuo', (6100.0, 420.0))
at = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

# ---- the motor hall: roller doors and a painted wall on the side to its yard
A, B = (6107.9, 424.1), (6137.2, 417.1); y = M.ground(6120, 424)
L.doors(at(A, B, 0.42), at(A, B, 0.97), y, 4, 2.9, name='MOOTTORIHALLI', neon=CYAN, lit=(0, 1, 3)); L.mural(at(A, B, 0.02), at(A, B, 0.38), 3.2, 'tattari')
L.mural((6096.9, 418.0), (6105.7, 415.95), 2.8, 'suo')
for i, c in enumerate((0x4f8fb0, 0xc0574f, 0xe0b25a, 0x6f8f72, 0x3f4350, 0xd9d3c4)): x, z = at((6109.6, 425.6), (6116.4, 424.0), i / 5); L.moped(x, z, 74 + 4 * (i % 3), c)
L.tyres(6122.4, 422.3, 5); L.tyres(6123.1, 422.0, 3); L.drums(6137.9, 419.4, -13); L.engine(6129.9, 421.2, 10); L.jack(6131.5, 422.4, 80)
L.trailer(6111.6, 432.6, 270, 'GRILLI', 0xf0c9a0, 0xfff2dc, PINK); L.picnic(6115.6, 435.4, 74); L.picnic(6117.0, 431.4, 100); L.rubbish(6112.6, 428.9)
L.lights([(6110.3, 428.2), (6118.8, 427.4), (6120.0, 436.6), (6110.6, 437.0)], h=3.8)

# ---- the practice yard: circles, a slalom, tall lights at two corners, what people sit on along its edge
for i, (x, z, r) in enumerate(((6022, 434, 4.6), (6034, 429, 5.4), (6047, 425.5, 4.2), (6059, 421, 5.2), (6067, 430, 4.0), (6053, 437, 6.0), (6039, 441, 4.4), (6027, 447.5, 5.2), (6066, 442, 4.8))):
    L.donut(x, z, r, 1.5 + 0.3 * (i % 3), start=i * 1.3)
L.burn((6016, 452), (6030, 436), 2.0); L.burn((6076, 418), (6062, 433), -2.4)
L.cones([(6020 + 6 * i, 456.2 - 1.33 * i) for i in range(9)])
L.flood(6005.2, 421.2, -45, 9.0, 3, throw=15, k=0.26); L.flood(6086.6, 450.6, 118, 9.0, 3, throw=15, k=0.26)
for i in range(7): x, z = at((6011.5, 444.5), (6016.5, 461.5), i / 6); L.tyres(x, z, 2 + (i * 5) % 3)
L.barrel(6045.5, 469.0); L.pallets(6043.2, 469.6, 8, 4, cushion=0xb86f86); L.chair(6047.4, 469.8, 190); L.chair(6048.7, 469.4, 170, 0xc97a8a); L.reel(6041.0, 469.4); L.cooler(6046.6, 470.4, 0); L.boombox(6041.0, 469.4, 0, y=M.ground(6041, 469.4) + 0.72)
L.banner((6052.0, 468.6), (6061.0, 467.0), 3.1, 'DRIFT', ink=0xb0407f); L.gazebo(6066.4, 463.6, 192, col=0x5f9ea8, side=0xd8c9ea)

# ---- the breaker's yard on the corner: a sheet fence, its gate to the street, shells three and four high along both sides of the way in
L.fence([(6175.0, 361.8), (6170.6, 366.0), (6173.6, 420.0), (6200.5, 414.4)], 2.3, 0x8fa3ad); L.fence([(6183.6, 359.6), (6199.5, 356.4)], 2.3, 0xa39b8f)
for i, z in enumerate((374.6, 379.4, 384.0, 388.8, 393.4, 398.2, 403.0, 407.6)): L.stack(6174.4 + 0.045 * (z - 366), z, -6 + 3 * (i % 3), 2 + (i * 7) % 3, i)
for i, z in enumerate((378.0, 382.6, 387.4, 392.0, 396.8)): L.stack(6196.4, z, 176 + 3 * (i % 3), 3 - (i % 2), i + 20)
L.wreck(6185.2, 412.2, -12, 0x6f86a0); L.wreck(6190.4, 408.8, 60, 0xb8a37a, kind='hatch'); L.wreck(6186.0, 403.4, 15, 0x9a5b52, kind='van')
L.box(6193.4, 364.0, 168, 0xb06a4a, words='PURKAAMO'); L.tyres(6187.7, 366.2, 6); L.tyres(6188.4, 366.6, 4); L.tyres(6188.0, 367.4, 5); L.engine(6198.6, 372.6, 40); L.engine(6197.4, 373.4, 100, 0x8d7f73); L.drums(6199.0, 367.6, 80, 4)
L.pylon(6185.0, 357.2, 0, 4.6, 2.4, rows=[('PURKAAMO', 0.34, AMBER, 'neon'), ('VARAOSIA', 0.24, 0xfff2dc, True)], edge=AMBER); L.flood(6173.0, 370.4, 270, 7.0, 1, col=WARM, throw=8, k=0.3)

# ---- the cars: along the yard's two long sides, noses to it, before the hall, and one that waits on the breaker's yard
L.row((6026, 465.1), (6076, 454), 3.1, 167.5, ['e30 #b3262a', '', 'volvo240 ~8f979c', 'ae86 white', 'lada #a8201a', '', 'm3 black', '', 'escort2 #e6e2d2', 'evo6 ~b9bdc2', '', 'w201 black', 'saab900 black', '', 'datsun100a #d8a13a'], 3.4)
L.row((6012, 420.6), (6070, 406.4), 3.4, -13.7, ['w201 silver', '', 'e30 ~2e3b57', '', '', 'm3 white', 'r32 ~54585f', '', 'volvo240 #7d2a2a', '', '', 'f31 cyan', 'e30 black'], 4.6)
L.car(6046.5, 432.5, 300.3, 'e30 #e9e4d8'); L.car(6128.5, 427.6, 166.8, 'hiace #9a6a3c'); L.car(6134.6, 426.2, 168.5, 'kupla #7fa6a0'); L.car(6141.6, 428, 346, 'passat black'); L.car(6185.6, 380, 354.7, 'hiace #c2ab7e')
L.S.clear((6170, 360), (6200, 355), (6202, 414), (6173, 421))
L.done()
