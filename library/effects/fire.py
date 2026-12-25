"""Fire and smoke for places that burn.

fire(s, [(x, y, z, width, height), ...], wind)     flames; the wind bends all of them the same way
smoke(s, points, size, density, color)             columns that already stand when the shot begins
firelight(s, at, power)                            the flickering light of it
blaze(s, house, i, yaw)                            sets a house on fire: roof ridge, windows, eaves
charred(mesh, k)                                   a sooty copy of a mesh"""

import random
from math import cos, pi, sin, tau

import bpy
from mathutils import Vector as V
from mathutils import noise

from engine.anim import R, T, key, object_in
from engine.mesh import Mesh
from engine.nodes import Net

GOLD, WHITE, CREAM, BRICK, TRIM = "#ffc532", "#fbf3e2", "#efe0c4", "#c8402c", "#fff6e4"
PASTEL = ["#f2cf7a", "#eab0a0", "#a9d0de", "#f4e3bd", "#b9d6a8", "#e8b878"]
GREENS = ["#3f8a5c", "#2f7a6c", "#58935a", "#8a5a3c", "#a5533a"]


def once(name, build):
    me = bpy.data.meshes.get("Moscow | " + name)
    if not me:
        g = Mesh()
        build(g)
        o = g.finish("m")
        me = o.data
        me.name = "Moscow | " + name
        bpy.data.objects.remove(o)
    return me


def put(name, build, at, yaw=0, k=1):
    o = object_in("Moscow | " + name, once(name, build))
    o.location = at
    o.rotation_euler.z = yaw
    o.scale = (k,) * 3 if isinstance(k, (int, float)) else k
    return o


# ---------------------------------------------------------------- pieces


def arch(g, x, y, z, w, h, c, d=0.5, n=9, face=-1):
    """Round-topped panel standing in the XZ plane, front at y, facing -Y (face -1) or +Y."""
    pts = [(-w / 2, 0), (w / 2, 0)] + [
        (w / 2 * cos(pi * i / n), h - w / 2 + w / 2 * sin(pi * i / n)) for i in range(n + 1)
    ]
    f = [(x + p, y, z + q) for p, q in pts]
    b = [(x + p, y + d * -face, z + q) for p, q in pts]
    m = len(pts)
    g.panel(f if face < 0 else f[::-1], c)
    for i in range(m):
        j = (i + 1) % m
        q = [f[i], b[i], b[j], f[j]]
        g.panel(q if face < 0 else q[::-1], c)


# ---------------------------------------------------------------- houses, front -Y, footprint centred on X, going back from y=0
WIN = {}


