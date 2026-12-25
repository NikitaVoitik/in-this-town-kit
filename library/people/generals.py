"""Two generals of 1812, and the furniture of a defeat.

kutuzov(s, pos, yaw=0, mood=None)                     moods: neutral (tired, the bad eye half shut), shut, one, wide, smirk
alexander(s, pos, yaw=0, mood=None, sabre=False)      moods: arrogant (default), neutral, angry, smirk, shocked, shut
    -> actors: s.gesture (bones Head, UpperTorso, RightUpperArm ...), s.hold and s.face work. The lips follow the words of
    who = "Kutuzov" or "Alexander". icicles=True hangs ice in their hair.
act(s, a, (frame, mood), ...)                         changes the face, the lips keep talking
hand_to(s, a, "Left", (frame, (x, y, z)), ...)        puts a hand to a place in his own space (chest y -0.6, shoulders z 1.75, eyes z 2.7)
sway(s, a, power)                                     wind in Alexander's plumes

folding_chair(s, pos, yaw) -> root                    sit(s, a, chair) puts him in it; afterwards move the chair, not him
iron_cage(s, pos, yaw) -> root                        root["door"] is the hinge: rotation_euler.z 0 = shut, -1.9 = open. put_in(s, cage, chair)"""

import math
import random
from math import cos, pi, radians, sin, tau

import bpy
from mathutils import Euler, Matrix
from mathutils import Vector as V

from engine.anim import R, T, empty, fcurves, key, object_in
from engine.colour import linear_rgb
from engine.lips.mouths import MOODS
from engine.mesh import Mesh
from engine.project import FONT_BOLD, asset
from library.armies import cavalry
from library.nature.snow import smooth
from library.people import faces
from library.people.cloth import _cloth, _glass, _only, _paint, _sheet
from library.people.commanders.smith import Smith, circle, curve, ring, rot, steps, swatches
from library.people.faces import SKIN

swatches.update(
    {
        "coatk": ("1f6440", 0.72, 0),
        "coatk2": ("123f2c", 0.72, 0),
        "vest": ("f6f1e4", 0.66, 0),
        "vest2": ("d8cfbd", 0.7, 0),
        "scarlet": ("c81f30", 0.62, 0),
        "greycloth": ("5d6670", 0.75, 0),
        "snow0": ("e9e7e4", 0.6, 0),
        "snow1": ("ffffff", 0.6, 0),
        "snow2": ("ffffff", 0.55, 0),
        "snow3": ("bdbcc2", 0.62, 0),
        "capw": ("f8f5ec", 0.66, 0),
        "capr": ("cc1b2c", 0.6, 0),
        "alba": ("fbf8f2", 0.6, 0),
        "alba2": ("d9dbe6", 0.62, 0),
        "ice": ("7cc4f2", 0.5, 0),
        "ice2": ("4a93d0", 0.5, 0),
        "blk": ("14141f", 0.45, 0.05),
        "org": ("f58a1f", 0.55, 0),
        "lime": ("a6f04a", 0.5, 0),
        "leaf": ("0ca45e", 0.6, 0),
        "deepg": ("074a38", 0.6, 0),
        "bl0": ("e8b548", 0.5, 0),
        "bl1": ("f6cf6c", 0.48, 0),
        "bl2": ("ffe9a4", 0.45, 0),
        "bl3": ("b97d2a", 0.55, 0),
        "rd0": ("b8391b", 0.52, 0),
        "rd1": ("d9531f", 0.5, 0),
        "rd2": ("f58440", 0.48, 0),
        "rd3": ("842711", 0.56, 0),
        "marsh": ("1b2f86", 0.62, 0),
        "marsh2": ("101c57", 0.64, 0),
        "cord": ("d01830", 0.55, 0),
        "cord2": ("940f22", 0.58, 0),
        "chemg": ("0fb56c", 0.68, 0),
        "chemd": ("067048", 0.68, 0),
    }
)


class Moods(tuple):
    """Unknown names fall back to the first face, so the duke's names work for everybody."""

    def index(self, m, *a):
        return tuple.index(self, m) if m in self else 0


MOODS.update({name: Moods(moods) for name, moods in faces.MOODS.items()})


# ---------------------------------------------------------------- shared body work
class Body:
    """A torso as rows of (z, half width, front depth, back depth). Points on it, so that everything sewn on lies on the cloth."""

    def __init__(b, rows, p=2.6):
        b.r, b.p = rows, p

    def row(b, z):
        r = b.r
        if z <= r[0][0]:
            return r[0][1:]
        for i in range(len(r) - 1):
            if z <= r[i + 1][0]:
                t = (z - r[i][0]) / (r[i + 1][0] - r[i][0])
                P = [r[max(0, i - 1)], r[i], r[i + 1], r[min(len(r) - 1, i + 2)]]
                out = []
                for k in (1, 2, 3):
                    a, c, d, e = [q[k] for q in P]
                    out.append(
                        0.5
                        * (2 * c + (d - a) * t + (2 * a - 5 * c + 4 * d - e) * t * t + (3 * c - a - 3 * d + e) * t**3)
                    )
                return out
        return r[-1][1:]

    def pt(b, z, th, off=0.0):
        w, f, k = b.row(z)
        u, v = sin(th), -cos(th)
        q = (abs(u) ** b.p + abs(v) ** b.p) ** (-1 / b.p)
        return V(((w + off) * u * q, ((f if v < 0 else k) + off) * v * q, z))

    def front(b, x, z, off=0.0):
        w, f, _ = b.row(z)
        q = min(0.995, abs(x) / (w + off))
        return V((x, -(f + off) * (1 - q**b.p) ** (1 / b.p), z))

    def rear(b, x, z, off=0.0):
        w, _, k = b.row(z)
        q = min(0.995, abs(x) / (w + off))
        return V((x, (k + off) * (1 - q**b.p) ** (1 / b.p), z))

    def normal(b, x, z):
        e = 0.03
        return ((b.front(x + e, z) - b.front(x - e, z)).cross(b.front(x, z + e) - b.front(x, z - e))).normalized()

    def angle(b, x, z, off=0.0):
        """The angle at which the cloth passes x on the front."""
        lo, hi = 0.0, pi / 2
        for _ in range(30):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if b.pt(z, m, off).x < x else (lo, m)
        return lo

    def rings(b, z0, z1, n=16, off=0.0, m=48):
        return [[b.pt(z0 + (z1 - z0) * i / n, tau * j / m, off) for j in range(m)] for i in range(n + 1)]


def _band(g, b, c, pts, width, off=0.03, thick=0.035, n=24):
    """A ribbon that lies on the cloth, pts are (x, z) on the front."""
    path = _spline([V((x, 0, z)) for x, z in pts], n)
    q = [b.front(p.x, p.z, off) for p in path]
    g.strip(
        c,
        q,
        width,
        thick,
        lambda t: b.normal(
            path[min(len(path) - 1, round(t * (len(path) - 1)))].x,
            path[min(len(path) - 1, round(t * (len(path) - 1)))].z,
        ),
        0.008,
    )


def _spline(pts, n=24):
    pts = [V(p) for p in pts]
    out = []
    m = len(pts) - 1
    for i in range(n + 1):
        t = i / n * m
        k = min(m - 1, int(t))
        t -= k
        p0, p1, p2, p3 = pts[max(0, k - 1)], pts[k], pts[k + 1], pts[min(m, k + 2)]
        out.append(
            0.5
            * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t**3)
        )
    return out


def _star(g, c, normal, r, col="steel", n=8, r2=0.5, thick=0.03):
    n0 = V(normal).normalized()
    u = V((0, 0, 1)).cross(n0).normalized()
    w = n0.cross(u)
    g.panel(
        col,
        [V(c) + (u * sin(a) + w * cos(a)) * r * (r2 if i % 2 else 1) for i, a in enumerate(circle(2 * n))],
        thick,
        0.004,
        n0,
    )


def _under(path, w):
    """Is a point covered by the sash that runs along path?"""
    q = _spline([V((x, 0, z)) for x, z in path], 40)
    return lambda p: min(math.hypot(p.x - c.x, p.z - c.z) for c in q) < w


def _leaves(g, pts, normals, size=0.10, step=0.105, col=("gold", "sun"), skip=None):
    """Thick gold oak leaves in pairs along a line."""
    L = sum((b - a).length for a, b in zip(pts, pts[1:]))
    n = max(2, int(L / step))
    path = _spline(pts, n)
    for i, p in enumerate(path):
        if skip and skip(p):
            continue
        d = (path[min(n, i + 1)] - path[max(0, i - 1)]).normalized()
        nn = V(normals(i / n)).normalized()
        u = d.cross(nn).normalized()
        a = 0.75
        for h in (-1, 1):
            e = d * cos(a) + u * h * sin(a)
            q = Matrix((e, nn.cross(e), nn)).transposed()
            g.ball(col[(i + (h > 0)) % 2], p + e * size * 0.62 + nn * 0.018, (size * 0.82, size * 0.40, 0.036), q, 8)
    g.tube(col[1], [p + V(normals(i / n)).normalized() * 0.03 for i, p in enumerate(path)], 0.020, n=6)


