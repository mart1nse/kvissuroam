"""The houses along Läänejala tee and the farm in the trees west of Hobunurme, east of Tartu (2 Jan 2027; eastkit.py says how they are made and measured). Walls in the shade or behind trees are
guessed.    python east2.py (bpy 5.3.1, 4 s)"""
from eastkit import East, Site

S = Site('east2', (7740, 3712), 0.0); E = East(S); W = 0xe9e7df
# a white house and its garage under red-brown hipped roofs
E.home(1563, 7756.3, 3657.3, wall=0xeceae5, roof=(0xa0776a, 'tile'), eaves=.7, chim=[(7758, 3656)], W={4: 'w1.9-3.6@1.2-2.4 w5.6-6@.4-2.4 w7.2-7.7@.4-2.4 w10.4-12@1-2.3 w14.9-16.6@1-2.3', 3: 'w3-3.7@.9-2.1 d4.7-5.5@.1-2.2', 2: 't.9-2.6@.1-2.2/2x1 t3.2-5.1@.1-2.2/2x1',
    5: 'w1.6-3.2@1-2.3 d6-7.1@.1-2.3 w9-10.6@1-2.3 w13.4-15@1-2.3'})
E.home(1590, 7725.4, 3671.1, wall=0xeceae5, roof=(0xa0776a, 'tile'), eaves=.6, W={2: 'w3.4-4.8@.8-2 w6-7.2@.8-2 w8.5-10@.8-2', 0: 'g1.4-4.2@0-2.3 g5-7.8@0-2.3 d9.2-10.2@.1-2.2', 1: 'w2.9-4.1@1-2.1', 3: ''})
S.ground('pavers', (7723, 3664), (7729, 3667), (7743, 3643), (7737, 3641)); E.table(7756, 3667, 20)
# a white gabled house with its terrace, a big paved yard before it
E.home(1373, 7796.9, 3766.1, wall=0xebe8e0, roof=(0x857873, 'tile'), eaves=.6, chim=[(7797, 3767)], W={5: 'w1.3-2.9@1.2-2.7 t5.3-7.8@.3-2.8/2x1 w4-5.7@4.1-5.5', 1: 'w1.6-3.3@4-5.4 d2-3.2@.1-2.3', 2: 'w.8-2.4@1.1-2 w5.2-6@1.1-2.2', 0: 'w1.5-3.2@1-2.1', 3: 'w.4-2@.9-2.1 w2.9-3.8@3.2-5 w6-7.6@.9-2.1',
    4: 'w1.6-3@.9-2.1 t6.2-8.6@.1-2.3/2x1 w11.5-13.2@.9-2.1'})
S.ground('pavers', (7777, 3741), (7791, 3747), (7786, 3757), (7773, 3747)); E.shed(7766, 3748.5, -30, 6, 5, 2.4, col=0xa89c8c, roof=0xcfcdc6, mono=True); E.shed(7761.5, 3701.5, 25, 7.5, 5, 2.4, col=0x8c857c, roof=0x8f979c)
E.trampoline(7790, 3797); E.glasshouse(7806, 3817, 55, 5, 3)
# the old farm in the trees
E.home(1531, 7679.9, 3734.2, wall=0xcfc8c0, roof=(0x8f8c88, 'felt'), chim=[(7680, 3733)], door=0x6b5b4e, W={2: 'w2.2-3.7@1.2-2.5 t4.6-7.2@.2-2.5/3x1 w5.6-7.2@4.1-5.3', 8: 'w1.8-3.2@1-2.2 w5-6.4@1-2.2', 1: 'd3.9-4.9@.1-2.2 w1.3-2.5@1-2.1', 5: 'w2-3.5@1-2.2 d5-6@.1-2.2 w7.4-8.8@1-2.2', 3: '', 9: 'w2.5-4@1-2.2',
    7: 'w2-3.4@1-2.2 w6-7.4@1-2.2'})
E.shed(7652, 3729, 5, 9, 9, 2.7, col=0x8c8378, roof=0xa9a7a2, rise=1.8, doors=2); E.glasshouse(7723, 3730, -65, 7, 3.5); E.logs(7637, 3738, 85, 5); E.shed(7640, 3718, 25, 6, 4, 2.2, col=0x8c7a68); E.table(7690, 3747)
E.save()
