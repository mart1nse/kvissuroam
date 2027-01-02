"""The farms west of Toonekure tee, east of Tartu (2 Jan 2027; eastkit.py says how they are made and measured). Two of them stand deep in trees: what those hide is guessed.    python east5.py (bpy 5.3.1, 3 s)"""
from eastkit import East, Site

S = Site('east5', (8490, 4172), 0.0); E = East(S); W = 0xe9e7df
# a white house with narrow windows, its round pool and terrace
E.home(821, 8531.4, 4277.5, wall=W, roof=(0x8d8b8a, 'seam'), chim=[(8531, 4276)], W={0: 'w1.2-2@1-2.6 w4.9-5.5@.5-2.4 t6.2-7.9@.1-2.6/2x1', 1: 'w2-3.1@1.1-2.4 w4.3-5.7@1.1-2.4 w8-9.4@1.1-2.4 w12-13.2@1.1-2.4', 3: 'w1.5-3@1-2.2 w5-6.3@1-2.2', 7: 'd3.6-4.5@.1-2.2 w1.2-2.5@1-2.2', 5: 'w.8-2.2@1-2.2', 2: 'w3.5-5.2@1-2.2'})
E.pool(8519.5, 4274.5, 2.3, 1); E.trampoline(8519, 4264); S.ground('pavers', (8537, 4279), (8541, 4278), (8548, 4289), (8538, 4289)); E.table(8546, 4279)
# two houses of old boards in the trees
E.home(898, 8437.9, 4255.3, wall=0x9a8b78, part='boards', roof=(0x8d8a86, 'felt'), chim=[(8438, 4254)], frame=0xe9e2d4, W={0: 'w1-2.2@1.2-2.5 w3.1-5@1.2-2.6 w5.6-7.6@1.2-2.5 w3.3-4.3@4-5.3', 4: 'd1.5-2.5@.1-2.1', 5: 'w1.4-2.6@1-2.2 w4.6-5.8@1-2.2', 1: 'w2.2-3.4@1-2.2 w6.8-8@1-2.2', 2: 'w2-3.2@1-2.2 w6-7.2@1-2.2', 3: ''})
E.home(851, 8455.2, 4249.6, wall=0x857a6e, part='upright', roof=(0x8d8a86, 'felt'), door=0x6d6258, W={0: 'd.4-1.4@.1-2.2 b4.3-7.2@.1-2.7 b10-12.6@.1-2.7 b13.3-15@.1-2.7 w16-17.9@.9-2', 3: 'w1.2-2@1.6-2.3', 1: '', 2: ''})
E.shed(8487.5, 4251.5, 75, 9, 5, 2.3, col=0x8c857c, roof=0xa9a7a2, mono=True); E.logs(8484, 4262, 80, 4)
E.home(1039, 8451.5, 4050.9, wall=0xb5a08c, part='boards', roof=(0x77797a, 'felt'), chim=[(8451, 4050)], frame=0xf1ece0, plinth=(.4, 0xa39c90), W={1: 'w3-4.1@1.2-2.5 w6.3-7.4@1.2-2.5', 0: 'w2-3.2@1-2.3 d5.4-6.4@.1-2.2 w7.3-8.3@1-2.3', 2: 'w3-4.2@1-2.3 w4.2-5.3@4-5', 3: 'w1.8-3@1-2.3 w6.2-7.4@1-2.3'})
E.shed(8416, 4043.5, -45, 9, 5, 2.4, col=0x8c857c, roof=0xa29f99, rise=1.2); E.shed(8432, 4044, -40, 8, 6, 2.5, col=0x9a8f80, roof=0x85837f, rise=1.5); E.shed(8422, 4066, 30, 9, 6, 2.4, col=0xb5b0a4, roof=0xc0beb8, mono=True)
E.save()
