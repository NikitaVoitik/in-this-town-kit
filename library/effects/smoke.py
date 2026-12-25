"""Smoke of a battle: thousands of puffs in one object, that grow, drift and fade by themselves."""

import random
from math import cos, hypot, sin

import bpy
import numpy as np
from mathutils import Vector as V

from engine.anim import object_in
from engine.nodes import Net


# ---------------------------------------------------------------- smoke
class Smoke:
    """Collects soft cards and builds them as one object: cards keep facing the lens, fly out, grow, drift and thin out. White, lit from above.
    lit, dark: the colour of the bright and the shadow side; side: where the light comes from on the screen."""

    def __init__(
        k, s, lit=(1.0, 0.98, 0.95), dark=(0.40, 0.49, 0.70), power=1.35, side=(-0.45, 0.85), contrast=1.0, name="Smoke"
    ):
        k.s, k.look, k.c, k.cam, k.fire, k.name = s, (lit, dark, power, side, contrast), [], [], [], name
        k.r = random.Random(11)

    def add(
        k,
        at,
        size,
        birth=-999,
        life=1e6,
        go=(0, 0, 0),
        vel=(0, 0, 0),
        grow=0.0,
        thick=0.8,
        pop=0.0,
        a0=1.0,
        a1=1.0,
        t0=0.0,
        t1=1.0,
        fade=1.3,
        soft=1.6,
        tone=1.0,
        squash=1.0,
        lens=False,
    ):
        (k.cam if lens else k.c).append(
            (
                *at,
                *go,
                *vel,
                size,
                birth,
                life,
                grow,
                thick,
                pop,
                a0,
                a1,
                t0,
                t1,
                fade,
                soft,
                tone,
                squash,
                k.r.uniform(0, 90),
            )
        )

    def shot(k, x, y, h, yaw, f, size=1.0, seed=1, thick=1.0, life=64, n=9, wind=(0.03, 0.05), reach=1.0):
        """What comes out of one cannon: a ball that shoots forward and becomes a slow bank."""
        q = random.Random(seed * 31 + int(x * 7))
        dx, dy = sin(yaw), -cos(yaw)
        for i in range(n):
            u = i / max(1, n - 1)
            L = (2 + 13 * u**1.2) * reach * size * q.uniform(0.85, 1.15)
            w = q.uniform(-1, 1) * (0.6 + 2.4 * u)
            k.add(
                (x, y, h + q.uniform(-0.2, 0.2)),
                (2.0 + 2.6 * u) * size * q.uniform(0.85, 1.2),
                f + 0.5 * i,
                life * q.uniform(0.8, 1.2),
                (dx * L - dy * w, dy * L + dx * w, q.uniform(-0.8, 1.6) * (0.4 + u)),
                (wind[0] + q.uniform(-0.02, 0.02), wind[1] + q.uniform(-0.02, 0.02), 0.022 + 0.02 * q.random()),
                0.013,
                thick * q.uniform(0.75, 1.0),
                1.0,
                tone=q.uniform(0.93, 1.06),
            )

    def bank(k, pts, size, thick=0.7, vel=(0.02, 0.0, 0.004), jitter=0.3, squash=0.62, grow=0.001, soft=2.2, **kw):
        """Smoke that lies there all shot long."""
        for p in pts:
            q = k.r.uniform(1 - jitter, 1 + jitter)
            k.add(
                p,
                size * q,
                thick=thick * k.r.uniform(0.7, 1.05),
                vel=tuple(v * k.r.uniform(0.5, 1.5) for v in vel),
                grow=grow,
                squash=squash,
                soft=soft,
                tone=k.r.uniform(0.94, 1.05),
                **kw,
            )

    def veil(
        k,
        frames,
        n=26,
        d=(3.5, 9.0),
        size=0.62,
        thick=0.95,
        hole=None,
        seed=5,
        drift=0.010,
        spread=5.0,
        out=0.0,
        top=1.25,
        low=-1.25,
    ):
        """Smoke right at the lens, fixed to the camera. frames: ((from, value), (to, value)): how thick it is before and after. hole=(u, v): it opens there first (or closes there last)."""
        (t0, a0), (t1, a1) = frames
        q = random.Random(seed)
        for i in range(n):
            u, v = -1.2 + 2.4 * (i * 0.618 % 1), low + (top - low) * (i + 0.5) / n
            dd = q.uniform(*d)
            r = 0.0 if hole is None else hypot(u - hole[0], (v - hole[1]) * 1.2)
            w = (r / 1.6) * spread * (1 if a1 < a0 else -1) + q.uniform(-1, 1)
            sg = 1 if u >= (hole or (0, 0))[0] else -1
            k.add(
                (u, v, dd),
                size * q.uniform(0.8, 1.25),
                thick=thick,
                vel=(sg * out + q.uniform(-drift, drift), q.uniform(0, drift), 0),
                a0=a0,
                a1=a1,
                t0=t0 + w,
                t1=t1 + w,
                tone=q.uniform(0.95, 1.05),
                soft=0,
                lens=True,
            )

    def done(k):
        if k.fire:
            F = Smoke(k.s, (1.0, 0.66, 0.14), (1.0, 0.13, 0.0), 1.9, (0.0, 0.0), 1.0, "Fire")
            for x, y, z, w, f, l in k.fire:
                F.add((x, y, z), w, f, l, grow=0.12, thick=1.0, fade=0.5, soft=0)
            F.done()
        lens = k.s.marks

        def at(f):
            a = [m for m in lens if m[0] <= f][-1]
            b = next((m for m in lens if m[0] > f), a)
            u = (f - a[0]) / max(1, b[0] - a[0])
            return V(a[1]).lerp(V(b[1]), u), V(a[2]).lerp(V(b[2]), u), a[3] + (b[3] - a[3]) * u

        for cards, locked in ((k.c, False), (k.cam, True)):
            if not cards:
                continue
            A = np.array(cards, np.float32)
            if locked:  # (u, v, depth) -> camera space, for the middle lens of the shot
                hw = 10.125 / at(k.s.n / 2)[2]
                d = A[:, 2].copy()
                mv = A[:, 6:8].copy()
                A[:, 0], A[:, 1], A[:, 2] = A[:, 0] * hw * d, A[:, 1] * hw * 16 / 9 * d, -d
                A[:, 9] *= hw * 16 / 9 * d
                A[:, 6], A[:, 7] = mv[:, 0] * hw * d, mv[:, 1] * hw * 16 / 9 * d
                order = np.argsort(-d)
            else:
                e, to, _ = at((1 + k.s.n) / 2)
                w = np.array((to - e).normalized())
                order = np.argsort(-((A[:, :3] + A[:, 3:6] * 0.8 - np.array(e)) @ w))
            A = A[order]
            n = len(A)
            rep = lambda a: np.repeat(a, 4, 0)
            me = bpy.data.meshes.new(k.name)
            me.from_pydata(rep(A[:, :3]).tolist(), [], [(i, i + 1, i + 2, i + 3) for i in range(0, 4 * n, 4)])
            fl = (
                np.array([k.s.z(float(a[0] + a[3]), float(a[1] + a[4])) if a[20] > 0 else -1e4 for a in A], np.float32)
                if not locked
                else np.full(n, -1e4, np.float32)
            )
            for nm, col in (("go", A[:, 3:6]), ("vel", A[:, 6:9])):
                me.attributes.new(nm, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", rep(col).ravel())
            me.attributes.new("corner", "FLOAT_VECTOR", "POINT").data.foreach_set(
                "vector",
                np.tile(np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], np.float32), (n, 1)).ravel(),
            )
            for j, nm in enumerate("wide birth life grow thick pop a0 a1 t0 t1 fade soft tone squash seed".split()):
                me.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", rep(A[:, 9 + j]).ravel())
            me.attributes.new("floor", "FLOAT", "POINT").data.foreach_set("value", rep(fl))
            me.materials.append(smoke_mat(k.name, *k.look))
            o = object_in(k.name + (" at the lens" if locked else ""), me)
            o.visible_shadow = False
            o.modifiers.new("Smoke", "NODES").node_group = smoke_nodes(k.s, locked)
            if locked:
                o.parent = k.s.cam
        print("SMOKE", k.name, len(k.c), len(k.cam), flush=True)