def stone(i):
    r = random.Random(700 + i)
    w, d = r.choice((22, 25, 28)), 18
    F = 2 + (i % 3 == 0)
    fh = 8.4
    h = F * fh + 1
    c = PASTEL[i % 6]
    roof = GREENS[i % 5]
    wins = []

    def build(g):
        g.box((0, d / 2, h / 2), (w, d, h), c)
        g.box((0, d / 2, 0.8), (w + 0.8, d + 0.8, 1.6), "#b8aa98")
        g.box((0, d / 2, h), (w + 2.2, d + 2.2, 0.9), TRIM)
        g.box((0, d / 2, fh + 0.8), (w + 0.9, d + 0.9, 0.6), TRIM)
        n = 4 if w > 23 else 3
        for f in range(F):
            z = f * fh + 5.0
            for k in range(n):
                x = -w / 2 + w * (k + 0.5) / n
                if f == 0 and k == n // 2:
                    arch(g, x, -0.5, 0, 4.4, 7.4, TRIM, 0.6)
                    arch(g, x, -0.62, 0, 3.2, 6.6, "#6b3a22", 0.3)
                    continue
                arch(g, x, -0.35, z - 2.6, 3.6, 5.9, TRIM, 0.5)
                arch(g, x, -0.5, z - 2.0, 2.5, 4.7, "#2f4068", 0.3)
                g.box((x, -0.6, z), (0.2, 0.12, 4.0), TRIM)
                g.box((x, -0.55, z - 2.5), (4.2, 0.8, 0.4), TRIM)
                wins.append((x, -0.68, z + 0.1, 2.4, 4.0))
        for k in range(n + 1):
            g.box((-w / 2 + w * k / n, -0.15, h / 2), (0.9, 0.7, h), TRIM)
        a = [(-w / 2 - 1, -1), (w / 2 + 1, -1), (w / 2 + 1, d + 1), (-w / 2 - 1, d + 1)]
        b = [(-w / 2 + 6, d / 2 - 1), (w / 2 - 6, d / 2 - 1), (w / 2 - 6, d / 2 + 1), (-w / 2 + 6, d / 2 + 1)]
        g.loft([[(x, y, h + 0.4) for x, y in a], [(x, y, h + 7.5) for x, y in b]], roof)
        if i % 2:
            arch(g, 0, -0.8, h - 0.2, w * 0.40, w * 0.30, c, 2.0)
            arch(g, 0, -0.95, h + 0.6, w * 0.16, w * 0.18, "#2f4068", 0.3)
        g.box((w * 0.3, d * 0.6, h + 6), (2.4, 2.4, 6), "#d8cdbf")

    me = once(f"Stone {i}", build)
    if wins:
        WIN[me.name] = (wins, w, d, h, 7.5)
    return f"Stone {i}", build, w, d


# ---------------------------------------------------------------- soot and fire
def charred(me, k=0.75, seed=1):
    """A sooty copy of a mesh: black from the top down, in patches."""
    name = me.name + f" | soot {k}"
    q = bpy.data.meshes.get(name)
    if q:
        return q
    q = me.copy()
    q.name = name
    at = q.color_attributes["Pigment"]
    n = len(at.data)
    buf = [0.0] * (4 * n)
    at.data.foreach_get("color_srgb", buf)
    top = max(v.co.z for v in q.vertices)
    for l in q.loops:
        p = q.vertices[l.vertex_index].co
        u = p.z / top + 0.7 * noise.noise(p * 0.16 + V((seed, 0, 0)))
        u = max(0, min(1, (u - 0.15) / 0.55)) * k
        j = l.index * 4
        for a, b in enumerate((0.10, 0.075, 0.07)):
            buf[j + a] = buf[j + a] * (1 - u) + b * u
    at.data.foreach_set("color_srgb", buf)
    return q


def _fire_mat():
    m = bpy.data.materials.get("Mote fire")
    if m:
        return m
    m = bpy.data.materials.new("Mote fire")
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    nt = m.node_tree
    nt.nodes.clear()
    N = Net(nt)
    a = N.n("Attribute")
    a.attribute_name = "t"
    t = a.outputs["Fac"]
    w = N.n("LayerWeight")
    w.inputs[0].default_value = 0.5
    rim = w.outputs["Facing"]
    u = N.m("ADD", N.m("MULTIPLY", t, 0.85), N.m("MULTIPLY", N.m("POWER", rim, 1.6), 0.50))
    c = N.mix(N.step(u, 0.14, 0.50), (1.0, 0.50, 0.06), (1.0, 0.17, 0.006))
    c = N.mix(N.step(u, 0.50, 0.95), c, (0.62, 0.016, 0.001))
    e = N.n("Emission")
    N.put(e.inputs[0], c)
    N.put(e.inputs[1], N.mix(N.step(u, 0.0, 0.8), (2.3,) * 3, (1.35,) * 3))
    al = N.m("MULTIPLY", N.step(N.m("ADD", t, N.m("MULTIPLY", rim, 0.18)), 1.06, 0.62), N.step(t, -0.01, 0.05))
    mx = N.n("MixShader")
    N.put(mx.inputs[0], al)
    nt.links.new(N.n("BsdfTransparent").outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], N.n("OutputMaterial").inputs[0])
    return m


