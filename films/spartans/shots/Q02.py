"""The smoke is still in the air. He measures, from the hat straight across to his own chin."""

from library.armies.guns import bank, battery

s.sun("afternoon", face="enemy", fill=1.9)
s.air()
s.field()
F = lambda f: (f - 1) / (s.n - 1)
BZ = 4.6
bank(s, -40, 40, 29.4, 52, BZ, gaps=(-4.6, 4.8, -11.5, 11.7))
battery(s, [(x, 32, BZ, []) for x in (-4.6, 4.8, -11.5, 11.7, -18.4, 18.6)])
s.troops("French", 240, (0, 53, 0), 24, 0, "stand", flags=lambda g, r_, k: r_ % 3 == 1 and k % 6 == 2)
for x in (-8.6, 8.2):
    s.standard("French", (x, 25.6, 0), 0.25, 15, 6.4)
s.fog([(x, 24 + (x % 5), 4.5) for x in range(-20, 21, 5)], 7, 0.10, 0.05, (1, 0.78, 0.62))
n = s.actor("Napoleon", (-1.75, 14, 0), 0.08)
s.gesture(n, (0, 0, 0, 0), (F(10), 0, 0, 0), (F(17), -9, 0, 34), (1, -9, 0, 36))
h = s.actor("Hero", (1.85, 14, 0), -0.12, mood="skeptical")
r_ = (1.45, -0.3, -0.2)
for f, hd, rh in (
    (1, (6, 0, -28), (-2.1, -0.3, 3.25)),
    (6, (8, 0, -32), (-2.55, -0.35, 3.12)),
    (11, (8, 0, -32), (-2.55, -0.35, 3.12)),
    (17, (4, 0, -8), (-1.30, -1.05, 3.12)),
    (s.n, (2, 0, -2), (-1.22, -1.05, 3.12)),
):
    s.pose_at(h, f, head=hd, left_hand=r_, right_hand=rh)
s.grass(-20, 20, 2, 27, 4200)
s.spot((0, 14, 4.6), (-3, -7, 1.6), (1, 0.84, 0.68), 420, 4)
s.mark_f(1, (0.1, -2.6, 4.6), (0.05, 14, 4.1), 40)
s.mark_f(s.n, (0.05, -1.6, 4.6), (0.05, 14, 4.2), 41)
