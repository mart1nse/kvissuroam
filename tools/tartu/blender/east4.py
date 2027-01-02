"""The farm by the north edge, Kungla, east of Tartu (2 Jan 2027; eastkit.py says how it is made and measured).    python east4.py (bpy 5.3.1, 3 s)"""
from eastkit import East, Site

S = Site('east4', (7595, 3397), 0.0); E = East(S)
E.home(1963, 7575.2, 3402.6, wall=0xcdb48a, part='boards', roof=(0xa3968c, 'felt'), plinth=(.5, 0xa39c90), chim=[(7575, 3400), (7575, 3406)], frame=0xefe9dc, door=0x7a5c45, W={1: 'w2-3.1@1.1-2.2 w5.1-6.1@1.1-2.2 w7.6-8.5@1.2-2.2 d10.7-11.6@.1-2.2', 2: 'w1.6-2.8@1-2.2 w3.3-4.3@2.6-4 w6-7.2@1-2.2',
    0: 'w2-3.2@1-2.2 w5.8-7@1-2.2 w4-5.1@3.6-4.8', 3: 'w2-3.2@1-2.2 w5.4-6.6@1-2.2 w9-10.2@1-2.2'})
E.home(1855, 7608.2, 3391.6, wall=0xe9e5db, roof=(0x9a8a80, 'felt'), plinth=None, door=0x7a6a5c, W={1: 'b.4-2.2@.1-2.3 d6.5-7.3@.1-2.2 w10-11.2@1-1.9', 3: 'b2-4.6@.1-2.3 b8.4-11@.1-2.3 w12.6-13.6@1.1-1.9', 0: '', 2: 'b2.4-5@.1-2.4'})
E.shed(7590, 3384.5, 5, 15, 7.5, 2.7, col=0x8c857c, roof=0x807b75, rise=2.2, doors=3); E.shed(7604, 3406, 10, 9, 6, 2.4, col=0xe2ddd2, part='render', roof=0xa08476, rise=1.4, doors=2); E.glasshouse(7609, 3379, 0, 8, 3); E.pool(7597, 3392.5, 2, .9)
E.logs(7601, 3384.5, 95, 4); E.logs(7578, 3388.5, 10, 4); E.table(7590, 3400)
E.save()
