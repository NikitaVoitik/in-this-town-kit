"""Small tools for modelling clothes and hair: one mesh for each piece."""

from math import cos, pi, sin

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


def bez(a, b, c, d, steps=16):
    a, b, c, d = [Vector(v) for v in (a, b, c, d)]
    return [
        a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t**2 * (1 - t) + d * t**3
        for t in (i / steps for i in range(steps + 1))
    ]


def arc(center, ru, rv, n=48, start=0, end=2 * pi):
    return [
        Vector(center) + Vector(ru) * cos(t) + Vector(rv) * sin(t)
        for t in (start + (end - start) * i / n for i in range(n + 1))
    ]


class Form:
    def __init__(self, actor, name, bone="UpperTorso", offset=(0, 0, 0)):
        self.actor, self.name, self.bone = actor, actor.name + " · " + name, bone
        self.offset = Vector(offset)
        self.bm = bmesh.new()
        self.mats, self.custom = [], {}

    def shade(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def mesh(self, points, faces, m, smooth=True, normals=None):
        vs = [self.bm.verts.new(self.offset + Vector(p)) for p in points]
        if normals is not None:
            self.custom.update(zip(vs, normals))
        slot = self.shade(m)
        for f in faces:
            face = self.bm.faces.new([vs[i] for i in f])
            face.material_index = slot
            face.smooth = smooth

    def box(self, c, size, m, r=0.025, rot=(0, 0, 0), steps=3):
        """Rounded box with true flat faces and radial fillet normals."""
        temp = bmesh.new()
        bmesh.ops.create_cube(temp, size=1.0)
        s = Vector(size)
        for v in temp.verts:
            v.co = Vector([v.co[i] * s[i] for i in range(3)])
        r = min(r, min(size) * 0.495)
        if r:
            bmesh.ops.bevel(temp, geom=temp.edges[:], offset=r, segments=steps, profile=0.5, affect="EDGES")
        temp.verts.index_update()
        R = rot if isinstance(rot, Matrix) else Euler(rot).to_matrix()
        normals = None
        if r:
            h = s * 0.5 - Vector((r,) * 3)
            normals = [
                R @ Vector([x - min(h[i], max(-h[i], x)) for i, x in enumerate(v.co)]).normalized() for v in temp.verts
            ]
        self.mesh(
            [Vector(c) + R @ v.co for v in temp.verts],
            [[v.index for v in f.verts] for f in temp.faces],
            m,
            bool(r),
            normals,
        )
        temp.free()

    def rings(self, rings, m, smooth=True, caps=True):
        n = len(rings[0])
        faces = [
            (a * n + j, a * n + (j + 1) % n, (a + 1) * n + (j + 1) % n, (a + 1) * n + j)
            for a in range(len(rings) - 1)
            for j in range(n)
        ]
        if caps:
            faces += [tuple(reversed(range(n))), tuple(range((len(rings) - 1) * n, len(rings) * n))]
        self.mesh([p for ring in rings for p in ring], faces, m, smooth)

    def ball(self, c, size, m, rot=(0, 0, 0), n=20):
        R = Euler(rot).to_matrix()
        temp = bmesh.new()
        bmesh.ops.create_uvsphere(temp, u_segments=n, v_segments=n // 2 + 2, radius=1)
        temp.verts.index_update()
        self.mesh(
            [Vector(c) + R @ Vector([v.co[i] * size[i] * 0.5 for i in range(3)]) for v in temp.verts],
            [[v.index for v in f.verts] for f in temp.faces],
            m,
        )
        temp.free()

    def patch(self, xz, y, depth, m, bevel=0):
        """Extruded vector graphic on the front (or back) of a garment."""
        pts = [[(x, y + dy, z) for x, z in xz] for dy in (-depth / 2, depth / 2)]
        if not bevel:
            self.rings(pts, m, False)
            return
        bm = bmesh.new()
        vs = [[bm.verts.new(v) for v in row] for row in pts]
        for j in range(len(xz)):
            bm.faces.new((vs[0][j - 1], vs[0][j], vs[1][j], vs[1][j - 1]))
        for row in vs:
            bm.faces.new(row)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, profile=0.5, affect="EDGES", clamp_overlap=True)
        bm.verts.index_update()
        self.mesh([v.co for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], m, False)
        bm.free()

    def tube(self, path, r, m, n=10, axis=None, depth=1.0, twist=0.0):
        """Transport a round or oval profile along a 3D path."""
        points = list(map(Vector, path))
        rings = []
        prev = None
        for i, p in enumerate(points):
            t = i / (len(points) - 1)
            tangent = (points[min(i + 1, len(points) - 1)] - points[max(0, i - 1)]).normalized()
            a = (
                Vector(axis(t) if callable(axis) else axis)
                if axis is not None
                else (prev if prev is not None else tangent.orthogonal().normalized())
            )
            a = (a - tangent * tangent.dot(a)).normalized()
            if a.length < 0.1:
                a = tangent.orthogonal().normalized()
            prev = a
            b = tangent.cross(a)
            radius = r(t) if callable(r) else r
            d = depth(t) if callable(depth) else depth
            rings.append(
                [p + radius * (a * cos(th) + b * d * sin(th)) for th in (2 * pi * k / n + t * twist for k in range(n))]
            )
        self.rings(rings, m)

    def finish(self):
        bm = self.bm
        if not bm.faces:
            bm.free()
            return
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.verts.index_update()
        normals = [(0.0, 0.0, 0.0)] * len(bm.verts)
        for v, n in self.custom.items():
            normals[v.index] = tuple(n)
        me = bpy.data.meshes.new(self.name)
        for m in self.mats:
            me.materials.append(m)
        bm.to_mesh(me)
        bm.free()
        if self.custom:
            me.normals_split_custom_set_from_vertices(normals)
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        self.actor.scene.collection.objects.link(ob)
        return self.actor.attach(ob, self.bone)
