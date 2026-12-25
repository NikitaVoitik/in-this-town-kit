"""Back on the mountain. The word 'seven' and every man is on his feet: the ropes come tight behind him, the guns move, the sky turns red."""

import random
from math import pi

from engine.anim import key
from films.spartans.stage.common import blur, fr, way
from films.spartans.stage.ground import ground
from films.spartans.stage.mountain import mountain
from films.spartans.stage.things import climb, haul, wind
from mathutils import Vector as V

x, y, z, a = climb(0.46)
d = way(a)
w = V((-d.y, d.x, 0))
C = V((x, y, 0))
G = lambda ah, sd, up=0: tuple(C + d * ah + w * sd + V((0, 0, ground(*(C + d * ah + w * sd).xy) + up)))
s.mark_f(1, G(-12.5, 3.2, 8.4), G(3, 0.5, 2.6), 31)
s.mark_f(20, G(-11, 2.6, 7.2), G(2, 0.3, 3.4), 32)
s.mark_f(s.n, G(-9.0, 1.5, 4.6), G(0, 0.1, 4.8), 34)
mountain(s, "five", dict(exposure=0.34))
n = s.actor("Napoleon", G(0, 0), a + pi + 0.10)
s.gesture(n, (0, 0, 0, -6), (fr(s, 14), -6, 0, 0), (fr(s, 30), -9, 0, 4), (1, -8, 0, 4))
s.face(n, "closed", fr(s, 38), "smug")
haul(s, G(1.2, 5.4)[:2], a, speed=0.13, start=14, n=8)
haul(s, G(2.6, -5.8)[:2], a, speed=0.13, start=18, n=8)
r = random.Random(5)
P0 = [
    (3.6, -2.9),
    (4.4, 2.8),
    (6.8, -0.6),
    (8.0, -4.2),
    (8.6, 3.2),
    (11, 0.8),
    (12, -2.6),
    (14, 3.8),
    (15.5, -0.4),
    (18, 2.2),
    (19, -3.0),
]
for i, (ah, sd) in enumerate(P0):
    o = s.one("French", G(ah, sd, -2.8), a + pi + r.uniform(-0.25, 0.25), "stand", 0, hero=i < 7)
    b = o.rotation_euler.z
    L = V(o.location)
    f0 = 9 + 1.3 * i
    for f, up, tilt in ((1, 0, 0.8), (f0, 0, 0.8), (f0 + 6, 3.05, -0.06), (f0 + 9, 2.82, 0), (s.n + 9, 2.82, 0)):
        key(o, f, location=L + V((0, 0, up)), rotation_euler=(tilt, 0, b))
wind(s, 0.7, at=G(-10, 2, 3))
p = G(0, 0, 4.6)
s.spot(p, V(G(-6, 5, 5)) - V(p), (1, 0.84, 0.72), 340, 3)
s.spot(p, V(G(9, -6, 13)) - V(p), (1, 0.56, 0.40), 1500, 4)
blur(s, 2.6)
