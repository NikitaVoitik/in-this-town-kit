"""Ground: a mesh from a height function, and trampled earth to paint it with."""

import bpy

from engine.anim import object_in
from engine.nodes import Net


def earth_mat(name="Borodino earth", bump=0.5, rough=0.92):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N = Net(nt)
    b = nt.nodes["Principled BSDF"]
    t = N.n("VertexColor")
    t.layer_name = "Tone"
    p = N.n("NewGeometry").outputs["Position"]
    a, c = N.noise(p, 0.75, 6, 0.62), N.noise(p, 0.12, 4, 0.55)
    col = N.mix(
        1.0, t.outputs["Color"], N.mix(N.step(a, 0.34, 0.66), (0.66, 0.66, 0.68), (1.30, 1.27, 1.18)), "MULTIPLY"
    )
    col = N.mix(1.0, col, N.mix(N.step(c, 0.35, 0.65), (0.86, 0.90, 0.92), (1.12, 1.07, 0.98)), "MULTIPLY")
    N.put(b.inputs["Base Color"], col)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.2
    q = N.n("Bump")
    q.inputs["Strength"].default_value = bump
    q.inputs["Distance"].default_value = 0.35
    N.put(q.inputs["Height"], a)
    nt.links.new(q.outputs[0], b.inputs["Normal"])
    return m


def sheet(name, vs, fs, tone, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    a = me.color_attributes.new("Tone", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", [q for c in tone for q in (*c, 1)])
    me.polygons.foreach_set("use_smooth", [True] * len(fs))
    me.materials.append(mat)
    me.update()
    return object_in(name, me)
