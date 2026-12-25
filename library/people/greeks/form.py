"""How the Greeks and Persians are modelled: a mesh builder with painted sheets (assets/textures/greeks.png), bronze and fire,
cut shells, and parts that are built once and stamped many times."""

from contextlib import contextmanager
from math import cos, pi, radians, sin, sqrt, tau

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt

from engine.anim import T, object_in
from engine.colour import rgb
from engine.mesh import cube
from engine.project import asset
from library.armies import cavalry, soldiers

TILES = dict(
    aspis=(0, 0, 2),
    skin=(2, 0, 1),
    cloak=(3, 0, 1),
    leather=(4, 0, 1),
    greave=(5, 0, 1),
    eyes=(6, 0, 1),
    wood=(7, 0, 1),
    hair=(2, 1, 1),
    face0=(3, 1, 1),
    face1=(4, 1, 1),
    face2=(5, 1, 1),
    face3=(6, 1, 1),
    bronze=(7, 1, 1),
    robe_a=(0, 2, 1),
    robe_b=(1, 2, 1),
    hem_a=(2, 2, 1),
    hem_b=(3, 2, 1),
    cuff_a=(4, 2, 1),
    cuff_b=(5, 2, 1),
    wicker=(6, 2, 1),
    quiver=(7, 2, 1),
    persian0=(0, 3, 1),
    persian1=(1, 3, 1),
    gasp0=(2, 3, 1),
    gasp1=(3, 3, 1),
    felt=(4, 3, 1),
    banner=(5, 3, 2),
    linen=(7, 3, 1),
    kingcloak=(0, 4, 2),
    royal=(2, 4, 1),
    royalhem=(3, 4, 1),
    royalcuff=(4, 4, 1),
    cushion=(2, 5, 1),
    meander=(3, 5, 1),
    goldwork=(4, 5, 1),
)
BLANK = (0.0625, 1 - 6.5 / 8)
BRONZE, BRONZE_D, BRONZE_L = "#cf964c", "#7e5228", "#f4c474"


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def paint(kind="paint"):
    """kind: paint (cloth, skin, leather), bronze, fire."""
    name = {"paint": "Greek paint", "bronze": "Greek bronze", "fire": "Greek fire"}[kind]
    if m := bpy.data.materials.get(name):
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    L = nt.links.new

    def node(k, x, y, **kw):
        n = nt.nodes.new("ShaderNode" + k)
        n.location = (x, y)
        for a, b in kw.items():
            setattr(n, a, b)
        return n

    col = node("VertexColor", -1100, 200, layer_name="Pigment")
    if kind == "fire":
        em = node("Emission", -200, 0)
        lw = node("LayerWeight", -900, -200)
        lw.inputs[0].default_value = 0.42
        mx = node("MixRGB", -500, 100)
        core = node("MixRGB", -700, -60, blend_type="MULTIPLY")
        core.inputs[0].default_value = 1.0
        core.inputs[2].default_value = (1.0, 0.30, 0.05, 1)
        L(col.outputs[0], core.inputs[1])
        L(lw.outputs["Facing"], mx.inputs[0])
        L(col.outputs[0], mx.inputs[1])
        L(core.outputs[0], mx.inputs[2])
        L(mx.outputs[0], em.inputs[0])
        st = node("MapRange", -500, -200)
        (
            st.inputs["From Min"].default_value,
            st.inputs["From Max"].default_value,
            st.inputs["To Min"].default_value,
            st.inputs["To Max"].default_value,
        ) = 0.0, 0.75, 1.75, 1.15
        L(lw.outputs["Facing"], st.inputs["Value"])
        L(st.outputs[0], em.inputs["Strength"])
        L(em.outputs[0], nt.nodes["Material Output"].inputs[0])
        return m
    tex = node("TexImage", -1200, -60)
    tex.image = bpy.data.images.load(str(asset("textures/greeks.png")), check_existing=True)
    mul = node("MixRGB", -800, 180, blend_type="MULTIPLY")
    mul.inputs[0].default_value = 1
    L(col.outputs[0], mul.inputs[1])
    L(tex.outputs[0], mul.inputs[2])
    rest = node("Attribute", -1400, -400, attribute_name="rest")
    no = node("TexNoise", -1200, -400)
    no.inputs["Scale"].default_value = 5.5 if kind == "bronze" else 3.2
    no.inputs["Detail"].default_value = 4
    L(rest.outputs["Vector"], no.inputs["Vector"])
    rng = node("MapRange", -1000, -400)
    rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = 0.32, 0.68
    rng.inputs["To Min"].default_value, rng.inputs["To Max"].default_value = (
        (0.78, 1.18) if kind == "bronze" else (0.90, 1.08)
    )
    L(no.outputs["Fac"], rng.inputs["Value"])
    dye = node("Attribute", -1000, -160, attribute_type="INSTANCER", attribute_name="dye")
    add = node("Math", -800, -140, operation="MULTIPLY_ADD")
    add.inputs[1].default_value = 1
    add.inputs[2].default_value = 1
    L(dye.outputs["Fac"], add.inputs[0])
    k = node("Math", -620, -200, operation="MULTIPLY")
    L(add.outputs[0], k.inputs[0])
    L(rng.outputs[0], k.inputs[1])
    out = node("VectorMath", -420, 200, operation="SCALE")
    L(mul.outputs[0], out.inputs[0])
    L(k.outputs[0], out.inputs["Scale"])
    L(out.outputs[0], bs.inputs["Base Color"])
    if kind == "bronze":
        bs.inputs["Metallic"].default_value = 0.52
        bs.inputs["Specular IOR Level"].default_value = 0.6
        ro = node("MapRange", -620, -420)
        (
            ro.inputs["From Min"].default_value,
            ro.inputs["From Max"].default_value,
            ro.inputs["To Min"].default_value,
            ro.inputs["To Max"].default_value,
        ) = 0.3, 0.7, 0.46, 0.24
        L(no.outputs["Fac"], ro.inputs["Value"])
        L(ro.outputs[0], bs.inputs["Roughness"])
    else:
        bs.inputs["Roughness"].default_value = 0.68
        bs.inputs["Specular IOR Level"].default_value = 0.22
    return m


