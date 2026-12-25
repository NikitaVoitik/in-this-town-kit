"""A line of muskets fires:  volley(s, [(x, y, yaw), ...], frame, smoke=1.0)"""

from math import cos, sin, tau

import bpy
import numpy as np
from mathutils import Vector as V

from engine.anim import object_in

VOLLEY_LIFE = 58


def volley(
    s, who, f0, z=None, smoke=1.0, seed=0, puffs=3, color=(1.25, 1.15, 1.10), light=True, flash=True, reach=5.2, h=4.1
):
    """Everybody in who, a list of (x, y, yaw), fires his musket on frame f0 (ragged, over four frames): small tongues of fire, one light,
    and a white bank that shoots out along the front, hangs there and thins out over two seconds. Two objects and a lamp, however many men."""
    who = np.array(who, float)
    r = np.random.default_rng(seed + 11)
    z = z or s.z
    m = len(who)
    gz = np.array([z(x, y) for x, y, _ in who])
    d = np.stack([np.sin(who[:, 2]), -np.cos(who[:, 2]), np.zeros(m)], 1)
    lag = r.integers(0, 4, m)
    muzzle = np.stack([who[:, 0], who[:, 1], gz + h], 1) + d * 3.4
    mid = V(muzzle.mean(0))
    far = min(((V(q[1]) - mid).length for q in s.marks), default=60) if s.marks else 60

    def moving(name, verts, faces, data, mat, build):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in np.asarray(verts) - np.array(mid)], [], faces)
        me.materials.append(mat)
        for k, v in data.items():
            v = np.asarray(v, np.float32)
            a = me.attributes.new(k, "FLOAT_VECTOR" if v.ndim == 2 else "FLOAT", "POINT")
            a.data.foreach_set("vector" if v.ndim == 2 else "value", v.ravel())
        o = object_in(name, me)
        o.location = mid
        o.visible_shadow = False
        o.modifiers.new("Volley", "NODES").node_group = build
        return o

    if f0 >= -2 and flash:  # the fire: a short cone for every man, there for two frames
        vs, fs, birth, at = [], [], [], []
        for i in range(m):
            L = r.uniform(1.7, 3.0)
            e = V(d[i])
            a = V((-e.y, e.x, 0))
            p = V(muzzle[i])
            k = len(vs)
            ring = lambda c, w: [c + a * w * cos(j * tau / 6) + V((0, 0, w * sin(j * tau / 6))) for j in range(6)]
            vs += [p, *ring(p + e * L * 0.35, 0.46), p + e * L + V((0, 0, 0.1))]
            fs += [(k, k + 1 + j, k + 1 + (j + 1) % 6) for j in range(6)] + [
                (k + 7, k + 1 + (j + 1) % 6, k + 1 + j) for j in range(6)
            ]
            birth += [f0 + lag[i]] * 8
            at += [p - mid] * 8
        moving(
            "Musket fire",
            vs,
            fs,
            dict(birth=birth, at=at),
            s.glow_mat("Musket fire", (1, 0.50, 0.12), 9),
            volley_nodes(s, True),
        )
    if f0 >= -2 and light:
        if far < 220:
            l = bpy.data.lights.new("Volley light", "POINT")
            l.color = (1, 0.64, 0.32)
            l.shadow_soft_size = 2
            o = object_in("Volley light", l)
            o.location = mid + V(d.mean(0)) * 2 + V((0, 0, 1.5))
            top = 700.0 * min(m, 36)
            for ff, e in ((1, 0), (max(1, f0 - 1), 0), (f0 + 1, top), (f0 + 4, top * 0.45), (f0 + 8, 0)):
                if ff >= 1:
                    l.energy = e
                    l.keyframe_insert("energy", frame=ff)
    N = m * puffs
    i = np.repeat(np.arange(m), puffs)
    k = np.tile(np.arange(puffs), m)
    size = r.uniform(1.5, 2.5, N) * (1 + 0.35 * k)
    go = d[i] * (reach * (0.35 + 0.42 * k) * r.uniform(0.7, 1.25, N))[:, None]
    go[:, :2] += r.normal(0, 0.8, (N, 2))
    rep = lambda a: np.repeat(a, 4, 0)
    moving(
        "Musket smoke",
        rep(muzzle[i] + r.normal(0, 0.25, (N, 3))),
        [(q, q + 1, q + 2, q + 3) for q in range(0, 4 * N, 4)],
        dict(
            birth=rep(f0 + lag[i] + k * 0.7),
            go=rep(go),
            wide=rep(size),
            corner=np.tile([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], (N, 1)),
            seed=rep(r.uniform(0, 90, N)),
            thick=rep(r.uniform(0.45, 0.8, N) * smoke),
        ),
        smoke_mat(color),
        volley_nodes(s, False),
    )


