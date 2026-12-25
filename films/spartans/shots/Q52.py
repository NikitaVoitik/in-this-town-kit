"""In the blowing snow, close, closer. He looks at the boy, then past him, at something that was long ago. The snow gets so thick that it takes the picture away."""

from math import pi

from films.spartans.stage.common import blur, fr, way
from films.spartans.stage.ground import ground
from films.spartans.stage.mountain import mountain
from films.spartans.stage.things import climb, wind
from library.effects.smoke import Smoke
from mathutils import Vector as V

x, y, z, a = climb(0.44)
d = way(a)
w = V((-d.y, d.x, 0))
C = V((x, y, 0))
G = lambda ah, sd, up=0: tuple(C + d * ah + w * sd + V((0, 0, ground(*(C + d * ah + w * sd).xy) + up)))
s.mark_f(1, G(-9.4, 1.6, 4.2), G(0, 0, 4.2), 40)
s.mark_f(s.n, G(-6.6, 1.1, 4.6), G(0, 0, 4.7), 47)
mountain(s, "five")
n = s.actor("Napoleon", G(0, 0), a + pi + 0.06)
s.gesture(n, (0, 12, 0, 20), (fr(s, 5), 10, 0, 18), (fr(s, 13), 0, 0, 0), (1, -2, 0, -4))
for _i, (ah, sd) in enumerate(((7, 4.4), (10, 1.6), (9, -4.8), (13, -2.4), (14, 4.6))):
    o = s.one("French", G(ah, sd, -1.7), a + pi + (0.3 if sd < 0 else -0.3), "stand", 0)
    o.rotation_euler.x = 0.30
wind(s, 1.0, at=G(-9, 1.5, 4.2))
p = G(0, 0, 4.6)
s.spot(p, V(G(-6, 5, 8)) - V(p), (1, 0.86, 0.76), 280, 3)
blur(s, 1.9)
S = Smoke(s, lit=(0.96, 0.97, 1.0), dark=(0.72, 0.78, 0.92), power=1.0)
S.veil(((s.n - 5, 0.0), (s.n, 1.0)), n=30, d=(2.2, 6.0), size=0.66, thick=1.0, hole=(0, 0.1), spread=2)
S.done()