class Fig(cavalry.Mesh):
    def __init__(s, hero=False):
        super().__init__(hero)
        s.rest = []
        s.kind = []
        s.now = 0

    @contextmanager
    def metal(s, k=1):
        old, s.now = s.now, k
        try:
            yield s
        finally:
            s.now = old

    def verts(s, pts):
        pts = [tuple(p) for p in pts]
        s.rest.extend(pts)
        return super().verts(pts)

    def face(s, ids, c, start=0, paint=None, uv=None, smooth=False):
        s.kind.append(s.now)
        s.f.append(tuple(i + start for i in ids))
        s.col.extend([(*rgb(c), 1.0)] * len(ids))
        s.smooth.append(smooth)
        if paint:
            a, b, n = TILES[paint]
            s.uv.extend(
                [
                    (
                        (a + 0.012 + min(1, max(0, x)) * (n - 0.024)) / 8,
                        1 - (b + n - 0.012 - min(1, max(0, y)) * (n - 0.024)) / 8,
                    )
                    for x, y in uv
                ]
            )
        else:
            s.uv.extend([BLANK] * len(ids))

    def solid(s, verts, faces, normals, c, front=None, back=None, sides=None, bounds=None, smooth=False, tile=None):
        """tile paints every side by box projection, tinted with c. front, back, sides as in geom."""
        start = s.verts(verts)
        X, Y, Z = bounds or (1, 1, 1)
        for f, n in zip(faces, normals):
            p = tile or (front if n[1] < -0.35 else back if n[1] > 0.35 else sides if abs(n[0]) > 0.7 else None)
            uv = None
            if p:
                a = max(range(3), key=lambda i: abs(n[i]))
                q = [verts[k] for k in f]
                uv = [
                    (0.5 + v[0] / X, 0.5 + v[2] / Z)
                    if a == 1
                    else (0.5 + v[1] / Y, 0.5 + v[2] / Z)
                    if a == 0
                    else (0.5 + v[0] / X, 0.5 + v[1] / Y)
                    for v in q
                ]
            s.face(f, c if tile or not p else "#ffffff", start, p, uv, smooth)

    def rbox(s, p, size, c, bev=0.05, seg=3, tile=None, **kw):
        """Rounded box that shades soft (hero) or a plain box."""
        with s.at(T(p)):
            s.solid(*cube(tuple(size), bev if s.hero else 0, seg), c, bounds=size, tile=tile, smooth=s.hero, **kw)

    def limb(s, key, a, b, w, d, c, ref, over=0.0, tile=None, **kw):
        """A body part from a (its lower end) to b, x side along ref: the same Roblox block as the other armies in hero, a box in the crowd."""
        a, b = V(a), V(b)
        L = (b - a).length + 2 * over
        with s.at(aim((a + b) / 2, b - a, ref)):
            if s.hero and key:
                vs, fs, ns = soldiers.R15[key]
                lo = [min(v[k] for v in vs) for k in range(3)]
                hi = [max(v[k] for v in vs) for k in range(3)]
                z = (w, d, L)
                s.solid(
                    [tuple((v[k] - (hi[k] + lo[k]) / 2) * z[k] / (hi[k] - lo[k]) for k in range(3)) for v in vs],
                    fs,
                    ns,
                    c,
                    bounds=z,
                    tile=tile,
                    **kw,
                )
            else:
                s.solid(*cube((w, d, L), 0.09 if s.hero else 0, 3), c, bounds=(w, d, L), tile=tile, smooth=s.hero, **kw)

    def sheet(s, P, nu, nv, c, tile=None, uv=None, flip=False, wrap=False, smooth=True):
        """Surface P(u, v), u and v from 0 to 1, colour c or c(u, v). Normal looks along dP/du x dP/dv."""
        U = [i / nu for i in range(nu + 1)]
        W = [j / nv for j in range(nv + 1)]
        st = s.verts(P(u, v) for v in W for u in U)
        n = nu + 1
        uv = uv or (lambda u, v: (u, v))
        col = c if callable(c) else (lambda u, v: c)
        for j in range(nv):
            for i in range(nu):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                q = q[::-1] if flip else q
                s.face(
                    [b * n + a for a, b in q],
                    "#ffffff",
                    st,
                    tile,
                    [uv(U[a], W[b]) for a, b in q] if tile else None,
                    smooth,
                )
                s.col[-4:] = [(*rgb(col(U[a], W[b])), 1.0) for a, b in q]

    def cord(s, pts, r, c, n=8, closed=False, smooth=True, flat=1.0):
        """A round bar along pts. r: a number or one per point. flat < 1 squashes it."""
        pts = [V(p) for p in pts]
        m = len(pts)
        rs = r if isinstance(r, (list, tuple)) else [r] * m
        ring = []
        u = None
        for k, p in enumerate(pts):
            d = (pts[(k + 1) % m] - pts[k - 1]) if closed else (pts[min(m - 1, k + 1)] - pts[max(0, k - 1)])
            d = d.normalized() if d.length > 1e-9 else V((0, 0, 1))
            if u is None:
                u = d.cross(V((0, 0, 1)) if abs(d.z) < 0.9 else V((1, 0, 0))).normalized()
            u = (u - d * u.dot(d)).normalized()
            w = d.cross(u)
            ring.append([p + u * cos(tau * i / n) * rs[k] + w * sin(tau * i / n) * rs[k] * flat for i in range(n)])
        st = s.verts(p for q in ring for p in q)
        for k in range(m if closed else m - 1):
            for i in range(n):
                j = (i + 1) % n
                a, b = k * n, ((k + 1) % m) * n
                s.face([a + i, a + j, b + j, b + i], c, st, smooth=smooth)
        if not closed:
            s.face(range(n - 1, -1, -1), c, st)
            s.face(range((m - 1) * n, m * n), c, st)

    def stamp(s, part, mat=None):
        """Set down a finished Fig."""
        M = s.mat @ (mat or Matrix.Identity(4))
        k = len(s.v)
        flip = M.determinant() < 0
        if len(part.v):
            a = np.asarray(part.v)
            m = np.array(M)
            s.v.extend(map(tuple, a @ m[:3, :3].T + m[:3, 3]))
        s.rest.extend(part.rest)
        if not flip:
            s.f.extend(tuple(i + k for i in f) for f in part.f)
            s.col.extend(part.col)
            s.uv.extend(part.uv)
        else:
            q = 0
            for f in part.f:
                n = len(f)
                s.f.append(tuple(i + k for i in f[::-1]))
                s.col.extend(part.col[q : q + n][::-1])
                s.uv.extend(part.uv[q : q + n][::-1])
                q += n
        s.smooth.extend(part.smooth)
        s.kind.extend(part.kind)

    def finish(s, name, collection=None, mat=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        me.color_attributes.new(name="Pigment", type="BYTE_COLOR", domain="CORNER").data.foreach_set(
            "color_srgb", np.asarray(s.col, "f").ravel()
        )
        me.uv_layers.new(name="Livery").data.foreach_set("uv", np.asarray(s.uv, "f").ravel())
        me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(s.rest, "f").ravel())
        me.polygons.foreach_set("use_smooth", s.smooth)
        used = sorted(set(s.kind))
        for k in used:
            me.materials.append(paint(("paint", "bronze", "fire")[k]))
        me.polygons.foreach_set("material_index", [used.index(k) for k in s.kind])
        me.update()
        if any(s.smooth):
            soft(me)
        return object_in(name, me, collection)


