"""The first Napoleon, made for the old six-part Roblox body, without his head. The Napoleon of the films wears his paint and his gear."""

import json

import bpy
from mathutils import Vector

from engine.anim import empty
from engine.project import asset


def conv(p):
    """Roblox axes (x right, y up, -z forward) to Blender's. He then looks to +Y."""
    return Vector((p[0], -p[2], p[1]))


def material(name, picture, roughness):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(asset(f"source/napoleon/{picture}")), check_existing=True)
    tex.extension = "EXTEND"
    paint = nt.nodes["Principled BSDF"]
    paint.inputs["Roughness"].default_value = roughness
    nt.links.new(tex.outputs["Color"], paint.inputs["Base Color"])
    return m


def mesh(name, shape, paint, parent):
    me = bpy.data.meshes.new(name)
    me.from_pydata([conv(v) for v in shape["verts"]], [], shape["faces"])
    uv = me.uv_layers.new(name="UVMap").data
    for loop in me.loops:
        u, v = shape["uvs"][loop.vertex_index]
        uv[loop.index].uv = (u, 1 - v)
    me.shade_smooth()
    me.validate()
    if len(me.vertices) == len(shape["normals"]):
        me.normals_split_custom_set_from_vertices([conv(n).normalized() for n in shape["normals"]])
    me.materials.append(paint)
    ob = bpy.data.objects.new(name, me)
    ob.parent = parent
    bpy.context.scene.collection.objects.link(ob)
    return ob


def load():
    """-> root, {part: object}, {part: his gear on it}, skin colour"""
    data = json.loads(asset("source/napoleon/model.json").read_text())
    shapes = data["parts"]
    body, gear = material("nap_body", "body.png", 0.62), material("nap_gear", "gear.png", 0.7)
    root, parts = empty("nap_root"), {}
    for name, shape in sorted(shapes.items(), key=lambda q: q[1]["parent"] is not None):  # the torso first
        if shape["verts"]:
            part = mesh("nap_" + name, shape, body, parts.get(shape["parent"], root))
        else:
            part = empty("nap_" + name)
            part.parent = parts[shape["parent"]]
        parts[name] = part
        part.location = conv(shape["center"]) if shape["parent"] else (0, 0, 3)
    worn = {name: mesh("nap gear " + name, shape, gear, parts[name]) for name, shape in data["gear"].items()}
    return root, parts, worn, data["skin"]
