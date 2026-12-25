"""The two sit on the end of the empty table with their phones, the army goes by behind them. Then what is on the phone: the mountain question, and the answer turns green."""

import random

import numpy as np
from films.spartans.stage.breakfast import feast
from films.spartans.stage.common import E_
from library.armies.herd import ROWS, Herd
from library.props.phone import phone

C = 38
s.mark_f(1, (-4.2, 114.0, 8.0), (-7.7, 134, 4.5), 38)
s.mark_f(C - 1, (-4.8, 116.0, 7.7), (-7.7, 134, 4.6), 38)
b = feast(s, eaters=False, near=(-8, 130, 16), look=dict(sunway=(-0.62, 0.48, -0.44)))
r = random.Random(5)
for who, x, md, w in (("Max", -10.6, "neutral", 0.16), ("Leo", -4.8, "happy", -0.10)):
    k = s.actor(who, (x, 133.0, 0), w, mood=md, right_hand=(-0.80, -1.50, 0.05), left_hand=(0.45, -1.62, 0.15))
    k.root.location.z = b.top - 1.52
    for sd, t in (("Left", 4), ("Right", -4)):
        s.gesture(k, (0, -84, 0, t), (1, -84, 0, t), bone=sd + "UpperLeg")
        s.gesture(k, (0, 72, 0, 0), (1, 72, 0, 0), bone=sd + "LowerLeg")
    s.gesture(k, (0, 24, 0, 6 if x < -8 else -6), (0.25, 26, 0, 8 if x < -8 else -8), (0.5, 22, 0, 0), (1, 26, 0, 4))
    p = s.prop("18 Phone")
    s.hold(p, k, "Left", (0.0, -0.42, 0.34), (-38, 0, 180))
    p.scale = [q * 0.60 for q in p.scale]
X, Y = ROWS(15, 3, (-20, 144.5), 0, 4.0, 3.9, 0.1)
f = np.arange(1, s.n + 2)[:, None]
H = Herd(s, "French", X + 0.21 * f, np.tile(Y, (s.n + 1, 1)), E_, "march", phase0=(np.arange(45) // 15 % 2) * 0.5)
H.put(hero=60, flag=lambda i: i in (19, 26))
s.spot((-7.7, 132, 6), (3, -8, 3), (1, 0.86, 0.66), 700, 4)
phone(s, (6, 112, 30), C, s.n, C + 13, C + 17)
s.cam.data.dof.use_dof = True
s.cam.data.dof.aperture_fstop = 2.0