def soft(me, limit=radians(48)):
    """Face-weighted normals (numpy)."""
    F, C = len(me.polygons), len(me.loops)
    g = lambda src, key, n, t="f": (lambda a: (src.foreach_get(key, a), a)[1])(np.empty(n, t))
    N = g(me.polygons, "normal", F * 3).reshape(-1, 3)
    A = g(me.polygons, "area", F)
    S = g(me.polygons, "use_smooth", F, "?")
    lt = g(me.polygons, "loop_total", F, "i")
    cv = g(me.loops, "vertex_index", C, "i")
    cf = np.repeat(np.arange(F), lt)
    order = np.argsort(cv, kind="stable")
    cnt = np.bincount(cv, minlength=len(me.vertices))
    first = np.concatenate(([0], np.cumsum(cnt)[:-1]))
    deg = cnt[cv]
    a = np.repeat(np.arange(C), deg)
    off = np.arange(len(a)) - np.repeat(np.cumsum(deg) - deg, deg)
    b = order[first[cv[a]] + off]
    fa, fb = cf[a], cf[b]
    ok = S[fa] & S[fb] & ((N[fa] * N[fb]).sum(1) > cos(limit))
    out = np.zeros((C, 3))
    np.add.at(out, a[ok], N[fb[ok]] * A[fb[ok]][:, None])
    ln = np.linalg.norm(out, axis=1)
    bad = ln < 1e-9
    out[bad] = N[cf[bad]]
    ln[bad] = 1
    me.normals_split_custom_set((out / ln[:, None]).tolist())


