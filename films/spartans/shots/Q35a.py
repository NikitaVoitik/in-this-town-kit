"""Night. What the storm has left: wrecks in the surf, and an army of thousands with torches that marches off the beach, the king in front."""

import bpy
from engine.anim import fcurves, key, linear
from films.spartans.stage.common import N_, way
from films.spartans.stage.fleet import ship
from films.spartans.stage.gap import spot
from films.spartans.stage.road import narrows
from library.people.greeks.formations import immortals
from library.people.greeks.kings import arms, xerxes
from library.people.running import run
from mathutils import Vector as V

V0 = 0.20
yaw = N_ + 0.22
go = way(yaw)
X0, Y0 = 70.0, -212.0
s.mark_f(1, (63.5, -195.5, 9.6), (73.5, -222, 4.6), 27)
s.mark_f(s.n, (62.5, -190.5, 10.2), (73.0, -218, 4.8), 27)
narrows(
    s,
    "night",
    clear=[(30, 130, -380, -170)],
    near=(66, -200, 24),
    focus=(120, -220),
    parts=("land", "sea", "rocks", "plants"),
    look=dict(exposure=0.85),
)
x = xerxes(s, (X0, Y0, 0), yaw, "arrogant", staff=False, torch=True, wind=0.25)
arms(s, x, right=(-1.5, -1.0, 2.2), f=1)
run(
    s,
    x,
    lambda f: (X0 + go.x * V0 * f, Y0 + go.y * V0 * f),
    step=2.0,
    fwd=22,
    back=16,
    knee=18,
    bounce=0.06,
    waddle=2,
    lean=1,
    twist=3,
    pump=0,
    arms=(),
    top=V0,
    turn=lambda f: yaw,
)
c = V((X0, Y0, 0)) - go * 9
immortals(
    s, 1100, (c.x, c.y, 0), files=12, yaw=yaw, torches=0.26, lights=14, king=True, seed=5, spacing=(3.7, 4.1), hero=4
)
for o in bpy.data.objects:
    if o.name.startswith("Torch light") and o.type == "LIGHT":
        for fc in fcurves(o.data):
            for k in fc.keyframe_points:
                k.co.y *= 2.6
o = spot(s, "His torch", (X0 - 4, Y0 + 11, 10), (X0, Y0 + 2, 5.0), ((1, 3600), (s.n, 3600)), size=1.3)
for f_ in (1, s.n):
    key(o, f_, location=V((X0 - 4, Y0 + 11, 10)) + go * V0 * f_)
linear(o)
for i, (a, b, w, tilt, roll_, z) in enumerate(
    (
        (118, -226, 0.7, 0.10, 0.62, -9),
        (126, -262, 2.4, -0.16, -0.5, -10),
        (146, -205, -0.5, 0.34, 0.4, -12),
        (150, -300, 0.2, 0.1, 0.9, -11),
    )
):
    q = ship(s, (a, b), yaw=w, kind=i % 4, rowing=False, sail=False, seed=i)
    o = q.obj
    o.animation_data_clear()
    o.location = (a, b, z)
    o.rotation_euler = (tilt, roll_, w)
    q.parts["top"].rotation_euler = (0.35, 1.6 * (-1) ** i, 0.3)
