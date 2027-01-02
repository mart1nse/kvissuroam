"""Ringraja tee 16, the farm east of the road, east of Tartu (2 Jan 2027; eastkit.py says how it is made and measured). Walls that no photo shows have guessed windows.    python ringraja16.py (bpy 5.3.1, 3 s)"""
from eastkit import East, Site

S = Site('ringraja16', (9105, 3750), 0.0); E = East(S); W = 0xe9e7df
E.home(1297, 9091.8, 3761.0, wall=0xe4c6a2, roof=(0x6c6763, 'sheet'), gable=(0x8b8680, 'upright', 3.6), chim=[(9092, 3761)], W={
    1: 'g1.2-3.8@0-2.2 g4.6-7.2@0-2.2 w3.5-5.1@4.7-5.9', 3: 'b3.9-5.2@0-2.1 w8.3-9.2@.9-1.8 b10.5-13.2@0-2.1', 0: 'w2-3.4@1-2.2 d6.4-7.4 w10-11.6@1-2.2', 2: 'w1.6-3@1.2-2.4 w5-6.6@1.2-2.4 w3.4-5@4.7-5.9'})
E.home(1305, 9111.7, 3730.3, wall=0xa59c8c, part='upright', roof=(0x8a8580, 'sheet'), yard=False, W={1: 'b19.3-21.8@0-2.2 b10-12.4@0-2.2 w4-5@1.1-1.7', 3: 'w6-7@1.1-1.7 w16-17@1.1-1.7', 0: '', 2: 'b2-4.2@0-2.2'})      # the long grey shed
E.home(1266, 9130.4, 3750.1, wall=0xdcc37a, roof=(0x77706a, 'sheet'), gable=(0x8d7c69, 'upright', 4.2), chim=[(9130, 3750)], W={
    0: 'w2.3-3.3@1.5-2.8 w5.7-6.7@1.5-2.8 v4.2-4.9@5.6-6.3', 2: 'w2-3.2@1.4-2.6 w6-7.2@1.4-2.6', 1: 'd5-6 w2-3.2@1.3-2.5 w8-9.2@1.3-2.5', 3: 'w2-3.2@1.3-2.5 w5-6.2@1.3-2.5 w8-9.2@1.3-2.5'})
E.home(1284, 9089.5, 3749.0, wall=0xa59c8c, part='upright', roof=(0x8a8580, 'sheet'), yard=False, W={0: 'b2-4.4@0-2.1', 1: 'w2-3@1-1.7', 2: '', 3: ''})
S.ground('gravel', (9098, 3740), (9122, 3742), (9120, 3762), (9104, 3766), (9098, 3758)); E.logs(9120, 3736, 20); E.glasshouse(9112, 3776, 20); E.table(9136, 3764, 20)
S.house(1260, 9086.2, 3762.1, hide=True)      # the same house, a second time in the survey
E.save()
