"""A crowd that goes through a short loop of poses, one mesh a frame, shown on many points."""

import random

import bpy

from engine.anim import object_in
from library.armies.crowd import pose_graph

# ---------------------------------------------------------------- many of one thing


def loop(name, make, period, pts, shadow=True):
    """A flipbook crowd: make(k) -> Mesh for frame k of the loop. pts: (x, y, z, yaw, start frame)."""
    col = bpy.data.collections.new(name + " loop")
    for k in range(period):
        make(k).finish(f"{name} {k:02d}", col)
    q = random.Random(4)
    me = bpy.data.meshes.new(name)
    me.from_pydata([p[:3] for p in pts], [], [])
    for k, v in (
        ("heading", [p[3] for p in pts]),
        ("phase", [p[4] % period for p in pts]),
        ("dye", [q.uniform(-0.1, 0.1) for _ in pts]),
    ):
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", [float(x) for x in v])
    o = object_in(name, me)
    o.modifiers.new("Ranks", "NODES").node_group = pose_graph(col, period)
    o.visible_shadow = shadow
    return o