def smoke_nodes(s, locked):
    name = f"Smoke cards {'lens' if locked else 'field'} • {s.s.name}"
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

    def put(sock, v):
        if isinstance(v, (int, float, tuple)):
            sock.default_value = v
        else:
            L(v, sock)

    def m(op, x, y=None, z=None):
        q = N("ShaderNodeMath")
        q.operation = op
        for sk, v in zip(q.inputs, (x, y, z)):
            if v is not None:
                put(sk, v)
        return q.outputs[0]

    def vm(op, x, y):
        q = N("ShaderNodeVectorMath")
        q.operation = op
        put(q.inputs[0], x)
        put(q.inputs["Scale"] if op == "SCALE" else q.inputs[1], y)
        return q.outputs[0]

    def store(geo, k, v):
        q = N("GeometryNodeStoreNamedAttribute")
        q.data_type = "FLOAT"
        q.domain = "POINT"
        q.inputs["Name"].default_value = k
        L(geo, q.inputs["Geometry"])
        L(v, q.inputs["Value"])
        return q.outputs[0]

    now = N("GeometryNodeInputSceneTime").outputs["Frame"]
    birth = attr("birth")
    age = m("SUBTRACT", now, m("MAXIMUM", birth, 0.0))
    real = m("SUBTRACT", now, birth)
    t = m("MAXIMUM", m("SUBTRACT", now, m("MAXIMUM", birth, -400.0)), 0.0)
    slow = m("MAXIMUM", age, 0.0)
    out = m("SUBTRACT", 1.0, m("EXPONENT", m("MULTIPLY", t, -0.20)))
    pos = N("GeometryNodeInputPosition").outputs[0]
    centre = vm("ADD", vm("ADD", pos, vm("SCALE", attr("go", True), out)), vm("SCALE", attr("vel", True), slow))
    pop = attr("pop")
    burst = m("ADD", m("SUBTRACT", 1.0, pop), m("MULTIPLY", pop, m("ADD", 0.30, m("MULTIPLY", out, 0.70))))
    alive = m("MULTIPLY", m("GREATER_THAN", real, -0.01), m("LESS_THAN", real, attr("life")))
    size = m(
        "MULTIPLY",
        m("MULTIPLY", attr("wide"), m("MULTIPLY", burst, m("ADD", 1.0, m("MULTIPLY", attr("grow"), slow)))),
        alive,
    )
    env = m(
        "POWER", m("MAXIMUM", m("SUBTRACT", 1.0, m("DIVIDE", m("MAXIMUM", real, 0.0), attr("life"))), 0.0), attr("fade")
    )
    u = N("ShaderNodeMapRange")
    u.interpolation_type = "SMOOTHSTEP"
    for i, v in enumerate((now, attr("t0"), attr("t1"), attr("a0"), attr("a1"))):
        put(u.inputs[i], v)
    fade = m("MULTIPLY", m("MULTIPLY", attr("thick"), env), u.outputs[0])
    geo = store(store(a.outputs[0], "alpha", fade), "turn", m("ADD", attr("seed"), m("MULTIPLY", now, 0.010)))
    sq = N("ShaderNodeCombineXYZ")
    put(sq.inputs[0], 1.0)
    L(attr("squash"), sq.inputs[1])
    corner = vm("MULTIPLY", attr("corner", True), sq.outputs[0])
    if not locked:
        cam = N("GeometryNodeObjectInfo")
        cam.transform_space = "RELATIVE"
        cam.inputs["Object"].default_value = s.cam
        r = N("FunctionNodeRotateVector")
        L(corner, r.inputs[0])
        L(cam.outputs["Rotation"], r.inputs[1])
        corner = r.outputs[0]
    p = N("GeometryNodeSetPosition")
    L(geo, p.inputs["Geometry"])
    L(vm("ADD", centre, vm("SCALE", corner, size)), p.inputs["Position"])
    L(p.outputs[0], o.inputs[0])
    return g