def _snail(g, c, at, normal, r=0.14, turns=1.35, w=0.048, spin=1, start=0.0, lift=0.03, hi=None):
    """One curl of hair, seen from the front: a strand rolled into itself."""
    n0 = V(normal).normalized()
    u = V((0, 0, 1)).cross(n0).normalized()
    v = n0.cross(u)
    at = V(at)
    path = []
    for i in range(23):
        t = i / 22
        a = start + spin * tau * turns * t
        q = r * (1 - 0.86 * t)
        path.append(at + (u * cos(a) + v * sin(a)) * q + n0 * (lift + 0.075 * t))
    g.tube(c, path, lambda t: w * (0.55 + 0.6 * sin(pi * min(1, t * 1.15) ** 0.7)), n=8)
    if hi:
        g.tube(hi, [p + n0 * w * 0.80 + v * 0.008 for p in path[2:17]], w * 0.26, n=5)


def _bones(a):
    """How a mesh made in the rig's rest space hangs on each bone."""
    A = a.arm
    up = next(
        o for o in a.col.all_objects if o.type == "MESH" and o.parent_type == "BONE" and o.parent_bone == "UpperTorso"
    )
    tail = lambda n: A.data.bones[n].matrix_local @ T((0, A.data.bones[n].length, 0))
    W = tail("UpperTorso") @ up.matrix_parent_inverse
    return {b.name: tail(b.name).inverted() @ W for b in A.data.bones}


def _hang(a, ob, bone, name=None):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    a.col.objects.link(ob)
    ob.parent, ob.parent_type, ob.parent_bone = a.arm, "BONE", bone
    ob.matrix_parent_inverse = a.rest[bone].copy()
    ob.matrix_basis = Matrix.Identity(4)
    ob.name = "chem " + (name or ob.name)
    return ob


def _arms(a, k=1.0, out=0.0, spread=0.0):
    """Thicker or thinner arms, moved out from the body, hanging a little away from it. Every mesh on an arm comes along."""
    for o in a.col.all_objects:
        if o.type != "MESH":
            continue
        where = (o.parent_bone if o.parent_type == "BONE" else "") + " " + o.name
        if not any(x in where for x in ("UpperArm", "LowerArm", "Hand")):
            continue
        if k != 1.0:
            if o.data.users > 1:
                o.data = o.data.copy()
            skinned = o.parent_type != "BONE"
            cap = "Elbow" in o.name
            c = 0 if cap else math.copysign(1.5, sum(v.co.x for v in o.data.vertices))
            j = 2 if skinned else 1
            for q in ([x.data for x in o.data.shape_keys.key_blocks] if o.data.shape_keys else []) + [o.data.vertices]:
                for v in q:
                    p = v.co.copy()
                    p.x = c + (p.x - c) * k
                    p[j] *= k
                    v.co = p
    for side, h in (("Left", 1), ("Right", -1)):
        pb = a.arm.pose.bones[side + "UpperArm"]
        m = a.arm.matrix_basis.to_3x3() @ pb.bone.matrix_local.to_3x3()
        pb.location = pb.location + m.inverted() @ V((h * out, 0, 0))
        pb.rotation_mode = "QUATERNION"
        q = m.to_quaternion()
        pb.rotation_quaternion = (
            q.inverted() @ Euler((0, radians(-spread * h), 0)).to_quaternion() @ q @ pb.rotation_quaternion
        )


def _face(a, name):
    """His own expressions and mouths on the head: the switches of the rig stay, so the lips and s.face keep working."""
    head = next(o for o in a.col.all_objects if o.type == "MESH" and o.name.split(".")[1:2] == ["Head"])
    m = head.active_material
    nt = m.node_tree
    L = nt.links.new
    M = MOODS[name]
    N = len(M)
    skin = (*linear_rgb(SKIN[name]), 1)
    face = next(n for n in nt.nodes if n.label == "face")
    sw = nt.nodes["Principled BSDF"].inputs["Base Color"].links[0].from_node
    on, patch = sw.inputs[6].links[0].from_node, sw.inputs[7].links[0].from_node
    tex = patch.inputs[7].links[0].from_node
    tex.image = bpy.data.images.load(str(asset(f"textures/faces/{name}_mouths.png")), check_existing=True)
    tex.inputs["Vector"].links[0].from_node.inputs[1].default_value = (0.25, 0.5 / N, 1)
    x = nt.nodes.new("ShaderNodeSeparateXYZ")
    L(nt.nodes.new("ShaderNodeTexCoord").outputs["UV"], x.inputs[0])
    q = nt.nodes.new("ShaderNodeMath")
    q.operation = "ADD"
    L(x.outputs[0], q.inputs[0])
    L(face.outputs[0], q.inputs[1])
    d = nt.nodes.new("ShaderNodeMath")
    d.operation = "DIVIDE"
    L(q.outputs[0], d.inputs[0])
    d.inputs[1].default_value = N
    c = nt.nodes.new("ShaderNodeCombineXYZ")
    L(d.outputs[0], c.inputs[0])
    L(x.outputs[1], c.inputs[1])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(asset(f"textures/faces/{name}_faces.png")), check_existing=True)
    t.extension = "CLIP"
    L(c.outputs[0], t.inputs["Vector"])
    L(t.outputs["Alpha"], on.inputs[0])
    L(t.outputs["Color"], on.inputs[7])
    on.inputs[6].default_value = patch.inputs[6].default_value = skin
    m["mouth_actor"] = name
    a.value = face.outputs[0]
    a.head = head
    return m


def act(s, a, *beats):
    """(frame, mood) ...: the expression changes, the lips are not touched."""
    M = MOODS[a.who.lower()]
    v = a.value
    m = v.id_data
    keyed = (
        m.animation_data
        and m.animation_data.action
        and any("Value" in fc.data_path and "Mouth" not in fc.data_path for fc in fcurves(m))
    )
    if not keyed and beats[0][0] > 1:
        v.keyframe_insert("default_value", frame=1)
    for f, mood in beats:
        v.default_value = float(M.index(mood))
        v.keyframe_insert("default_value", frame=f)
    for fc in fcurves(m):
        if "Mouth" not in fc.data_path:
            for p in fc.keyframe_points:
                p.interpolation = "CONSTANT"


def _man(s, who, pos, yaw, mood, drop, paint):
    a = s.actor("Wellington", pos, yaw, "neutral", voice=who)
    a.who = who
    a.extra = {}
    a.rest = _bones(a)
    a.skin_ = None
    for o in list(a.col.all_objects):
        if o.type == "MESH" and o.name.split(".")[1] in drop:
            bpy.data.objects.remove(o)
    made = {}
    for o in a.col.all_objects:
        if o.type != "MESH" or o.name.split(".")[1] == "Head":
            continue
        part = o.name.split(".")[1]
        for i, m in enumerate(o.data.materials):
            q = m.name.split(".")[0] if m else ""
            c = paint.get((part, q), paint.get(q))
            if c:
                if (q, c) not in made:
                    made[q, c] = _paint(m, c, 0.62 if q == "skin" else None, 0 if q == "iron" else None)
                if o.data.users > 1:
                    o.data = o.data.copy()
                o.data.materials[i] = made[q, c]
    _face(a, who.lower())
    a.value.default_value = float(MOODS[who.lower()].index(mood))
    a.extra["eyes"] = lambda f, shut=True: act(
        s, a, (f, "one" if shut == "one" else "shut" if shut else MOODS[who.lower()][0])
    )
    g = Smith(s.s)
    g.palette("skin", SKIN[who.lower()].lstrip("#"), 0.62)
    return a, g


def _dress(a, g, names=()):
    """Put on what the smith made. Parts are found by name in a.extra."""
    for bone, ob in list(g.finish()):
        n = ob.name.split(".")[0]
        _hang(a, ob, bone, n)
        a.extra.setdefault(n, []).append(ob)
    bpy.context.view_layer.update()


def _skirt_off(a):
    for k in ("skirt",):
        for o in a.extra.get(k, []):
            bpy.data.objects.remove(o)
        a.extra.pop(k, None)


def _icicles(a, spots, seed=4):
    g = Mesh()
    r = random.Random(seed)
    for x, y, z, L in spots:
        k = L * r.uniform(0.75, 1.2)
        g.tube((x, y, z + 0.05), (x, y, z - k), 0.046, "#cdeeff", 7, 0.004, True)
    a.extra["icicles"] = _hang(a, _only(g, "icicles", _glass("Icicle", "#bfe9ff", 0.08, 0.18)), "Head", "icicles")


