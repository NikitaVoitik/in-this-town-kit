"""What nearly all shots of this film share.

North is +Y, where the wall stands; Napoleon comes from the south. People look south at yaw 0, north at pi.
geo_banner(s, at, yaw)       a banner of the Geography exam         wall(s, ...)          the three hundred across the road
gunners(s, places)           a crew round each cannon               ball(r)               a cannon ball
nap, kid                     Napoleon and the kids, standing        fr(s, f)              frame -> moment 0..1
kid_lips(s, hero, words)     the boy's mouth while he says a line   blur(s, stop, on)     sharp background and foreground from a frame on"""

import math
import random
from math import cos, pi, sin

import bpy
from mathutils import Vector as V

from engine.anim import empty, key, object_in
from engine.mesh import Mesh, mesh_of
from engine.project import FONT_BOLD
from films.spartans.stage.ground import ground
from library.armies import gunners as gunners_
from library.people.greeks import formations

N_, E_, W_ = pi, pi / 2, -pi / 2
SOUTH_SUN = dict(sunway=(-0.55, 0.40, -0.74))


def way(yaw):
    return V((sin(yaw), -cos(yaw), 0))


def _font():
    return bpy.data.fonts.load(str(FONT_BOLD), check_existing=True)


def plain(name, c, rough=0.7):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Roughness"].default_value = rough
    return m


def geo_banner(s, at, yaw=0, height=24, width=11, k=0, word="GEOGRAPHY", wave=True):
    """A hanging banner on a cross pole: dark red cloth, gold rim, a globe, the word. Foot at the origin, front to -Y. It moves in the wind."""
    H = width * 1.45
    top = height - 1.2
    root = empty("Geography banner")
    root.location = at
    root.rotation_euler.z = yaw
    P = lambda x, z, d=0: V((x, -1.05 - d + 0.55 * sin(x * 0.55 + z * 0.35 + k) * min(1, (top - z) / 5), z))
    g = Mesh()
    g.tube((0, 0, -1), (0, 0, height), 0.26, "#6b4526", 10)
    g.tube((-width / 2 - 0.7, -0.75, top + 0.1), (width / 2 + 0.7, -0.75, top + 0.1), 0.2, "#6b4526", 8)
    g.ball((0, 0, height + 0.4), (0.55, 0.55, 0.55), "#f3b63a", 12)
    for h in (-1, 1):
        g.ball((h * (width / 2 + 0.8), -0.75, top + 0.1), (0.36, 0.36, 0.36), "#f3b63a", 8)
    o = g.finish("Banner pole")
    o.parent = root
    c = Mesh()
    nx, nz = 14, 18
    X = lambda i: -width / 2 + width * i / nx
    Z = lambda i, j: top - H * j / nz - (1.6 * (1 - abs(2 * i / nx - 1)) * j / nz)
    for i in range(nx):
        for j in range(nz):
            q = [P(X(a), Z(a, b)) for a, b in ((i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j))]
            rim = i in (0, nx - 1) or j in (0, nz - 1)
            c.panel([tuple(v) for v in q], "#f0b43c" if rim else "#a3161c")
            c.panel([tuple(v + V((0, 0.22, 0))) for v in q[::-1]], "#7c1016")
    R0, cx, cz = width * 0.30, 0, top - H * 0.44
    GOLD = "#ffd166"

    def strip(pts, w, closed=False):
        for a, b in zip(pts, pts[1:] + (pts[:1] if closed else [])):
            a, b = V(a), V(b)
            if (b - a).length < 1e-5:
                continue
            n = (b - a).normalized()
            m = V((-n.y, n.x)) * w / 2
            q = [a - m, b - m, b + m, a + m]
            c.panel([tuple(P(v.x, v.y, 0.15)) for v in q], GOLD)

    disc = [(cx + R0 * cos(t * pi / 18), cz + R0 * sin(t * pi / 18)) for t in range(36)]
    for a, b in zip(disc, disc[1:] + disc[:1]):
        for u, v in [(k_ / 8, (k_ + 1) / 8) for k_ in range(8)]:
            q = [(cx + (p[0] - cx) * w, cz + (p[1] - cz) * w) for p, w in ((a, u), (a, v), (b, v), (b, u))]
            q = [p for i_, p in enumerate(q) if u or i_ != 3]
            c.panel([tuple(P(x, z, 0.09)) for x, z in q[::-1]], "#1d5fb8")
    strip(disc, R0 * 0.13, True)
    for e in (0.42,):
        strip([(cx + e * R0 * cos(t * pi / 18), cz + R0 * sin(t * pi / 18)) for t in range(36)], R0 * 0.075, True)
    strip([(cx, cz - R0 + 2 * R0 * t / 10) for t in range(11)], R0 * 0.075)
    for h in (-0.5, 0, 0.5):
        L = R0 * math.sqrt(1 - h * h)
        strip([(cx - L + 2 * L * t / 12, cz + h * R0) for t in range(13)], R0 * 0.075)
    o = c.finish("Banner cloth")
    o.parent = root
    d = bpy.data.curves.new("Banner word", "FONT")
    d.body, d.size, d.align_x, d.align_y, d.font, d.resolution_u = word, width * 0.165, "CENTER", "CENTER", _font(), 3
    t = object_in("Banner word src", d)
    t.location = (0, 0, 0)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    wz = top - H * 0.80
    for v in me.vertices:
        v.co = P(v.co.x, wz + v.co.y - 0.10 * (1 - abs(2 * v.co.x / width)), 0.07)
    me.materials.clear()
    me.materials.append(plain("Banner gold", (1.0, 0.60, 0.13)))
    w = object_in("Banner word", me)
    w.parent = root
    if wave:
        for f in range(1, s.n + 4, 4):
            key(
                root,
                f,
                rotation_euler=(
                    0.018 * sin(f * 0.21 + k),
                    0.022 * sin(f * 0.17 + k * 2),
                    yaw + 0.03 * sin(f * 0.13 + k),
                ),
            )
    return root


