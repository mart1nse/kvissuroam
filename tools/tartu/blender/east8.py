"""The white house in its fenced field north of Ringraja tee, east of Tartu (2 Jan 2027; eastkit.py says how it is made and measured).    python east8.py (bpy 5.3.1, 3 s)"""
from eastkit import East, Site

S = Site('east8', (8885, 3387), 0.0); E = East(S)
E.home(1325, 8890.7, 3385.4, wall=0xece9e4, roof=(0x6f6f70, 'tile'), chim=[(8891, 3383)], W={5: 'w1-2@1-2.2 d3-4@.1-2.2 w4.5-5.7@1-2.2 w8.6-9.8@1-2.2', 6: 'w2.7-4.1@1.8-3 w3.5-4.6@4.6-6', 3: 'w1.6-3@1.7-2.7 d3.4-4.4@.7-2.7', 0: 'w.3-1.6@1.9-3.1 w.3-1.6@4.6-5.6', 1: 'w.2-1.6@1.8-2.8', 4: 'w2-3.4@1-2.2 w6.4-7.8@1-2.2 w4.4-5.6@4.5-5.6', 2: ''})
E.shed(8867, 3385, 90, 13, 10, 2.8, col=0x8c857c, roof=0x7e7f80, rise=2.2, doors=3, door=0xd9d8d4); E.shed(8875, 3400, 85, 4.5, 3.5, 2.2, col=0x9a8f80); S.ground('gravel', (8874, 3372), (8881, 3373), (8884, 3366), (8876, 3366)); E.table(8896, 3397)
E.save()
