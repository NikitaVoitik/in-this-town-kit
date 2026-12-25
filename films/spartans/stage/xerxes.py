"""The king with the ships: his court on the bow of the gold ship, and the column of torches on the mountain path."""

from math import sin

import bpy
import numpy as np
from mathutils import Vector as V

from engine.anim import key, linear, object_in
from engine.mesh import Mesh
from films.spartans.stage.common import way
from films.spartans.stage.ground import PATH, ground
from library.people.greeks.kings import seated, throne, xerxes


def aboard(s, r, root, x, y, yaw=0.0, up=0.0):
    """Keeps a thing at (x, y) of the ship's bow platform."""
    q = root.root if hasattr(root, "root") else root
    for f in range(1, s.n + 3, 3):
        key(q, f, location=r.stand(x, y, f) + V((0, 0, up)), rotation_euler=(0, 0, r.yaw + yaw))
    linear(q)


def bow(r):
    """Origin and axes of the bow platform: point(ahead, left, up) in the world."""
    c = r.stand(0, r.throne[1], 1)
    a = way(r.yaw)
    b = V((-a.y, a.x, 0))
    return lambda ahead, left=0, up=0: tuple(c + a * ahead + b * left + V((0, 0, up)))


def court(s, r, mood="arrogant", leo=True):
    T_ = r.throne
    c = throne(s, (0, 0, 0))
    x = xerxes(s, (0, 0, 0), 0, mood)
    seated(s, x, c)
    aboard(s, r, c, 0, T_[1] + 0.6)
    l = None
    if leo:
        l = s.actor("Leo", (0, 0, 0), 0, mood="happy", right_hand=(-1.4, -0.3, -0.2), left_hand=(1.4, -0.3, -0.2))
        aboard(s, r, l, 3.9, T_[1] - 0.2, -0.12)
    return x, l, c


PATH_D = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(PATH)[:, :2], axis=0).T))]


def on_path(d):
    P = np.array(PATH)
    return np.array([np.interp(d, PATH_D, P[:, k]) for k in range(3)])


def torches(s, D, off=None, bright=10, size=1.5, every=2):
    """A column of torches seen from very high: D = array (s.n + 1, m) of distances along the path. off = frame when each goes out."""
    n, m = D.shape
    mat = s.glow_mat("Torch from above", (1, 0.46, 0.10), bright)
    for i in range(m):
        g = "Torch dot"
        me = bpy.data.meshes.get(g)
        if not me:
            q = Mesh()
            q.ball((0, 0, 0), (size, size, size), "#ffffff", 8)
            o = q.finish(g, mat=mat)
            me = o.data
            me.name = g
            bpy.data.objects.remove(o)
        o = object_in("Torch", me)
        o.visible_shadow = False
        for f in range(1, s.n + 2, 3):
            x, y, z = on_path(D[f - 1, i])
            key(
                o,
                f,
                location=(x + (1.2 if i % 2 else -1.2), y, max(z, ground(x, y)) + 5.4),
                scale=(0.85 + 0.25 * sin(f * 1.7 + i),) * 3,
            )
        linear(o)
        if off is not None and off[i] <= s.n:
            key(o, 1, hide_render=False)
            key(o, int(off[i]), hide_render=True)
        if i % 9 == 0:
            l = bpy.data.lights.new("Torch glow", "POINT")
            l.color = (1, 0.5, 0.16)
            l.energy = 26000
            l.shadow_soft_size = 1
            p = object_in("Torch glow", l)
            for f in range(1, s.n + 2, 6):
                x, y, z = on_path(D[f - 1, i])
                key(p, f, location=(x, y, max(z, ground(x, y)) + 11))
            if off is not None and off[i] <= s.n:
                key(l, max(1, int(off[i]) - 1), energy=26000)
                key(l, int(off[i]) + 1, energy=0)