def _goggles(a, at, tilt, k=1.0, gap=0.34):
    """Chemistry's goggles, pushed up on whatever he wears."""
    g, l = Mesh(), Mesh()
    at = V(at)
    for h in (-1, 1):
        ax = V((h * 0.22, -cos(tilt), sin(tilt))).normalized()
        m = (
            T(at + V((h * gap, 0.10 * 0, 0)))
            @ V((0, 0, 1)).rotation_difference(ax).to_matrix().to_4x4()
            @ Matrix.Scale(k, 4)
        )
        with g.at(m):
            g.turned([(-0.16, 0.38), (0.02, 0.42), (0.10, 0.40), (0.10, 0.31), (0.03, 0.31)], "#0b5a3c", 24)
            g.turned([(0.03, 0.425), (0.085, 0.425)], "#b4f24e", 24, True, False)
        with l.at(m):
            l.turned([(0.03, 0.325), (0.07, 0.27), (0.095, 0.15), (0.10, 0.01)], "#8efaff", 24)
        with g.at(m @ T((-0.10 * h, 0.12, 0.105)) @ R("Z", 0.7)):
            g.box((0, 0, 0), (0.05, 0.20, 0.02), "#ffffff")
            g.box((0.09, 0.02, 0), (0.03, 0.13, 0.02), "#ffffff")
    g.tube(at + V((-0.10, -0.03, 0)), at + V((0.10, -0.03, 0)), 0.05, "#0b5a3c", 10)
    return g, l


def _blade(hilt="#f0b13c"):
    """A drawn sabre: grip at the origin, blade up +Z, edge to -Y."""
    g = cavalry.Mesh(True)
    g.shine = True
    n = 14
    rows = []
    for i in range(n + 1):
        t = i / n
        z = 0.40 + 3.25 * t
        y = 0.38 * t * t
        w = 0.235 * (1 - 0.35 * t) * (1 if t < 0.9 else (1 - t) / 0.1 * 0.95 + 0.05)
        rows.append([V((-0.05, y, z)), V((0, y - w, z)), V((0.05, y, z)), V((0, y + w * 0.5, z))])
    g.loft(rows, "#eef4fb")
    g.shine = False
    g.tube((0, 0, -0.42), (0, 0, 0.36), 0.125, "#17172a", 10)
    g.shine = True
    g.box((0, 0, 0.40), (0.30, 0.78, 0.11), hilt, 0.04)
    g.ball((0, 0.02, -0.48), (0.17, 0.19, 0.14), hilt, 10)
    q = [V((0, -0.36, 0.38)), V((0, -0.52, 0.12)), V((0, -0.46, -0.22)), V((0, -0.10, -0.50))]
    for p0, p1 in zip(q, q[1:]):
        g.tube(p0, p1, 0.050, hilt, 8)
    return g.finish("Drawn sabre")


def _give_sabre(s, a, drawn):
    a.arm.data.pose_position = "POSE"
    o = _blade()
    s.hold(o, a, "Right", (0, 0, 0.05), (158, 0, 0))
    a.extra["sabre"] = o
    o.hide_render = not drawn


# ---------------------------------------------------------------- Kutuzov
BELLY = Body(
    [
        (-1.62, 1.34, 0.86, 1.00),
        (-1.10, 1.24, 0.90, 0.86),
        (-0.62, 1.16, 0.96, 0.72),
        (-0.30, 1.16, 1.12, 0.66),
        (0.05, 1.24, 1.32, 0.68),
        (0.45, 1.30, 1.46, 0.70),
        (0.85, 1.28, 1.44, 0.70),
        (1.25, 1.20, 1.24, 0.67),
        (1.60, 1.10, 0.98, 0.62),
        (1.88, 1.00, 0.76, 0.56),
        (2.06, 0.74, 0.62, 0.48),
    ],
    2.35,
)