def smoke_mat(color):
    name = "Musket smoke " + " ".join(f"{c:.2f}" for c in color)
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    nt.nodes.clear()
    N = lambda t: nt.nodes.new("ShaderNode" + t)
    L = nt.links.new

    def attr(k):
        a = N("Attribute")
        a.attribute_name = k
        return a

    def ramp(x, a, b, c, d, soft=False):
        q = N("MapRange")
        q.interpolation_type = "SMOOTHSTEP" if soft else "LINEAR"
        q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = (
            a,
            b,
            c,
            d,
        )
        L(x, q.inputs[0])
        return q.outputs[0]

    co = attr("corner").outputs["Vector"]
    ln = N("VectorMath")
    ln.operation = "LENGTH"
    L(co, ln.inputs[0])
    nz = N("TexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 1.5
    nz.inputs["Detail"].default_value = 4
    L(co, nz.inputs["Vector"])
    L(attr("seed").outputs["Fac"], nz.inputs["W"])
    a, b = N("Math"), N("Math")
    a.operation = b.operation = "MULTIPLY"
    L(ramp(ln.outputs["Value"], 0.15, 1.0, 1.0, 0.0, True), a.inputs[0])
    L(ramp(nz.outputs[0], 0.33, 0.66, 0.0, 1.0), a.inputs[1])
    L(a.outputs[0], b.inputs[0])
    L(attr("fade").outputs["Fac"], b.inputs[1])
    em, tr, mix, out = N("Emission"), N("BsdfTransparent"), N("MixShader"), N("OutputMaterial")
    em.inputs[0].default_value = (*color, 1)
    em.inputs[1].default_value = 0.62
    L(b.outputs[0], mix.inputs[0])
    L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs[0])
    return m


def volley_nodes(s, fire):
    """fire: a cone that is there for two frames of its life. smoke: cards that fly out to go, grow, rise and thin out, turned to the camera."""
    name = f"Volley {'fire' if fire else 'smoke'} • {s.s.name}"
    g = bpy.data.node_groups.get(name)
    if g:
        return g
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket(name="In", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket(name="Out", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new
    L = g.links.new
    a, o = N("NodeGroupInput"), N("NodeGroupOutput")

    def attr(k, vec=False):
        q = N("GeometryNodeInputNamedAttribute")
        q.data_type = "FLOAT_VECTOR" if vec else "FLOAT"
        q.inputs[0].default_value = k
        return q.outputs[0]

    def math_(op, x, y=None, z=None, vec=False):
        q = N("ShaderNodeVectorMath" if vec else "ShaderNodeMath")
        q.operation = op
        for sock, v in zip(
            [
                q.inputs["Scale"] if vec and op == "SCALE" and i == 1 else q.inputs[i]
                for i in range(2 if vec else len(q.inputs))
            ],
            (x, y, z),
        ):
            if v is None:
                continue
            if isinstance(v, (int, float, tuple)):
                sock.default_value = v
            else:
                L(v, sock)
        return q.outputs[0]

    age = math_("SUBTRACT", N("GeometryNodeInputSceneTime").outputs["Frame"], attr("birth"))
    pos = N("GeometryNodeInputPosition").outputs[0]
    put = N("GeometryNodeSetPosition")
    if fire:
        on = math_("MULTIPLY", math_("GREATER_THAN", age, -0.5), math_("LESS_THAN", age, 1.5))
        c = attr("at", True)
        L(a.outputs[0], put.inputs["Geometry"])
        L(
            math_("ADD", c, math_("SCALE", math_("SUBTRACT", pos, c, vec=True), on, vec=True), vec=True),
            put.inputs["Position"],
        )
        L(put.outputs[0], o.inputs[0])
        return g
    t = math_("MAXIMUM", age, 0.0)
    out = math_("SUBTRACT", 1.0, math_("EXPONENT", math_("MULTIPLY", t, -0.22)))
    up = N("ShaderNodeCombineXYZ")
    L(math_("MULTIPLY", t, 0.035), up.inputs[2])
    L(math_("MULTIPLY", t, 0.02), up.inputs[0])
    centre = math_(
        "ADD", math_("ADD", pos, math_("SCALE", attr("go", True), out, vec=True), vec=True), up.outputs[0], vec=True
    )
    cam = N("GeometryNodeObjectInfo")
    cam.transform_space = "RELATIVE"
    cam.inputs["Object"].default_value = s.cam
    turn = N("FunctionNodeRotateVector")
    L(attr("corner", True), turn.inputs[0])
    L(cam.outputs["Rotation"], turn.inputs[1])
    alive = math_("MULTIPLY", math_("GREATER_THAN", age, -0.01), math_("LESS_THAN", age, float(VOLLEY_LIFE)))
    size = math_(
        "MULTIPLY",
        math_(
            "MULTIPLY",
            attr("wide"),
            math_("ADD", 0.35, math_("ADD", math_("MULTIPLY", out, 0.75), math_("MULTIPLY", t, 0.014))),
        ),
        alive,
    )
    fade = math_(
        "MULTIPLY",
        attr("thick"),
        math_("POWER", math_("MAXIMUM", math_("SUBTRACT", 1.0, math_("DIVIDE", t, float(VOLLEY_LIFE))), 0.0), 1.3),
    )
    keep = N("GeometryNodeStoreNamedAttribute")
    keep.data_type = "FLOAT"
    keep.domain = "POINT"
    keep.inputs["Name"].default_value = "fade"
    L(a.outputs[0], keep.inputs["Geometry"])
    L(fade, keep.inputs["Value"])
    L(keep.outputs[0], put.inputs["Geometry"])
    L(math_("ADD", centre, math_("SCALE", turn.outputs[0], size, vec=True), vec=True), put.inputs["Position"])
    L(put.outputs[0], o.inputs[0])
    return g
