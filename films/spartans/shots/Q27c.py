"""The red wall rolls down the road, full of men to the edge of the picture: over the edge or away, that is all that is left to them. Behind the wall only an empty road. Then Caesar, alone at the edge, shields on every side."""

from math import atan2, cos, pi, sin, tau

import bpy
import numpy as np
from engine.anim import key, linear
from films.spartans.stage.caesar import F
from films.spartans.stage.common import W_, fr
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from films.spartans.stage.rout import litter, rout, rout_put
from library.armies.herd import ROWS, Herd, smooth

C = 27
s.mark_f(1, (31, -108, 60), (5, -36, 0), 26)
s.mark_f(C - 1, (30, -122, 58), (6, -56, 0), 26)
QX, QY = 20.6, -46.0
s.mark_f(C, (10.4, -55.0, 9.4), (QX + 0.4, QY, 3.4), 29)
s.mark_f(C + 11, (11.6, -54.6, 9.8), (QX + 2.6, QY, 2.6), 30)
s.mark_f(s.n, (13.4, -53.8, 11.0), (QX + 4.6, QY, -1.6), 30)
narrows(s, "day", clear=[(-40, 34, -190, 70)], fine=[(8, 30, -60, -34, 0.3)], focus=(46, -50))
f = F(s)
r = np.random.default_rng(8)
S = lambda f: -16.0 - (f - 1) * 1.2 - 0.042 * (f - 1) ** 2
X, Y = ROWS(20, 7, (0, 0), 0, 2.2, 3.1, 0.25)
go = np.array([S(k) for k in range(1, s.n + 2)])[:, None]
L = Herd(s, "Spartan", X, Y + go, 0.0, "charge")
L.hide(slice(None), C)
L.put(hero=0, flag=None)
R = rout(
    s.n,
    S,
    files=17,
    rows=44,
    y0=-19.0,
    late=-10,
    news=5.0,
    fall=0.40,
    north=0.42,
    south=2.0,
    seed=5,
    start=24,
    shove=0.34,
    gap=2.3,
)
Rh = rout_put(s, R, hero=0, flags=47)
for o in [o for o in bpy.data.objects if o.name.startswith("Roman herd")]:
    s.only(o, 1, C - 1)
q = np.random.default_rng(12)
X, Y = q.uniform(-18, 19, 34), q.uniform(-40, 14, 34)
D = Herd(s, "Roman", X, Y, q.uniform(-pi, pi, 34), "charge", phase0=0.25)
D.loose[:] = True
D.pitch[:] = np.where(q.uniform(0, 1, 34) < 0.7, -1, 1) * pi / 2
D.size[:] = np.where(go + 19 < Y, 1, 0)
D.put(hero=0, flag=None)
litter(s, 90, (-18, 20, -34, 14))
# the ring
P = []
for ring, (rad, k) in enumerate(((6.4, 9), (9.2, 13), (12.0, 17))):
    for i in range(k):
        a = pi * 0.5 + (i + 0.5) / k * pi + (0.0 if ring % 2 else 0)
        x, y = QX + rad * cos(a) * 1.0, QY + rad * sin(a)
        if abs((a - 3.76 + pi) % tau - pi) < (0.44, 0.62, 0.74)[ring]:
            continue
        P.append((x, y, atan2(QX - x, -(QY - y)), ring))
P = np.array(P)
c = np.clip((f - C) / 16, 0, 1)
k = 1 + 0.22 * (1 - smooth(c))
G = Herd(
    s,
    "Spartan",
    QX + (P[:, 0] - QX) * k + 2.6 * smooth((f - C) / 10),
    QY + (P[:, 1] - QY) * k,
    np.tile(P[:, 2], (s.n + 1, 1)),
    "wall",
    phase0=q.uniform(0, 1, len(P)),
)
G.mode[:] = np.where(P[:, 3] == 0, "wall", "wall2")
G.hide(slice(None), 1)
G.size[C - 1 :] = 1
G.put(hero=40, flag=None)
EX = 24.15
T1 = C + 11  # the edge of the cliff; from here he tips over his heels
a = s.actor("Caesar", (QX, QY, 0), W_)
s.faces(a, "proud", "roar")
s.show(a, 1, 0)
s.show(a, C + 5, 1)
s.hold(s.gladius(), a, "Right", rot=(135, 0, 0))
s.gesture(
    a,
    (0, -70, 0, 0),
    (fr(s, T1 - 2), -80, 0, 0),
    (fr(s, T1 + 3), -150, 0, -20),
    (fr(s, T1 + 7), -100, 0, -50),
    (1, -165, 0, -30),
    bone="RightUpperArm",
)
s.gesture(
    a,
    (0, 0, 0, 0),
    (fr(s, T1 - 2), -20, 0, 0),
    (fr(s, T1 + 2), -110, 0, 40),
    (fr(s, T1 + 6), -60, 0, 60),
    (1, -160, 0, 30),
    bone="LeftUpperArm",
)
s.gesture(
    a,
    (0, 4, 0, 40),
    (fr(s, C + 3), 4, 0, 40),
    (fr(s, C + 7), 2, 0, -40),
    (fr(s, T1), 0, 0, 0),
    (fr(s, T1 + 4), 22, 0, 0),
    (1, 10, 0, 0),
)
for g in range(1, s.n + 2):
    b = max(0, min(1, (g - C - 1) / 10))
    t = max(0, g - T1)
    hop = 0.22 * abs(sin(b * 3 * pi)) * (b < 1)
    th = min(2.3, 0.035 * t + 0.026 * t * t)
    d = max(0, t - 5)
    x = QX + (EX - QX) * b + 0.16 * d
    z = ground(min(x, EX), QY) + hop - 0.13 * d * d
    key(a.mark, g, location=(x, QY, z), rotation_euler=(-th - 0.10 * sin(b * 3 * pi) * (b < 1), 0, W_))
linear(a.mark)
for side, w in (("Left", 1), ("Right", -1)):
    s.gesture(
        a,
        (0, 0, 0, 0),
        *[(fr(s, C + 1 + q), 24 * w * sin(q / 10 * 3 * pi), 0, 0) for q in range(0, 11, 2)],
        (fr(s, T1 + 4), -20 - 14 * w, 0, 0),
        (1, -44 - 22 * w, 0, 0),
        bone=side + "UpperLeg",
    )
s.dust(
    lambda g: [(EX + 0.3, QY + e, ground(EX, QY) + 0.2) for e in (-0.8, 0.8)] if g in (T1 - 1, T1 + 2, T1 + 5) else [],
    0.9,
    density=0.7,
)
s.spot((QX, QY, 5.4), (-6, -8, 4), (1, 0.84, 0.66), 520, 4)
