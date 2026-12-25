"""A man with the bread at his mouth stops: a light runs over his face. Cut. From behind him: high on the mountain something flashes. He springs up and points."""

import math
from math import cos, pi, radians, sin

import bpy
import numpy as np
from engine.anim import aim, key, object_in
from engine.mesh import Mesh
from films.spartans.stage.breakfast import feast
from films.spartans.stage.breakfast_guard import guard, loose
from films.spartans.stage.common import blur
from library.armies.herd import Herd
from mathutils import Vector as V

C = 11
GL = V((-63.6, 43.0, 113.0))
b = feast(s, skip=(3, 4, 5, 12, 13, 14, 15, 16, 17), near=None, look=dict(sunway=(-0.86, 0.10, -0.34), exposure=0.06))
x, y, z, w = b.seats[13]
x, y, z = float(x), float(y), float(z)
d = (V((x, y, 0)) - V((GL.x, GL.y, 0))).normalized()
s.mark_f(1, (x + 1.6, y - 6.6, z + 6.4), (x, y, z + 3.2), 38)
s.mark_f(C - 1, (x + 1.4, y - 6.0, z + 6.2), (x, y, z + 3.4), 40)
e = V((x + 3.2, y + 11.4, z + 3.0))
B_ = radians(-25)
tg = lambda el: tuple(e + V((sin(B_) * 40, -cos(B_) * 40, 40 * math.tan(radians(el)))))
s.mark_f(C, tuple(e), tg(18), 25)
s.mark_f(s.n, tuple(e + V((0.1, -0.8, 0))), tg(19), 26)
guard(s)
loose(s, 26, clear=((-20, 26, 130, 160),))
M = np.full((s.n + 1, 1), "sit", object)
M[C - 1 :] = "see"
h = Herd(s, "Spartan 1 bare", np.array([x]), np.array([y]), w, M)
h.phase[: C - 1] = np.interp(np.arange(1, C), (1, 3, 9), (0.5, 0.5, 0.10))[:, None]
h.clock("see", C - 1)
h.fixed = np.full((s.n + 1, 1), z)
h.put(hero=90)
gm = s.glow_mat("Glint star", (1.0, 0.90, 0.62), 14)
g = Mesh()
for q in range(4):
    a = q * pi / 4
    L = 7.5 if q % 2 == 0 else 3.4
    u = V((cos(a), sin(a), 0))
    v = V((-sin(a), cos(a), 0)) * 0.34
    g.panel([tuple(u * L), tuple(v), tuple(-u * L), tuple(-v)], "#ffffff")
o = g.finish("Glint", mat=gm)
o.location = GL
o.rotation_euler = (V(e) - GL).to_track_quat("Z", "Y").to_euler()
o.visible_shadow = False
for f, k in ((1, 0), (C, 0.2), (C + 2, 1.5), (C + 5, 0.5), (C + 7, 1.8), (C + 10, 0.6), (C + 13, 1.4), (s.n, 0.8)):
    key(o, f, scale=(k, k, k))
l = bpy.data.lights.new("Flash on his face", "SPOT")
l.color = (1, 0.93, 0.74)
l.spot_size = 0.9
l.shadow_soft_size = 0.3
lo = object_in("Flash on his face", l)
lo.location = (x - 7, y - 9, z + 9)
aim(lo, V((x, y, z + 3.6)) - lo.location)
for f, k in ((1, 0), (4, 0), (6, 9000), (8, 800), (9, 7000), (C - 1, 3000), (C, 0)):
    key(l, f, energy=k)
s.spot((x, y, z + 4), (-4, -8, 3), (1, 0.84, 0.62), 300, 3)
blur(s, 2.8)
