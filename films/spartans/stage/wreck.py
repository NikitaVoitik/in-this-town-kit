"""A ship that breaks in two.

halves(s, root, at=0)          cuts hull and oars of a ship() at y = at (its own space, bow at -Y) -> (bow, stern), two empties at the break; the mast goes with the stern
sink_halves(s, root, f0)       the bow rears up, stands, slides down; the stern rolls over and goes first"""

import random
from math import radians

import bmesh

from engine.anim import empty, key, linear, object_in
from engine.mesh import Mesh
from films.spartans.stage import fleet


def _cut(ob, at, keep, dark="#1d120e"):
    me = ob.data.copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(
        bm, geom=g, plane_co=(0, at, 0), plane_no=(0, 1, 0), clear_outer=keep < 0, clear_inner=keep > 0
    )
    bm.to_mesh(me)
    bm.free()
    o = object_in(ob.name + (" bow" if keep < 0 else " stern"), me)
    return o


def ragged(g, at, sgn, q):
    """Broken planks and ribs that stand out of the break."""
    for i in range(46):
        a = q.uniform(-1, 1)
        z = q.uniform(-2.5, 9.0)
        x = a * 5.6
        L = q.uniform(1.2, 5.2)
        g.beam(
            (x, at - sgn * 0.6, z),
            (x + q.uniform(-0.7, 0.7), at + sgn * L, z + q.uniform(-0.9, 0.9)),
            q.uniform(0.35, 0.85),
            0.24,
            ("#c4955c", "#8a5a34", "#5b3a2c", "#d9b27a")[i % 4],
        )
    g.box((0, at - sgn * 0.4, 3.2), (10.6, 0.3, 11.4), "#120b09")
    for z in (2.6, 6.2):
        g.box((0, at - sgn * 0.1, z), (10.8, 1.0, 0.4), "#7a5230")


def halves(s, root, at=-4.0, seed=1):
    q = random.Random(seed)
    out = []
    for keep in (-1, 1):
        e = empty("Half " + ("bow" if keep < 0 else "stern"), (0, at, 0), 0, root.obj)
        for n in ("hull", "oars"):
            o = _cut(root.parts[n], at, keep)
            o.parent = e
            o.location = (0, -at, 0)
        g = Mesh()
        ragged(g, at, -keep, q)
        o = g.finish("Break", None, FL_timber())
        o.parent = e
        o.location = (0, -at, 0)
        out.append(e)
    for n in ("hull", "oars"):
        root.parts[n].hide_render = True
    m = root.parts["mast"]
    m.parent = out[1]
    m.location = (0, m.location.y - at, m.location.z)
    return out


def FL_timber():
    return fleet._timber()


def sink_halves(s, root, f0, up=58, rise=9, hold=6, fall=16, at=-4.0, side=1, seed=1):
    """from f0: crack; f0 + rise: the bow stands; then it slides under."""
    b, t = halves(s, root, at, seed)
    sm = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0, min(1, u)))
    tp = root.parts["top"]
    for f in range(1, s.n + 3):
        k = f - f0
        u = sm(k / rise) if k > 0 else 0
        d = max(0, k - rise - hold * 0.4) / fall
        dn = d * d * 46 if d > 0 else 0
        key(
            b,
            f,
            location=(0, at - 3.0 * u, 3.0 * u - dn),
            rotation_euler=(-radians(up) * u - radians(18) * sm(d), side * 0.20 * u, 0),
        )
        w = sm(k / (rise * 1.7)) if k > 0 else 0
        key(
            t,
            f,
            location=(0, at + 2.4 * w, -5.0 * w - max(0, k - rise) ** 2 * 0.030),
            rotation_euler=(radians(34) * w, side * (0.55 * w + 0.035 * max(0, k - rise)), 0),
        )
        v = max(0, min(1, (k + 1) / 11))
        key(
            tp,
            f,
            rotation_euler=(0.30 * v * v, side * 1.5 * v**2, 0.2 * v),
            location=(side * 0.5 * v, 0, 13.4 - 0.5 * v),
        )
    for o in (b, t, tp):
        linear(o)
    return b, t
