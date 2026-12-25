"""Close. He looks up at the boy, then at us."""

from library.armies.guns import bank, battery

s.sun("afternoon", face="enemy", fill=1.7)
s.air()
s.field()
F = lambda f: (f - 1) / (s.n - 1)
BZ = 4.6
bank(s, -40, 40, 29.4, 52, BZ, gaps=(-4.6, 4.8, -11.5, 11.7))
battery(s, [(x, 32, BZ, []) for x in (-4.6, 4.8, -11.5, 11.7, -18.4, 18.6)])
s.troops("French", 200, (0, 53, 0), 24, 0, "stand", flags=lambda g, r_, k: r_ % 3 == 1 and k % 6 == 2)
for x in (-6.6, 6.2):
    s.standard("French", (x, 25.6, 0), 0.25, 15, 6.4)
n = s.actor("Napoleon", (0, 14, 0), 0.06)
s.gesture(n, (0, -9, 0, 30), (F(5), -9, 0, 30), (F(14), 0, 0, 0), (1, 1, 0, -2))
s.face(n, "closed", F(42), "smug")
s.motes(22, (-5, 5, 9, 19, 1, 8), (0.05, 0, 0.03), 0.05, color=(1, 0.45, 0.12), seed=8, power=1.5)
s.spot((0, 14, 4.6), (-3, -6, 1.0), (1, 0.84, 0.68), 330, 3)
s.cam.data.dof.use_dof = True
s.cam.data.dof.aperture_fstop = 1.8
s.mark_f(1, (0.6, 5.2, 4.0), (0.05, 14, 4.65), 46)
s.mark_f(s.n, (0.35, 6.2, 4.1), (0.05, 14, 4.7), 49)