def aim(p, d, ref=(1, 0, 0)):
    """Matrix at p with z along d and x as close as possible to ref."""
    z = V(d).normalized()
    x = V(ref)
    x = x - z * x.dot(z)
    x = (x if x.length > 1e-4 else z.orthogonal()).normalized()
    y = z.cross(x)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = V(p)
    return m


def spline(pts, n=6, closed=False):
    """Catmull-Rom through pts, n steps between two."""
    p = [V(q) for q in pts]
    m = len(p)
    at = (
        (lambda i: p[i % m])
        if closed
        else (lambda i: p[i] if 0 <= i < m else (p[0] * 2 - p[1] if i < 0 else p[-1] * 2 - p[-2]))
    )
    out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n):
            t = k / n
            out.append(
                0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return out if closed else out + [p[-1]]


class Oval:
    """Chunky cross-section |x/a|^n + |y/b|^n = 1 walked by distance from the front centre (0) to the back centre (1)."""

    def __init__(s, a, b, n=3.2, steps=400):
        import bisect

        s.b_ = bisect
        pts = []
        for i in range(steps + 1):
            t = pi * i / steps
            x, y = sin(t), -cos(t)
            q = (abs(x / a) ** n + abs(y / b) ** n) ** (-1 / n)
            pts.append((x * q, y * q))
        d = [0]
        [d.append(d[-1] + sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)) for p, q in zip(pts[1:], pts)]
        s.length = d[-1]
        s.d = d
        s.p = pts

    def at(s, u):
        """u: studs from the front centre, negative to the other side."""
        h = -1 if u < 0 else 1
        u = min(abs(u), s.length)
        i = min(len(s.d) - 2, max(0, s.b_.bisect(s.d, u) - 1))
        t = (u - s.d[i]) / (s.d[i + 1] - s.d[i])
        a, b = s.p[i], s.p[i + 1]
        return h * (a[0] + (b[0] - a[0]) * t), a[1] + (b[1] - a[1]) * t


