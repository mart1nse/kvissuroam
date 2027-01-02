"""Ringraja tee 13 to 19 and Mäe tee, the white bungalows and the dark boarded houses at the road's bend east of Tartu (2 Jan 2027; eastkit.py has the way it is made).

Measured: shapes, roofs and heights the Land Board's 3D houses; windows, doors and colours its slanted air photos of 2025 and Martin's street pictures (nos 13 to 17, June 2023);
yards its straight photo. Guessed: what stands behind the glass, the gutters, the walls no photo shows (no 19's north side), what the sheds are made of.

    python ringraja2.py          # bpy 5.3.1; some 10 s
"""
from eastkit import East, Site

S = Site('ringraja2', (8800, 3630), 0.0); E = East(S)
WHITE, TILE, BLACK = 0xe9e7df, 0x80665b, 0x3d3937
S.ground('pavers', (8700, 3566), (8712, 3563), (8733, 3574), (8730, 3580), (8713, 3588), (8709, 3604), (8703, 3606), (8699, 3590))
S.ground('pavers', (8744, 3600), (8752, 3597), (8763, 3609), (8755, 3617), (8746, 3611))

# 13: a long low house, its porch to the street
R, w = E.home(1361, 8721.4, 3598.4, wall=WHITE, roof=(0x6f5a50, 'tile'), gable=(0xd9c48f, 'upright', 3.3), chim=[(8721, 3599)], W={
    3: 'w1.8-3.2@1.1-2.7 w6.2-7.2@1.1-2.7 d8.5-9.5 w11.2-12.7@1.1-2.7 w15.2-16.1@1.1-2.7', 0: 'v5.6-6.8@4.4-5.2 w6.3-7.2@1.2-2.7 w2.4-3.6@1.2-2.5',
    2: 'v5.6-6.8@4.3-5.2 w4.2-5.1@1.5-2.7 w8.2-9.4@1.3-2.6', 1: 'd10.1-10.9 w3-4.5@1.1-2.5 w6.4-7.6@1.1-2.5 t13.9-17.3'})
E.canopy(w[3], 7.6, 10.4, 1.6, 2.55, 0x6f5a50); E.deck(w[1], 12.8, 17.7, 3.4); E.table(*E.xz(w[1], 15.3, 2), 30)

# 15: the long white bungalow with the brown-red roof
R, w = E.home(1289, 8748.2, 3626.1, wall=WHITE, roof=(TILE, 'tile'), chim=[(8747, 3625.5)], W={
    1: 'w1.6-3.2@1.1-2.5 w6-8.5@.9-2.5 d10.8-11.9 w13.7-15.2@.9-2.5 t17.3-19.8 t20.5-23.2', 0: 'w1.8-2.4@.8-2 w4-4.6@.8-2 w6.1-6.8@.8-2 v4.9-5.7@3.3-4.1', 2: 'w3-4.6@.9-2.3 w6.5-8@.9-2.3',
    3: 'd.3-1.2 w2-2.6@1.6-2.3 w3.7-4.3@1.6-2.3 w5.8-6.4@1.6-2.3 w8.4-10@1-2.5 w11.9-13.4@1-2.5 t16-18.6 w19.2-20.8@1-2.3 t21.3-23.2'})
E.canopy(w[1], 9.6, 13.2, 1.5, 2.5, TILE); E.deck(w[3], 15.4, 23.5, 4.2, col=0xa8a198, part='slabs'); E.table(*E.xz(w[3], 20, 2.4), -45); E.shed(8743, 3610, 40, 3, 2.4, col=0xa5675a, roof=0x6a5a54)

# 17: two houses in near-black upright boards
R, w = E.home(1165, 8785.4, 3688.2, wall=0x4a4340, part='upright', roof=(BLACK, 'tile'), frame=0xf1efea, plinth=(.3, 0x8f8c86), W={
    1: 'z.3-1.3@.4-3/d8d4ca:plaster z5.5-6.5@.4-3/d8d4ca:plaster t1.5-5.3@.15-2.7/4x1 w1.9-4.9@3-4.3/3x1', 4: 'z0-6.9@3.7-12/b0694c:upright w2.5-3.9@1.3-2.6', 3: 'w1.4-2.6@1.2-2.6 w6.2-7.8@1.2-2.7 w10.8-12.5@1.2-2.6',
    2: 'w.4-1.1@1.5-2.7 w1.8-2.8@1.5-2.7 w4.1-5.7@1.2-2.7 w6.7-8@1.2-2.7 d9.2-10.2/e9e6df', 0: 'w3-4.4@1.2-2.6 w8-9.4@1.2-2.6', 5: 'w3-4.4@1.2-2.6 w8-9.6@1.2-2.6'}, chim=[(8785, 3687.5, .8, 0x4b4a4b, .3)])
R, w = E.home(1205, 8800.4, 3665.4, wall=0x4a4340, part='upright', roof=(BLACK, 'tile'), frame=0xf1efea, plinth=(.3, 0x8f8c86), W={
    1: 'w1.8-2.5@1.5-2.6 w2.8-3.6@1.5-2.6 w4.4-6.7@1.1-2.6/3x1 w7.1-8.1@1.5-2.6 d8.7-9.8/e9e6df w10.6-12.8@1.1-2.6/3x1', 0: 'w2.5-4@1.1-2.5 w8.2-9.6@1.1-2.5 w14-15.6@1.1-2.5', 5: 'w.7-2@1.3-2.7 w5-6.8@1.1-2.6',
    2: 'd1.9-2.9/e9e6df t4.6-7.4', 3: 'w2-3.6@1.1-2.5 t7-10 w13-14.6@1.1-2.5'}, chim=[(8800, 3665, .8, 0x4b4a4b, .3)])