def _bank(s, v, wind):
    """One unit fire: a dozen tongues, base radius 1, height 1. A wave runs up every tongue, for ever."""
    col = bpy.data.collections.get(f"Fire bank {v}")
    if col:
        return col
    col = bpy.data.collections.new(f"Fire bank {v}")
    r = random.Random(90 + v)
    n, m = 9, 9
    vs, fs, ts, dat = [], [], [], []
    prof = lambda t: (0.16 + 0.84 * sin(pi * min(1, 0.16 + t * 0.96) ** 0.72) ** 1.0) * (1 - t**2.4) + 0.01
    for i in range(12):
        a, q = r.uniform(0, tau), r.random() ** 0.6
        bx, by = cos(a) * q * 0.82, sin(a) * q * 0.82
        h = (1.0 - 0.55 * q) * r.uniform(0.72, 1.0)
        w = r.uniform(0.22, 0.36) * (1.1 - 0.35 * q)
        ph = r.uniform(0, tau)
        lx, ly = bx * 0.10, by * 0.10
        st = len(vs)
        for j in range(m + 1):
            t = j / m
            R_ = prof(t) * w
            for k in range(n):
                vs.append(
                    (
                        bx * (1 - 0.35 * t) + lx + wind[0] * t * t * h + R_ * cos(tau * k / n),
                        by * (1 - 0.35 * t) + ly + wind[1] * t * t * h + R_ * sin(tau * k / n),
                        t * h,
                    )
                )
                ts.append(t)
                dat.append((t, ph, w, h, i))
        for j in range(m):
            for k in range(n):
                fs.append(
                    (st + j * n + k, st + j * n + (k + 1) % n, st + (j + 1) * n + (k + 1) % n, st + (j + 1) * n + k)
                )
    me = bpy.data.meshes.new(f"Fire {v}")
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set("use_smooth", [True] * len(fs))
    at = me.attributes.new("t", "FLOAT", "POINT")
    at.data.foreach_set("value", ts)
    me.materials.append(_fire_mat())
    o = bpy.data.objects.new(f"Fire {v}", me)
    col.objects.link(o)
    o.visible_shadow = False
    o.shape_key_add(name="Basis")
    K = 5.2
    keys = []
    for nm, fx, fz in (("sin", cos, 0), ("cos", sin, 0), ("up", None, 1)):
        k = o.shape_key_add(name=nm)
        k.slider_min = -1
        k.slider_max = 1
        keys.append(k)
        for p, d, (t, ph, w, h, i) in zip(vs, k.data, dat):
            if fz:
                d.co = (p[0], p[1], p[2] * (1 + 0.16 * sin(ph * 3)))
                continue
            A = 0.34 * w * 1.6 * t**0.8
            q = K * t + ph
            d.co = (p[0] + A * fx(q), p[1] + A * 0.8 * fx(q + 1.3), p[2])
    om = tau / (11 + v)
    for f in range(-1, s.n + 3):
        for k, val in zip(keys, (-sin(om * f), cos(om * f), sin(f * 0.9 + v) * 0.6 + sin(f * 0.37 + v) * 0.4)):
            k.value = val
            k.keyframe_insert("value", frame=f)
    return col


def fire(s, places, wind=(0.38, 0), seed=1, start=None):
    """start(x, y) -> frame at which the fire jumps up there (None: burns from the beginning)."""
    r = random.Random(seed)
    out = []
    for x, y, z, w, h in places:
        o = s.instance(_bank(s, r.randrange(4), wind), (x, y, z), 0)
        k = r.uniform(0.9, 1.1)
        o.scale = (w * k, w * k, h * r.uniform(0.85, 1.15))
        f0 = start(x, y) if start else None
        out.append(o)
        if f0 is not None and f0 > 1:
            f0 = round(f0)
            q = V(o.scale)
            key(o, 1, hide_render=True)
            key(o, f0, hide_render=False)
            for df, u in ((0, 0.1), (3, 1.25), (6, 0.9), (10, 1.0)):
                key(o, f0 + df, scale=(q.x * min(1, u * 1.1), q.y * min(1, u * 1.1), q.z * u))
    return out


