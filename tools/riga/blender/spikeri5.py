"""The Spikeri quarter by Riga's Central Market, its eastern half: the three low warehouses of golden brick along the tram street, the dark roofed one behind them, the pale
plain ones built up again, the one with small gables at the corner of the canal street (warekit.store).

    /tmp/bv/bin/python tools/riga/blender/spikeri5.py
"""
from riga import Kit, Site
from tirguskit import finish
from warekit import RED, hide, store

S = Site('spikeri5', (1133.0, 1100.0), 5.0); K = {n: Kit(S.y0) for n in ('main', 'mainfine')}
ZINC, PALE, SKY, DARK = 0xa9bbc2, 0xcdd8dc, 0x8fb4e6, 0x6a6470
CREAM, SAND, LOW = 0xfae7b4, 0xe3cf9c, ((1.2, 2.6), (4.7, 6.0))


def row():
    """Along the tram street: the blue roof, the grey, the pale."""
    store(S, K, (1098.3, 1061.3), 18.0, (-11.7, 11.7), (-6.3, 6.3), 12.4, 16.5, SKY, h=3.0, rows=LOW, seed=11, gates=(1, 4), lights=4)
    store(S, K, (1131.6, 1072.1), 18.0, (-11.7, 11.7), (-6.2, 6.3), 12.35, 16.3, ZINC, rows=LOW, seed=12, gates=(2, 5), lights=4)
    w = store(S, K, (1170.6, 1085.8), 18.1, (-17.8, 17.0), (-7.3, 5.4), 12.25, 16.3, PALE, rows=LOW, vr=-0.9, seed=13, gates=(1, 4, 8), lights=6)
    t = w.t; t.box('brick', 8.6, 11.8, 4.6, 7.3, w.ground(10, 7) - 0.4, 16.8, 0xecc98c, 'bt'); t.box('paint', 8.35, 12.05, 3.6, 7.55, 16.8, 17.0, PALE, ''); t.small().box('boards', 9.5, 10.9, 7.3, 7.36, w.ground(10, 7), w.ground(10, 7) + 2.4, 0x4b4549, 'b')
    q = w.out; S.wall(*[q(*p) for p in ((8.6, 5.4), (8.6, 7.3), (11.8, 7.3), (11.8, 5.4))], top=12.0)


def back():
    """Behind them: the dark roof with one cross gable; two of pale cream brick with hardly a strip."""
    store(S, K, (1123.8, 1096.1), 18.1, (-11.7, 11.7), (-7.8, 7.8), 12.55, 16.9, DARK, s=[(0.1, 15.7)], h=3.3, rows=LOW, seed=14, gates=(1, 4), lights=4)
    store(S, K, (1158.9, 1107.4), 17.9, (-13.4, 11.0), (-7.8, 7.8), 12.75, 15.7, ZINC, wall=CREAM, red=SAND, rows=LOW, seed=15, gates=(2, 5), lights=5, strips=False)
    store(S, K, (1142.5, 1128.7), -51.2, (-12.6, 10.2), (-9.3, 9.3), 14.85, 18.9, 0x7a808a, n=[(-4.1, 17.2)], h=2.4, wall=CREAM, red=SAND, rows=((1.2, 2.5), (4.4, 5.7), (7.3, 8.4)), seed=16, gates=(1, 4), lights=4, strips=False)


def corner():
    """The one with three small gables a side, towards the river."""
    store(S, K, (1121.7, 1148.3), 33.9, (-13.8, 13.2), (-7.7, 7.7), 16.05, 19.2, PALE, ZINC, n=[(-10.0, 17.6), (0.0, 17.6), (9.4, 17.6)], s=[(-10.0, 17.6), (0.0, 17.6), (9.4, 17.6)], h=1.8, flush=1.0, rows=((1.3, 2.7), (5.0, 6.3), (8.2, 9.4)), seed=17, lights=5)


if __name__ == '__main__':
    for part in (row, back, corner): n0 = [len(k.f) for k in K.values()]; part(); print(part.__name__, *[len(k.f) - n for k, n in zip(K.values(), n0)], flush=True)
    for q in ((1172.7, 1105.9, 107.9, 2.3, 0.9), (1154.9, 1123.1, -51.2, 1.2, 3.1)): S.free(*q[:3], q[3] + 0.8, q[4] + 0.8)          # (where the map's house reaches past this one)
    hide(S, (1098.3, 1061.3), (1131.6, 1072.1), (1170.6, 1085.8), (1123.8, 1096.1), (1158.9, 1107.4), (1142.5, 1128.7), (1121.7, 1148.3)); finish(S, K)
