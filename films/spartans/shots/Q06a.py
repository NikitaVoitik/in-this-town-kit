"""Chemistry, already beaten: muskets on the ground, hands up. Kutuzov sits in Ney's own iron cage. Napoleon walks past and does not look."""

import random
from math import pi

import bpy
from engine.anim import key, object_in
from engine.mesh import Mesh
from library.armies.soldiers import posed
from library.armies.white_flag import white_flag
from library.people.generals import alexander, folding_chair, hand_to, iron_cage, kutuzov, put_in, sit
from library.people.running import run

s.sun("afternoon", face="enemy", fill=1.8)
s.air()
s.field()
r = random.Random(6)
F = lambda f: (f - 1) / (s.n - 1)
s.mark_f(1, (2.2, -4.6, 6.2), (0.7, 14, 4.9), 28)
s.mark_f(s.n, (1.0, -3.8, 5.9), (0.2, 14, 4.8), 28)
n = s.actor("Napoleon", (0, 0, 0), pi / 2 + 0.25)
run(
    s,
    n,
    lambda f: (-5.6 + 0.115 * f, 6.8),
    step=1.7,
    fwd=22,
    back=18,
    knee=24,
    bounce=0.05,
    waddle=2,
    lean=1,
    twist=3,
    pump=0,
    arms=(),
    top=0.115,
    turn=lambda f: -pi / 2 + 0.42 + pi,
)
c = iron_cage(s, (4.1, 13.2, 0), 0.16)
ch = folding_chair(s, (4.1, 13.2, 0))
k = kutuzov(s, (4.1, 13.2, 0), 0, "neutral")
sit(s, k, ch)
put_in(s, c, ch)
s.gesture(k, (0, 10, 0, 0), (F(26), 10, 0, 0), (F(40), 4, 0, 14), (1, 6, 0, 14))
a = alexander(s, (-4.9, 14.2, 0), -0.12, "shocked")
for sd, h in (("Left", 1), ("Right", -1)):
    hand_to(s, a, sd, (1, (2.0 * h, -0.5, 4.3)), (30, (2.0 * h, -0.5, 4.45)), (s.n, (2.0 * h, -0.5, 4.3)))
P = []
for i, (z, w, nod) in enumerate(((3.5, 1.9, 0), (3.3, 2.2, 0.1), (3.6, 1.7, -0.08))):
    o = posed("Chemistry", (-w, -0.25, z), (w, -0.25, z), hero=True, nod=nod).finish(f"Hands up {i}")
    P.append(o.data)
    bpy.data.objects.remove(o)
for row in range(11):
    for j in range(-9, 10):
        x, y = j * 3.9 + (1.9 if row % 2 else 0), 21 + row * 4.6
        o = object_in("Hands up", P[(j * 5 + row * 3) % 3])
        o.location = (x, y, 0)
        for f in range(1, s.n + 1, 4):
            key(o, f, rotation_euler=(0, 0, r.uniform(-0.05, 0.05)))
g = Mesh()
g.box((0, 0, 0), (0.26, 3.4, 0.30), "#6b4526", 0.06)
g.tube((0, -1.2, 0.16), (0, 3.6, 0.16), 0.10, "#aeb6c4", 8)
g.box((0, -1.9, -0.18), (0.30, 1.3, 0.52), "#5a371d", 0.08)
g.tube((0, 3.6, 0.16), (0, 5.0, 0.16), 0.05, "#dfe6f0", 6)
m = g.finish("Musket down")
M = m.data
bpy.data.objects.remove(m)
for i in range(34):  # they throw them down, one after the other
    x, y = r.uniform(-13, 13), r.uniform(15.4, 19.0)
    if 1.0 < x < 8.2 and y < 17:
        y = 18.2
    o = object_in("Musket down", M)
    w = r.uniform(0, 6.3)
    f0 = 2 + r.uniform(0, 30)
    z = 0.16 + 0.012 * i
    if f0 < 6:
        o.location = (x, y, z)
        o.rotation_euler = (0, 0, w)
        continue
    for q, (dy, dz, t) in enumerate(((4.0, 4.2, 1.2), (2.4, 4.8, 0.8), (0.6, 2.2, 0.3), (0, 0, 0))):
        key(o, f0 + 3 * q, location=(x, y + dy, z + dz), rotation_euler=(t, 0, w - 0.6 * t))
    key(o, 1, location=(x, y + 4.0, -20))
    key(o, f0 - 1, location=(x, y + 4.0, -20))
for i, (x, y) in enumerate(((-9.5, 25), (9.5, 26), (-2.0, 30), (-15, 36), (15, 37), (4.5, 41))):
    white_flag(s, (x, y, 0), 11.5, i)
s.grass(-20, 20, -3, 15, 3600)
s.spot((0, 9, 6), (-3, -9, 3), (1, 0.86, 0.70), 700, 5)
