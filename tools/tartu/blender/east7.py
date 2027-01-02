"""The farm in the bend by the Põvvatu junction, and the red house south of Toonekure tee, east of Tartu (2 Jan 2027; eastkit.py says how they are made and measured).    python east7.py (bpy 5.3.1, 3 s)"""
from eastkit import East, Site

S = Site('east7', (8720, 4445), 0.0); E = East(S)
E.home(738, 8830, 4416.2, wall=0xe2d2c0, roof=(0x7e7a77, 'felt'), chim=[(8829, 4414)], plinth=(.5, 0xa39c90), W={2: 'w3.7-4.5@2.9-3.7 w1.4-2.6@1-2 w5-6.2@1-2', 1: 'w1.6-3@1-2.2 d5.4-6.4@.1-2.2 w8.6-10@1-2.2', 0: 'w2-3.2@1-2.2 w3.3-4.4@4-5', 3: 'w1.6-3@1-2.2', 4: 'w2-3.4@1-2.2 w5-6.2@1-2.2'})
E.home(589, 8804.6, 4434.4, wall=0x857b76, part='upright', roof=(0x8f8b86, 'felt'), door=0x6d6258, W={0: '', 1: 'b3-5.6@.1-2.4', 2: 'b2.4-5@.1-2.5', 3: 'w3.6-4.4@1.6-2.2 b8.2-10.8@.1-2.4'})
E.shed(8819.5, 4434, -32, 13, 6, 2.5, col=0x9a8f80, roof=0xa9a6a0, rise=1.9, doors=2); E.shed(8831, 4440, -12, 8, 9, 2.5, col=0xb5b0a4, roof=0x8b9688, rise=1.6); E.shed(8839, 4434.5, 82, 11, 4, 2.3, col=0x8c857c, roof=0x8f8b86, mono=True)
S.ground('pavers', (8808, 4424), (8810, 4423), (8814, 4428), (8811, 4430)); E.glasshouse(8855, 4416, 85, 8, 3); E.logs(8846, 4424, 85, 4)
E.home(887, 8594.2, 4471.1, wall=0xa95b4b, part='boards', roof=(0x9d9a97, 'sheet'), frame=0xf3efe6, trim=0xefe9de, plinth=(.9, 0xc2bdb4), chim=[(8594, 4470)], W={1: 'd.6-1.6@.5-2.5 w3.7-4.8@1.9-2.9 w7.9-9@1.9-2.9 w11.4-12.4@1.9-2.9', 0: 'w2.4-3.6@1.6-2.8 w6.2-7.4@1.6-2.8 w4.4-5.6@4.6-5.6',
    2: 'w2.4-3.6@1.6-2.8 w6.2-7.4@1.6-2.8 w4.4-5.6@4.6-5.6', 3: 'w2.4-3.6@1.6-2.8 d6.6-7.6@.5-2.6 w10.4-11.6@1.6-2.8'})
E.deck(E.home and dict(x=8587, z=4476.2, ux=1, uz=0, nx=0, nz=1, L=14), 11, 14, 2.5); E.glasshouse(8615, 4475.5, 0, 6, 3); E.pool(8599, 4486, 1.6, .5)
E.save()