def kutuzov(s, pos, yaw=0, mood=None, icicles=False):
    a, g = _man(
        s,
        "Kutuzov",
        pos,
        yaw,
        mood or "neutral",
        ("Cocked hat", "Hair", "Scarlet tunic", "Sash and tails", "Regimental cuff", "Sabre", "Collar"),
        {
            "red": "#1f6440",
            "skin": SKIN["kutuzov"],
            "cream": "#6b7480",
            "iron": "#c9922e",
            ("LowerTorso", "red"): "#6b7480",
        },
    )
    X = a.extra
    b = BELLY
    r = random.Random(5)
    # the waistcoat, about to give up
    g.place("UpperTorso", "waistcoat")
    g.loft("vest", b.rings(-0.42, 2.06, 22), sharp=60)
    g.tube("vest2", [b.front(0.05, z, 0.004) for z in [-0.40 + 2.2 * t for t in steps(20)]], 0.016)
    for i in range(7):
        z = -0.12 + 0.285 * i
        p = b.front(0, z, 0.02)
        g.ball("gold", p, (0.075, 0.040, 0.075))
        g.ball("sun", p + V((0, -0.028, 0.008)), (0.036, 0.022, 0.036), n=8)
        if 0 < i < 6:
            for h in (-1, 1):
                g.tube(
                    "vest2",
                    [
                        b.front(h * x, z + dz, 0.004)
                        for x, dz in ((0.10, 0.0), (0.22, 0.012 * (i - 3)), (0.36 + 0.03 * (i % 2), 0.035 * (i - 3)))
                    ],
                    lambda t: 0.016 * (1 - 0.8 * t),
                    n=6,
                )
    for h in (-1, 1):
        g.tube("vest2", [b.front(h * x, z, 0.004) for x, z in ((0.34, 0.20), (0.62, 0.17), (0.74, 0.19))], 0.018)
    g.tube(
        "gold",
        [
            b.front(x, 0.42 - 0.26 * (1 - ((x - 0.33) / 0.29) ** 2) * 0.55, 0.035)
            for x in [0.04 + 0.58 * t for t in steps(14)]
        ],
        0.022,
        n=6,
    )  # watch chain
    # the red collar, standing round the chins
    g.place("UpperTorso", "collar")
    for col, r0, z0, z1, k in (
        ("scarlet", 0.0, 1.88, 2.14, 0.05),
        ("gold", 0.010, 2.105, 2.155, 0.06),
        ("gold", 0.010, 1.875, 1.915, 0.06),
    ):
        th = [0.60 + (tau - 1.20) * j / 40 for j in range(41)]
        f = lambda t, z, q: V(
            (
                (0.86 + q + 0.22 * (z - 1.9)) * sin(t),
                0.0 - (0.86 + q + 0.22 * (z - 1.9)) * cos(t) * (0.96 if cos(t) > 0 else 0.80),
                z,
            )
        )
        g.loft(col, [[f(t, z0, r0), f(t, z1, r0), f(t, z1, r0 + k), f(t, z0, r0 + k)] for t in th], 0.0)
    # shoulders, slumped
    g.place("UpperTorso", "yoke")
    for h in (-1, 1):
        g.box("coatk", (h * 0.93, 0.0, 1.80), (0.92, 1.12, 0.36), 0.13, rot(0, 7 * h, 0))
    # cuffs
    for side, h in (("Left", 1), ("Right", -1)):
        g.place(side + "LowerArm", "cuff")
        g.box("scarlet", (h * 1.5, 0, 0.48), (1.07, 1.07, 0.40), 0.05)
        for z in (0.30, 0.66):
            g.box("gold", (h * 1.5, 0, z), (1.085, 1.085, 0.045), 0.014)
        for i in range(3):
            g.ball("sun", (h * (1.18 + 0.30 * i), -0.55, 0.48), (0.055, 0.035, 0.055), n=10)
    # head: chins, jowls, nose, white hair and brows, the cap
    g.place("Head", "chins")
    g.ball("skin", (0, -0.24, 1.965), (0.60, 0.50, 0.235), n=28)
    g.ball("skin", (0, -0.10, 1.82), (0.68, 0.46, 0.19), n=28)
    for h in (-1, 1):
        g.ball("skin", (h * 0.405, -0.34, 2.185), (0.205, 0.300, 0.190), n=22)
    g.place("Head", "nose")
    g.palette("nose", "e88b74", 0.5)
    g.ball("nose", (0, -0.655, 2.475), (0.128, 0.125, 0.118), n=22)
    for h in (-1, 1):
        g.ball("nose", (h * 0.098, -0.622, 2.440), (0.070, 0.070, 0.062), n=14)
    g.place("Head", "hair")
    layers = []
    for t in steps(10):
        row = []
        for i, p in enumerate(ring(0, 0, 0, 0.640, 0.640, 64, 3.8)):
            q = i * pi / 32
            low = 2.98 - 0.42 * max(0, min(1, (0.62 - cos(q)) * 1.5)) - 0.10 * max(0, -cos(q))
            u = 0.04 + 0.96 * min(1, sin(min(t * 4, pi / 2)))
            row.append((p.x * u, p.y * u, 3.24 - (3.24 - low) * t**1.5))
        layers.append(row)
    g.loft("snow3", layers)

    def side_pt(q, z, d):
        f = d / (sin(q) ** 4 + cos(q) ** 4) ** 0.25
        return V((sin(q) * f, -cos(q) * f, z))

    for h in (-1, 1):
        for row, (z0, z1, d0, n) in enumerate(((2.98, 2.46, 0.80, 15), (2.80, 2.32, 0.76, 13))):  # fluffy, sticking out
            for i in range(n):
                q = h * (1.02 + 2.10 * i / (n - 1))
                k = r.uniform(-0.05, 0.05)
                m = (sin(q), -cos(q), 0)
                pts = [
                    side_pt(q, z0, 0.60),
                    side_pt(q + 0.05 * h, (z0 + z1) / 2 + 0.10, d0 + 0.05),
                    side_pt(q + 0.10 * h, z1 + 0.08 + k, d0 + 0.02),
                    side_pt(q + 0.20 * h, z1 + k + 0.03, d0 + 0.13),
                ]
                g.lock(("snow0", "snow1", "snow0", "snow3")[(i + row) % 4], pts, 0.115, 0.75, m, 0.05)
        for i in range(4):
            z = 2.90 - 0.055 * i
            y = -0.34 - 0.075 * i
            g.lock(
                ("snow0", "snow1", "snow3", "snow1")[i],
                [
                    (h * 0.60, y, z + 0.02),
                    (h * (0.735 - 0.02 * i), y - 0.07, z - 0.16),
                    (h * (0.70 - 0.03 * i), y - 0.05, z - 0.40 + 0.05 * i),
                    (h * (0.76 - 0.03 * i), y - 0.02, z - 0.50 + 0.06 * i),
                ],
                0.115,
                0.75,
                (h * 0.9, -0.5, 0),
                0.05,
            )  # short side whiskers
        dz = -0.045 if h < 0 else 0.0
        for i in range(8):  # brows like two old brushes
            t = i / 7
            x = 0.095 + 0.40 * t
            z = 2.775 + dz + 0.075 * sin(pi * min(1, t * 1.15)) - 0.03 * t
            g.lock(
                "snow1" if i % 2 else "snow0",
                [
                    (h * x, -0.585, z - 0.03),
                    (h * (x + 0.05), -0.700, z + 0.03 + 0.03 * (i % 2)),
                    (h * (x + 0.155), -0.700 + 0.05 * t, z + 0.02 - 0.06 * t - 0.05 * (i % 2)),
                ],
                0.070,
                0.85,
                (0, -1, 0.3),
                0.05,
            )
    g.place("Head", "cap")
    tilt = rot(5, 4, 0)
    C = V((0, 0.02, 3.03))
    O = lambda rows, n=56, p=2.7: [
        [C + tilt @ (V(q) - V((0, 0, 0))) for q in ring(0, 0, z, w, w, n, p)] for z, w in rows
    ]
    g.loft("capr", O([(-0.10, 0.700), (-0.08, 0.735), (0.14, 0.742), (0.17, 0.72)]))
    g.loft(
        "capw",
        O(
            [
                (0.14, 0.725),
                (0.18, 0.79),
                (0.27, 0.985),
                (0.335, 1.045),
                (0.385, 1.035),
                (0.43, 0.93),
                (0.445, 0.60),
                (0.445, 0.05),
            ]
        ),
    )
    g.loft("capr", O([(0.318, 1.049), (0.330, 1.060), (0.352, 1.060), (0.364, 1.049)]))
    for z in (-0.095, 0.150):
        g.loft("sun", O([(z - 0.014, 0.735), (z - 0.010, 0.752), (z + 0.010, 0.752), (z + 0.014, 0.735)]))
    _dress(a, g)
    # the coat: open, it stopped meeting over the belly years ago
    edge = lambda z: 0.36 + 0.44 * smooth((1.98 - z) / 1.2) + 0.16 * smooth((0.2 - z) / 1.6)

    def cloth(name, z0, z1, n, off, col, th0=None):
        rows = []
        for i in range(n + 1):
            z = z0 + (z1 - z0) * i / n
            t0 = b.angle(edge(z), z, off)
            rows.append(
                [
                    b.pt(z, t0 + (tau - 2 * t0) * j / 52, off + 0.045 * smooth((0.1 - z) / 1.4) * sin(j * 1.05 + 0.4))
                    for j in range(53)
                ]
            )
        return _sheet(name, rows, col, 0.075), rows

    up, r1 = cloth("coat body", 2.02, -0.30, 20, 0.055, "#1f6440")
    dn, r2 = cloth("coat skirt", -0.30, -1.60, 12, 0.055, "#1f6440")
    X["coat"] = [_hang(a, up, "UpperTorso")]
    X["skirt"] = [_hang(a, dn, "UpperTorso")]
    for rows, dst in ((r1, "coat"), (r2, "skirt")):
        g = Smith(s.s)
        g.place("UpperTorso", "facing")
        for j, _i0, h in ((0, 0, 1), (52, 0, -1)):  # red facings turned back, with a gold edge
            q = [x[j] for x in rows]
            wd = [0.55 + 2.0 * smooth((x[0].z - 1.05) / 0.75) for x in rows]
            pick = lambda x, w: x[j + (int(w) if j == 0 else -int(w))].lerp(
                x[j + (int(w) + 1 if j == 0 else -int(w) - 1)], w % 1
            )
            q2 = [pick(x, w) for x, w in zip(rows, wd)]
            m = [V((c.x, c.y, 0)).normalized() for c in q]
            fold = [
                [p + n * 0.052, p.lerp(e, 0.55) + n * 0.080, p.lerp(e, 1.0) + n * 0.055] for p, e, n in zip(q, q2, m)
            ]
            o = _sheet("coat facing", fold, "#c81f30", 0.04)
            X[dst].append(_hang(a, o, "UpperTorso"))
            g.tube("gold", [p + n * 0.045 for p, n in zip(q, m)], 0.030, n=8)
        if dst == "skirt":
            g.tube("gold", [p + V((0, 0, 0.02)) for p in rows[-1]], 0.026, n=6)
        for bone, ob in g.finish():
            X[dst].append(_hang(a, ob, bone, "coat edge"))
    # the star of Saint George on the coat
    g = Smith(s.s)
    g.place("UpperTorso", "star")
    x, z = 0.80, 1.30
    c, n = b.front(x, z, 0.11), b.normal(x, z)
    _star(g, c, n, 0.300, "gold", 8, 0.56)
    _star(g, c + n * 0.02, n, 0.235, "sun", 8, 0.50)
    g.badge("org", c + n * 0.05, 0.125, 0.05, axis=n)
    g.rim("blk", c + n * 0.055, 0.122, 0.014, n)
    g.badge("white", c + n * 0.075, 0.085, 0.04, axis=n)
    u = V((0, 0, 1)).cross(n).normalized()
    for d in (u, V((0, 0, 1))):
        g.rod("scarlet", c + n * 0.082 - d * 0.062, c + n * 0.082 + d * 0.062, 0.017)
    _dress(a, g)
    gm, gl = _goggles(a, (0, -0.90, 3.36), 0.62, 0.70, 0.33)
    q = O([(0.341, 1.072)])[0][5:52]
    for p0, p1 in zip(q, q[1:]):
        gm.tube(p0, p1, 0.036, "#0b5a3c", 8)
    X["goggles"] = [
        _hang(a, gm.finish("goggles"), "Head", "goggles"),
        _hang(a, _only(gl, "goggle glass", _glass("Goggle glass", "#6fe9ff", 0.08, 0.35)), "Head", "goggle glass"),
    ]
    if icicles:
        _icicles(
            a,
            [
                (h * x, y, z, L)
                for h in (-1, 1)
                for x, y, z, L in (
                    (0.62, -0.62, 2.93, 0.22),
                    (0.44, -0.78, 2.93, 0.30),
                    (0.24, -0.80, 2.93, 0.18),
                    (0.80, -0.30, 2.93, 0.30),
                    (0.30, -0.68, 1.96, 0.26),
                    (0.15, -0.72, 1.92, 0.34),
                    (0.45, -0.60, 2.02, 0.20),
                )
            ]
            + [(0.02, -0.74, 2.40, 0.20)],
        )
    _arms(a, 0.92, 0.20, 9)
    pb = a.arm.pose.bones["Head"]
    pb.scale = (1.10, 0.97, 1.05)
    pb.location = pb.location + V((0, -0.10, -0.0))
    bpy.context.view_layer.update()
    return a


