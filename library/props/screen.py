"""Puts a picture on the screen of the phone from props.blend."""

import bpy


def apply_screen(material, path):
    tree = material.node_tree
    tex = tree.nodes.get("Study app") or tree.nodes.new("ShaderNodeTexImage")
    tex.name = "Study app"
    tex.image = bpy.data.images.load(str(path), check_existing=True)
    tex.image.pack()
    tex.extension = "EXTEND"
    emit = tree.nodes.get("Display light") or tree.nodes.new("ShaderNodeEmission")
    emit.name = "Display light"
    emit.inputs[1].default_value = 0.92
    out = tree.nodes["Material Output"]
    tex.location = (-400, -550)
    emit.location = (20, -550)
    tree.links.new(tex.outputs["Color"], emit.inputs["Color"])
    tree.links.new(emit.outputs[0], out.inputs["Surface"])
    return material
