"""The whole Math army charges him. He stands there, hand in coat. Every cannon behind him fires over his shoulders, the army comes back through the air, and out of the smoke rises one white flag."""

import random
from math import pi, sin

from engine.anim import key
from library.armies.guns import bank, battery
from library.armies.white_flag import white_flag
from mathutils import Vector as V

s.sun("afternoon", face="enemy", fill=1.9)
s.air()
s.field()
r = random.Random(11)
F = lambda f: min(1, (f - 1) / (s.n - 1))
T1, T2, BZ = 7, 17, 4.6
bank(s, -40, 40, 29.4, 52, BZ, gaps=(-4.6, 4.8, -11.5, 11.7, -18.4, 18.6))
battery(
    s,
    [(x, 32, BZ, [T1 + i // 2, T2 + i]) for i, x in enumerate((-4.6, 4.8, -11.5, 11.7, -18.4, 18.6))],
    dense=0.9,
    size=3.0,
)
s.troops("French", 240, (0, 53, 0), 24, 0, "stand", flags=lambda g, r_, k: r_ % 3 == 1 and k % 6 == 2)
for x in (-8.6, 8.2):
    s.standard("French", (x, 25.6, 0), 0.25, 15, 6.4)
n = s.actor("Napoleon", (0.2, 14, 0), 0)
s.gesture(n, (0, 4, 0, 0), (F(T1), 0, 0, 0), (1, -4, 0, 4))
s.face(n, "closed", F(22), "smug")
h = s.actor("Hero", (4.7, 14.6, 0), -0.1, mood="scared", right_hand=(-1.4, -0.3, -0.2), left_hand=(1.4, -0.3, -0.2))
D, U = (
    dict(right_hand=(-1.4, -0.3, -0.2), left_hand=(1.4, -0.3, -0.2)),
    dict(right_hand=(-0.95, -0.45, 2.6), left_hand=(0.95, -0.45, 2.6)),
)
for f, q in ((1, D), (T1 - 2, D), (T1 + 2, U), (s.n, U)):
    s.pose_at(h, f, head=(0 if q is D else 16, 0, 0), **q)
men = []
for i, (x, y) in enumerate(
    (
        (-2.9, 4.4),
        (6.1, 4.4),
        (-6.4, 7.6),
        (9.4, 7.2),
        (-8.0, 4.6),
        (11.6, 4.0),
        (-10.4, 8.2),
        (13.6, 8.0),
        (-12.0, 5.0),
        (15.6, 4.6),
        (-4.6, 2.2),
        (6.8, 1.6),
        (17.5, 6.0),
        (-14.5, 6.5),
    )
):
    o = s.one("Math", (x, y, 0), pi, "charge", (i % 4) * 0.25)
    hit = T1 + 2 + (0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 2, 3, 4, 5)[i]
    p = V((x, y - 1.6, 0))
    for f in range(1, hit):
        key(o, f, location=p + V((0, 0.30 * (f - 1), 0.35 * abs(sin(f * 0.55 + i)))))
    o.location = p + V((0, 0.30 * (hit - 1), 0))
    d = 1 if x > 0 else -1
    s.fling(
        o,
        hit,
        (-d * r.uniform(-0.22, -0.05), -r.uniform(0.14, 0.30), r.uniform(0.62, 0.92)),
        (r.uniform(-0.24, -0.13), r.uniform(-0.06, 0.06), r.uniform(-0.1, 0.1)),
        g=0.040,
    )
    men.append(o)
for i, (x, y) in enumerate(((-3.6, 6.6), (4.4, 6.0), (-5.0, 9.6), (7.4, 9.8), (-2.6, 3.4), (4.0, 2.6))):
    o = s.one("Math", (x, y, 0), pi, "charge", (i % 3) * 0.3)
    hit = T1 + 1 + i // 2
    p = V((x, y - 1.8, 0))
    for f in range(1, hit):
        key(o, f, location=p + V((0, 0.30 * (f - 1), 0.35 * abs(sin(f * 0.55 + i)))))
    o.location = p + V((0, 0.30 * (hit - 1), 0))
    d = 1 if x > 0 else -1
    s.fling(
        o,
        hit,
        (d * r.uniform(0.02, 0.10), r.uniform(-0.06, 0.06), r.uniform(0.60, 0.80)),
        (r.uniform(-0.24, -0.15), r.uniform(-0.06, 0.06), r.uniform(-0.1, 0.1)),
        g=0.036,
    )
st = s.standard("Math", (-5.6, 11.2, 0), 0.1, 11, 5)
for f, a in ((1, 0), (T1 + 2, 0), (T1 + 6, 0.5), (T1 + 10, 1.35), (s.n, 1.35)):
    key(st, f, rotation_euler=(a, 0.3 * a, 0.1))
for k, (x, y, f0, H) in enumerate(((-3.3, 8.2, 20, 8.2), (7.6, 9.4, 25, 9.0), (-8.2, 12.0, 27, 9.5))):
    w = white_flag(s, (x, y, 0), H, k, wave=False)
    for f, z, a in ((1, -11, -0.9), (f0, -11, -0.9), (f0 + 5, 0.3, 0.12), (f0 + 8, 0, -0.04)):
        key(w, f, location=(x, y, z), rotation_euler=(a, 0.06, 0))
    for f in range(f0 + 10, s.n + 1, 3):
        key(w, f, rotation_euler=(0, 0.10 * sin(f * 0.32 + k), 0.1 * sin(f * 0.2 + k)))
s.dust(
    lambda f: [(x, 7 + r.uniform(-2, 2), 0.3) for x in range(-14, 15, 4)] if f in (T1 + 3, T1 + 5) else [],
    2.0,
    density=0.5,
)
s.grass(-20, 20, 2, 27, 4200)
s.spot((0, 14, 4.6), (-3, -7, 1.6), (1, 0.84, 0.68), 420, 4)
s.mark_f(1, (0.9, -7.4, 4.2), (1.1, 14, 5.3), 30)
s.mark_f(T1, (1.0, -6.4, 4.0), (1.3, 14, 5.4), 30)
s.mark_f(s.n, (1.2, -3.8, 3.5), (1.2, 14, 5.1), 31)
s.shake(T1, T1 + 9, 0.5)
s.shake(T2, T2 + 10, 0.4, 4)
