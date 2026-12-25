"""He sits in the snow, frost in his hair, an end of torn rope in his hands."""

import random
from math import pi

import bpy
from engine.mesh import Mesh
from films.spartans.stage.common import blur, fr, kid_lips, way
from films.spartans.stage.ground import ground
from films.spartans.stage.mountain import mountain
from films.spartans.stage.things import carriage_parts, climb, hemp, rope, wind
from mathutils import Vector as V

x, y, z, a = climb(0.44)
d = way(a)
w = V((-d.y, d.x, 0))
C = V((x, y, 0))
G = lambda ah, sd, up=0: tuple(C + d * ah + w * sd + V((0, 0, ground(*(C + d * ah + w * sd).xy) + up)))
s.mark_f(1, G(-9.2, 2.4, 6.9), G(0, 0, 3.4), 37)
s.mark_f(s.n, G(-8.0, 2.1, 6.6), G(0, 0, 3.5), 39)
mountain(s, "five")
h = s.actor(
    "Hero",
    G(0, 0, -1.5),
    a + pi + 0.80,
    mood="skeptical",
    right_hand=(-1.45, -0.55, -0.35),
    left_hand=(0.75, -1.40, 0.05),
)
for sd, t in (("Left", 6), ("Right", -6)):
    s.gesture(h, (0, -98, 0, t * 0.5), (1, -98, 0, t * 0.5), bone=sd + "UpperLeg")
    s.gesture(h, (0, 72, 0, 0), (1, 72, 0, 0), bone=sd + "LowerLeg")
    s.gesture(h, (0, 26, 0, 0), (1, 26, 0, 0), bone=sd + "Foot")
s.gesture(h, (0, 26, 0, -18), (fr(s, 5), 24, 0, -20), (fr(s, 11), 4, 0, -34), (fr(s, 30), 6, 0, -34), (1, 24, 0, -24))
kid_lips(s, h)
for t_ in h.rig.head_mat.node_tree.nodes:  # sad eyes instead of the doubtful ones, with the same three mouths
    if t_.type == "TEX_IMAGE" and t_.image:
        for k_, f_ in (("skeptical", "closed"), ("examhero_mid", "mid"), ("examhero_open", "open")):
            if k_ in t_.image.name.lower():
                t_.image = bpy.data.images.load(str(s.picture(f"sadhero_{f_}.png")), check_existing=True)
                break
g = Mesh()
p0 = V(G(-1.55, 0, 2.35))
q = [
    V((0.35, 0.1, 0.30)),
    V((0.7, 0, 0.38)),
    V((1.3, -0.6, 0.0)),
    V((1.8, -1.6, -0.7)),
    V((2.6, -2.0, -1.0)),
    V((3.6, -1.6, -1.05)),
]
rope(g, q, 0.11, seg=6)
o = g.finish("Torn rope", mat=hemp())
o.location = p0
o.rotation_euler.z = a + pi + 0.80
r = random.Random(5)
g = Mesh()
for _ in range(60):
    u, v = r.uniform(-1, 1), r.uniform(-1, 1)
    g.ball(
        (u * 1.02, v * 1.0, 1.25 + 0.22 * (1 - u * u * 0.5 - v * v * 0.5) + r.uniform(-0.05, 0.05)),
        (r.uniform(0.05, 0.14),) * 3,
        "#f4f8ff",
        5,
    )
carriage_parts(s, G(7, -4.5)[:2], a + 0.7, snow=True)
wind(s, 0.8, at=G(-8, 2, 5))
p = G(0, 0, 4.4)
s.spot(p, V(G(-6, 5, 9)) - V(p), (0.86, 0.92, 1), 320, 4)
blur(s, 2.2)
