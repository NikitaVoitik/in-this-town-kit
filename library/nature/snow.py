"""Falling and blowing snow.

flakes(s, box, n, kind=...)     snow in a volume (x0, x1, y0, y1, z0, z1): "calm" big slow flakes, "fall" steady snow, "blizzard" fast streaks.
                                wind = (x, y, z) studs a frame, left out: what fits the kind. lens=k adds k soft flakes right at the camera.
gust(s, points, wind)           snow smoke blown along the ground from these points
near(s, n)                      only the soft flakes at the camera

It goes with the moods "blizzard", "frost", "snowdusk" and "bleak" of engine/moods.py."""

import math
import random
from math import sin, tau

import bpy
from mathutils import Vector as V

from engine.anim import key, linear, object_in
from engine.mesh import Mesh
from engine.nodes import Net

SNOW, SHADE = (0.86, 0.91, 0.985), (0.60, 0.72, 0.93)
smooth = lambda u: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, u)))


# ---------------------------------------------------------------- materials
def _snow_group():
    """One shader: soft white with blue hollows, wind ripples and grain. Principled sits inside a group, so look.earth() leaves it alone."""
    g = bpy.data.node_groups.get("Snow shader")
    if g:
        return g
    g = bpy.data.node_groups.new("Snow shader", "ShaderNodeTree")
    N = Net(g)
    g.interface.new_socket("Tint", in_out="INPUT", socket_type="NodeSocketColor").default_value = (1, 1, 1, 1)
    g.interface.new_socket("Rough", in_out="INPUT", socket_type="NodeSocketFloat").default_value = 0.62
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    i, o = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    p = N.n("NewGeometry").outputs["Position"]
    big, mid, fine = (
        N.noise(p, 0.055, 4, 0.55, 0.3),
        N.noise(N.v("MULTIPLY", p, (0.55, 0.9, 1.0)), 0.75, 4, 0.5, 0.35),
        N.noise(p, 11.0, 2, 0.6),
    )
    col = N.mix(N.step(N.m("ADD", N.m("MULTIPLY", big, 0.6), N.m("MULTIPLY", mid, 0.4)), 0.36, 0.62), SHADE, SNOW)
    col = N.mix(1.0, col, i.outputs["Tint"], "MULTIPLY")
    h = N.m("ADD", N.m("MULTIPLY", mid, 1.0), N.m("MULTIPLY", fine, 0.055))
    b = N.n("Bump")
    b.inputs["Strength"].default_value = 0.42
    b.inputs["Distance"].default_value = 0.42
    g.links.new(h, b.inputs["Height"])
    q = N.n("BsdfPrincipled")
    N.put(q.inputs["Base Color"], col)
    N.put(q.inputs["Roughness"], i.outputs["Rough"])
    q.inputs["Specular IOR Level"].default_value = 0.3
    g.links.new(b.outputs[0], q.inputs["Normal"])
    g.links.new(q.outputs[0], o.inputs[0])
    return g


# ---------------------------------------------------------------- falling snow
def _flake_mat(s, name, color, power, soft=False):
    m = bpy.data.materials.get(name)
    if m:
        return m
    if not soft:
        return s.glow_mat(name, color, power)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    nt.nodes.clear()
    N = Net(nt)
    d = N.v("LENGTH", N.n("TexCoord").outputs["Object"], out=1)
    a = N.m("MULTIPLY", N.step(d, 0.25, 1.0, 1.0, 0.0), N.n("ObjectInfo").outputs["Alpha"])
    e = N.n("Emission")
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = power
    mx = N.n("MixShader")
    N.put(mx.inputs[0], a)
    nt.links.new(N.n("BsdfTransparent").outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], N.n("OutputMaterial").inputs[0])
    return m


KINDS = dict(
    calm=dict(wind=(0.015, 0.0, -0.085), size=0.085, sway=0.45, stretch=1.0, power=0.95),
    fall=dict(wind=(0.09, 0.03, -0.17), size=0.075, sway=0.35, stretch=1.0, power=0.95),
    blizzard=dict(wind=(1.05, 0.28, -0.26), size=0.06, sway=0.22, stretch=2.6, power=0.85),
)


