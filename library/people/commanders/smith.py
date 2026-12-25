"""Small tools for modelling armour. All pieces of one accessory become one mesh with several materials."""

from collections import defaultdict
from math import cos, pi, sin, tau
from math import radians as rad

import bmesh
import bpy
from mathutils import Euler, Matrix
from mathutils import Vector as V

from engine.colour import linear_rgb
from engine.modeling import mat

SIDES = ((-1, "Right"), (1, "Left"))

# sRGB swatches, roughness, metal
swatches = {
    "sun": ("ffd978", 0.27, 0.55),
    "gold": ("e9a43c", 0.32, 0.56),
    "shade": ("99501d", 0.38, 0.47),
    "brass": ("c0783f", 0.36, 0.62),
    "copper": ("f6ad61", 0.31, 0.53),
    "patina": ("67332b", 0.4, 0.48),
    "steel": ("a5bbd6", 0.3, 0.61),
    "iron": ("414c66", 0.38, 0.58),
    "gun": ("202336", 0.39, 0.45),
    "pearl": ("fff1d7", 0.36, 0.16),
    "bone": ("f3d9a9", 0.43, 0),
    "ivory": ("ffedce", 0.54, 0),
    "ox": ("541e22", 0.52, 0),
    "hide": ("7e3b27", 0.47, 0),
    "hide2": ("a15531", 0.47, 0),
    "dark": ("341c24", 0.51, 0),
    "sole": ("131220", 0.57, 0),
    "boot": ("222237", 0.37, 0.08),
    "red": ("c9142c", 0.63, 0),
    "wine": ("770f27", 0.65, 0),
    "blood": ("92112c", 0.6, 0),
    "royal": ("ef2336", 0.6, 0),
    "night": ("1b1a31", 0.72, 0),
    "navy": ("263259", 0.58, 0),
    "cream": ("f9edda", 0.62, 0),
    "white": ("fff9ef", 0.5, 0),
    "sky": ("69c7fd", 0.43, 0.12),
    "teal": ("086267", 0.61, 0),
    "deep": ("092e40", 0.64, 0),
    "jade": ("19dfbe", 0.23, 0.26),
    "ruby": ("dd142f", 0.26, 0.28),
    "lacquer": ("b81520", 0.25, 0.25),
    "vermilion": ("ed3320", 0.29, 0.24),
    "black": ("121326", 0.29, 0.22),
    "rope": ("efba7d", 0.58, 0.04),
    "fur": ("e7dbba", 0.86, 0),
    "fur2": ("b79b80", 0.82, 0),
    "fur3": ("fff0d9", 0.8, 0),
    "sea": ("234581", 0.63, 0),
    "blue": ("336eac", 0.52, 0),
    "wood": ("63302a", 0.6, 0),
    "sash": ("821238", 0.57, 0),
}


def rot(x=0, y=0, z=0):
    return Euler(tuple(map(rad, (x, y, z)))).to_matrix()


def mix(a, b, t):
    return V(a).lerp(V(b), t)


def curve(*coords, n=12):
    def point(t):
        p = list(map(V, coords))
        while len(p) > 1:
            p = [a.lerp(b, t) for a, b in zip(p, p[1:])]
        return p[0]

    return [point(i / n) for i in range(n + 1)]


def steps(n):
    return [i / n for i in range(n + 1)]


def circle(n):
    return [tau * i / n for i in range(n)]


def ring(x, y, z, a, b, n=48, p=2, phase=0):
    # Superellipse (p=2 for a regular ellipse). Polar sampling is even at the seams.
    r = []
    for t in circle(n):
        u, v = sin(t + phase), -cos(t + phase)
        f = (abs(u) ** p + abs(v) ** p) ** (-1 / p)
        r.append(V((x + a * u * f, y + b * v * f, z)))
    return r


def ref(tangent, normal):
    u = tangent.cross(V(normal))
    if u.length < 1e-6:
        u = tangent.orthogonal()
    u.normalize()
    return u, u.cross(tangent).normalized()


def val(a, t):
    return a(t) if callable(a) else a


