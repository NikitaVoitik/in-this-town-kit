"""A black night with one light, and torches that flare up one after the other.

narrows(..., look=DARK)              no moon: only what a torch reaches can be seen
torch_for(s, a, lit)                 a torch in the right hand of Leonidas; it burns from frame `lit` on (None: never)
reveal(s, G, herd, T0, every)        torches over the ranks of a herd, rank by rank, from frame T0"""

import bpy

from engine.anim import key, object_in
from engine.mesh import Mesh
from films.spartans.stage.ground import ground
from library.people.greeks import kings
from library.people.greeks.form import Fig

DARK = dict(
    sun=("#9fbcff", 0.22),
    rim=("#b8d0ff", 0.55),
    fill=("#7c98f4", 0.07),
    world=("#24388a", 0.10),
    sky=("#141f4a", "#0d1638", "#080f28", "#04081a"),
    cloud=("#24345f", "#080e26"),
    glow=("#a8c4ff", 0.12),
    air=("#0b1430", "#141f44"),
    air_power=0.35,
    exposure=0.50,
)  # narrows(..., look=DARK)


def torch_for(s, a, lit=None):
    g = Fig(True)
    g.stamp(kings.kings_torch())
    t = kings._give(a, g, "torch", "Right")
    a.aims["torch"] = (-0.12, -0.42, 1)
    kings.show(a, "torch", True)
    f = None
    if lit:
        f = kings.fire(s, (0, 0, 1.45), 1.45, t, light=2.2)
        s.only(f, lit)
        for o in f.children:
            if o.type == "LIGHT":
                o.data.animation_data_clear()
                for q, e in ((1, 0), (lit - 1, 0), (lit, 3600), (lit + 3, 1500), (s.n, 1300)):
                    key(o.data, q, energy=e)
    return t, f


def reveal(s, G, h, T0, every=2, files=4):
    """Real torches: one man at each side of every second rank holds one; it flares up on his frame."""
    for i in range(len(h.row)):
        if h.row[i] % every or h.file[i] not in (0, files - 1):
            continue
        f0 = int(T0[i])
        x, y = h.X[0, i], h.Y[0, i]
        z = ground(x, y)
        g = object_in("Raised torch", _stick())
        g.location = (x, y, z)
        fl = kings.fire(s, (0, 0, 7.6), 1.5, g, light=0, seed=i)
        s.only(g, max(2, f0))
        s.only(fl, max(2, f0))
        l = bpy.data.lights.new("Raised light", "POINT")
        l.color = (1, 0.52, 0.17)
        l.shadow_soft_size = 0.5
        o = object_in("Raised light", l)
        o.location = (x, y, z + 8.6)
        for q, e in ((1, 0), (f0 - 1, 0), (f0, 2600), (f0 + 4, 1150), (s.n, 950)):
            key(l, max(1, q), energy=e)


def _stick():
    me = bpy.data.meshes.get("Torch stick")
    if not me:
        g = Mesh()
        g.tube((0, 0, 4.6), (0, 0, 7.5), 0.13, "#5a3a20", 8)
        g.tube((0, 0, 7.0), (0, 0, 7.7), 0.26, "#2c1c12", 10)
        o = g.finish("Torch stick")
        me = o.data
        me.name = "Torch stick"
        bpy.data.objects.remove(o)
    return me
