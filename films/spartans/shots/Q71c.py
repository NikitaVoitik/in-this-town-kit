"""Alone in a ring of bayonets. One goes flying to the left, one to the right, one over his head. Then a cannonball strikes the shield: it spins away and he goes down on one knee."""

import random
from math import atan2, cos, pi, radians, sin

import bpy
import numpy as np
from engine.anim import fcurves, key, linear, object_in
from films.spartans.stage.common import E_, W_, ball, blur, fr
from films.spartans.stage.ground import ground
from films.spartans.stage.last_stand import beaten, guards, kneel, last, star
from library.effects.smoke import Smoke
from library.people.greeks.kings import arms, leonidas
from mathutils import Vector as V

P = (0.0, -15.0)
H1, H2, H3, HB = 5, 13, 19, 26
s.mark_f(1, (-2.6, -29.5, 4.4), (0, -15, 4.6), 30)
s.mark_f(HB - 2, (-2.2, -28.0, 3.8), (0, -15, 5.0), 31)
s.mark_f(HB + 14, (-1.6, -26.4, 3.0), (0.2, -13.4, 3.6), 33)
s.mark_f(s.n, (-1.3, -25.2, 2.8), (0.2, -13.2, 3.3), 36)
last(s, near=(0, -14, 14))
z = ground(*P)
a = leonidas(s, (*P, z), 0, "fierce", wind=0.5)
D = dict(a.aims)


def pose(f, r, l, sp, sh):
    a.aims.update(spear=sp, shield=sh)
    arms(s, a, right=r, left=l, f=f)


G1, LV = (-1.75, 0.1, 1.9), (-0.05, -1, -0.05)
pose(1, G1, (1.45, -1.0, 0.8), LV, (0.36, -1, 0))
pose(H1 - 2, G1, (0.9, -1.0, 1.0), LV, (-0.2, -1, 0))
pose(H1 + 2, G1, (2.35, -0.75, 1.5), LV, (0.9, -0.7, 0.1))
pose(H2 - 3, (-0.9, -1.2, 1.6), (1.9, -0.8, 1.2), (0.7, -1, 0), (0.6, -0.9, 0))
pose(H2 + 2, (-2.5, -0.4, 1.9), (1.7, -0.8, 1.0), (-1, -0.8, 0.05), (0.5, -1, 0))
pose(H3, (-1.9, 0.2, 2.2), (0.9, -1.5, 1.7), LV, (0.1, -1, 0.2))
pose(HB - 2, (-1.9, 0.3, 1.8), (0.9, -1.2, 2.5), LV, (-0.35, -1, 0.6))
pose(HB, (-1.9, 0.3, 1.8), (1.3, -0.8, 2.3), LV, (-0.1, -1, 0.7))
UP = (-0.10, -0.25, 1)
pose(HB + 6, (-2.1, -0.7, 1.7), (2.2, 0.3, 0.8), (-0.4, -0.6, 1), (0.4, -1, 0.3))
pose(HB + 14, (-1.55, -1.05, 1.9), (1.45, -1.25, 0.15), UP, (0.4, -1, 0))
pose(s.n, (-1.55, -1.05, 1.8), (1.45, -1.25, 0.05), UP, (0.4, -1, 0))
F = lambda f: fr(s, f)
s.gesture(
    a,
    (0, 0, 0, 10),
    (F(H1), 4, 0, 40),
    (F(H2), 4, 0, -40),
    (F(H3), 2, 0, 0),
    (F(HB - 1), -20, 0, -14),
    (F(HB + 3), 14, 0, 10),
    (F(HB + 12), 16, 0, 0),
    (F(HB + 20), 8, 0, 0),
    (1, -8, 0, 0),
)
s.gesture(
    a,
    (0, 6, 0, -14),
    (F(H1), 6, 0, 24),
    (F(H2 - 3), 6, 0, 18),
    (F(H2 + 1), 6, 0, -26),
    (F(H3), 12, 0, 0),
    (F(HB - 1), -4, 0, -8),
    (F(HB + 3), -16, 0, 16),
    (F(HB + 14), 9, 0, 0),
    (1, 5, 0, 0),
    bone="UpperTorso",
)
kneel(s, a, (1, 0), (HB + 3, 0.0), (HB + 11, 0.95), (HB + 14, 1.0), (s.n, 1.0))
for f, dy, up in ((1, 0, 0), (HB, 0, 0), (HB + 3, 1.0, 0.5), (HB + 8, 2.2, 0), (s.n, 2.4, 0)):
    key(a.mark, f, location=(0, P[1] + dy, ground(0, P[1] + dy) + up))
# the shield leaves his arm
ob = a.extra["shield"][0]
s.s.frame_set(HB)
W = ob.matrix_world.copy()
s.s.frame_set(1)
o = ob.copy()
o.parent = None
o.animation_data_clear()
if o.name not in s.s.collection.objects:
    s.s.collection.objects.link(o)
