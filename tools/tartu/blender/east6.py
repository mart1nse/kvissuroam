"""The houses along the gravel road to the south, east of Tartu (2 Jan 2027; eastkit.py says how they are made and measured). Walls behind trees are guessed.    python east6.py (bpy 5.3.1, 3 s)"""
from eastkit import East, Site

S = Site('east6', (7850, 4430), 0.0); E = East(S); W = 0xe9e7df
E.home(941, 7894.5, 4396.2, wall=0xeae6e0, roof=(0x9a8277, 'tile'), chim=[(7894, 4397)], W={1: 'd1.4-2.4@.1-2.2 w3.7-5@1.1-2.3 w7-8.4@1.1-2.3 w12-13.4@1.1-2.3', 2: 'w2.2-3.6@1-2.2 w5.6-7@1-2.2 w4-5.2@4-5.1', 0: 'w4.5-5.5@4.8-5.5 w1.4-2.6@1-2.2 w5.8-7@1-2.2', 3: 'w1-2.6@1-2.2 w5-6.6@1-2.2 w9.4-11@1-2.2 w12.6-14@1-2.2'})
S.ground('gravel', (7890, 4392), (7890, 4396), (7868, 4394), (7868, 4390)); E.shed(7889, 4381.5, 5, 6, 5, 2.3, col=0x6f6a60, roof=0x6e7468, rise=1.1); E.shed(7914, 4393, 5, 7, 6, 2.3, col=0x8c857c, roof=0x77797a, rise=1.2)
E.home(860, 7841.9, 4454.1, wall=0xd6c7b4, part='boards', roof=(0x8f8b85, 'felt'), chim=[(7842, 4453)], frame=0xf1ece0, plinth=(.4, 0xa39c90), W={1: 'w1.8-3.2@1-2.2 d4.6-5.5@.1-2.1 w7.4-8.8@1-2.2', 2: 'w2-3.2@1-2.3 w5.6-6.8@1-2.3 w3.8-4.9@4-5', 3: 'w2-3.3@1-2.2 w6.6-7.9@1-2.2', 0: 'w2.6-3.9@1-2.2 w5.6-6.8@1-2.2'})
E.home(863, 7806.9, 4456.9, wall=0xe0d6c8, roof=(0xc2b0aa, 'sheet'), plinth=(.4, 0xa39c90), door=0x7a6a5c, W={3: 'b3.6-5.8@.1-2.4 w8-9.2@1-2 w11.6-12.8@1-2 b14.6-17.2@.1-2.6', 0: 'z0-9@3.1-9/8d8378:upright b3-6@.1-2.7', 1: 'w3-4.2@1.2-2 w8.4-9.6@1.2-2 w13.8-15@1.2-2', 2: 'z0-9@3.1-9/8d8378:upright'})
E.shed(7825, 4433.5, -8, 8, 5, 2.3, col=0x9a8f80, roof=0xcfcdc6, mono=True); E.shed(7825.5, 4466, 85, 9, 5, 2.4, col=0xb0a594, roof=0x85837f, rise=1.4)
E.save()
