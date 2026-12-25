"""Cloth, glass and paint for clothes that are modelled in a shot: used by generals.py."""

import bpy

from engine.anim import object_in
from engine.colour import linear_rgb


# ---------------------------------------------------------------- the general
def _paint(m, color, rough=None, metal=None):
    m = m.copy()
    b = m.node_tree.nodes["Principled BSDF"]
    i = b.inputs["Base Color"]
    for l in list(i.links):
        m.node_tree.links.remove(l)
    i.default_value = (*linear_rgb(color), 1)
    if rough is not None:
        b.inputs["Roughness"].default_value = rough
    if metal is not None:
        b.inputs["Metallic"].default_value = metal
    return m


def _sheet(name, rows, color, thick=0.07, smooth_=True):
    """Cloth: a grid of points with some thickness."""
    n, m = len(rows), len(rows[0])
    me = bpy.data.meshes.new(name)
    me.from_pydata(
        [tuple(p) for r in rows for p in r],
        [],
        [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)],
    )
    me.polygons.foreach_set("use_smooth", [smooth_] * len(me.polygons))
    me.materials.append(_cloth(color))
    o = object_in(name, me)
    q = o.modifiers.new("Cloth", "SOLIDIFY")
    q.thickness = thick
    q.offset = 0
    return o


def _cloth(color, rough=0.75):
    m = bpy.data.materials.get("Lab cloth " + color)
    if not m:
        m = bpy.data.materials.new("Lab cloth " + color)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*linear_rgb(color), 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Specular IOR Level"].default_value = 0.25
    return m


def _glass(name, color, rough=0.12, glow=0.0):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*linear_rgb(color), 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Specular IOR Level"].default_value = 0.8
        b.inputs["Emission Color"].default_value = (*linear_rgb(color), 1)
        b.inputs["Emission Strength"].default_value = glow
    return m


def _only(g, name, mat):
    o = g.finish(name)
    o.data.materials.clear()
    o.data.materials.append(mat)
    return o