def flakes(s, box, n=1800, wind=None, kind="fall", size=None, lens=0, seed=1, color=(0.88, 0.94, 1.0), power=None):
    """Every flake has its own speed and flutter and comes back in on the other side, so the snow never stops or thins out."""
    K = KINDS[kind]
    wind = V(wind or K["wind"])
    size = size or K["size"]
    power = power or K["power"]
    r = random.Random(seed)
    lo, hi = V(box[::2]), V(box[1::2])
    ext = hi - lo
    g = Mesh()
    g.ball((0, 0, 0), (1, 1, 1), "#ffffff", 6)
    f = g.finish("Snowflake")
    f.data.materials.clear()
    f.data.materials.append(_flake_mat(s, f"Mote snow {power:g} {color[0]:g}", color, power))
    f.data.polygons.foreach_set("use_smooth", [True] * len(f.data.polygons))
    f.hide_render = True
    f.visible_shadow = False
    f.location = (0, 0, -500)
    me = bpy.data.meshes.new("Snowfall")
    me.from_pydata([tuple(r.uniform(a, b) for a, b in zip(lo, hi)) for _ in range(n)], [], [])
    for nm, v in (
        ("w", [r.uniform(0, tau) for _ in range(n)]),
        ("k", [r.uniform(0.7, 1.3) for _ in range(n)]),
        ("sz", [size * r.uniform(0.55, 1.0) ** 1.5 * (1.7 if r.random() < 0.08 else 1) for _ in range(n)]),
    ):
        a = me.attributes.new(nm, "FLOAT", "POINT")
        a.data.foreach_set("value", v)
    o = object_in("Snowfall", me)
    o.visible_shadow = False
    t = bpy.data.node_groups.new("Snowfall", "GeometryNodeTree")
    t.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry")
    t.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    L = t.links.new

    def nd(k, **kw):
        q = t.nodes.new(k)
        for a, b in kw.items():
            setattr(q, a, b)
        return q

    def put(sock, v):
        if hasattr(v, "is_output"):
            L(v, sock)
        else:
            sock.default_value = v

    def M(op, a, b=None):
        q = nd("ShaderNodeMath", operation=op)
        put(q.inputs[0], a)
        if b is not None:
            put(q.inputs[1], b)
        return q.outputs[0]

    def VM(op, a, b=None, c=None, scale=None):
        q = nd("ShaderNodeVectorMath", operation=op)
        put(q.inputs[0], a)
        if b is not None:
            put(q.inputs[1], b)
        if c is not None:
            put(q.inputs[2], c)
        if scale is not None:
            put(q.inputs["Scale"], scale)
        return q.outputs[0]

    at = lambda nm: (
        lambda q: (
            setattr(q, "data_type", "FLOAT"),
            setattr(q.inputs["Name"], "default_value", nm),
            q.outputs["Attribute"],
        )[2]
    )(nd("GeometryNodeInputNamedAttribute"))
    F, w, k, sz = nd("GeometryNodeInputSceneTime").outputs["Frame"], at("w"), at("k"), at("sz")
    sway = nd("ShaderNodeCombineXYZ")
    S = K["sway"]
    put(sway.inputs[0], M("MULTIPLY", M("SINE", M("ADD", M("MULTIPLY", F, 0.11), w)), S))
    put(sway.inputs[1], M("MULTIPLY", M("SINE", M("ADD", M("MULTIPLY", F, 0.083), M("MULTIPLY", w, 1.7))), S))
    put(sway.inputs[2], M("MULTIPLY", M("SINE", M("ADD", M("MULTIPLY", F, 0.19), M("MULTIPLY", w, 2.3))), S * 0.18))
    p = VM(
        "ADD",
        VM("ADD", nd("GeometryNodeInputPosition").outputs[0], VM("SCALE", tuple(wind), scale=M("MULTIPLY", F, k))),
        sway.outputs[0],
    )
    p = VM("WRAP", p, tuple(hi), tuple(lo))
    u = VM("ABSOLUTE", VM("SUBTRACT", VM("DIVIDE", VM("SUBTRACT", p, tuple(lo)), tuple(ext)), (0.5, 0.5, 0.5)))
    x = nd("ShaderNodeSeparateXYZ")
    L(u, x.inputs[0])
    e = M("MAXIMUM", x.outputs[0], M("MAXIMUM", x.outputs[1], x.outputs[2]))
    fade = M("MINIMUM", M("MAXIMUM", M("MULTIPLY", M("SUBTRACT", 0.5, e), 16.0), 0.0), 1.0)
    eye = nd("GeometryNodeObjectInfo")
    eye.inputs[0].default_value = s.cam
    far = nd("ShaderNodeVectorMath", operation="DISTANCE")
    L(p, far.inputs[0])
    L(eye.outputs["Location"], far.inputs[1])
    fade = M(
        "MULTIPLY",
        fade,
        M("MINIMUM", M("MAXIMUM", M("MULTIPLY", M("SUBTRACT", far.outputs["Value"], 2.5), 0.25), 0.0), 1.0),
    )  # none right in the lens
    sp = nd("GeometryNodeSetPosition")
    L(nd("NodeGroupInput").outputs[0], sp.inputs["Geometry"])
    L(p, sp.inputs["Position"])
    inst = nd("GeometryNodeInstanceOnPoints")
    info = nd("GeometryNodeObjectInfo")
    info.inputs[0].default_value = f
    info.inputs["As Instance"].default_value = True
    L(sp.outputs[0], inst.inputs["Points"])
    L(info.outputs["Geometry"], inst.inputs["Instance"])
    inst.inputs["Rotation"].default_value = wind.to_track_quat("Z", "Y").to_euler()
    L(VM("SCALE", (1.0, 1.0, K["stretch"]), scale=M("MULTIPLY", sz, fade)), inst.inputs["Scale"])
    one = nd("GeometryNodeRealizeInstances")
    L(inst.outputs[0], one.inputs[0])
    L(one.outputs[0], nd("NodeGroupOutput").inputs[0])
    o.modifiers.new("Snowfall", "NODES").node_group = t
    if lens:
        near(s, lens, kind, seed)
    return o


