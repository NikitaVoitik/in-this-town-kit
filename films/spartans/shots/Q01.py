"""Three kids run from three exam armies, and between each of them and his exam a commander falls out of the burning sky: Kai's Viking, Leo's Xerxes, Max's Caesar. The impact throws the exam soldiers into the air. Three hits, three cuts."""

import random
from math import sin

from engine.anim import key
from library.effects.comets import comet, land
from library.people.greeks.kings import xerxes

s.sun("afternoon", face="enemy", fill=1.9)
s.air()
s.field()
r = random.Random(3)
F = lambda f: min(1, max(0, (f - 1) / (s.n - 1)))
X1, X2, X3 = -34.0, 0.0, 34.0
C2, C3 = 23, 46
H1, H2, H3 = 5, 28, 51
KY, Y = 13.2, 13.0
E_ = dict(right_hand=(-0.95, -0.45, 2.6), left_hand=(0.95, -0.45, 2.6))
W = dict(right_hand=(-1.7, -0.4, 3.1), left_hand=(1.7, -0.4, 3.1))
A1, A2 = (
    dict(right_hand=(-1.3, -1.2, 0.9), left_hand=(1.3, 0.5, 0.2)),
    dict(right_hand=(-1.3, 0.5, 0.2), left_hand=(1.3, -1.2, 0.9)),
)
for who, x, hit, m0, m1, f0 in (
    ("Kai", X1, H1, "scared", "happy", 1),
    ("Leo", X2, H2, "sad", "amazed", C2),
    ("Max", X3, H3, "crying", "happy", C3),
):
    k = s.actor(who, (x + 2.0, KY, 0), -0.10, mood=m0)
    s.mood(k, (1, m0), (hit + 9, m1))
    for f, p, hd in (
        (f0, A1, (0, 0, 24)),
        (f0 + 3, A2, (0, 0, 18)),
        (hit, E_, (14, 0, 0)),
        (hit + 8, E_, (12, 0, 0)),
        (hit + 13, W, (-6, 0, 24)),
        (hit + 18, W, (-10, 0, 26)),
    ):
        s.pose_at(k, f, head=hd, **p)
    for f, dy, z in (
        (max(1, f0 - 1), 2.6, 0),
        (f0, 2.4, 0),
        (f0 + 2, 1.2, 0.5),
        (hit, 0.2, 0),
        (hit + 3, -0.5, 0.9),
        (hit + 6, -0.5, 0),
        (s.n, -0.5, 0),
    ):
        key(k.mark, f, location=(x + 2.0, KY + dy, z))


def army(name, x, hit, seed):
    P = [
        (x + dx + r.uniform(-0.5, 0.5), y + r.uniform(-0.6, 0.6))
        for y, n, w in ((20.4, 5, 3.3), (24.6, 6, 3.3), (29.0, 7, 3.4))
        for dx in [(i - (n - 1) / 2) * w for i in range(n)]
    ]
    for i, (px, py) in enumerate(P):
        o = s.one(name, (px, py, 0), 0, "charge", (i * 0.37) % 1)
        L = py - Y
        at = hit + 1 + int((L - 6) * 0.35)
        for f in range(1, at):
            key(o, f, location=(px, py + 0.34 * (at - 1 - f), 0.35 * abs(sin(f * 0.55 + i))))
        key(o, at - 1, location=(px, py, 0))
        o.location = (px, py, 0)
        d = 1 if px > x else -1
        k_ = 1.0 - 0.02 * (L - 6)
        s.fling(
            o,
            at,
            (d * r.uniform(0.03, 0.16) * k_, r.uniform(0.10, 0.30), r.uniform(0.95, 1.45) * k_),
            (r.uniform(0.12, 0.24), r.uniform(-0.07, 0.07), r.uniform(-0.1, 0.1)),
            g=0.040,
        )
    s.troops(name, 72, (x, 40, 0), 8, 0, "stand", flags=lambda g, r_, q: r_ % 2 == 0 and q % 5 == 2)