# ---------------------------------------------------------------- Emperor Alexander
SLIM = Body(
    [
        (-0.10, 0.84, 0.50, 0.50),
        (0.12, 0.82, 0.49, 0.49),
        (0.34, 0.79, 0.47, 0.46),
        (0.75, 0.86, 0.54, 0.50),
        (1.15, 0.95, 0.63, 0.53),
        (1.50, 0.99, 0.65, 0.54),
        (1.80, 0.97, 0.58, 0.52),
        (2.00, 0.80, 0.52, 0.48),
        (2.08, 0.66, 0.48, 0.46),
    ],
    3.0,
)


def _plume(g, base, tip, col, tipcol, w=0.13, bend=(0, 0.35, 0), seed=1, n=13):
    """An ostrich feather: a spine with soft barbs, darker or lighter at the end."""
    r = random.Random(seed)
    base, tip = V(base), V(tip)
    mid = base.lerp(tip, 0.55) + V((0, 0, (tip - base).length * 0.18)) - V(bend) * 0.3
    q = curve(base, mid, tip + V((0, 0, 0.12)), tip + V(bend) * 0.8 - V((0, 0, 0.16)), n=n)
    g.tube(col, q, lambda t: w * (0.45 + 0.75 * sin(pi * min(1, 0.12 + t * 0.95)) ** 0.7), n=9)
    for i in range(1, n):
        t = i / n
        d = (q[i + 1] - q[i]).normalized()
        u = d.orthogonal().normalized()
        for k in range(6):
            a = tau * k / 6 + i * 0.7
            o = u * cos(a) + d.cross(u) * sin(a)
            L = w * (1.05 + 0.75 * sin(pi * t)) * r.uniform(0.85, 1.2)
            p = q[i]
            g.lock(
                tipcol if t > 0.60 else col,
                [p + o * w * 0.4, p + o * L * 0.95 + d * L * 0.35, p + o * L * 1.15 + d * L * 1.05],
                w * 0.42,
                0.7,
                o,
                0.05,
                6,
            )


