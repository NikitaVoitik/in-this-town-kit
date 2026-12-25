"""People who fall out of the sky.

comet(s, to, hit, v=(-.9, 1.6, -7), size=1)     a burning trail that ends at `to` on frame `hit` (v = its way in one frame)
land(s, actor, x, y, hit)                       somebody at the end of a trail: hits the ground, knees bent, gets up
ring(s, x, y, hit)                              the ring of dust that runs outwards"""

from math import cos, pi, sin

import bpy
from mathutils import Vector as V

from engine.anim import key, linear, object_in


def _fire(name, hot, cold, power, k):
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
    co = N("TexCoord")
    sp = N("SeparateXYZ")
    L(co.outputs["Generated"], sp.inputs[0])
    nz = N("TexNoise")
    nz.inputs["Scale"].default_value = 2.2
    mp = N("Mapping")
    mp.inputs["Scale"].default_value = (1, 1, 0.12)
    L(co.outputs["Object"], mp.inputs[0])
    L(mp.outputs[0], nz.inputs[0])
    mix = N("MixRGB")
    mix.inputs[1].default_value = (*hot, 1)
    mix.inputs[2].default_value = (*cold, 1)
    L(sp.outputs[2], mix.inputs[0])
    em = N("Emission")
    em.inputs[1].default_value = power
    L(mix.outputs[0], em.inputs[0])
    inv = N("Math")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1
    L(sp.outputs[2], inv.inputs[1])
    pw = N("Math")
    pw.operation = "POWER"
    pw.inputs[1].default_value = k
    L(inv.outputs[0], pw.inputs[0])
    mu = N("Math")
    mu.operation = "MULTIPLY_ADD"
    mu.inputs[1].default_value = 1.6
    mu.inputs[2].default_value = -0.05
    L(nz.outputs[0], mu.inputs[0])
    al = N("Math")
    al.operation = "MULTIPLY"
    al.use_clamp = True
    L(pw.outputs[0], al.inputs[0])
    L(mu.outputs[0], al.inputs[1])
    tr = N("BsdfTransparent")
    ms = N("MixShader")
    out = N("OutputMaterial")
    L(al.outputs[0], ms.inputs[0])
    L(tr.outputs[0], ms.inputs[1])
    L(em.outputs[0], ms.inputs[2])
    L(ms.outputs[0], out.inputs[0])
    return m


def _cone(name, r, L, mat, n=14):
    me = bpy.data.meshes.get(name)
    if me:
        return me
    P, F = [], []
    R = [
        (-0.15, 0.02),
        (-0.12, 0.42),
        (-0.07, 0.74),
        (0, 0.95),
        (0.06, 1.0),
        (0.18, 0.86),
        (0.40, 0.58),
        (0.70, 0.28),
        (1, 0.03),
    ]
    for t, k in R:
        P += [(r * k * cos(i * 2 * pi / n), r * k * sin(i * 2 * pi / n), L * t) for i in range(n)]
    for j in range(len(R) - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(P, [], F)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return me


def comet(s, to, hit, v=(-0.9, 1.6, -7), size=1.0, light=0, f0=1, up=2.6):
    """f0: first frame it is seen. Positions before `hit` lie on a straight line."""
    v = V(v)
    to = V(to) + V((0, 0, up * size))
    q = (-v).to_track_quat("Z", "Y").to_euler()
    out = []
    A = _cone("Trail outer", 2.5, 30, _fire("Trail outer", (1, 0.30, 0.03), (0.90, 0.10, 0.03), 1.5, 1.35))
    B = _cone("Trail inner", 1.35, 17, _fire("Trail inner", (1, 0.66, 0.20), (1, 0.34, 0.05), 3.0, 1.0))
    for me in (A, B):
        o = object_in("Trail", me)
        o.visible_shadow = False
        o.scale = (size,) * 3
        o.rotation_euler = q
        out.append(o)
        for f in (min(f0, hit - 1), hit):
            key(o, f, location=to - v * (hit - f))
        linear(o)
        s.only(o, max(1, f0), hit)
    if light:
        l = bpy.data.lights.new("Trail light", "POINT")
        l.color = (1, 0.55, 0.2)
        l.shadow_soft_size = 2
        lo = object_in("Trail light", l)
        for f, e in ((max(1, hit - 7), 0), (hit - 1, light), (hit, light * 2.4), (hit + 3, light * 0.7), (hit + 9, 0)):
            key(l, f, energy=e)
        lo.location = to + V((0, -2.5, 1.5))
    return out


def ring(s, x, y, hit, r0=3.0, step=1.5, n=12, size=1.9, density=0.30, life=18, back=False):
    s.dust(
        lambda f: (
            [
                (x + cos(t) * (r0 + (f - hit) * step), y + sin(t) * (r0 + (f - hit) * step), 0.3)
                for t in [k * 2 * pi / n + f for k in range(n)]
                if back or sin(t) > -0.35
            ]
            if hit <= f <= hit + 3
            else []
        ),
        size,
        density=density,
        rise=0.04,
        life=life,
    )


def land(s, a, x, y, hit, size=1.4, v=(-0.9, 1.6, -7), rise=16, light=2600, trail=1.25, drop=0.72, crouch=True):
    v = V(v)
    f0 = max(1, hit - 6)
    z = 0.0
    if hit > 1:
        for f in (f0, hit):
            key(a.mark, f, location=V((x, y, z)) - v * (hit - f))
        linear(a.mark)
        if f0 > 1:
            s.only(a.mark, f0)
    F = lambda f: min(1, max(0, (f - 1) / (s.n - 1)))
    if crouch:
        s.crouch(a, (1, 0.15), (hit, 1), (hit + 6, 0.95), (min(s.n, hit + rise), 0), drop=drop)
    s.gesture(a, (0, 10, 0, 0), (F(hit), 34, 0, 0), (F(hit + 6), 30, 0, 0), (F(hit + rise), 0, 0, 0), bone="UpperTorso")
    comet(s, (x, y, z), hit, v, trail, light, f0=min(1, hit - 12))
    s.blast((x, y, z), hit, size)
    ring(s, x, y, hit)
    s.patch([(x, y, 3.2), (x + 1.3, y - 1, 2.2), (x - 1.5, y + 0.9, 2.0)])