army("Physics", X1, H1, 1)
army("Biology", X2, H2, 2)
army("Math", X3, H3, 3)
a = s.actor("Viking", (X1 - 1.8, Y, 0), 0.10)
land(s, a, X1 - 1.8, Y, H1, 1.7, v=(0.4, 0.5, -3.0), rise=14)
b = xerxes(s, (X2 - 1.9, Y, 0), 0.10, "arrogant")
land(s, b, X2 - 1.9, Y, H2, 1.7, v=(-0.7, 1.0, -7), drop=0.5, rise=14)
c = s.actor("Caesar", (X3 - 1.8, Y, 0), 0.10)
s.faces(c, "proud", "roar")
s.show(c, 1, 0)
s.show(c, H3 + 9, 1)
land(s, c, X3 - 1.8, Y, H3, 1.9, v=(0.8, 1.0, -7), rise=12)
st = s.standard("Math", (X3 + 5.0, 21.5, 0), -0.1, 12, 5.4)
for f, q in ((1, 0), (H3 + 1, 0), (H3 + 6, -0.5), (H3 + 12, -1.35), (s.n, -1.35)):
    key(st, f, rotation_euler=(q, 0.2 * q, -0.1))
# more of them further back, all over the valley
for x0 in (X1, X2, X3):
    for i, (x, y, h, z) in enumerate(
        (
            (-13, 66, 11, 1.2),
            (9, 58, 19, 1.1),
            (-5, 90, 26, 1.5),
            (15, 74, 34, 1.3),
            (-10, 60, 41, 1.1),
            (6, 84, 48, 1.4),
            (-15, 80, 57, 1.4),
            (11, 62, 63, 1.2),
            (-3, 72, 74, 1.3),
            (17, 96, 80, 1.6),
        )
    ):
        comet(s, (x0 + x, y, 0), h, (0.9 + 0.1 * (i % 3), 1.0, -3.2 - 0.3 * (i % 4)), z)
        s.dust(
            lambda f, x=x0 + x, y=y, h=h: (
                [(x + dx, y - 1, 1 + abs(dx) * 0.1) for dx in (-3, 0, 3)] if f in (h, h + 1) else []
            ),
            3.4,
            density=0.5,
            color=(1.1, 0.80, 0.52),
            life=26,
        )
for x in (X1, X2, X3):
    s.grass(x - 11, x + 11, 1, 24, 2600)
    s.spot((x, Y - 1, 4.8), (-3, -7, 1.6), (1, 0.84, 0.68), 420, 4)
s.mark_f(1, (X1 + 0.5, -4.2, 2.6), (X1 + 0.1, Y, 6.2), 33)
s.mark_f(H1, (X1 + 0.5, -4.0, 2.6), (X1 + 0.1, Y, 6.0), 33)
s.mark_f(C2 - 1, (X1 + 0.7, -2.6, 2.8), (X1 + 0.1, Y, 5.7), 34)
s.mark_f(C2, (X2 - 2.6, -4.2, 2.3), (X2 + 0.1, Y, 6.2), 33)
s.mark_f(H2, (X2 - 2.5, -4.0, 2.3), (X2 + 0.1, Y, 6.0), 33)
s.mark_f(C3 - 1, (X2 - 2.1, -2.6, 2.6), (X2 + 0.1, Y, 5.7), 34)
s.mark_f(C3, (X3 + 1.6, -4.6, 2.7), (X3 + 0.1, Y, 6.3), 33)
s.mark_f(H3, (X3 + 1.5, -4.2, 2.7), (X3 + 0.1, Y, 6.0), 33)
s.mark_f(s.n, (X3 + 0.4, -1.2, 3.0), (X3 + 0.0, Y, 5.5), 35)
for h, p in ((H1, 0.6), (H2, 0.6), (H3, 0.9)):
    s.shake(h, h + 10, p, h)