def alexander(s, pos, yaw=0, mood=None, icicles=False, sabre=False):
    a, g = _man(
        s,
        "Alexander",
        pos,
        yaw,
        mood or "arrogant",
        (
            "Cocked hat",
            "Hair",
            "Scarlet tunic",
            "Sash and tails",
            "Regimental cuff",
            "Sabre",
            "Collar",
            "UpperTorso",
            "LowerTorso",
        ),
        {"red": "#fbf8f2", "skin": SKIN["alexander"], "cream": "#f1eee9", "iron": "#e9a43c"},
    )
    X = a.extra
    b = SLIM
    r = random.Random(8)
    a.root.scale = [x * 1.08 for x in a.root.scale]
    a.root.location.z *= 1.08
    g.place("UpperTorso", "tunic")
    g.loft("alba", b.rings(-0.08, 2.08, 20), sharp=60)
    g.loft("alba", [[p for p in x] for x in b.rings(-0.22, 0.06, 3, -0.01)], sharp=60)
    S0 = [(-0.80, 1.98), (-0.52, 1.66), (-0.10, 1.22), (0.36, 0.76), (0.72, 0.42)]
    on_sash = _under(S0, 0.27)
    for h in (-1, 1):
        side = [(h * x, z) for x, z in ((0.44, 1.92), (0.40, 1.45), (0.30, 0.95), (0.24, 0.46))]
        path = _spline([V((x, 0, z)) for x, z in side], 24)
        g.tube("gold", [b.front(p.x, p.z, 0.012) for p in path], 0.026, n=8)
        _leaves(
            g,
            [b.front(x * 1.32, z, 0.012) for x, z in side],
            lambda t, q=side: b.normal(q[0][0] * 1.3, 1.9 - 1.4 * t),
            0.075,
            0.095,
            skip=on_sash,
        )
        for i in range(7):
            t = i / 6
            p = path[round(2 + 21 * t)]
            c = b.front(p.x * 0.62, p.z, 0.02)
            if on_sash(c):
                continue
            g.ball("gold", c, (0.062, 0.040, 0.062), n=14)
            g.ball("sun", c + V((0, -0.03, 0.01)), (0.030, 0.018, 0.030), n=8)
    # blue sash of Saint Andrew over the right shoulder, star on the heart
    _band(g, b, "ice2", S0, 0.44, 0.030, 0.030)
    _band(g, b, "ice", S0, 0.37, 0.046, 0.030)
    g.strip(
        "ice",
        [b.rear(x, z, 0.045) for x, z in ((-0.80, 1.98), (-0.40, 1.60), (0.05, 1.20), (0.50, 0.75), (0.76, 0.42))],
        0.38,
        0.03,
        (0, 1, 0),
    )
    c, n = b.front(0.55, 1.40, 0.05), b.normal(0.55, 1.40)
    _star(g, c, n, 0.235, "steel", 8, 0.45)
    _star(g, c + n * 0.018, n, 0.180, "pearl", 8, 0.45)
    g.badge("ice2", c + n * 0.045, 0.095, 0.045, axis=n)
    g.rim("sun", c + n * 0.05, 0.092, 0.013, n)
    g.badge("sun", c + n * 0.065, 0.045, 0.03, axis=n)
    # the high gold collar and white cravat
    g.place("UpperTorso", "collar")
    g.loft(
        "white",
        [
            [V((0.60 * sin(t) * k, -0.58 * cos(t) * k, z)) for t in circle(40)]
            for z, k in ((1.90, 1.02), (2.00, 1.10), (2.09, 1.10), (2.13, 1.02))
        ],
        sharp=60,
    )
    for i, (z, w) in enumerate(((1.98, 0.20), (1.87, 0.23), (1.76, 0.17))):
        g.loft(
            "white" if i % 2 else "pearl",
            [
                [
                    V(
                        (
                            w * u,
                            -0.66 - 0.05 * i * (i < 2) - 0.05 * (1 - u * u) + 0.022 * sin(u * 14) + dy,
                            z + dz - 0.03 * (1 - u * u),
                        )
                    )
                    for u in [-1 + 2 * j / 24 for j in range(25)]
                ]
                + [V((w * u, -0.60 - 0.05 * i * (i < 2) + dy, z + dz)) for u in [1 - 2 * j / 24 for j in range(25)]]
                for dy, dz in ((0, 0.07), (-0.035, -0.06))
            ],
            sharp=60,
        )
    f = lambda t, z, q: V(((0.70 + q) * sin(t), -(0.70 + q) * cos(t) * 0.94, z + 0.10 * (1 - cos(t)) * 0.5 * (z > 2.1)))
    th = [0.42 + (tau - 0.84) * j / 44 for j in range(45)]
    for col, z0, z1, q, k in (
        ("gold", 1.92, 2.26, 0.0, 0.055),
        ("sun", 2.235, 2.285, -0.008, 0.075),
        ("sun", 1.90, 1.94, -0.008, 0.075),
    ):
        g.loft(col, [[f(t, z0, q), f(t, z1, q), f(t, z1, q + k), f(t, z0, q + k)] for t in th], 0.0)
    _leaves(
        g,
        [f(0.50 + (pi - 0.7) * t, 2.09, 0.062) for t in steps(16)],
        lambda t: (sin(0.5 + 2.44 * t), -cos(0.5 + 2.44 * t), 0),
        0.070,
        0.10,
        ("shade", "gold"),
    )
    _leaves(
        g,
        [f(-0.50 - (pi - 0.7) * t, 2.09, 0.062) for t in steps(16)],
        lambda t: (-sin(0.5 + 2.44 * t), -cos(0.5 + 2.44 * t), 0),
        0.070,
        0.10,
        ("shade", "gold"),
    )
    # silver sash round the waist, knotted at the side
    g.place("UpperTorso", "belt")
    g.loft("steel", b.rings(0.20, 0.46, 4, 0.045), sharp=60)
    for z, c in ((0.24, "org"), (0.33, "blk"), (0.42, "org")):
        g.loft(c, [[p for p in x] for x in b.rings(z - 0.018, z + 0.018, 1, 0.060)], sharp=0)
    g.ball("steel", (0.70, -0.42, 0.33), (0.15, 0.13, 0.15))
    for k in (-1, 1):
        q = [
            V((0.70 + 0.04 * k, -0.46, 0.28)),
            V((0.74 + 0.10 * k, -0.56, -0.02)),
            V((0.74 + 0.09 * k, -0.56, -0.30 - 0.08 * (k > 0))),
        ]
        g.tube("steel", curve(*q), 0.050)
        g.ball("sun", q[-1], (0.085, 0.085, 0.07))
        [
            g.rod(
                "sun",
                q[-1] + V((0.05 * cos(t), 0.05 * sin(t), 0)),
                q[-1] + V((0.09 * cos(t), 0.09 * sin(t), -0.24)),
                0.020,
            )
            for t in circle(8)
        ]
    # tails
    g.place("UpperTorso", "skirt")
    for h in (-1, 1):
        g.box("alba", (h * 0.44, 0.60, -0.42), (0.80, 0.14, 1.18), 0.05, rot(9, 0, -4 * h))
        g.panel(
            "gold", [(h * 0.78, 0.70, 0.02), (h * 0.80, 0.80, -0.92), (h * 0.20, 0.80, -0.92)], 0.06, 0.012, (0, 1, 0)
        )
        g.box("alba", (h * 0.80, 0.20, -0.36), (0.13, 0.86, 1.02), 0.05, rot(4, -5 * h, 0))
        g.box("gold", (h * 0.86, 0.23, -0.86), (0.15, 0.88, 0.07), 0.02, rot(4, -5 * h, 0))
    # cuffs, the green band of Chemistry on his arm
    for side, h in (("Left", 1), ("Right", -1)):
        g.place(side + "LowerArm", "cuff")
        g.box("gold", (h * 1.5, 0, 0.47), (1.07, 1.07, 0.40), 0.05)
        g.box("alba", (h * 1.5, 0, 0.47), (1.085, 1.085, 0.15), 0.03)
        for z in (0.285, 0.655):
            g.box("sun", (h * 1.5, 0, z), (1.09, 1.09, 0.045), 0.014)
        g.place(side + "LowerLeg", "boot top")
        g.box("gold", (h * 0.5, 0, -0.925), (1.075, 1.105, 0.075), 0.02)
        g.ball("sun", (h * 0.5, -0.585, -0.98), (0.09, 0.07, 0.09))
        [
            g.rod("gold", (h * 0.5 + 0.03 * k, -0.60, -1.02), (h * 0.5 + 0.055 * k, -0.62, -1.24), 0.022)
            for k in (-1, 0, 1)
        ]
    g.place("LeftUpperArm", "armband")
    g.box("leaf", (1.5, 0, 1.40), (1.055, 1.055, 0.36), 0.045)
    for z in (1.225, 1.575):
        g.box("lime", (1.5, 0, z), (1.07, 1.07, 0.04), 0.012)
    for ax, u in (((1, 0, 0), V((0, 1, 0))), ((0, -1, 0), V((1, 0, 0)))):  # a flask on the band
        n = V(ax)
        c = V((1.5, 0, 1.36)) + n * 0.540
        q = lambda x, z: c + u * x + V((0, 0, z))
        g.panel(
            "white",
            [q(-0.035, 0.14), q(0.035, 0.14), q(0.035, 0.04), q(0.12, -0.09), q(-0.12, -0.09), q(-0.035, 0.04)],
            0.02,
            0.003,
            n,
        )
    # scabbard on the left hip
    g.place("UpperTorso", "scabbard")
    p = lambda t: V((0.98 + 0.42 * t, -0.18 + 0.75 * t, 0.36 - 1.95 * t + 0.20 * t * t))
    q = [p(t) for t in steps(20)]
    g.tube("gold", q, 0.090, 0.060)
    g.tube("sun", [x + V((0.08, 0, 0)) for x in q], 0.018)
    for t in (0.03, 0.22, 0.45, 0.97):
        g.rod("sun", p(t - 0.015), p(t + 0.015), 0.115, 0.01)
    # hair: blond curls, curls down the cheeks
    g.place("Head", "hair")
    layers = []
    for t in steps(10):
        row = []
        for i, p in enumerate(ring(0, 0, 0, 0.635, 0.635, 64, 3.6)):
            q = i * pi / 32
            low = 2.97 - 0.52 * max(0, min(1, (0.70 - cos(q)) * 1.4)) - 0.14 * max(0, -cos(q))
            u = 0.04 + 0.96 * min(1, sin(min(t * 4, pi / 2)))
            row.append((p.x * u, p.y * u, 3.25 - (3.25 - low) * t**1.5))
        layers.append(row)
    g.loft("bl3", layers)
    cols = ("bl0", "bl1", "bl0", "bl1")
    for i in range(8):
        x = -0.56 + 0.16 * i
        k = i % 2
        _snail(
            g,
            cols[i % 4],
            (x, -0.625 + 0.10 * abs(x), 2.965 + 0.035 * k - 0.10 * (abs(x) > 0.5)),
            (x * 0.5, -1, 0.15),
            0.125 + 0.02 * k,
            1.3,
            0.052,
            1 if x > 0 else -1,
            1.6 + i,
            hi="bl2",
        )
    for h in (-1, 1):
        for row, z in enumerate((2.93, 2.74, 2.55, 2.37)):
            for i in range(6 if row < 3 else 5):
                q = h * (1.12 + (2.0 * i + (row % 2)) / 6 * 1.0)
                d = 0.655
                e = d / (sin(q) ** 4 + cos(q) ** 4) ** 0.25
                _snail(
                    g,
                    cols[(i + row) % 4],
                    (sin(q) * e, -cos(q) * e, z + r.uniform(-0.02, 0.02)),
                    (sin(q), -cos(q), 0),
                    0.135,
                    1.3,
                    0.055,
                    h,
                    r.uniform(0, 6),
                    hi="bl2",
                )
        for i in range(5):
            z = 2.78 - 0.125 * i
            _snail(
                g,
                cols[i % 4],
                (h * (0.605 - 0.012 * i), -0.50 - 0.018 * i, z),
                (h * 0.75, -1, 0),
                0.105 - 0.006 * i,
                1.25,
                0.045,
                h,
                0.6 + i,
                hi="bl2",
            )
    # the big black bicorne, worn across
    g.place("Head", "hat")
    g.bands(
        "blk",
        [(0, 0, 2.99, 0.76, 0.755), (0, 0, 3.14, 0.77, 0.765), (0, 0, 3.40, 0.62, 0.62), (0, 0, 3.50, 0.50, 0.50)],
        p=2.7,
        b=0.02,
    )
    for s_ in (-1, 1):

        def at(t, u, w0=1.52, lift=1.02):
            k = abs(t)
            spread = (1 - t * t) ** 0.62
            y = (0.03 + 0.80 * spread) * (1 - u) + (0.03 + 0.15 * spread) * u
            z = 3.05 - 0.24 * k**2.0 + (0.11 + lift * (0.80 if s_ < 0 else 1.0) * (1 - k**2.2) ** 0.80) * u
            return V((t * w0, s_ * y - 0.10 * k * k, z))

        ts = [sin((t - 0.5) * pi) for t in steps(54)]
        g.loft(
            "blk",
            [
                [
                    at(t, u) + V((0, s_ * d, e))
                    for u, d, e in ((0, -0.11, 0), (0, 0, -0.004), (0.05, 0.011, 0), (1, 0.006, 0), (1, -0.08, 0))
                ]
                for t in ts
            ],
            0.014,
        )
        for u, w, c in ((0.955, 0.050, "gold"), (1.0, 0.022, "sun"), (0.05, 0.022, "gold")):
            g.tube(c, [at(t, u) + V((0, s_ * 0.016, 0)) for t in ts], w, normal=(0, s_, 0.4), n=8)
    for e in (-1, 1):
        t0 = at(e * 0.995, 0.4)
        t0.y = -0.09
        g.ball("gold", t0, (0.10, 0.10, 0.10))
        for j in range(4):
            g.tube("sun", [t0, t0 + V((e * 0.03, (j - 1.5) * 0.04, -0.17))], 0.024, n=6)
    s_ = -1
    c = at(0.0, 0.52) + V((0, -0.05, 0))
    ax = V((0, -1, 0.42)).normalized()  # cockade: black, orange, white; gold loop
    for k, rr, w, col in (
        (0.0, 0.205, 0.05, "blk"),
        (0.035, 0.160, 0.05, "org"),
        (0.065, 0.105, 0.04, "white"),
        (0.095, 0.055, 0.05, "gold"),
    ):
        g.badge(col, c + ax * k, rr, w, 30, ax)
    for k in (-1, 1):
        g.tube("sun", [c + ax * 0.08 + V((0.03 * k, 0, 0)), c + V((0.045 * k, -0.02, -0.40))], 0.020)
    g.place("Head", "plume")
    top = V((0, 0.02, 3.90))
    _plume(g, top + V((0, -0.05, -0.15)), top + V((0.05, 0.10, 1.05)), "white", "white", 0.165, (0.10, 0.42, 0), 1, 15)
    _plume(g, top + V((-0.10, 0, -0.18)), top + V((-0.46, 0.05, 0.78)), "blk", "blk", 0.135, (-0.40, 0.20, 0), 2, 13)
    _plume(g, top + V((0.10, 0, -0.18)), top + V((0.50, 0.05, 0.80)), "org", "org", 0.135, (0.40, 0.20, 0), 3, 13)
    _dress(a, g)
    pl = X["plume"][0]
    pl.name = "chem moustache plume"  # (that name keeps caps() from piling snow on the feathers)
    pl.shape_key_add(name="Basis")
    kb = pl.shape_key_add(name="Wind")
    for v in kb.data:
        k = max(0, v.co.z - 3.85)
        q = 0.42 * k**1.5
        v.co = v.co + V((0.35 * q, q, -0.24 * k * k * 0.5))
    a.wind = kb
    sway(s, a, 0.35)
    _legs_slim(a, 0.90)
    _arms(a, 0.86, -0.06, 4)
    if icicles:
        _icicles(
            a,
            [
                (h * x, y, z, L)
                for h in (-1, 1)
                for x, y, z, L in (
                    (0.30, -0.80, 2.98, 0.30),
                    (0.55, -0.72, 2.95, 0.20),
                    (0.85, -0.56, 2.90, 0.34),
                    (1.15, -0.36, 2.84, 0.24),
                    (1.42, -0.16, 2.80, 0.30),
                )
            ]
            + [(0.0, -0.64, 2.44, 0.20), (0.03, -0.62, 1.98, 0.22), (-0.12, -0.60, 1.99, 0.15)],
        )
    pb = a.arm.pose.bones["Head"]
    pb.scale = (0.97, 1.03, 0.99)
    _give_sabre(s, a, sabre)
    bpy.context.view_layer.update()
    return a


