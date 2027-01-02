"""Houses along Vankri tee and Ringraja tee that are newer than the land survey, east of Tartu (2 Jan 2027; eastkit.py says how they are made): size, roof and colour off the straight air photo, heights and openings guessed after their
neighbours.    python vankri5.py (bpy 5.3.1, 3 s)"""
from eastkit import East, Site

S = Site('vankri5', (8820, 3800), 0.0); E = East(S); W = 0xe9e7df
T = lambda x, z, w=3: (x, z, 't', w, .1, 2.3, '3x1')
D = lambda x, z: (x, z, 'd', 1.0, .1, 2.2)
E.home(0, 8770.4, 3749.3, wall=W, roof=(0x85817c, 'seam'), eaves=.6, made=[(8770.4, 3749.3, 41, 16, 14, 3.0, 2.9, 'gable')], chim=[(8768, 3748)], solar=[(8768, 3752, 6, 2)], gable=(0x8a7764, 'upright', 3.0), on=[
    (8763, 3755, 'g', 4.6, 0, 2.3), D(8769, 3758), T(8777, 3755, 4), T(8773, 3742)])
E.home(0, 8744.5, 3778.9, wall=0xe6e2da, roof=(0x4b4747, 'seam'), made=[(8744.5, 3778.9, 43, 18, 11.5, 3.0, 3.0, 'gable')], chim=[(8746, 3779)], on=[
    (8746, 3771, 'g', 2.8, 0, 2.3), D(8750, 3775), T(8740, 3783, 4), T(8753, 3786)])
E.home(0, 8790.5, 3819.2, wall=0xe4e1db, roof=(0x5b5856, 'seam'), gable=(0x6a6866, 'upright', 3.0), made=[(8790.5, 3819.2, 41, 22, 10, 3.0, 3.1, 'gable')], chim=[(8793, 3821)], solar=[(8788, 3820, 8, 2)], on=[
    (8789, 3810, 'g', 4.6, 0, 2.3), D(8798, 3818), (8795, 3815.5, 'w', 1.6, 1, 2.2), T(8784, 3821, 4), T(8789, 3825), T(8799, 3827)])
E.home(0, 8900.5, 3875.4, wall=0xeceae4, roof=(0x6a6663, 'seam'), made=[(8901.6, 3875.4, 77, 21, 11.4, 3.3, 3.0, 'gable'), (8894.5, 3878.6, 77, 7, 7.4, 2.9, 0, 'flat')], chim=[(8903, 3874)], on=[
    (8891, 3879, 'g', 5, 0, 2.4), D(8896, 3871), T(8907, 3872, 4), T(8909, 3880), T(8899, 3865)])
E.home(0, 8804, 3705.5, wall=0xe1ddd2, roof=(0x8d8378, 'sheet'), made=[(8804, 3705.5, -45, 12.5, 10, 3.0, 2.3, 'gable')], W={0: ''}, on=[(8797, 3712, 'g', 3, 0, 2.5), (8801, 3701, 'g', 3, 0, 2.5), D(8808, 3709)])
E.home(0, 8881, 3857, wall=W, roof=(0xa3a09a, 'sheet'), made=[(8881, 3857, -48, 5.5, 5, 2.4, 1.2, 'gable')], on=[(8879, 3859, 'g', 2.6, 0, 2.1)])
E.shed(8819, 3900, 40, 8, 5, 2.4, col=0xdad7ce, mono=True, doors=2); E.shed(8881, 3935.5, 42, 6, 5, 2.3, col=0x6d675f, mono=True)
E.save()
