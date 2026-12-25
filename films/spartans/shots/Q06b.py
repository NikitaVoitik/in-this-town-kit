"""He stands before the three armies he has just beaten: Math on its knees left, Physics hands up right, and behind them Chemistry, hands up too. He says it to us."""

import random

import bpy
from engine.anim import key, object_in
from library.armies.soldiers import posed
from library.armies.white_flag import white_flag

s.sun("afternoon", face="enemy", fill=1.8)
s.air()
s.field()
r = random.Random(6)
F = lambda f: (f - 1) / (s.n - 1)
n = s.actor("Napoleon", (0, 9.5, 0), 0.04)
s.gesture(n, (0, 6, 0, -16), (F(10), 0, 0, -10), (F(24), -2, 0, 10), (F(40), -3, 0, 0), (1, -4, 0, 0))
s.face(n, "closed", F(86), "smug")
for row in range(10):
    for k in range(0, 8):
        x, y = -4.6 - k * 4.0 - (2 if row % 2 else 0), 19 + row * 4.8
        o = s.one("Math", (x, y - 0.5, -2.05), r.uniform(-0.05, 0.05), "stand", 0, hero=row < 4)
        o.rotation_euler.x = -0.48
KN = next((round((c["start"] - s.offset) * 24) for c in s.spec["cues"] if c["word"].startswith("equals")), 50) - 6


def kneel(o, f0):
    x, y, z = o.location
    w = r.uniform(-0.05, 0.05)
    for f, a in ((1, 0), (f0, 0), (f0 + 4, 0.5), (f0 + 6, 1.05), (f0 + 8, 0.97), (f0 + 10, 1)):
        key(o, f, location=(x, y - 0.5 * a, -2.05 * a), rotation_euler=(-0.42 * a, 0, w))


s.dust(
    lambda f: (
        [(x, 20 + (f - KN) * 2.2, 0.3) for x in range(-14, 15, 5) if abs(x) > 3]
        if KN + 6 <= f <= KN + 14 and f % 4 == 0
        else []
    ),
    1.7,
    density=0.35,
)
P = []
for i, (z, w, nod) in enumerate(((3.5, 1.9, 0), (3.3, 2.2, 0.1), (3.6, 1.7, -0.08))):
    o = posed("Physics", (-w, -0.25, z), (w, -0.25, z), hero=True, nod=nod).finish(f"Hands up {i}")
    P.append(o.data)
    bpy.data.objects.remove(o)
for row in range(10):
    for k in range(0, 8):
        o = object_in("Hands up", P[(k * 5 + row * 3) % 3])
        o.location = (4.6 + k * 4.0 + (2 if row % 2 else 0), 19 + row * 4.8, 0)
        kneel(o, KN + row * 1.4 + k * 0.5)
C = []
for i, (z, w, nod) in enumerate(((3.5, 1.9, 0), (3.3, 2.2, 0.1), (3.6, 1.7, -0.08))):
    o = posed("Chemistry", (-w, -0.25, z), (w, -0.25, z), hero=True, nod=nod).finish(f"Hands up C{i}")
    C.append(o.data)
    bpy.data.objects.remove(o)
for row in range(9):
    for k in range(-1 - row // 2, 2 + row // 2):
        o = object_in("Hands up", C[(k * 5 + row * 3) % 3])
        o.location = (k * 3.9 + (1.9 if row % 2 else 0), 25 + row * 4.6, 0)
        kneel(o, KN + 2 + row * 1.6 + abs(k) * 0.4)
for k, (x, y) in enumerate(((-6.5, 25), (7.0, 26), (-14, 34), (15, 35), (-4.5, 44), (5.5, 45), (-20, 48), (21, 50))):
    white_flag(s, (x, y, 0), 11.5, k)
s.grass(-20, 20, -2, 30, 4600)
s.spot((0, 9.5, 4.6), (-3, -7, 1.6), (1, 0.84, 0.68), 420, 4)
s.mark_f(1, (0.8, -6.5, 6.6), (0, 14, 5.6), 34)
s.mark_f(38, (0.6, -3.4, 5.4), (0, 11, 5.2), 38)
s.mark_f(s.n, (0.4, 1.9, 4.3), (0, 9.5, 4.75), 46)
