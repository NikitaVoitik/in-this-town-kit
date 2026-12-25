"""Mesh: build a model from boxes, tubes, balls and panels, in painted colours. Everything in the library is made with it.

g = Mesh()
g.box((0, 0, 1), (2, 1, 2), "#d52b35", 0.1)
g.tube((0, 0, 2), (0, 0, 5), 0.1, "#6b4526")
flag = g.finish("Flag")                       # one Blender object, one material"""

import random
from contextlib import contextmanager
from functools import lru_cache
from math import cos, pi, sin, tau

import bmesh
import bpy
from mathutils import Matrix as M
from mathutils import Vector as V

from library.armies.palette import tile

from .anim import R, T, object_in  # noqa: F401  (R is handed on)
from .colour import rgb
from .project import asset


def material():
    if m := bpy.data.materials.get("Regimental paint"):
        return m
    m = bpy.data.materials.new("Regimental paint")
    m.use_nodes = True
    nt = m.node_tree

    def node(kind, pos):
        n = nt.nodes.new("ShaderNode" + kind)
        n.location = pos
        return n

    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.65
    bs.inputs["Specular IOR Level"].default_value = 0.24
    col = node("VertexColor", (-860, 200))
    col.layer_name = "Pigment"
    tex = node("TexImage", (-1000, -60))
    tex.image = bpy.data.images.load(str(asset("textures/regiments.png")), check_existing=True)
    mul = node("MixRGB", (-550, 180))
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1
    nt.links.new(col.outputs[0], mul.inputs[1])
    nt.links.new(tex.outputs[0], mul.inputs[2])
    tint = node("Attribute", (-570, -80))
    tint.attribute_type = "INSTANCER"
    tint.attribute_name = "dye"
    fac = node("Math", (-345, -30))
    fac.operation = "ADD"
    fac.inputs[1].default_value = 1
    nt.links.new(tint.outputs["Fac"], fac.inputs[0])
    out = node("VectorMath", (-170, 230))
    out.operation = "SCALE"
    nt.links.new(mul.outputs[0], out.inputs[0])
    nt.links.new(fac.outputs[0], out.inputs["Scale"])
    nt.links.new(out.outputs[0], bs.inputs["Base Color"])
    return m


@lru_cache(None)
def cube(size, bevel, segments):
    x, y, z = size
    if not bevel:
        v = [(x * i * 0.5, y * j * 0.5, z * k * 0.5) for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return (
            v,
            [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
            [(0, 0, -1), (0, 0, 1), (0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)],
        )
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts[:])
    bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=bevel, segments=segments, profile=0.5, affect="EDGES")
    bm.normal_update()
    bm.verts.index_update()
    out = (
        [tuple(v.co) for v in bm.verts],
        [tuple(v.index for v in f.verts) for f in bm.faces],
        [tuple(f.normal) for f in bm.faces],
    )
    bm.free()
    return out