class Smith:
    def __init__(self, scene):
        self.scene = scene
        self.materials = {}
        self.parts = defaultdict(list)
        self.place("UpperTorso", "Uniform")

    def palette(self, key, color, rough=0.6, metal=0):
        self.materials[key] = mat(key, linear_rgb(color), rough, metal)

    def m(self, c):
        if c not in self.materials:
            self.palette(c, *swatches[c])
        return self.materials[c]

    def place(self, bone, name):
        self.part = (bone, name)

    def emit(self, color, verts, faces, bevel=0, sharp=46, smooth=True):
        self.parts[self.part].append((color, verts, faces, bevel, sharp, smooth))

    def finish(self):
        for (bone, name), pieces in self.parts.items():
            bm = bmesh.new()
            cols = []
            for c, vs, fs, b, angle, smooth in pieces:
                if c not in cols:
                    cols.append(c)
                mid = cols.index(c)
                vertices = [bm.verts.new(p) for p in vs]
                faces = [bm.faces.new([vertices[i] for i in f]) for f in fs]
                bmesh.ops.recalc_face_normals(bm, faces=faces)
                for f in faces:
                    f.material_index = mid
                    f.smooth = smooth
                edges = {e for f in faces for e in f.edges}
                if b:
                    geom = [e for e in edges if e.calc_face_angle(0) > rad(27)]
                    if geom:
                        result = bmesh.ops.bevel(
                            bm,
                            geom=geom + vertices,
                            offset=b,
                            segments=3,
                            profile=0.5,
                            affect="EDGES",
                            clamp_overlap=True,
                        )
                        for f in result["faces"]:
                            f.smooth = True
                            f.material_index = mid
                        edges = set(result["edges"])
                if angle:
                    for e in edges:
                        if e.is_valid and e.calc_face_angle(0) > rad(angle):
                            e.smooth = False
            mesh = bpy.data.meshes.new(name)
            bm.to_mesh(mesh)
            bm.free()
            for c in cols:
                mesh.materials.append(self.m(c))
            ob = bpy.data.objects.new(name, mesh)
            self.scene.collection.objects.link(ob)
            if any(p[3] for p in pieces):
                normal = ob.modifiers.new("Polished edges", "WEIGHTED_NORMAL")
                normal.keep_sharp = True
                normal.weight = 45
            yield bone, ob

    def loft(self, c, rings, b=0, sharp=46, smooth=True, closed=False):
        n = len(rings[0])
        verts = [p for ring_ in rings for p in ring_]
        faces = []
        for i in range(len(rings) if closed else len(rings) - 1):
            a = i * n
            d = (i + 1) % len(rings) * n
            faces.extend((a + j, a + (j + 1) % n, d + (j + 1) % n, d + j) for j in range(n))
        if not closed:
            faces.extend([list(range(n))[::-1], list(range(len(verts) - n, len(verts)))])
        self.emit(c, verts, faces, b, sharp, smooth)

    def box(self, c, pos, size, b=0.025, R=None):
        x, y, z = [s * 0.5 for s in size]
        self.loft(
            c,
            [
                [V(pos) + (R or Matrix.Identity(3)) @ V((u, v, w)) for u, v in ((-x, -y), (x, -y), (x, y), (-x, y))]
                for w in (-z, z)
            ],
            b,
        )

    def panel(self, c, outline, thick=0.04, b=0.012, normal=(0, -1, 0)):
        self.loft(c, [[V(p) + V(normal) * k for p in outline] for k in (-thick, 0)], b)

    def plate(self, c, y, xz, thick=0.04, b=0.012):
        self.panel(c, [(x, y, z) for x, z in xz], thick, b)

    def ball(self, c, center, scale, R=None, n=18):
        self.loft(
            c,
            [
                [
                    V(center)
                    + (R or Matrix.Identity(3))
                    @ V((scale[0] * cos(a) * cos(t), scale[1] * cos(a) * sin(t), scale[2] * sin(a)))
                    for t in circle(n)
                ]
                for a in ((i - 0.5) * (pi - 0.015) for i in steps(max(6, n // 2)))
            ],
            sharp=0,
        )

    def tube(self, c, path, r, depth=None, normal=(0, -1, 0), n=10, b=0, smooth=True):
        path = list(map(V, path))
        rings = []
        for i, p in enumerate(path):
            t = i / (len(path) - 1)
            d = (path[min(i + 1, len(path) - 1)] - path[max(0, i - 1)]).normalized()
            u, v = ref(d, val(normal, t))
            rings.append(
                [
                    p + u * (cos(a) * val(r, t)) + v * (sin(a) * val(depth if depth is not None else r, t))
                    for a in circle(n)
                ]
            )
        self.loft(c, rings, b, 65, smooth)

    def rod(self, c, a, b, r, edge=0, n=16):
        self.tube(c, [a, b], r, n=n, b=edge)

    def badge(self, c, pos, r, thick=0.044, n=32, axis=(0, -1, 0), b=0.009):
        self.rod(c, V(pos) - V(axis) * thick, V(pos), r, b, n)

    def rim(self, c, pos, r, w=0.014, axis=(0, -1, 0), n=36):
        axis = V(axis).normalized()
        u, v = ref(axis, (0, 0, 1))
        self.loft(
            c,
            [
                [V(pos) + (u * cos(a) + v * sin(a)) * (r + w * cos(b)) + axis * w * sin(b) for b in circle(8)]
                for a in circle(n)
            ],
            closed=True,
        )

    def strip(self, c, path, width, thick=0.025, normal=(0, -1, 0), b=0.006):
        path = list(map(V, path))
        rings = []
        for i, p in enumerate(path):
            t = i / (len(path) - 1)
            d = (path[min(i + 1, len(path) - 1)] - path[max(0, i - 1)]).normalized()
            u, v = ref(d, val(normal, t))
            rings.append(
                [p + u * (j * val(width, t) * 0.5) + v * (k * thick) for j, k in ((-1, 0), (1, 0), (1, -1), (-1, -1))]
            )
        self.loft(c, rings, b)

    def bands(self, c, profile, p=2, n=48, b=0):
        self.loft(c, [ring(x, y, z, a, d, n, p) for x, y, z, a, d in profile], b)

    def lock(self, c, pts, w, depth=0.6, normal=(0, -1, 0), tip=0.025, n=8):
        self.tube(
            c,
            curve(*pts),
            lambda t: w * (0.7 + 0.3 * sin(pi * t)) * (1 - (1 - tip) * t**3),
            lambda t: w * depth * (1 - (1 - tip) * t * t),
            normal,
            n,
        )
