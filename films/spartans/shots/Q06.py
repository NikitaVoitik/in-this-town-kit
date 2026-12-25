"""Physics: every gun wears a white flag, every soldier has his hands up. He rides along the line and doesn't even turn his head."""

import random
from math import pi

import bpy
from engine.anim import key, linear, object_in
from library.armies import cavalry
from library.armies.soldiers import posed
from library.armies.white_flag import white_flag

s.sun("storm", face="enemy", fill=1.7)
s.air()
s.field()
r = random.Random(6)
gun = s.append("army", "Physics cannon • hero")
X0, X1 = -4.4, 4.2
n = s.actor("Napoleon", (0, 0, 0))
h = s.actor("Hero", (0, 0, 0), mood="neutral")
m = cavalry.ride(
    s, n, h, "walk", yaw=pi / 2, peek=-1, phase=lambda f: (X1 - X0) * (f - 1) / (s.n - 1) / cavalry.TRAVEL["walk"]
)
for f in (1, s.n):
    key(m.root, f, location=(X0 + (X1 - X0) * (f - 1) / (s.n - 1), 11.5, 0), rotation_euler=(0, 0, pi / 2))
linear(m.root)
for k, x in enumerate((-13, -5.2, 2.6, 10.4, 18.2)):
    s.instance(gun, (x, 22, 0), 0.12 * (-1) ** k)
    white_flag(s, (x + 1.6, 20.6, 0), k=k)
P = []
for i, (z, w, nod) in enumerate(((3.5, 1.9, 0), (3.3, 2.2, 0.1), (3.6, 1.7, -0.08))):
    o = posed("Physics", (-w, -0.25, z), (w, -0.25, z), hero=True, nod=nod).finish(f"Hands up {i}")
    P.append(o.data)
    bpy.data.objects.remove(o)
for row in range(6):
    for k in range(-9, 10):
        x, y = k * 3.9 + (1.9 if row % 2 else 0), 27 + row * 4.4
        o = object_in("Hands up", P[(k * 5 + row * 3) % 3])
        o.location = (x, y, 0)
        for f in range(1, s.n + 1, 4):
            key(o, f, rotation_euler=(0, 0, r.uniform(-0.05, 0.05)))
s.troops("Physics", 220, (0, 56, 0), 22, 0, "stand", flags=lambda g, r_, k: r_ % 3 == 1 and k % 6 == 2)
s.grass(-22, 22, 2, 34, 4200)
s.spot((0, 11, 7), (-3, -8, 2), (1, 0.86, 0.72), 480, 5)
s.mark_f(1, (6.2, -5.4, 5.0), (-2.6, 14, 6.0), 31)
s.mark_f(s.n, (8.6, -5.0, 5.0), (0.6, 14, 6.0), 31)