def cut(g, edge, P, step, c, thick=0.05, inner="#2b1712", rim=None):
    """A shell with cut openings, mirrored left and right. edge: closed outline [(u, v)] of the half with u >= 0.
    P(u, v) -> (point, normal). step: grid distance inside. rim: outline points that get a raised edge, (points, radius, colour)."""
    n = len(edge)
    us, vs = [p[0] for p in edge], [p[1] for p in edge]
    pts = [Vector(p) for p in edge]

    def inside(x, y):
        k = False
        j = n - 1
        for i in range(n):
            if (vs[i] > y) != (vs[j] > y) and x < (us[j] - us[i]) * (y - vs[i]) / (vs[j] - vs[i]) + us[i]:
                k = not k
            j = i
        return k

    near = step * 0.42
    y = min(vs) + step * 0.5
    r = 0
    while y < max(vs):
        x = step * (0.5 + 0.5 * (r % 2)) * 0.9
        while x < max(us):
            if inside(x, y) and min((x - a) ** 2 + (y - b) ** 2 for a, b in edge) > near**2:
                pts.append(Vector((x, y)))
            x += step
        y += step * 0.87
        r += 1
    co, _, tri, *_ = delaunay_2d_cdt(pts, [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-6)
    for h in (1, -1):
        out = [P(h * q.x, q.y) for q in co]
        a = g.verts(p for p, _ in out)
        b = g.verts(p - m * thick for p, m in out) if thick else None
        for t in tri:
            t = list(t)
            q = [out[i][0] for i in t]
            if ((q[1] - q[0]).cross(q[2] - q[0])).length < 1e-9:
                continue
            if ((q[1] - q[0]).cross(q[2] - q[0])).dot(out[t[0]][1]) < 0:
                t.reverse()
            g.face(t, "#ffffff", a, smooth=True)
            g.col[-3:] = [(*rgb(c(h * co[i].x, co[i].y) if callable(c) else c), 1.0) for i in t]
            if thick:
                k, g.now = g.now, 0
                g.face(t[::-1], inner, b, smooth=True)
                g.now = k
        for pts_, rad, col in rim or ():
            g.cord([P(h * u, v)[0] + P(h * u, v)[1] * rad * 0.2 for u, v in pts_], rad, col, 8 if g.hero else 4)