def smoke_mat(name, lit, dark, power, side, contrast):
    name = "Mote smoke " + name
    m = bpy.data.materials.get(name)  # a name that starts with Mote: look.py puts no haze on it
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    nt.nodes.clear()
    N = Net(nt)

    def attr(k):
        a = N.n("Attribute")
        a.attribute_name = k
        return a

    co = attr("corner").outputs["Vector"]
    w = attr("turn").outputs["Fac"]

    def nz(scale, detail):
        q = N.n("TexNoise")
        q.noise_dimensions = "4D"
        q.inputs["Scale"].default_value = scale
        q.inputs["Detail"].default_value = detail
        q.inputs["Roughness"].default_value = 0.52
        nt.links.new(co, q.inputs["Vector"])
        nt.links.new(w, q.inputs["W"])
        return N.m("SUBTRACT", q.outputs[0], 0.5)

    big, small = nz(1.15, 2), nz(3.0, 4)
    ln = N.v("LENGTH", co, out=1)
    edge = N.m("ADD", ln, N.m("ADD", N.m("MULTIPLY", big, 0.80), N.m("MULTIPLY", small, 0.42)))
    x = N.n("SeparateXYZ")
    nt.links.new(co, x.inputs[0])
    sh = N.m("ADD", N.m("MULTIPLY", x.outputs[0], side[0] * 0.75), N.m("MULTIPLY", x.outputs[1], side[1] * 0.75))
    sh = N.step(
        N.m("ADD", sh, N.m("ADD", N.m("MULTIPLY", big, 1.5), N.m("MULTIPLY", small, 1.7))),
        -0.62,
        0.50,
        0.5 - 0.5 * contrast,
        0.5 + 0.5 * contrast,
    )
    col = N.mix(1.0, N.mix(sh, dark, lit), attr("tone").outputs["Fac"], "MULTIPLY")
    e = N.n("Emission")
    N.put(e.inputs[0], col)
    e.inputs[1].default_value = power
    z = N.n("SeparateXYZ")
    nt.links.new(N.n("NewGeometry").outputs["Position"], z.inputs[0])
    up = N.m("SUBTRACT", z.outputs[2], attr("floor").outputs["Fac"])
    soft = N.step(
        N.m("DIVIDE", N.m("ADD", up, N.m("MULTIPLY", big, 1.5)), N.m("MAXIMUM", attr("soft").outputs["Fac"], 0.01)),
        0.0,
        1.0,
    )
    near = N.step(N.n("CameraData").outputs["View Z Depth"], 0.8, 6.0) if name != "Mote smoke Veil" else 1.0
    al = N.m(
        "MULTIPLY",
        N.m(
            "MULTIPLY",
            N.m("MULTIPLY", N.step(edge, 0.42, 0.84, 1.0, 0.0), soft),
            attr("alpha").outputs["Fac"],
            clamp=True,
        ),
        near,
    )
    mx = N.n("MixShader")
    N.put(mx.inputs[0], al)
    nt.links.new(N.n("BsdfTransparent").outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], N.n("OutputMaterial").inputs[0])
    return m
