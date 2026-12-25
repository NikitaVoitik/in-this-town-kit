"""The men who serve a cannon. gunner("French", "ram") is one of them as a mesh; POSES lists what they can do.

CREW says who stands where round a gun that looks to -Y; local(x, y, yaw, dx, dy) turns such a place into world x, y."""

from math import cos, sin

import bpy
from mathutils import Vector as V

from engine.mesh import mesh_of
from library.armies.soldiers import posed

# ---------------------------------------------------------------- cannons and gunners

POSES = {  # right hand, left hand (torso space, -Y front), and how he holds himself
    "fuse": dict(r=(-1.55, -1.35, 1.20), l=(1.66, -0.06, 0.13), lean=0.10, look=-0.15),
    "ram": dict(r=(-0.85, -1.00, 1.25), l=(0.75, -1.05, 0.55), lean=0.03),
    "ears": dict(r=(-1.20, -0.10, 2.75), l=(1.20, -0.10, 2.75), lean=0.16, nod=0.30),
    "ball": dict(r=(-0.62, -0.98, 0.60), l=(0.62, -0.98, 0.60), lean=-0.06),
    "point": dict(r=(-1.75, -1.35, 1.95), l=(1.66, -0.06, 0.13), lean=-0.03, twist=0.08),
    "watch": dict(r=(-0.75, -0.80, 2.80), l=(1.66, -0.06, 0.13), lean=0.05),
}


def gunner(army, pose, hero=False):
    k = f"Gunner {army} {pose} {'hero' if hero else 'crowd'}"
    if k in bpy.data.meshes:
        return bpy.data.meshes[k]

    def extra(g, r, l):
        n = 10 if hero else 5
        if pose == "fuse":
            e = r + V((0.05, -2.3, 0.35))
            g.tube(r + V((0, 0.9, -0.2)), e, 0.085, "#6b3a1c", n)
            g.ball(e, (0.16, 0.16, 0.16), "#ff8a2a", 8 if hero else 5)
        elif pose == "ram":
            g.tube(r.lerp(l, 0.5) + V((0, -0.35, -2.3)), r.lerp(l, 0.5) + V((0, -0.35, 4.4)), 0.09, "#8a5228", n)
            g.tube(r.lerp(l, 0.5) + V((0, -0.35, 3.9)), r.lerp(l, 0.5) + V((0, -0.35, 4.7)), 0.33, "#efe6d2", n)
        elif pose == "ball":
            g.ball((r + l) / 2 + V((0, -0.15, 0.10)), (0.46,) * 3, "#23252f", 12 if hero else 7)
        elif pose == "point":
            e = r + V((-0.1, -2.6, 0.7))
            g.beam(r, e, 0.10, 0.20, "#e8edf7")
            g.box(r + V((0, -0.1, 0.05)), (0.5, 0.2, 0.4), "#ffc93c")

    q = dict(POSES[pose])
    g = posed(army, extra=extra, hero=hero, **q)
    me = mesh_of(g, k)
    me.name = k
    return me


CREW = (
    ("fuse", 3.0, 2.4, -0.5),
    ("ears", -3.2, 1.6, 0.35),
    ("ram", -3.1, -1.6, 0.5),
    ("ball", 2.9, 6.6, 0.0),
    ("point", -2.6, 6.9, 0.0),
    ("watch", 3.4, -0.8, -0.2),
)  # pose, to his left, behind, turn: round a gun that looks to -Y


def local(x, y, yaw, dx, dy):
    return x + dx * cos(yaw) - dy * sin(yaw), y + dx * sin(yaw) + dy * cos(yaw)
