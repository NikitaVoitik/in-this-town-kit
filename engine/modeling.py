"""Small helpers for models that are shaped point by point (faces, hair, coats), where Mesh is too coarse."""

import math

import bmesh
import bpy
from mathutils import Vector


def bbox(objects):
    """Lowest and highest corner of some meshes, in the world."""
    pts = [o.matrix_world @ v.co for o in objects for v in o.data.vertices]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])


def sstep(a, b, x):
    """0 below a, 1 above b, a soft S in between."""
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def mat(name, col, rough, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def own_mesh(scene, name, verts, faces, material, uv=None, smooth=True, sharp=0):
    """A mesh object from points and faces. uv: one point of the picture for all of it, so it takes the paint's colour there."""
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        try:
            bm.faces.new([vs[k] for k in f])
        except ValueError:  # the same face twice
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if uv is not None:
        layer = bm.loops.layers.uv.new("uv")
        for f in bm.faces:
            for loop in f.loops:
                loop[layer].uv = uv
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    if sharp:
        me.set_sharp_from_angle(angle=math.radians(sharp))
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    me.materials.append(material)
    return ob


def loft(scene, name, rings, material, sharp=0):
    """Skin a list of rings (each a list of points, same count) into one mesh."""
    n = len(rings[0])
    verts = [p for ring in rings for p in ring]
    faces = [
        (a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i)
        for a in range(len(rings) - 1)
        for i in range(n)
    ]
    faces += [tuple(range(n))[::-1], tuple((len(rings) - 1) * n + i for i in range(n))]
    return own_mesh(scene, name, verts, faces, material, sharp=sharp)