def sway(s, a, power=0.35, seed=2):
    """Wind in the plumes."""
    for f in range(1, s.n + 2, 2):
        a.wind.value = power * (0.72 + 0.26 * sin(f * 0.17 + seed) + 0.07 * sin(f * 0.61 + seed * 2))
        a.wind.keyframe_insert("value", frame=f)


def _legs_slim(a, k):
    for o in a.col.all_objects:
        if o.type != "MESH":
            continue
        where = (o.parent_bone if o.parent_type == "BONE" else "") + " " + o.name
        if not any(x in where for x in ("Leg", "Foot")):
            continue
        o.data = o.data.copy()
        c = math.copysign(0.5, sum(v.co.x for v in o.data.vertices))
        j = 2 if o.parent_type != "BONE" else 1
        for v in o.data.vertices:
            p = v.co
            p.x = c + (p.x - c) * k
            p[j] *= k


# ---------------------------------------------------------------- the folding chair
WOOD, WOOD2, CANVAS = "#a8692f", "#7a4820", "#0f7a4c"
SEAT_H = 0.95


def _lettering(body, size, col, radius=None, align="CENTER"):
    """Painted words as a mesh in the XY plane (or rolled round a tube along X)."""
    t = bpy.data.curves.new("lettering", "FONT")
    t.body, t.size, t.align_x, t.align_y, t.resolution_u = body, size, align, "CENTER", 3
    t.font = bpy.data.fonts.load(str(FONT_BOLD), check_existing=True)
    o = object_in("lettering", t)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    if radius:
        for v in me.vertices:
            a = v.co.y / radius
            v.co = (v.co.x, -radius * cos(a), radius * sin(a))
    me.materials.clear()
    me.materials.append(_cloth(col, 0.8))
    return object_in("lettering", me)


def folding_chair(s, pos, yaw=0):
    root = empty("Folding chair", pos, yaw)
    root["seat"] = SEAT_H
    g = Mesh()
    W = 1.72
    for y in (-1.02, 1.16):
        for h in (-1, 1):
            g.beam(
                (h * W, y + 0.07 * h, 0.05),
                (-h * W, y + 0.07 * h, SEAT_H - 0.04),
                0.17,
                0.12,
                WOOD if h > 0 else WOOD2,
                0.03,
            )
        g.tube((0, y - 0.18, SEAT_H / 2), (0, y + 0.18, SEAT_H / 2), 0.10, "#f0b13c", 10)
    for h in (-1, 1):
        g.beam((h * W, -1.20, SEAT_H - 0.02), (h * W, 1.34, SEAT_H - 0.02), 0.19, 0.17, WOOD, 0.04)
        g.beam((h * (W - 0.04), 1.27, 0.0), (h * (W - 0.04), 1.62, 4.05), 0.19, 0.17, WOOD, 0.04)
        g.ball((h * (W - 0.04), 1.63, 4.11), (0.15, 0.15, 0.13), "#f0b13c", 10)
    o = g.finish("Chair frame")
    o.parent = root
    sag = [
        [
            V((-W + 2 * W * i / 12, -1.12 + 2.36 * j / 6, SEAT_H + 0.05 - 0.14 * (1 - (2 * i / 12 - 1) ** 2)))
            for i in range(13)
        ]
        for j in range(7)
    ]
    c = _sheet("Chair seat", sag, CANVAS, 0.07)
    c.parent = root
    y = lambda x, z: 1.27 + 0.35 * z / 4.05 + 0.16 * (1 - (x / W) ** 2)
    back = [
        [V((-W + 2 * W * i / 12, y(-W + 2 * W * i / 12, z), z)) for i in range(13)] for z in (2.35, 2.7, 3.1, 3.5, 3.88)
    ]
    c = _sheet("Chair back", back, CANVAS, 0.07)
    c.parent = root
    for f in (-1, 1):
        t = _lettering("KUTUZOV", 0.60, "#fbf6e6")
        for v in t.data.vertices:
            x, z = v.co.x * -f, v.co.y + 3.12
            v.co = (x, y(x, z) + f * 0.055, z)
        t.parent = root
        t.name = "Chair name"
    return root


def _seat_plan(k):
    return {
        h: (
            (h * 0.50 * k, 0, 0),
            (h * 0.60 * k, -1.60 * k, 0.02 * k),
            (h * 0.62 * k, -1.66 * k, -0.95 * k),
            (0.12, 0.0),
        )
        for h in (-1, 1)
    }


def sit(s, a, chair, lean=-7):
    c = chair if "seat" in chair else chair.get("chair")
    k = a.root.scale.x
    _skirt_off(a)
    hip = c["seat"] + 0.50 * k
    plan = _seat_plan(k)
    a.mark.parent = None
    a.mark.rotation_euler = (0, 0, 0)
    a.mark.location = (0, 0, 0)
    a.mark.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    h0 = (a.arm.matrix_world @ a.arm.data.bones["LowerTorso"].head_local).z
    knees = empty("His lap", (0, 0.18, hip), 0, c)
    cavalry._legs(a, knees, plan)
    a.mark.parent = c
    a.mark.location = (0, 0.18, hip - h0)
    a.lap = knees
    bpy.context.view_layer.update()
    if a.who == "Kutuzov":  # the blanket: over the knees, down the shins, a fringe
        L = [
            (-0.55, 0.64),
            (-1.05, 0.67),
            (-1.60, 0.69),
            (-2.20, 0.69),
            (-2.66, 0.62),
            (-2.86, 0.34),
            (-2.89, -0.10),
            (-2.92, -0.52),
            (-2.98, -0.92),
        ]
        rows = []
        for i in range(29):
            t = i / 28
            q = t * (len(L) - 1)
            j = min(len(L) - 2, int(q))
            y, z = [p + (n - p) * (q - j) for p, n in zip(L[j], L[j + 1])]
            row = []
            for m in range(37):
                u = -1 + 2 * m / 36
                W = 1.86
                side = max(0, abs(u) - 0.74) / 0.26
                x = u * W if side == 0 else math.copysign(0.74 * W + 0.17 * sin(side * pi / 2) + 0.03 * side, u)
                gap = 0.10 * math.exp(-((u / 0.16) ** 2)) * (1 if z > 0.2 else 0.5)
                row.append(
                    V(
                        (
                            x,
                            y + 0.045 * sin(u * 15 + i * 0.15) * smooth((t - 0.45) / 0.4) + (gap if z < 0.4 else 0),
                            z
                            - (gap if z >= 0.4 else 0)
                            - 0.95 * side**1.2 * (1 if z > 0.2 else 0.25)
                            + 0.012 * sin(u * 9 + i),
                        )
                    )
                )
            rows.append(row)
        o = _sheet("blanket", rows, "#8d949e", 0.085)
        o.parent = knees
        o.scale = (k / 1.2048,) * 3
        g = Mesh()
        for i in (21, 23):
            for m in range(36):
                g.tube(rows[i][m] + V((0, -0.055, 0)), rows[i][m + 1] + V((0, -0.055, 0)), 0.035, "#c9ced6", 6)
        for m in range(0, 37):
            p = rows[-1][m]
            g.tube(p, p + V((0, -0.01, -0.17)), 0.030, "#c9ced6", 5)
        q = g.finish("blanket stripe")
        q.parent = knees
        q.scale = o.scale
        a.extra["blanket"] = [o, q]
    if lean:
        s.gesture(a, (0, lean, 0, 0), (1, lean, 0, 0), bone="UpperTorso")
    return a


# ---------------------------------------------------------------- the iron cage
def _iron():
    m = bpy.data.materials.get("Cage iron")
    if not m:
        m = bpy.data.materials.new("Cage iron")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*linear_rgb("#3a4152"), 1)
        b.inputs["Metallic"].default_value = 0.45
        b.inputs["Roughness"].default_value = 0.42
    return m


