"""The farms and houses west of Vankri tee, east of Tartu (2 Jan 2027; eastkit.py says how they are made and measured). Roofs, colours and the sunny walls' openings off the Land Board's straight and
slanted air photos; the shaded and the grown-over walls are guessed, as such farms have them.    python east1.py (bpy 5.3.1, 5 s)"""
from eastkit import East, Site

S = Site('east1', (8355, 3632), 0.0); E = East(S); W = 0xe9e7df
B = lambda n, **o: {**{j: '' for j in range(n)}, **{int(k[1:]): v for k, v in o.items()}}         # (a shed or a barn: nothing is guessed into its other walls)
# a white house with a green roof, its path and its summer house in the grass
E.home(1341, 8250.4, 3596.8, wall=W, roof=(0x6f7a70, 'seam'), chim=[(8249, 3595)], W={1: 'w1.5-3@1-2.2 w5.6-7.2@1.2-2.3 d9.5-10.6@.1-2.3 w13-13.9@1.3-2.2', 5: 'w6.4-7.1@1.2-2.1 t8.4-11.3@.1-2.5/3x1', 2: 'w2.7-3.6@1.3-2.7 d4.2-5.4@.1-2.6 w6.1-7@1.5-2.6', 0: 'w2.1-3@1.3-2.7 w5.1-6@1.3-2.7'})
E.shed(8276, 3604.5, 28, 8.5, 6.5, 2.5, col=0xb8ab98, roof=0x767a74, rise=1.6); S.ground('slabs', (8257, 3592), (8259, 3594), (8270, 3602), (8271, 3600)); E.table(8265, 3594, 30)
# a white house of two storeys by the trees, sheds and cars along the drive
E.home(1348, 8370.5, 3668.1, wall=0xe3e6e2, roof=(0xbdbcb8, 'sheet'), plinth=(.9, 0xbdb9b0), chim=[(8370, 3668)], W={0: 'w2.9-4.1@5.2-6 w6.8-8@5.3-6', 7: 'w3.2-4@1-3 w4.8-5.6@1.9-2.8', 9: 'w1.5-3.8@5-5.6 w1.9-3.7@2.2-3.3', 3: 'w1.6-3.7@5-5.6 w5.2-7.3@5-5.6 w6.4-7.4@2-3.2',
    4: 'w3.3-5@4.7-6 w3.9-6.1@2.1-3.3', 6: 'w4.4-5.1@1.8-3', 1: 'd2-3@.1-2.2 w3.1-4.2@2.5-3.4', 8: 'w1.8-2.5@1.1-2.1'})
