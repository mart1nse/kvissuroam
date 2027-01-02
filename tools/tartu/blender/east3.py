"""The farms at the west end, beyond Hobunurme: Lambriku, and the houses north and south of it, east of Tartu (2 Jan 2027; eastkit.py says how they are made and measured). Walls in the shade or
behind trees are guessed.    python east3.py (bpy 5.3.1, 4 s)"""
from eastkit import East, Site

S = Site('east3', (7605, 3965), 0.0); E = East(S); W = 0xe9e7df
B = lambda n, **o: {**{j: '' for j in range(n)}, **{int(k[1:]): v for k, v in o.items()}}
# a tall white house, boarded wine red upstairs at its corner
E.home(1429, 7577.8, 3857.8, wall=0xeae8e2, roof=(0x8f979c, 'sheet'), plinth=(.6, 0xb5b1a8), chim=[(7578, 3856)], W={3: 'z0-6@3.6-9/8f5a50:upright w2.6-4.4@4.8-6 w6.8-7.5@4.6-6 w4.1-4.9@1.6-3 d6.6-7.5@1-2.9 w8.2-9.4@1.6-2.8',
    4: 'w1.5-2.4@5.6-6.5 w2.7-3.5@5.6-6.5 w4.7-5.5@5.6-6.5 w6.6-7.4@5.6-6.5 w2.1-3.3@2.7-3.5 w6.5-7.5@2.7-3.8', 2: 'w4.1-5@2-3.4 w8.1-9@2-3.4 w10.9-13@2-3.3 w2-3.6@4.9-5.9', 1: 't3.6-5.7@1.2-3.3/2x1 w1.2-3.6@4.6-6', 5: 'w.6-3.1@2.2-3.3', 0: 'w1-2.7@1.7-3 w1.8-3@5-6'})
# Lambriku: the old house with yellowed boards and a stone foot, and the white and red one across the yard
E.home(1427, 7563, 3901.1, wall=0xd8c096, part='boards', roof=(0x9a9791, 'felt'), plinth=(.5, 0xa39c90), chim=[(7563, 3896), (7563, 3906)], frame=0xefe9dc, door=0x7a5c45, W={
    3: 'd1-2@.1-2.1 w3.6-5@1-2.1 z6-11.5@0-5/8a8072:upright b7-9.8@.1-2.2 w13.6-15@1-2.1 w17-18.4@1-2.1', 0: 'z0-10@0-3.1/a49c90:upright w2.2-3.4@1.2-2.4 w5.6-6.8@1.2-2.4', 1: 'w2.6-3.8@1-2.1 w6.4-7.6@1-2.1 b11-13.4@.1-2.2 w17-18.2@1-2.1', 2: 'w2-3.2@1-2.1 w6-7.2@1-2.1'})
E.home(1384, 7594.8, 3907.9, wall=0xe7e3d8, roof=(0x9a9791, 'felt'), plinth=(.5, 0xa39c90), chim=[(7590, 3910)], door=0x7a5c45, W={3: 'z12-20.3@0-5/8f5a50:upright w3-4.3@1-2 w6-7.3@1-2 w8.6-9.3@1-1.7 b15.6-17.4@.1-2.1', 2: 'z0-10.6@0-9/8f5a50:upright b5.2-6@.1-2.3 w3.2-5@1.6-2.5',
    4: 'w1.6-2.9@1-2.1 w5-6.3@1-2.1', 5: 'w2-3.3@1-2.1 d6.5-7.4@.1-2.1 b10-12.5@.1-2.1', 0: '', 1: 'z0-5.8@0-5/8f5a50:upright b1.5-4@.1-2.2'})
for q in ((7617, 3899, -25, 11, 6), (7578, 3887, 15, 7, 6), (7568, 3870, -20, 9, 5), (7586, 3880, 20, 7, 5)): E.shed(*q, 2.3, col=(0x8c857c, 0x9a7f6c)[int(q[0]) % 2], roof=0x9a9791, rise=1.2)
E.logs(7575, 3893, 15, 4); E.shed(7553, 3923, -25, 4, 3, 2.1, col=0x8c7a68)
# a white house under a red-brown roof, and a low one beside it
E.home(1278, 7596, 4012.2, wall=0xebe8e2, roof=(0x94604f, 'tile'), chim=[(7597, 4011)], W={6: 'w2.1-3@5.1-6.1 w5.3-6.1@5.1-6 w1.5-2.4@2.2-3 w4.6-5.4@1-2.2', 0: 'w2.4-3.4@4.8-5.8 w5-5.8@4-5.5 t3.6-6.5@.4-2.3/3x1', 7: 'w1.6-3@1-2.2 t6-8.4@.1-2.3/2x1 w9.8-11.2@1-2.2', 1: 'w2.2-3.1@1.9-2.9', 2: 'd.8-2@.5-2.9', 5: 'w.3-1@1.5-2.3', 4: 'w2.2-3.6@1-2.1'})
E.home(1256, 7646.5, 4067.7, wall=0xebe7df, roof=(0x8c8077, 'tile'), chim=[(7646, 4067)], W={4: 'w1.1-2.6@1.2-2.7 w3.7-5@1.3-2.9 w6.3-7.5@1.3-2.9 w9-10.2@1.3-2.5', 1: 'w1.8-3.2@1-2.3 w6.4-7.8@1-2.3 w4.4-5.5@4-5.1', 2: 'w4.1-5@4-4.8 w1.6-2.8@1-2.2 w6.4-7.6@1-2.2', 6: 'w1.6-2.3@1.9-2.9 d2.9-3.8@.9-2.9', 0: 'w1.2-2.4@1.4-2.5', 3: 'w.8-1.9@1-2.1'})
E.home(0, 7633.5, 4012.5, wall=0xe9e0d2, roof=(0xa08476, 'tile'), made=[(7633.5, 4012.5, -18, 14, 8, 2.6, 2.4, 'gable')], on=[(7629, 4018, 'g', 2.6, 0, 2.1), (7633, 4017, 'd', 1, .1, 2.1), (7637, 4015.5, 'w', 1.3, 1, 2.1)], chim=[(7636, 4012)])
E.home(0, 7631.5, 4060.5, wall=0xece9e2, roof=(0x6a6c6e, 'tile'), made=[(7631.5, 4061, -15, 8, 9, 2.7, 2.6, 'gable')], on=[(7632, 4066, 'g', 2.8, 0, 2.2)])
E.shed(7648.5, 4047, 20, 4.5, 4, 2.2, col=0x9a8f80); E.shed(7597, 4071, 80, 6, 4, 2.3, col=0xc4beb2, roof=0xd2d0ca, mono=True); E.shed(7591, 4078, -10, 3, 3, 2, col=0x8c857c); E.pool(7608, 4070, 1.5, .5); E.table(7627, 4078)
E.save()
