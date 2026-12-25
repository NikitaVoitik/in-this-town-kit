"""Seven o'clock, seen from behind the white line: out of the low sun comes the cavalry, Napoleon in front of it, and goes straight through."""

import random

import numpy as np
from engine.anim import key, linear
from films.spartans.stage.common import N_, blur
from films.spartans.stage.marengo import AU, RID, plain, village
from library.armies import cavalry
from library.armies.herd import ROWS
from library.effects.smoke import Smoke

VR = cavalry.TRAVEL["gallop"] / cavalry.LOOP["gallop"]
HIT = 10
YL = 26.0
YF = YL - 2.5 - VR * (HIT - 1)
yN = lambda f: YF + 3 + VR * (f - 1)
eye = lambda f: (-10.5 - 0.10 * f, max(53.5, yN(f) + 21.5), 14.2 - 0.05 * f)
tgt = lambda f: (0.8, max(17.0, yN(f) - 1.0), 5.4)
for q_ in (1, 8, 14, 20, 26, s.n):
    s.mark_f(q_, eye(q_), tgt(q_), 29)
plain(s, "gold", exposure=0.22)
village(s, [(-52, -58, 0.3, 0), (-20, -84, 0.1, 3), (34, -76, -0.2, 2), (66, -50, -0.4, 1)], k=1.7)
f = np.arange(1, s.n + 2, dtype=float)[:, None]
r = np.random.default_rng(8)
n = s.actor("Napoleon", (0, 0, 0))
m = cavalry.ride(s, n, None, "gallop", yaw=N_, phase=lambda f: VR * (f - 1) / cavalry.TRAVEL["gallop"])
for k in range(1, s.n + 2):
    key(m.root, k, location=(1.2, YF + 3 + VR * (k - 1), s.z(1.2, YF + 3 + VR * (k - 1))))
linear(m.root)
for j, coat in enumerate(("dark", "bay", "black", "chestnut")):
    P = [
        (x, -9.5 * k - 2.6 * abs(x) / 9 + r.uniform(-1.4, 1.4))
        for k in range(6)
        for i, x in enumerate(np.arange(-34, 38, 4.6))
        if (i + k * 3) % 4 == j and not (k == 0 and abs(x - 1.2) < 4)
    ]
    A, B = np.array([p[0] for p in P]) + r.uniform(-0.5, 0.5, len(P)), np.array([p[1] for p in P]) + YF
    H = RID(s, np.broadcast_to(A, (s.n + 1, len(A))), B + VR * (f - 1), N_, coat)
    H.put(hero=46, flag=lambda i: j == 1 and i in (2, 9), z=s.z)
A, B = ROWS(30, 4, (0, YL), 0, 2.6, 3.4, 0.25)
w = AU(s, A, B, 0.0, "stand")
for i in range(len(A)):
    t = HIT + (B[i] - YL) / VR + 2.6 * abs(A[i]) / 9 / VR + r.uniform(-1, 1.5) - (5 if abs(A[i] - 1.2) < 4.4 else 0)
    if t < s.n + 2:
        t = max(2, int(t))
        dx = A[i] - 1.2
        ln = abs(dx) < 7.5
        sg = (
            (1 if dx > 0 else -1) if ln else (1 if r.random() < 0.5 else -1)
        )  # in his lane they go aside and stay low, so that he is always seen
        w.fling(
            i,
            t,
            (
                sg * (r.uniform(0.55, 0.85) if ln else r.uniform(0.25, 0.75)),
                r.uniform(0.30, 0.60) if ln else r.uniform(0.45, 1.0),
                r.uniform(0.26, 0.42) if ln else r.uniform(0.45, 0.85),
            ),
            spin=(r.uniform(0.12, 0.24), r.uniform(-0.14, 0.14)),
            floor=0.0,
        )
w.put(hero=44, flag=lambda i: i in (6, 24), z=s.z)
q = random.Random(4)
s.dust(
    lambda f: [(q.uniform(-26, 28), YF - 4 + VR * (f - 1) - q.uniform(0, 24), 0.6) for _ in range(3)],
    3.6,
    density=0.34,
    color=(1.5, 1.05, 0.66),
    rise=0.08,
    life=30,
    grow=2.2,
)
S = Smoke(s, lit=(1.0, 0.86, 0.62), dark=(0.62, 0.44, 0.40), power=1.15)
S.bank([(k * 10 - 40, -26 + (k % 3) * 8, 5) for k in range(9)], 7.0, 0.55)
S.done()
s.motes(70, (-20, 20, 6, 50, 1, 16), (0, 0.16, 0.05), 0.07, color=(1, 0.52, 0.16), seed=5, power=2.2)
s.shake(3, s.n, 0.34)
blur(s, 4)