def blaze(s, o, i, yaw, start=None, k=1.0, seed=1, glow=True, front=True):
    """Set a house on fire: tongues on the ridge, out of the windows, along the eaves; glowing panes."""
    name = o.data.name.split(" | soot")[0]
    wins, w, d, h, rise = WIN[name]
    r = random.Random(seed * 31 + i)
    M = lambda p: T(o.location) @ R("Z", yaw) @ V(p)
    L = []
    top = h - (rise * 0.55 if "Izba" in name else 0)
    for u in (0.15, 0.42, 0.70, 0.95):
        L.append(
            (
                *M((r.uniform(-0.12, 0.12) * w, d * u, top + rise * (0.18 if "Izba" in name else 0.5))),
                w * r.uniform(0.26, 0.36) * k,
                r.uniform(9, 15) * k,
            )
        )
    for q in (-1, 1):
        L.append((*M((q * w * 0.36, d * r.uniform(0.2, 0.8), top - rise * 0.10)), w * 0.20 * k, r.uniform(6, 10) * k))
    if front:
        for x, y, z, a, b in wins:
            if r.random() < 0.8:
                L.append((*M((x, y - 0.2, z + b * 0.1)), a * 0.52, r.uniform(4.2, 7.0) * k))
        for x in (-0.3, 0.05, 0.34):
            if r.random() < 0.6:
                L.append((*M((x * w, -1.6, 0)), 1.6 * k, r.uniform(3, 6) * k))
    f = fire(s, L, seed=seed * 7 + i, start=(lambda x, y: start + r.uniform(0, 8)) if start else None)
    if glow:
        n = name + " glow"
        me = bpy.data.meshes.get(n)
        if not me:
            g = Mesh()
            for x, y, z, a, b in wins:
                g.panel(
                    [
                        (x - a / 2, y, z - b / 2),
                        (x + a / 2, y, z - b / 2),
                        (x + a / 2, y, z + b / 2),
                        (x - a / 2, y, z + b / 2),
                    ],
                    "#ffffff",
                )
            q = g.finish(n, mat=s.glow_mat("Mote window", (1, 0.30, 0.025), 2.6))
            me = q.data
            me.name = n
            bpy.data.objects.remove(q)
        q = object_in("Window glow", me)
        q.location = o.location
        q.rotation_euler.z = yaw
        q.visible_shadow = False
        if start:
            key(q, 1, hide_render=True)
            key(q, round(start) + 3, hide_render=False)
    return f


def firelight(s, at, power=9000, color=(1, 0.42, 0.12), size=6, seed=1, start=None, shadow=False):
    d = bpy.data.lights.new("Fire light", "POINT")
    d.color = color
    d.shadow_soft_size = size
    d.use_shadow = shadow
    o = object_in("Fire light", d)
    o.location = at
    r = random.Random(seed)
    for f in range(1, s.n + 1, 2):
        d.energy = 0 if start and f < start else power * r.uniform(0.78, 1.15)
        d.keyframe_insert("energy", frame=f)
    return o


def smoke(
    s,
    pts,
    size=16,
    density=0.85,
    color=(0.15, 0.10, 0.10),
    rise=0.5,
    drift=(0.35, 0),
    life=90,
    step=5,
    seed=2,
    grow=1.6,
):
    """Columns that already stand when the shot begins."""
    r = random.Random(seed)
    return s.dust(
        lambda f: [(x + r.uniform(-3, 3), y, z) for i, (x, y, z) in enumerate(pts) if (f + 3 * i) % step == 0],
        size,
        -life,
        None,
        rise,
        drift,
        color,
        1,
        seed,
        density,
        grow,
        life,
    )