def iron_cage(s, pos, yaw=0):
    root = empty("Iron cage", pos, yaw)
    W, D, Z0, Z1 = 2.80, 2.55, 1.05, 7.35
    m = _iron()
    root["floor"] = Z0 + 0.10
    I = "#ffffff"
    g = Mesh()
    for z, b_ in ((Z0, 0.30), (Z1, 0.26), (4.25, 0.16)):
        for h in (-1, 1):
            g.box((h * W, 0, z), (b_, 2 * D + b_, b_), I, 0.03)
        g.box((0, D, z), (2 * W + b_, b_, b_), I, 0.03)
        if z != 4.25:
            g.box((0, -D, z), (2 * W + b_, b_, b_), I, 0.03)
    for h in (-1, 1):
        for k in (-1, 1):
            g.box((h * W, k * D, (Z0 + Z1) / 2), (0.30, 0.30, Z1 - Z0), I, 0.04)
            g.ball((h * W, k * D, Z1 + 0.30), (0.22, 0.22, 0.26), I, 12)
        for i in range(1, 8):
            y = -D + 2 * D * i / 8
            g.tube((h * W, y, Z0), (h * W, y, Z1), 0.085, I, 10)
        g.box((h * 1.86, -D, (Z0 + Z1) / 2), (0.20, 0.22, Z1 - Z0), I, 0.03)
        g.tube((h * 2.33, -D, Z0), (h * 2.33, -D, Z1), 0.085, I, 10)
        g.box((h * 2.33, -D, 4.25), (0.94, 0.14, 0.16), I, 0.02)
    for i in range(1, 9):
        x = -W + 2 * W * i / 9
        g.tube((x, D, Z0), (x, D, Z1), 0.085, I, 10)
    for i in range(1, 8):
        x = -W + 2 * W * i / 8
        g.tube((x, -D, Z1), (x, D, Z1), 0.075, I, 8)
    for y in (-0.85, 0.85):
        g.box((0, y, Z1), (2 * W, 0.14, 0.12), I, 0.02)
    g.tube((0, 0, Z1 + 0.05), (0, 0, Z1 + 0.35), 0.13, I, 10)  # the ring on the roof
    for i in range(18):
        p, q = [V((0.36 * cos(tau * j / 18), 0, Z1 + 0.68 + 0.36 * sin(tau * j / 18))) for j in (i, i + 1)]
        g.tube(p, q, 0.075, I, 8)
    for h in (-1, 1):
        g.beam((h * 1.6, D, 3.55), (h * 1.6, D + 0.95, 3.65), 0.17, 0.17, I, 0.03)  # the push bar
    g.tube((-1.95, D + 0.95, 3.65), (1.95, D + 0.95, 3.65), 0.125, I, 12)
    for h in (-1, 1):
        g.box((0, h * 1.75, 0.62), (2 * W + 0.55, 0.20, 0.20), I, 0.03)
        for k in (-1, 1):
            g.box((k * (W - 0.25), h * 1.75, 0.82), (0.24, 0.34, 0.42), I, 0.03)
    o = g.finish("Cage bars", mat=m)
    o.parent = root
    f = Mesh()
    n = 9
    for i in range(n):
        f.box(
            (-W + 0.12 + (2 * W - 0.24) * (i + 0.5) / n, 0, Z0 + 0.05),
            ((2 * W - 0.24) / n - 0.03, 2 * D - 0.1, 0.12),
            ("#6b4326", "#7a4d2c", "#5f3b21")[i % 3],
            0.02,
        )
    for h in (-1, 1):
        for i in range(12):
            f.ball((-W + 0.25 + (2 * W - 0.5) * i / 11, h * (D + 0.13), Z0), (0.055, 0.04, 0.055), "#aab3c2", 8)
    o = f.finish("Cage floor")
    o.parent = root
    wheels = []
    for wx in (-1, 1):
        for wy in (-1, 1):
            g = Mesh()
            g.turned([(-0.13, 0.42), (-0.13, 0.55), (0.13, 0.55), (0.13, 0.42)], I, 26, False, False)
            g.tube((0, 0, -0.20), (0, 0, 0.20), 0.13, I, 10)
            for i in range(3):
                a_ = i * pi / 3
                d = V((cos(a_), sin(a_), 0)) * 0.46
                g.beam(-d, d, 0.12, 0.10, I)
            o = g.finish("Cage wheel", mat=m)
            o.data.transform(R("Y", pi / 2))
            o.parent = root
            o.location = (wx * (W + 0.32), wy * 1.75, 0.55)
            wheels.append(o)
    hinge = empty("Cage door", (-1.74, -D - 0.02, 0), 0, root)
    g = Mesh()
    L = 3.48
    for x in (0.10, L - 0.10):
        g.box((x, 0, (Z0 + Z1) / 2), (0.17, 0.17, Z1 - Z0 - 0.5), I, 0.03)
    for z in (Z0 + 0.32, 4.25, Z1 - 0.32):
        g.box((L / 2, 0, z), (L, 0.17, 0.18), I, 0.03)
    for i in range(1, 6):
        x = L * i / 6
        g.tube((x, 0, Z0 + 0.3), (x, 0, Z1 - 0.3), 0.085, I, 10)
    for z in (2.2, 6.2):
        g.tube((0, 0, z - 0.22), (0, 0, z + 0.22), 0.15, I, 10)
    o = g.finish("Cage door bars", mat=m)
    o.parent = hinge
    g = Mesh()
    x = L - 0.12
    g.box((x, -0.16, 3.62), (0.66, 0.24, 0.62), "#d99a2e", 0.06)
    g.box((x, -0.285, 3.60), (0.11, 0.03, 0.24), "#2a1c10")
    g.ball((x, -0.285, 3.70), (0.09, 0.03, 0.09), "#2a1c10", 10)  # a big brass padlock
    for i in range(10):
        p, q = [V((x + 0.20 * cos(pi * j / 10), -0.14, 3.92 + 0.26 * sin(pi * j / 10))) for j in (i, i + 1)]
        g.tube(p, q, 0.055, "#aab3c2", 8)
    o = g.finish("Padlock")
    o.parent = hinge
    root["door"] = hinge
    root["wheels"] = [o.name for o in wheels]
    root["radius"] = 0.55
    return root


def put_in(s, cage, chair, y=0.15):
    chair.parent = cage
    chair.location = (0, y, cage["floor"])
    chair.rotation_euler = (0, 0, 0)
    cage["chair"] = chair
    return cage


# ---------------------------------------------------------------- hands
def hand_to(s, a, arm, *beats):
    """Puts a hand where it is wanted: beats (frame, (x, y, z)) in his own rest space, unscaled: origin between the hips, chest at y -0.6, shoulders z 1.75, eyes z 2.7, -Y in front of him. None = hanging down.
    Call it instead of s.gesture for that arm. Returns nothing; the arm is about 1.8 long, further away it points there."""
    B_ = a.arm.data.bones
    up, lo, ha = (a.arm.pose.bones[arm + n] for n in ("UpperArm", "LowerArm", "Hand"))
    W = B_["UpperTorso"].matrix_local @ T((0, B_["UpperTorso"].length, 0)) @ a.rest["UpperTorso"]
    h = 1 if arm == "Left" else -1
    S = up.bone.head_local + up.bone.matrix_local.to_3x3() @ up.location
    E0, H0 = lo.bone.head_local, ha.bone.head_local
    d1, d2 = E0 - up.bone.head_local, H0 - E0
    l1, l2 = d1.length, d2.length + 0.20 * W.to_scale().x
    q1, q2 = (b.bone.matrix_local.to_quaternion() for b in (up, lo))
    old = None
    for b in (up, lo):
        b.rotation_mode = "QUATERNION"
    for f, p in beats:
        P = W @ V(p if p is not None else (h * 1.72, -0.05, 0.05))
        d = P - S
        L = min(d.length, (l1 + l2) * 0.998)
        L = max(L, abs(l1 - l2) + 0.02)
        d.normalize()
        x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
        k = math.sqrt(max(0, l1 * l1 - x * x))
        pole = W.to_3x3() @ V((h * 0.55, 0.5, -0.8))
        pole = (pole - d * pole.dot(d)).normalized()
        E = S + d * x + pole * k
        r1 = d1.normalized().rotation_difference((E - S).normalized())
        r2 = r1.inverted() @ (r1 @ d2.normalized()).rotation_difference((S + d * L - E).normalized()) @ r1
        v1, v2 = q1.inverted() @ r1 @ q1, q2.inverted() @ r2 @ q2
        if old:
            v1.make_compatible(old[0])
            v2.make_compatible(old[1])
        old = (v1.copy(), v2.copy())
        key(up, f, rotation_quaternion=v1)
        key(lo, f, rotation_quaternion=v2)
