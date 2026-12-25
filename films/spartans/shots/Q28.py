"""The same day. His golden wreath rocks on the water, helmets and shields round it. Up on the edge, where a whole army stood, stands only Max."""

import random
from math import cos, pi, sin, tau

from engine.anim import key, linear
from engine.mesh import Mesh
from films.spartans.stage.common import E_
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from library.armies import soldiers
from mathutils import Vector as V

s.mark_f(1, (53.0, -13.6, -11.3), (30, -4.9, -12.4), 24)
s.mark_f(s.n, (51.6, -13.1, -11.4), (30, -4.9, -12.3), 24)
narrows(
    s,
    "day",
    clear=[(10, 40, -30, 20)],
    fine=[(14, 40, -24, 16, 0.4)],
    focus=(40, -10),
    look=dict(sunway=(-0.62, 0.50, -0.60)),
)
W = s.water


def afloat(o, x, y, up=0, tilt=(0, 0), spin=0, k=1.0):
    for f in range(1, s.n + 3, 3):
        e = 0.8
        z = W.z(x, y, f)
        key(
            o,
            f,
            location=(x, y, z + up),
            rotation_euler=(
                tilt[0] + k * (W.z(x, y + e, f) - W.z(x, y - e, f)) * 0.8 + 0.07 * sin(f * 0.16 + x),
                tilt[1] - k * (W.z(x + e, y, f) - W.z(x - e, y, f)) * 0.8 + 0.07 * sin(f * 0.13 + y),
                spin + f * 0.004,
            ),
        )
    linear(o)


g = Mesh()
q = random.Random(3)
for i in range(44):
    a = i * tau / 44 + q.uniform(-0.03, 0.03)
    for lay in (-1, 1):
        c = V((cos(a) * 1.35, sin(a) * 1.35, 0.10 + 0.06 * lay))
        d = V((-sin(a), cos(a), 0))
        n_ = V((cos(a), sin(a), 0)) * lay
        tip = c + d * 0.62 + n_ * 0.34 + V((0, 0, 0.16 + 0.05 * lay))
        sd = (n_ * 0.5 + V((0, 0, 0.5))).normalized() * 0.15
        m_ = c.lerp(tip, 0.45)
        g.solid(
            [tuple(c), tuple(m_ + sd), tuple(tip), tuple(m_ - sd), tuple(m_ + V((0, 0, 0.05)))],
            [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)],
            [(0, 0, 0)] * 5,
            ("#ffb81f", "#e8960f", "#ffc93f")[(i + lay) % 3],
        )
for i in range(24):
    a, b = i * tau / 24, (i + 1) * tau / 24
    g.tube((cos(a) * 1.35, sin(a) * 1.35, 0.08), (cos(b) * 1.35, sin(b) * 1.35, 0.08), 0.07, "#d99a28", 8)
w = g.finish("Wreath")
w.scale = (0.98,) * 3
afloat(w, 43.4, -9.9, 0.62, (0.30, 0.62), k=0.5)
for i, (x, y, t) in enumerate(
    (
        (41.6, -13.4, 2.5),
        (41.0, -6.6, 0.5),
        (38.6, -11.0, 2.9),
        (44.6, -6.4, 0.3),
        (36.5, -3.0, 2.7),
        (45.6, -12.6, 2.2),
    )
):
    h = Mesh()
    soldiers.helmet(h, "Roman", True)
    o = h.finish("Helmet afloat")
    o.scale = (0.95,) * 3
    afloat(o, x, y, 0.15, (t, 0.3 * (-1) ** i), i * 1.3)
for i, (x, y) in enumerate(((40.6, -15.4), (37.0, -7.6), (41.8, -2.2), (35.0, -14.0), (34.0, 0.4), (47.0, -7.2))):
    g = Mesh()
    soldiers.shield(g, "Roman", True)
    o = g.finish("Shield afloat")
    afloat(o, x, y, 0.05, (pi / 2 - 0.1, 0.1), 0.8 + 1.7 * i)
for i, (x, y, t) in enumerate(
    ((36.0, -9.6, 0.4), (33.4, -5.4, 2.6), (42.0, -11.6, 0.5), (37.4, 1.4, 2.8), (32.6, -11.4, 0.3))
):
    h = Mesh()
    soldiers.helmet(h, "Roman", True)
    o = h.finish("Helmet afloat")
    o.scale = (0.95,) * 3
    afloat(o, x, y, 0.15, (t, 0.3 * (-1) ** i), i * 1.9)
m = s.actor(
    "Max",
    (20.4, -2.6, ground(20.4, -2.6)),
    E_ - 0.4,
    mood="crying",
    right_hand=(-0.8, -1.2, 1.0),
    left_hand=(0.8, -1.2, 1.0),
)
s.gesture(m, (0, 26, 0, 0), (1, 32, 0, 0))
s.spot((20.4, -2.6, 5), (8, -4, 1.5), (1, 0.88, 0.74), 2200, 3)