def near(s, n=10, kind="fall", seed=1, size=0.045, alpha=0.42):
    """Soft flakes out of focus right in front of the lens."""
    r = random.Random(seed + 40)
    m = _flake_mat(s, "Mote soft flake", (0.86, 0.93, 1.0), 0.9, True)
    q = bpy.data.meshes.get("Soft flake")
    if not q:
        q = bpy.data.meshes.new("Soft flake")
        q.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
        q.materials.append(m)
    fast = kind == "blizzard"
    vx, vy = (0.13, -0.035) if fast else (0.012, -0.020) if kind == "fall" else (0.003, -0.011)
    for _i in range(n):
        d = r.uniform(1.3, 2.8)
        hh = d * 18 / 40 * 1.25
        hw = hh * 0.62
        o = object_in("Soft flake", q)
        o.parent = s.cam
        o.visible_shadow = False
        k = size * d / 2 * r.uniform(0.5, 1.5)
        a = alpha * r.uniform(0.35, 1)
        x, y = r.uniform(-hw, hw), r.uniform(-hh, hh)
        sx = r.uniform(0.7, 1.4)
        ph = r.uniform(0, 6)
        o.scale = (k * (2.6 if fast else 1), k, k)
        o.color = (1, 1, 1, a)
        o.rotation_euler.z = math.atan2(vy, vx) if fast else 0
        jump = False
        for f in range(1, s.n + 1):
            if x > hw:
                x, jump = -hw, True
            if y < -hh:
                y, jump = hh, True
            if jump:
                key(o, f - 1, hide_render=True)
                key(o, f, hide_render=True)
                key(o, f + 1, hide_render=False)
                jump = False
            key(o, f, location=(x + 0.02 * sin(f * 0.13 + ph), y, -d))
            x += vx * sx * d
            y += vy * sx * d
        linear(o)


def gust(
    s, pts, wind=(1.1, 0.25, 0.02), size=5, density=0.42, life=30, color=(0.92, 0.97, 1.08), seed=3, rate=1.0, flat=0.42
):
    """Snow smoke torn off the ground, one stream per point, running for the whole shot (also before frame 1)."""
    r = random.Random(seed)
    s.dust(lambda f: [], 1)
    w = V(wind)
    for p in pts:
        k = 0
        f = 1 - r.uniform(0, life)
        while f < s.n:
            o = object_in("Snow smoke", s.puff)
            o.visible_shadow = False
            c = o.constraints.new("COPY_ROTATION")
            c.target = s.cam
            s0 = size * r.uniform(0.6, 1.25)
            a = density * r.uniform(0.6, 1.1)
            q = V(p) + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 0.4))) * size * 0.5
            v = w * r.uniform(0.75, 1.2)
            for u, b in ((0, 0), (0.25, 1), (0.6, 0.8), (1, 0)):
                e = s0 * (0.8 + 0.8 * u)
                key(
                    o,
                    f + u * life,
                    location=q + v * life * u,
                    scale=(e * 1.5, e * flat * 1.5, 1),
                    color=(*color, a * b),
                )
            linear(o)
            f += life / 2.2 / rate * r.uniform(0.8, 1.2)
            k += 1
