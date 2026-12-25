"""Seven o'clock. The sun comes up out of the sea, straight into the ten muzzles."""

import math
from math import radians

import bpy
from engine.anim import key
from films.spartans.stage.common import E_
from films.spartans.stage.last_stand import drifts
from films.spartans.stage.ledge import LZ, ledge
from mathutils import Vector as V

s.mark_f(1, (-87.0, -10.4, 111.8), (40, -38.4, 98), 23)
s.mark_f(s.n, (-86.2, -9.9, 112.4), (40, -37.4, 99), 23)
G = ledge(s, look=dict(sunway=(-1, 0.22, -0.10)), wall_=False, skip=(1,), near=(-78, 6, 24), crew=(5, 6, 7, 8, 9))
e = V((1, -0.22, 0)).normalized()
n = s.actor("Napoleon", (-71.4, -12.7, LZ), E_ - 0.05)
drifts(s, [(-80, -2, 3), (-79.5, -14.5, 4), (-77, -6.5, 2.2), (-75.5, 2.5, 3), (-75.5, -17, 3)])
RISE_ = lambda f: V((e.x, e.y, math.tan(radians(-2.2 + 9.0 * ease01((f - 14) / 30))))).normalized()


def ease01(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def climb():
    """The sun of the sky, and its light."""
    for m in bpy.data.materials:  # the sun of the sky climbs
        if not m.use_nodes:
            continue
        for q in m.node_tree.nodes:
            if q.type == "VECT_MATH" and q.operation == "DOT_PRODUCT" and not q.inputs[1].is_linked:
                v = V(q.inputs[1].default_value)
                g = 1 if v.x > 0 else -1
                for f in range(1, s.n + 2, 3):
                    q.inputs[1].default_value = tuple(RISE_(f) * g)
                    q.inputs[1].keyframe_insert("default_value", frame=f)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name.startswith("Still sun"):
            E0 = o.data.energy
            for f, k_ in ((1, 0.03), (16, 0.05), (24, 0.5), (36, 1.0), (s.n, 1.1)):
                key(o.data, f, energy=E0 * k_)


s.after_look(climb)