E.pool(8790, 3666, 2.6)

# 19: dark green boards, white windows
R, w = E.home(1143, 8840.8, 3699.2, wall=0x4f6255, part='upright', roof=(0x554a45, 'tile'), plinth=(.35, 0x9a968e), trim=0x56695c, chim=[(8841, 3699)], W={
    3: 'w2.3-4@1.1-2.6 w6.8-9.5@.9-2.6/3x1 w12.9-14.5@1.1-2.6 w16.6-18@1.1-2.6', 1: 'w1.8-3.7@1.1-2.6 d4.6-5.7/e9e6df w8.5-10.6@1.1-2.6', 0: 'w2-3.4@1.1-2.6 t8.2-11.4 w15-16.6@1.1-2.6', 2: 'w3-4.6@1.1-2.6 w8.6-10.2@1.1-2.6'})
E.deck(w[0], 7, 13, 3.2); E.table(*E.xz(w[0], 10, 2), 60); E.trampoline(8826, 3714)
R, w = E.home(1147, 8810.6, 3684.1, wall=0x5b4c42, part='upright', roof=(0x6b5f58, 'sheet'), frame=0xe9e6df, plinth=None, W={3: 'z.8-4.8@2.3-3.4/e4e1d8:plaster b1-3.4@0-2.2/6e5c4e d5.6-6.6', 0: 'b3-5.6@0-2.4/6e5c4e w9-10.4@1.2-2.1 w14-15.4@1.2-2.1', 2: 'w3.4-4.6@1.2-2.1 w9-10.2@1.2-2.1', 1: ''})

# Mäe tee 1, 2 and 4: white plaster, charcoal hipped tiles, glass down to the terrace
M = dict(wall=WHITE, roof=(0x4c4a4a, 'tile'), frame=0x55524f, fascia=0xd9d6ce)
R, w = E.home(1318, 8831.9, 3605.8, **M, chim=[(8832, 3606, .8, 0x4b4a4b, .3)], W={7: 'd.3-1.3 d3.1-4.1 w5.6-7@1-2.1 d8.3-9.3 t10.1-13.1/3x1 w15-15.7@1-2.2', 6: 't1.8-4.5/3x1 t6.9-9.5/3x1', 1: 'w2-2.8@1.5-2.3 w4.7-5.5@1.5-2.3', 3: 'w3-4.4@.9-2.2 w7.7-8.3@.8-2.2 w8.7-9.3@.8-2.2 w11.1-11.7@.8-2.2 w14.4-15.1@.8-2.2', 0: 'd1-1.9 g2.3-5.2@0-2.2'})
E.deck(w[6], 1.2, 9.6, 3.0, col=0xa8a198, part='slabs')
R, w = E.home(1314, 8859.5, 3637.5, **M, chim=[(8859.5, 3637, .8, 0x4b4a4b, .3)], W={4: 'w2.3-3.2@.9-2.3 t5-8/3x1 w9.2-9.9@1.3-2.3 t11.2-15/4x1', 7: 't3.6-8/4x1', 0: 'w4-4.7@1.2-2.2 w6.4-7.2@1.2-2.2', 3: 'd1.2-2.2 w4-5.2@1-2.2 w9-10.4@1-2.2', 6: 'g1-4.2@0-2.2'})
E.deck(w[4], 4.4, 15.6, 3.4, col=0xa8a198, part='slabs'); E.table(*E.xz(w[4], 13, 2.2), 20); E.trampoline(8846, 3652)
R, w = E.home(1363, 8881, 3559.3, **M, chim=[(8881, 3559, .8, 0x4b4a4b, .3)], W={5: 'w1.5-4.3@.9-1.7/3x1 t7.5-10 d14.5-15.5', 6: 't3.5-6.1 t8.6-10', 7: 'd2.3-3.3 w5-6@1.5-2.4 w10.4-11.4@1.5-2.4 w12.4-15.2@1.5-2.4/3x1', 3: 'w3.1-4.1@1.3-2.3', 4: 'w.5-1.3@1-2 g4-7.4@0-2.2 d8.4-9.4'})
E.deck(w[6], 3, 10.2, 3.2, col=0xa8a198, part='slabs')
R, w = E.home(1409, 8913.45, 3585.8, **M, chim=[(8913.5, 3586, .8, 0x4b4a4b, .3)], W={3: 'd3.2-4.1 t6-8.5@.3-2.5/3x1 w9.9-10.8@1.2-2.2 w13-14.4@1-2.2', 6: 'd8.4-9.3 w10.8-12.1@1.1-2 w13.6-14.8@1-2.1', 1: 'w.6-1.5@1-2.1 w2.9-3.9@1-2.1', 7: 'w2-3.4@1-2.2 w6.4-7.6@1-2.2', 5: 'w1.5-3.2@1-2.2'})
E.deck(w[3], 4.6, 10, 3.0, col=0xa8a198, part='slabs')
E.home(0, 8700, 3602, wall=0xcfc6b6, part='boards', roof=(0x8d8378, 'sheet'), made=[(8700, 3602, -41, 9.5, 8.5, 2.7, 2.2, 'gable')], on=[(8703.5, 3605.5, 'g', 3, 0, 2.3)])      # the garage by no 13, newer than the survey
E.save()