def ball(r=0.62):
    if "Iron ball" in bpy.data.meshes:
        return bpy.data.meshes["Iron ball"]
    g = Mesh()
    g.ball((0, 0, 0), (r, r, r), "#4b4f5e", 28)
    g.ball((0.3 * r, -0.5 * r, 0.55 * r), (0.45 * r,) * 3, "#646a7c", 12)
    return mesh_of(g, "Iron ball")


def linstock(lit=True):
    """The long match for a cannon, held upright: grip at the origin, the glowing end at (0, 0, 2.6)."""
    g = Mesh()
    g.tube((0, 0, -2.2), (0, 0, 2.3), 0.10, "#7a4a24", 10)
    g.tube((0, 0, 1.7), (0, 0, 2.5), 0.16, "#d9c9a2", 10)
    g.ball((0, 0, 2.62), (0.17, 0.17, 0.17), "#ff8a2a", 10)
    return g.finish("Linstock")


def gunners(s, places, army="French", hero=True, seed=2, crew=None):
    """places: (x, y, yaw[, z]) of the guns. Puts a crew round each."""
    q = random.Random(seed)
    for _i, p in enumerate(places):
        x, y, yaw = p[:3]
        for pose, dx, dy, tw in [gunners_.CREW[c] for c in crew] if crew else gunners_.CREW[: 5 if hero else 3]:
            a, b = gunners_.local(x, y, yaw, -dx, dy)
            o = object_in("Gunner", gunners_.gunner(army, pose, hero))
            o.location = (a, b, p[3] if len(p) > 3 else ground(a, b))
            o.rotation_euler.z = yaw + tw + q.uniform(-0.1, 0.1)


def wall(s, at=(0, 0, 0), mode="wall", rows=15, files=20, hero=3, yaw=0, flags=None):
    """The three hundred across the road: shields closed, spears down in front and up behind."""
    return formations.wall(s, at, files, rows, yaw, mode, hero)


def fr(s, f):
    return (f - 1) / (s.n - 1)


def nap(s, x, y, yaw=0, **k):
    return s.actor("Napoleon", (x, y, ground(x, y)), yaw, **k)


def kid(s, name, x, y, yaw=0, **k):
    return s.actor(name, (x, y, ground(x, y)), yaw, **k)


REST = dict(right_hand=(-1.4, -0.3, -0.2), left_hand=(1.4, -0.3, -0.2))


def blur(s, stop=1.8, on=None):
    s.cam.data.dof.use_dof = True
    s.cam.data.dof.aperture_fstop = stop


def kid_lips(s, h, words=None):
    """The hero's own mouth while he says his line: two drawings of his doubtful face, mouth half open and open."""
    s.speak_with(h, ("skeptical", None), ("excited", "examhero_mid.png"), ("scared", "examhero_open.png"), words)
