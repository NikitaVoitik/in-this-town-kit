"""David's "Napoleon Crossing the Alps" with our Napoleon in it, in a gold frame on a museum wall.

Places are pixels of the real painting (960 x 1126): W(px, py, depth). The picture plane is y = 0, the camera looks north from -Y.
The painting was finished in 1801 and is in the public domain. No picture of it is used, everything is modelled."""

import math
from math import atan2, cos, pi, radians, sin

import bpy
import numpy as np
from mathutils import Matrix
from mathutils import Vector as V

from engine.anim import aim, empty, fcurves, key, linear, object_in
from engine.colour import linear_rgb
from engine.mesh import Mesh
from engine.nodes import Net
from engine.project import FONT_BOLD
from films.spartans.stage.common import W_
from films.spartans.stage.picture import FAR, HEIGHT, WALL, WIDTH, U
from library.armies import cavalry

ZC = 20.0  # height of the middle of the picture


def W(px, py, y=0.0):
    k = (FAR + y) / FAR
    return V(((px - 480) * U * k, y, ZC + (563 - py) * U * k))


def paint(name, c, rough=0.6, metal=0.0, two=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*linear_rgb(c), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.use_backface_culling = False
    return m


def grid(name, P, mat, smooth=True):
    """P[i][j] -> mesh"""
    P = np.asarray(P, float)
    a, b = P.shape[:2]
    i = np.arange(a * b).reshape(a, b)
    F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist()
    me = bpy.data.meshes.new(name)
    me.from_pydata(P.reshape(-1, 3).tolist(), [], F)
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    me.materials.append(mat)
    return object_in(name, me)


def backdrop(s):
    m = bpy.data.materials.new("Canvas")
    m.use_nodes = True
    nt = m.node_tree
    e = nt.nodes.new("ShaderNodeEmission")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(s.picture("alps_back.png")))
    t.extension = "MIRROR"
    nt.links.new(t.outputs[0], e.inputs[0])
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    e.inputs[1].default_value = 1.0
    k = 1.10
    me = bpy.data.meshes.new("Canvas")
    w, h = WIDTH / 2 * (FAR + WALL) / FAR, HEIGHT / 2 * (FAR + WALL) / FAR
    w, h = w * k, h * k
    me.from_pydata([(-w, WALL, ZC - h), (w, WALL, ZC - h), (w, WALL, ZC + h), (-w, WALL, ZC + h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for l, c in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[l.index].uv = c
    me.materials.append(m)
    o = object_in("Canvas", me)
    o.visible_shadow = False
    return o


def frame(s, wall="#4c1016"):
    """Gold leaf, carved: a hollow, two rounds, a bead row and leaves in the corners."""
    G_ = paint("Old gold", "#e0a53a", 0.34, 0.75)
    paint("Dark gold", "#8a5a18", 0.5, 0.6)
    prof = [
        (-0.02, 0.75),
        (0.0, -0.08),
        (0.10, -0.16),
        (0.20, -0.10),
        (0.26, -0.10),
        (0.34, -0.30),
        (0.46, -0.36),
        (0.58, -0.30),
        (0.66, -0.12),
        (0.86, -0.10),
        (1.02, -0.26),
        (1.12, -0.52),
        (1.26, -0.66),
        (1.42, -0.64),
        (1.54, -0.48),
        (1.60, -0.20),
        (1.62, 0.5),
    ]
    fine = []
    for a, b in zip(prof, prof[1:]):
        fine += [(a[0] + (b[0] - a[0]) * t / 4, a[1] + (b[1] - a[1]) * t / 4) for t in range(4)]
    fine.append(prof[-1])
    q = np.array(fine)
    q[2:-2, 1] = (q[1:-3, 1] + 2 * q[2:-2, 1] + q[3:-1, 1]) / 4
    w, h = WIDTH / 2, HEIGHT / 2
    for ax, az, L, l in ((1, 0, w, h), (0, 1, h, w), (-1, 0, w, h), (0, -1, h, w)):  # side by side, mitred
        rows = []
        for o, d in q:
            row = []
            for t in np.linspace(-1, 1, 161):
                along = t * (L + o)
                r = 0.0
                if 0.84 < o < 1.12:
                    r = -0.05 * abs(sin(along * 5.2)) ** 0.7  # the carved hollow
                if 1.16 < o < 1.5:
                    r = -0.035 * sin(along * 7.0 + o * 9)
                p = (
                    (along, -(l + o))
                    if ax == 1
                    else (l + o, along)
                    if az == 1
                    else (-along, l + o)
                    if ax == -1
                    else (-(l + o), -along)
                )
                row.append((p[0], d + r, ZC + p[1]))
            rows.append(row)
        grid("Gold frame", rows, G_)
    g = Mesh()
    col = "#e6ab40"

    def row(o, step_, r, d):
        for sx, _sz, L, l in ((1, 0, w + o, h + o), (0, 1, h + o, w + o)):
            n = int(2 * L / step_)
            for i in range(n + 1):
                t = -L + 2 * L * i / n
                for q_ in (-1, 1):
                    p = (t, q_ * l) if sx else (q_ * l, t)
                    g.ball((p[0], d, ZC + p[1]), (r, r, r), col, 6)

    row(0.76, 0.30, 0.095, -0.14)

    def leaf(cx, cz, ang, L, wd, d=-0.62):
        for i in range(6):
            u = i / 5
            x = cx + cos(ang) * L * u
            z = cz + sin(ang) * L * u
            rr = wd * (sin(pi * (0.12 + 0.84 * u)) ** 0.8)
            g.ball((x, d - 0.10 * sin(pi * u), z), (rr, 0.13, rr), col, 10)

    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * (w + 1.08), ZC + sz * (h + 1.08)
            base = atan2(-sz, -sx)
            g.ball((cx, -0.70, cz), (0.46, 0.24, 0.46), col, 14)
            g.ball((cx, -0.92, cz), (0.22, 0.14, 0.22), "#f7cf74", 12)
            for k_, L in (
                (0, 1.0),
                (0.55, 1.25),
                (-0.55, 1.25),
                (0.80, 2.1),
                (-0.80, 2.1),
                (pi, 0.62),
                (pi * 0.72, 0.62),
                (-pi * 0.72, 0.62),
            ):
                leaf(cx, cz, base + k_, L, 0.24)
    for cx, cz, dx, dz in ((0, ZC + h + 1.1, 1, 0), (-w - 1.1, ZC, 0, 1), (w + 1.1, ZC, 0, 1)):
        g.ball((cx, -0.74, cz), (0.42, 0.22, 0.42), col, 14)
        for q_ in (-1, 1):
            a0 = atan2(dz * q_, dx * q_)
            leaf(cx, cz, a0, 1.5, 0.25)
            leaf(cx, cz, a0 + 0.5, 0.95, 0.20)
            leaf(cx, cz, a0 - 0.5, 0.95, 0.20)
    o = g.finish("Carved leaves")
    o.data.materials.clear()
    o.data.materials.append(G_)
    [setattr(p, "use_smooth", True) for p in o.data.polygons]
    # the plate under the picture
    g = Mesh()
    pz = ZC - h - 1.12
    g.box((0, -0.72, pz), (6.0, 0.16, 0.98), "#caa042", 0.05)
    o = g.finish("Plate")
    o.data.materials.clear()
    o.data.materials.append(paint("Brass", "#f0c25a", 0.3, 0.55))
    for word, z, size in (
        ("NAPOLEON CROSSING THE ALPS", pz + 0.12, 0.315),
        ("Jacques-Louis David, 1801", pz - 0.30, 0.25),
    ):
        d = bpy.data.curves.new(word, "FONT")
        d.body, d.size, d.align_x, d.font = (
            word,
            size,
            "CENTER",
            bpy.data.fonts.load(str(FONT_BOLD), check_existing=True),
        )
        t = object_in(word, d)
        t.location = (0, -0.815, z)
        t.rotation_euler.x = pi / 2
        d.materials.append(paint("Engraved", "#2a1606", 0.7))
    # the wall round it
    m = paint("Museum wall", wall, 0.85)
    nt = m.node_tree
    N = Net(nt)
    geo = N.n("NewGeometry")
    n_ = N.noise(geo.outputs["Position"], 0.9, 4, 0.6)
    b = nt.nodes["Principled BSDF"]
    nt.links.new(N.mix(n_, linear_rgb(wall), tuple(v * 1.5 for v in linear_rgb(wall))), b.inputs["Base Color"])
    X, Z = 40, 50
    O, H_ = w + 1.3, h + 1.3
    me = bpy.data.meshes.new("Museum wall")
    v = [
        (-X, 0.35, ZC - Z),
        (X, 0.35, ZC - Z),
        (X, 0.35, ZC + Z),
        (-X, 0.35, ZC + Z),
        (-O, 0.35, ZC - H_),
        (O, 0.35, ZC - H_),
        (O, 0.35, ZC + H_),
        (-O, 0.35, ZC + H_),
    ]
    me.from_pydata(v, [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(m)
    object_in("Museum wall", me)


def lamp(name, kind, color, power, at, to, size=3, shadow=True):
    d = bpy.data.lights.new(name, kind)
    d.color, d.energy, d.use_shadow = linear_rgb(color), power, shadow
    if kind == "AREA":
        d.shape = "DISK"
        d.size = size
    else:
        d.angle = 0.06
    o = object_in(name, d)
    o.location = at
    aim(o, V(to) - V(at))
    return o


def spline(P, t):
    """Catmull-Rom through the rows of P at t 0..1 (array)."""
    P = np.asarray(P, float)
    n = len(P) - 1
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    x = np.clip(np.asarray(t, float) * n, 0, n - 1e-6)
    i = x.astype(int)
    u = (x - i)[..., None]
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return 0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u**2 + (-a + 3 * b - 3 * c + d) * u**3)


def wool():
    m = bpy.data.materials.get("Orange cloak") or paint("Orange cloak", "#d97f45", 0.85)
    b = m.node_tree.nodes["Principled BSDF"]
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = 0.25
    return m


def sheet(s, name, edges, fold, nu=84, nv=44, every=2, flip=False):
    """A cloth between edge curves: edges = rows (from one side to the other) of points (px, py, depth). fold(U, V, f) -> (dpx, dpy, ddepth). It moves on every second frame."""
    u, v = np.linspace(0, 1, nu), np.linspace(0, 1, nv)
    R_ = np.stack([spline(e, u) for e in edges])  # rows x nu x 3
    B = np.stack([spline(R_[:, i], v) for i in range(nu)])
    Uu, Vv = np.meshgrid(u, v, indexing="ij")

    def at(f):
        d = fold(Uu, Vv, f)
        p = B + np.stack(np.broadcast_arrays(*d), -1)
        k = (FAR + p[..., 2]) / FAR
        q = np.stack([(p[..., 0] - 480) * U * k, p[..., 2], ZC + (563 - p[..., 1]) * U * k], -1)
        return q[:, ::-1] if flip else q

    o = grid(name, at(1), wool())
    me = o.data
    o.shape_key_add(name="Basis")
    fs = list(range(1, s.n + 4, every))
    for f in fs[1:]:
        o.shape_key_add(name=f"f{f}").data.foreach_set("co", at(f).reshape(-1))
    sk = me.shape_keys
    sk.use_relative = False
    q = [b.frame for b in sk.key_blocks]
    for f, x in zip(fs, q):
        sk.eval_time = x
        sk.keyframe_insert("eval_time", frame=f)
    for fc in fcurves(sk):
        for p in fc.keyframe_points:
            p.interpolation = "LINEAR"
    t = o.modifiers.new("Thick", "SOLIDIFY")
    t.thickness = 0.05
    return o


def only_shadows_of(l, objs):
    """This lamp's shadows come from these things only: the frame must not darken the picture."""
    c = bpy.data.collections.new("Casts shadows")
    for o in objs:
        c.objects.link(o)
    l.light_linking.blocker_collection = c


UP_, HOOF = 13, W(400, 1052, 2.0)


def still(f):
    return (
        float(f) if f <= 21 else 21 + 8.0 * (1 - (1 - min(1, (f - 21) / 16)) ** 2)
    )  # everything moves until it is paint, then it stands still


def tilt(f):
    t = (f - 1) / (UP_ - 1)
    return (
        17
        + 28 * (1 - (1 - min(1, t)) ** 2.2)
        + (2.6 * math.exp(-(f - UP_) / 6) * sin((f - UP_) * 0.55) if f > UP_ else 0)
        + 1.2 * sin(still(f) * 0.21)
    )


def the_rider(s, M=None):
    """Napoleon on the rearing horse, cloak and hand, as David painted him. M: where the picture space lies in the world."""
    E = empty("Picture space", (0, 0, 0))
    E.matrix_world = M or Matrix.Identity(4)
    bpy.context.view_layer.update()
    K_ = 1.2
    n = s.actor("Napoleon", (0, 0, 0))
    ph = lambda f: 0.10 + 0.045 * sin(still(f) * 0.19) - 0.34 * (1 - min(1, (f - 1) / (UP_ - 1))) ** 2
    m = cavalry.ride(s, n, None, "gallop", at=(0, 0, 0), yaw=W_, phase=ph)
    r = m.root
    r.parent = E
    r.matrix_parent_inverse = Matrix.Identity(4)
    r.rotation_mode = "QUATERNION"
    r.scale = (-K_, K_, K_)
    T_, R_ = Matrix.Translation, Matrix.Rotation
    pose = lambda a: T_(HOOF) @ R_(W_, 4, "Z") @ R_(-radians(a), 4, "X") @ T_(-V((0, 1.9, 0)))
    for f in range(1, s.n + 3):
        P = pose(tilt(f))
        key(r, f, location=P.translation, rotation_quaternion=P.to_quaternion())
    linear(r)
    F_ = pose(45.0) @ Matrix.Diagonal((-K_, K_, K_, 1))
    s.gesture(n, (0, 28, 0, 0), (1, 28, 0, 0), bone="LowerTorso")
    s.gesture(n, (0, -2, 0, -20), ((UP_ + 2) / s.n, -3, 0, -68), (1, -3, 0, -66))
    s.gesture(n, (0, 0, 0, 0), (1, 0, 0, 0), bone="LeftLowerArm")
    s.gesture(n, (0, -152, 0, 0), (1, -152, 0, 0), bone="LeftUpperArm")
    n.arm.pose.bones["LeftUpperArm"].scale = (1.15, 1.62, 1.15)
    d_ = (W(480, 92, 0) - W(590, 165, 0)).normalized()
    up_ = V((d_.z, 0, -d_.x))
    g = Mesh()
    skin = "#f3cda5"
    Q = Matrix((up_, V((0, 1, 0)), d_)).transposed().to_4x4()
    Q.translation = W(592, 160, 3.9) + d_ * 0.10
    with g.at(Q @ Matrix.Scale(1.75, 4)):
        g.box((-0.02, 0, 0), (0.52, 0.50, 0.46), skin, 0.10, 3)
        g.box((0.17, 0, 0.50), (0.21, 0.22, 0.66), skin, 0.08, 3)
        g.box((-0.10, 0, 0.22), (0.34, 0.46, 0.18), skin, 0.08, 3)
    hand = g.finish("Pointing hand")
    sin_ = np.sin
    fly = [
        [(760, 400, 3.6), (660, 236, 4.2), (530, 128, 4.5), (392, 80, 4.6), (262, 66, 4.5), (150, 70, 4.2)],
        [(735, 460, 3.6), (610, 335, 4.4), (490, 240, 4.8), (365, 175, 4.8), (255, 138, 4.6), (178, 112, 4.1)],
        [(730, 540, 3.6), (590, 430, 4.3), (460, 340, 4.6), (350, 262, 4.6), (262, 206, 4.4), (196, 176, 4.0)],
    ]
    back = [
        [(668, 432, 0.55), (716, 408, 0.30), (764, 414, 0.55), (806, 446, 1.5), (828, 480, 2.8), (820, 500, 3.6)],
        [(690, 520, 0.10), (748, 500, -0.25), (812, 492, 0.05), (872, 512, 1.2), (900, 548, 2.7), (886, 566, 3.7)],
        [(716, 600, 0.15), (776, 600, -0.15), (838, 606, 0.20), (892, 622, 1.3), (914, 648, 2.7), (896, 660, 3.6)],
        [(744, 652, 0.60), (790, 676, 0.45), (836, 694, 0.75), (876, 700, 1.6), (890, 704, 2.7), (878, 700, 3.4)],
    ]

    def f1_(U_, V_, f):
        f = still(f)
        w = U_ * 9.5 - f * 0.34
        g_ = U_**0.8
        r = sin_(V_ * 17 + U_ * 5.0 + 0.8 * np.sin(w)) + 0.5 * sin_(V_ * 31 - U_ * 7.0)
        return (
            6 * g_ * np.sin(w + V_ * 3),
            17 * g_ * np.sin(w * 0.62 + 1.0) + 5 * r * g_,
            (0.05 + 0.30 * g_) * r + 0.22 * g_ * np.sin(w),
        )

    def f2_(U_, V_, f):
        f = still(f)
        w = V_ * 4 - f * 0.32
        r = sin_(U_ * 15 - V_ * 7.0) + 0.6 * sin_(U_ * 26 + V_ * 5.0)
        g_ = np.minimum(1, V_ * 2.2)
        return (
            6 * r * g_ + 9 * V_ * U_ * np.sin(w),
            5 * V_ * np.sin(w + 1) + 4 * r * g_,
            0.24 * r * (0.35 + 0.65 * g_) + 0.1 * V_ * np.sin(w),
        )

    for o in (sheet(s, "Cloak in the wind", fly, f1_, flip=True), sheet(s, "Cloak round his shoulders", back, f2_)):
        o.parent = r
        o.matrix_parent_inverse = F_.inverted()
    s.s.frame_set(UP_ + 1)
    bpy.context.view_layer.update()
    hand.parent = m.seat
    bpy.context.view_layer.update()
    D_ = pose(tilt(UP_ + 1)) @ pose(45.0).inverted()
    hand.matrix_world = E.matrix_world @ D_
    s.s.frame_set(1)
    return n, m, E
