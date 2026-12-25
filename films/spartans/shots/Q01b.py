"""The biggest one comes down right in front of us and throws the hero back. Out of the dust, upright, hand in coat: Napoleon. Then his cannons and his flags drop out of the sky behind him."""

import random

from engine.anim import key, linear
from library.armies.guns import bank
from library.effects.comets import comet, ring

s.sun("afternoon", face="enemy", fill=1.9)
s.air()
s.field()
r = random.Random(5)
F = lambda f: (f - 1) / (s.n - 1)
HIT, BZ = 5, 4.6
NX, HX, Y = -1.75, 1.85, 14.0
bank(s, -40, 40, 29.4, 52, BZ, gaps=(-4.6, 4.8, -11.5, 11.7))
n = s.actor("Napoleon", (NX, Y, 0), 0.05)
s.only(n.mark, HIT + 1)
s.gesture(n, (0, 12, 0, 0), (F(HIT + 7), 12, 0, 0), (F(HIT + 14), -4, 0, 0), (F(HIT + 24), -4, 0, 0), (1, -6, 0, 20))
s.face(n, "closed", 0, "smug")
comet(s, (NX, Y, 0), HIT, (0.5, 0.6, -7.5), 2.0, 7000)
s.blast((NX, Y, 0), HIT, 2.3, 1)
ring(s, NX, Y, HIT, 3.4, 1.9, 14, 2.4, 0.42, 17)
s.patch([(NX, Y, 4.4), (NX + 1.9, Y - 1.3, 2.8), (NX - 2.1, Y + 1.0, 2.6)])
s.dust(
    lambda f: (
        [(NX + dx, Y - 1.6, 1.6 + 1.6 * j) for dx in (-1.6, 0, 1.6) for j in range(3)] if f in (HIT, HIT + 1) else []
    ),
    2.6,
    density=0.62,
    color=(1.15, 0.82, 0.52),
    life=13,
)
h = s.actor("Hero", (HX, Y, 0), -0.12, mood="scared", right_hand=(-1.4, -0.3, -0.2), left_hand=(1.4, -0.3, -0.2))
s.mood(h, (1, "scared"), (HIT + 12, "skeptical"), (HIT + 15, "scared"), (HIT + 27, "excited"))
UP, DN = (
    dict(right_hand=(-1.0, -1.5, 2.3), left_hand=(1.0, -1.5, 2.3)),
    dict(right_hand=(-1.4, -0.3, -0.2), left_hand=(1.4, -0.3, -0.2)),
)
EA = dict(right_hand=(-0.95, -0.45, 2.6), left_hand=(0.95, -0.45, 2.6))
for f, p, hd in (
    (1, UP, (-24, 0, 10)),
    (HIT - 1, UP, (-10, 0, 0)),
    (HIT + 5, UP, (14, 0, 0)),
    (HIT + 11, DN, (10, 0, 34)),
    (HIT + 15, DN, (10, 0, 34)),
    (HIT + 19, EA, (12, 0, 0)),
    (s.n, EA, (10, 0, 14)),
):
    s.pose_at(h, f, head=hd, **p)
for f, dx, dy, z in (
    (1, 0, 0, 0),
    (HIT, 0, 0, 0),
    (HIT + 3, 0.9, 1.6, 1.1),
    (HIT + 7, 1.2, 2.2, 0),
    (HIT + 14, 0.5, 0.8, 0),
    (s.n, 0, 0, 0),
):
    key(h.mark, f, location=(HX + dx, Y + dy, z))
# cannons, flags, men: thud, thud, thud
G = [(-4.6, 17), (4.8, 19), (-11.5, 21), (11.7, 22), (-18.4, 24), (18.6, 25)]
src = s.append("army", "Field gun • hero")
for x, f in G:
    o = s.instance(src, (x, 32, BZ), 0)
    q = (r.uniform(-0.25, 0.25), r.uniform(-0.3, 0.3), 0)
    for ff, dz, a in ((f - 8, 46, 1), (f, 0, 0.15), (f + 2, 0.9, 0.3), (f + 4, 0, 0)):
        key(o, ff, location=(x, 32, BZ + dz), rotation_euler=(q[0] * a, q[1] * a, 0))
    linear(o)
    s.only(o, max(1, f - 8))
for x, f in ((-8.6, 20), (8.2, 23)):
    o = s.standard("French", (x, 25.6, 0), 0.25, 15, 6.4)
    for ff, dz, a in ((f - 6, 40, 0.1), (f, 0, 0.10), (f + 2, 0, -0.07), (f + 4, 0, 0.03), (f + 6, 0, 0)):
        key(o, ff, location=(x, 25.6, dz), rotation_euler=(a, 0, 0.25))
    s.only(o, f - 6)
g = s.troops("French", 240, (0, 53, 0), 24, 0, "stand", flags=lambda g, r_, k: r_ % 3 == 1 and k % 6 == 2)
L = g if isinstance(g, (list, tuple)) else [g]
L = [o for o in L if hasattr(o, "location")]
print("TROOPS", type(g), len(L))
for o in L:
    z0 = o.location.z
    for f, dz in ((18, 50), (27, 0), (29, 1.2), (31, 0)):
        p = o.location.copy()
        p.z = z0 + dz
        key(o, f, location=p)
    linear(o)
    s.only(o, 18)
DU = {f: [(x + dx, 30.5, BZ) for dx in (-2, 0, 2)] for x, f in G}
DU |= {27: [(x, 49, BZ) for x in range(-22, 23, 4)]}
s.dust(lambda f: DU.get(f, []), 2.6, density=0.62, color=(1.1, 0.82, 0.55), life=20)
s.grass(-20, 20, 2, 27, 4200)
s.spot((0, 14, 4.6), (-3, -7, 1.6), (1, 0.84, 0.68), 420, 4)
s.mark_f(1, (0.2, -4.6, 3.2), (0.1, 14, 6.4), 30)
s.mark_f(HIT, (0.2, -4.4, 3.2), (0.1, 14, 5.4), 30)
s.mark_f(HIT + 11, (0.1, -3.4, 3.5), (0.05, 14, 4.9), 34)
s.mark_f(s.n, (0.1, -2.6, 4.2), (0.05, 14, 4.8), 36)
s.shake(HIT, HIT + 12, 1.0)
for _, f in G:
    s.shake(f, f + 3, 0.28, f)
s.shake(27, 32, 0.25, 9)