for q in ((8342, 3671, -72, 11, 5.5), (8330, 3660, 20, 4, 3), (8349, 3688, -8, 15, 5), (8362, 3686, -5, 5, 4), (8332, 3678, -60, 7, 4)): E.shed(*q, 2.3, col=(0x8c857c, 0x9a8f80, 0xa39d94)[int(q[0]) % 3], roof=(0xa9a7a2, 0x8d8a85)[int(q[1]) % 2], mono=q[3] < 8)
E.logs(8346, 3661, 20, 4); E.logs(8340, 3686, -60, 3)
# the yard of light brown roofs by the turn: a garage under a boarded gable, the house, a shed
E.home(1296, 8293.1, 3719.3, wall=0xebe7de, roof=(0xa58573, 'tile'), W={3: 'd3.8-4.6@.5-2.7 g8-10.7@0-2.5', 0: 'w3.1-4.2@1.6-2.4 w7-8.1@1.6-2.4', 2: 'w4-5.4@.9-1.9 z0-10.2@3-9/7b6858:upright w4.3-5.8@3.4-4.6'}, chim=[(8293, 3718)])
E.home(1204, 8285.4, 3744.6, wall=0xebe8e3, roof=(0xa58573, 'tile'), chim=[(8284, 3744)], W={7: 'w4-5.3@6-6.8 w6.3-7.2@3-4 w5.4-6.9@1.3-2.4 t1.5-3.5@.1-2.3', 6: 'w2.4-3.2@1.9-2.9 w4-5.2@.9-1.9', 4: 'w2.1-3.2@3.9-5 d2.2-3.2@.1-2.2', 2: 'w1.6-3.2@1-2.2', 0: 'w1.6-2.8@1.6-2.8'})
E.shed(8309, 3728, 72, 10, 8, 2.9, col=0xe5e0d6, part='render', roof=0xa58573, rise=2.6, door=0x7b6858, doors=2); E.shed(8313, 3738, 72, 7, 9, 2.6, col=0xe5e0d6, part='render', roof=0xa58573, rise=2.3)
E.shed(8315, 3746, 65, 6, 5, 2.2, col=0x6d5f54); E.table(8300, 3738, 15); E.pool(8282, 3733, 1.4, .5); S.ground('pavers', (8282, 3725), (8300, 3722), (8305, 3738), (8288, 3741))
# the long pale house under a brown hipped roof
E.home(1325, 8453, 3534.2, wall=0xe9e9ee, roof=(0x8c6456, 'tile'), chim=[(8452, 3533)], W={0: 'g.5-3.1@0-2.3 d3.6-4.5@.1-2.2 w10.9-11.7@1.1-2.4 w15.3-16.2@1.1-2.4 w20.2-21@1.1-2.4', 2: 'w2.4-3.4@1-2.3 w6.5-7.3@1-2.3', 3: 't9.5-11.2@.1-2.2/2x1 w3-4.6@1-2.2'})
# the old farm: a red brick house of two storeys at the end of its barn, board barns with grey sheets
E.home(1392, 8372.7, 3605, wall=0xb5695a, part='brick', roof=(0x8d8a86, 'felt'), chim=[(8373, 3605)], frame=0xece7dc, W={4: 'w1.3-3.1@1-2 w1.3-3.1@3.6-4.6 w6-7@6-6.5', 3: 'w.7-2.1@4.7-5.7 w.7-2.1@2.2-3.2 w3.2-4@4.7-5.6', 6: 'w1.9-3@4.5-5.8 w1.7-3.6@2-3.2 d.1-1@.9-2.6', 5: 'w2.3-3.6@1.8-3 w7.7-9.1@1.8-3', 2: 'b1-3@.1-2.6', 0: '', 1: ''})
E.home(1341, 8362.3, 3589.7, wall=0x8e857a, part='upright', roof=(0x85837f, 'felt'), door=0x6d6258, plinth=(.5, 0xa19b92), W=B(4, w2='b4-6.6@.1-2.6 b11-13.6@.1-2.6', w0='w1.4-3.8@1.6-2.5 w14-14.9@1.2-2'))
E.home(1323, 8381, 3575.8, wall=0xa39b98, part='upright', roof=(0x6f6d6c, 'felt'), chim=[(8383, 3574), (8376, 3577)], frame=0xe6e1d6, W={4: 'w3-4.2@1-2.1 w6.6-8.2@1-2.1 w9.4-10.3@1-2 d11.5-12.4@.1-2.1', 9: 'd1.9-2.8@.1-2.1 w3.3-4.6@1-2.1', 0: 'w1.8-3@1-2.2'})
E.home(1323, 8351.6, 3577.6, wall=0x92867a, part='upright', roof=(0x85837f, 'felt'), door=0x6d6258, W=B(4, w0='b2.8-6@.1-2.2', w3='w1-1.8@1-1.7 b6-7.6@.1-2.1'))
E.home(1321, 8346.1, 3570.2, wall=0x988c80, part='upright', roof=(0x7f7c78, 'felt'), door=0x6d6258, W=B(4, w0='b5.5-8@.1-2.4 b11-14@.1-2.4', w1='w2.6-3.6@1.5-2.2'))
E.home(1297, 8365.8, 3557.8, wall=0x9c9088, part='upright', roof=(0x9b9893, 'felt'), door=0x6d6258, W=B(4, w0='b1.4-3.4@.1-2.2 b4.3-6.9@.1-2.2 w8.4-9.1@1.2-1.9 b11.4-14@.1-2.2 b14.6-16.8@.1-2.2', w3='b1-4@.1-2.3'))
E.shed(8345, 3545, -58, 7, 3, 2.2, col=0x8c7a68); E.logs(8385, 3568, 30, 4); E.glasshouse(8331, 3562, 65, 6, 3); E.glasshouse(8325, 3566, 65, 6, 3); E.glasshouse(8459, 3623, 65, 9, 4); E.glasshouse(8466, 3637, 65, 9, 4)
E.save()