class Mesh:
    def __init__(self):
        self.v = []
        self.f = []
        self.col = []
        self.uv = []
        self.smooth = []
        self.mat = M.Identity(4)

    @contextmanager
    def at(self, mat):
        old = self.mat
        self.mat = old @ mat
        try:
            yield
        finally:
            self.mat = old

    def verts(self, points):
        start = len(self.v)
        self.v.extend(tuple(self.mat @ V(p)) for p in points)
        return start

    def face(self, ids, c, start=0, paint=None, uv=None, smooth=False):
        self.f.append(tuple(i + start for i in ids))
        self.col.extend([(*rgb(c), 1.0)] * len(ids))
        self.smooth.append(smooth)
        if paint:
            u, v = tile(*paint)
            self.uv.extend([((u + 0.009 + x * 0.982) / 8, 1 - (v + 0.991 - y * 0.982) / 8) for x, y in uv])
        else:
            self.uv.extend([(0.5, 0.0625)] * len(ids))

    def panel(self, pts, c, paint=None, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        self.face(range(len(pts)), c, self.verts(pts), paint, uv)

    def solid(self, verts, faces, normals, c, front=None, back=None, sides=None, bounds=None, smooth=False):
        start = self.verts(verts)
        for f, n in zip(faces, normals):
            paint = front if n[1] < -0.35 else back if n[1] > 0.35 else sides if abs(n[0]) > 0.7 else None
            uv = None
            if paint:
                x, y, z = bounds
                uv = [
                    (0.5 + (verts[k][0] / x if abs(n[1]) > 0.35 else verts[k][1] / y), 0.5 + verts[k][2] / z) for k in f
                ]
            self.face(f, "#ffffff" if paint else c, start, paint, uv, smooth)

    def box(self, p, size, c, bev=0, seg=2, **kw):
        with self.at(T(p)):
            self.solid(*cube(tuple(size), bev, seg), c, bounds=size, **kw)

    def loft(self, rings, c, smooth=False, caps=True):
        n = len(rings[0])
        m = len(rings)
        start = self.verts(p for r in rings for p in r)
        for k in range(m - 1):
            for i in range(n):
                j = (i + 1) % n
                self.face([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i], c, start, smooth=smooth)
        if caps:
            self.face(range(n - 1, -1, -1), c, start)
            self.face(range((m - 1) * n, m * n), c, start)

    def tube(self, a, b, r, c, N=10, end=None, smooth=False):
        axis = V(b) - V(a)
        mat = V((0, 0, 1)).rotation_difference(axis.normalized()).to_matrix().to_4x4()
        with self.at(T(a) @ mat):
            self.turned([(0, r), (axis.length, r if end is None else end)], c, N, smooth)

    def turned(self, profile, c, N=16, smooth=True, caps=True):
        self.loft(
            [[(r * cos(tau * i / N), r * sin(tau * i / N), z) for i in range(N)] for z, r in profile],
            c,
            smooth,
            caps,
        )

    def beam(self, a, b, w, d, c, bev=0, **kw):
        v = V(b) - V(a)
        with self.at(T((V(a) + V(b)) * 0.5) @ V((0, 0, 1)).rotation_difference(v.normalized()).to_matrix().to_4x4()):
            self.box((0, 0, 0), (w, d, v.length), c, bev, **kw)

    def ball(self, p, r, c, N=12):
        with self.at(T(p) @ M.Diagonal((*r, 1))):
            self.turned([(sin(k * pi / N), max(0.01, cos(k * pi / N))) for k in range(-N // 2, N // 2 + 1)], c, N)

    def finish(self, name, collection=None, mat=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        cols = me.color_attributes.new(name="Pigment", type="BYTE_COLOR", domain="CORNER")
        cols.data.foreach_set("color_srgb", [v for col in self.col for v in col])
        layer = me.uv_layers.new(name="Livery")
        layer.data.foreach_set("uv", [v for uv in self.uv for v in uv])
        me.polygons.foreach_set("use_smooth", self.smooth)
        me.materials.append(mat or material())
        me.update()
        return object_in(name, me, collection)


def mesh_of(g, name):
    """The finished mesh datablock, without an object: for `object_in`, `many` and other instances."""
    o = g.finish(name)
    me = o.data
    bpy.data.objects.remove(o)
    return me


def many(name, meshes, pts, shadow=True):
    """One object that shows a mesh (or one of several) on many points: (x, y, z, yaw, scale[, which mesh])."""
    if not len(pts):
        return None
    col = bpy.data.collections.new(name + " models")
    for i, me in enumerate(meshes if isinstance(meshes, (list, tuple)) else [meshes]):
        col.objects.link(bpy.data.objects.new(f"{name} {i:03d}", me))
    q = random.Random(len(pts))
    n = len(col.objects)
    me = bpy.data.meshes.new(name)
    me.from_pydata([p[:3] for p in pts], [], [])
    for k, v in (
        ("yaw", [p[3] for p in pts]),
        ("size", [p[4] for p in pts]),
        ("pick", [p[5] if len(p) > 5 else q.randrange(n) for p in pts]),
        ("dye", [q.uniform(-0.12, 0.10) for _ in pts]),
    ):
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", [float(x) for x in v])
    o = object_in(name, me)
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket(name="In", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket(name="Out", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    new, link = g.nodes.new, g.links.new

    def at(k):
        a = new("GeometryNodeInputNamedAttribute")
        a.data_type = "FLOAT"
        a.inputs[0].default_value = k
        return a.outputs[0]

    start, end = new("NodeGroupInput"), new("NodeGroupOutput")
    models, put, turn = (
        new("GeometryNodeCollectionInfo"),
        new("GeometryNodeInstanceOnPoints"),
        new("ShaderNodeCombineXYZ"),
    )
    models.inputs["Collection"].default_value = col
    models.inputs["Separate Children"].default_value = models.inputs["Reset Children"].default_value = True
    put.inputs["Pick Instance"].default_value = True
    link(start.outputs[0], put.inputs["Points"])
    link(models.outputs[0], put.inputs["Instance"])
    link(at("pick"), put.inputs["Instance Index"])
    link(at("yaw"), turn.inputs["Z"])
    link(turn.outputs[0], put.inputs["Rotation"])
    link(at("size"), put.inputs["Scale"])
    link(put.outputs[0], end.inputs[0])
    o.modifiers.new("Many", "NODES").node_group = g
    o.visible_shadow = shadow
    return o