o.rotation_mode = "XYZ"
k = W.to_scale()
p = W.to_translation()
e = W.to_euler()
R_ = 1.95
for q, f0, f1 in ((ob, 1, HB), (o, HB, None)):
    for f, hid in ((1, f0 > 1), (f0, False)) + (((f1, True),) if f1 else ()):
        q.hide_render = hid
        q.keyframe_insert("hide_render", frame=f)
    for fc in fcurves(q):
        if "hide" in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def at(f):
    t = f - HB
    if t <= 8:
        u = t / 8
        return (p.x + (3.3 - p.x) * u, p.y + (-16.2 - p.y) * u, p.z + (R_ - p.z) * u + 2.6 * 4 * u * (1 - u) * 0.8), (
            e.x * (1 - u),
            e.y + 2.4 * u,
            0,
        )
    if t <= 20:
        u = (t - 8) / 12
        d = -0.5 * (1 - (1 - u) ** 1.6)
        return (3.3 + d, -16.2 - 0.4 * u, R_ + 0.5 * abs(sin(u * 7)) * (1 - u)), (
            0.06 * sin(u * 9),
            e.y + 2.4 + d / R_,
            0,
        )
    u = min(1, (t - 20) / 6)
    u = u * u
    return (2.8, -16.6 - 0.2 * u, R_ + (0.42 - R_) * u), (-pi / 2 * u, e.y + 2.4 - 0.5 / R_, 0)


for f in range(HB, s.n + 2):
    l, ro = at(f)
    key(o, f, location=(l[0], l[1], l[2] + ground(l[0], l[1])), rotation_euler=ro, scale=k)
linear(o)
# the ball from the mountain
hit = V((p.x - 0.3, p.y - 0.8, p.z + 0.3))
b = object_in("Cannonball", ball(0.8))
src = V((-26, -4, 44))
for f in (1, HB - 7, HB, HB + 1, HB + 8):
    l = src + (hit - src) * min(1, max(0, (f - HB + 7) / 7)) if f <= HB else hit + V((3.2, -2.0, 2.6)) * (f - HB) * 0.7
    key(b, f, location=l)
linear(b)
for f, hid in ((1, True), (HB - 6, False), (HB + 8, True)):
    b.hide_render = hid
    b.keyframe_insert("hide_render", frame=f)
star(
    s,
    tuple(hit + V((-0.3, -1.2, 0.2))),
    (1, 0),
    (HB - 1, 0),
    (HB, 1.0),
    (HB + 1, 0.8),
    (HB + 2, 0.35),
    (HB + 3, 0),
    size=1.5,
)
l = bpy.data.lights.new("Hit light", "POINT")
l.color = (1, 0.78, 0.45)
lo = object_in("Hit light", l)
lo.location = hit + V((-0.5, -2.0, 1))
[key(l, f, energy=e_) for f, e_ in ((1, 0), (HB - 1, 0), (HB, 5000), (HB + 2, 2200), (HB + 5, 0))]
s.dust(
    lambda f: (
        [tuple(hit + V((0.3 * j - 0.5, -0.6, -0.4 * j))) for j in range(4)]
        if f in (HB, HB + 1)
        else [(random.Random(f).uniform(-1.4, 1.4), -13.4, 0.4)] * 3
        if f in (HB + 10, HB + 11)
        else []
    ),
    1.9,
    density=0.6,
    color=(1.2, 1.0, 0.8),
    life=16,
)
# the ring of the Guard, open towards us
Q = []
out = []
for n_, R0 in ((9, 8.6), (13, 12.8)):
    for i in range(n_):
        t = radians(-90 + (42 if R0 > 9 else 80) + (276 if R0 > 9 else 200) * i / (n_ - 1))
        Q.append((P[0] + R0 * cos(t), P[1] + R0 * sin(t), atan2(-cos(t), sin(t))))
        out.append((cos(t), sin(t)))
Q += [(3.2, P[1] - 1.8, W_), (-3.3, P[1] - 1.6, E_), (-1.6, P[1] + 6.6, 0.0)]
G = guards(s, Q)
f = np.arange(1, s.n + 2)[:, None]
m = len(Q)
C_ = np.clip((f - (HB + 8)) / 16, 0, 1)
C_ = C_ * C_ * (3 - 2 * C_)
ox, oy = np.array([u for u, _ in out] + [0, 0, 0]), np.array([v for _, v in out] + [0, 0, 0])
cl = np.where(np.arange(m) < 9, 0.7, 2.4)
G.X -= ox * cl * C_
G.Y += (2.4 - oy * cl) * C_ * (np.arange(m) < 22)
G.fling(m - 3, H1, (0.13, 0.05, 0.66), spin=(0.06, 0.17), floor=0.2)
G.fling(m - 2, H2, (-0.13, 0.05, 0.66), spin=(0.06, -0.17), floor=0.2)
G.X[:, m - 1] = -1.6 + 0.0 * f[:, 0]
G.hide(m - 1, 1)
G.put(hero=44)
beaten(s, 120, clear=[(-12, 12, -40, 3)])
S = Smoke(s, lit=(1.0, 0.86, 0.70), dark=(0.50, 0.42, 0.46), power=1.15)
r = random.Random(3)
S.bank([(r.uniform(-24, 24), r.uniform(4, 34), r.uniform(1, 7)) for _ in range(30)], 6.0, 0.5)
S.done()
s.spot((0, -14, 5), (6, -9, 4), (1, 0.80, 0.56), 700, 4)
s.spot((0, -14, 5), (-7, 9, 6), (1, 0.60, 0.34), 1500, 4)
s.shake(H1, H1 + 4, 0.2)
s.shake(H2, H2 + 4, 0.2)
s.shake(HB, HB + 9, 0.5)
blur(s, 3.4)
