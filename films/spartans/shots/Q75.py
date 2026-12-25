"""Two sheets, two red A's, two grins."""

import random
from math import cos, pi, sin

from engine.anim import key
from films.spartans.stage.breakfast import feast
from films.spartans.stage.common import blur
from films.spartans.stage.ground import ground
from mathutils import Vector as V

s.mark_f(1, (-7.2, 109.6, 6.2), (-7.6, 128, 3.9), 37)
s.mark_f(s.n, (-7.2, 111.0, 6.0), (-7.6, 128, 3.9), 38)
b = feast(s, eaters=False, near=(-8, 128, 16), look=dict(sunway=(-0.62, 0.48, -0.44)))
r = random.Random(5)
for who, x, md, w, t in (("Max", -10.4, "happy", 0.10, 3), ("Leo", -4.8, "amazed", -0.10, 7)):
    z = ground(x, 128)
    k = s.actor(who, (x, 128, z), w, mood=md)
    H = {}
    for f, up in ((1, 0), (t, 0), (t + 5, 1.12), (t + 7, 1.0)):
        s.pose_at(
            k,
            f,
            right_hand=(-1.15, -1.35, -0.9 + 0.75 * up),
            left_hand=(1.15, -1.35, -0.9 + 0.75 * up),
            head=(8 - 12 * up, 0, 0),
        )
        H[f] = up
    p = s.paper(
        title="GEOGRAPHY",
        lines=("Highest mountain?", "Longest river?", "Napoleon crossed..."),
        grade="A",
        bar="#a8121c",
    )
    p.scale = (1.15,) * 3
    for o in p.children:
        if o.type == "FONT" and o.data.body == "GEOGRAPHY":
            o.data.size = 0.27
    for f, up in H.items():
        d = V((sin(w), -cos(w)))
        key(
            p,
            f,
            location=(x + d.x * 2.45, 128 + d.y * 2.45, z + 1.75 + 0.72 * up),
            rotation_euler=(pi / 2 - 0.10, 0, w),
        )
s.spot((-7.6, 126, 5), (3, -8, 3), (1, 0.88, 0.70), 620, 4)
blur(s, 3.0)
