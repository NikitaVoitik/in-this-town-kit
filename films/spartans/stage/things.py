"""The things of this film. Every function returns the root, an empty that stands on the ground.

field_table(s, at, yaw=0) -> t       French field table, 2.5 high, with a relief map of this very place. North of the map = +Y of the table.
        t.spot(x, y) is the place on the model of (x, y) in the real land; t.plate_at, t.free: places beside the map
        block(t, x, y, color, size)  a little wooden block: blue (French), red (Spartans), white (Caesar), purple (Xerxes)
        toy_ship(t, x, y, tilt=0)    a wooden trireme (tilt=80: tipped over)
camp_chair(s, at, yaw=0)             folding chair, blue canvas; generals.sit puts somebody on it
plate(s, at, food=None)              china plate with a gold rim, fork and knife. food="chop": the lamb chop. clay=True: a Greek dish
sledge(s, at, yaw=0)                 half a hollow trunk with a bronze barrel lashed in it, front to -Y
haul(s, at, yaw=0, n=12) -> h        sledge, two ropes and n men who pull it: h.root carries all, h.sledge, h.men
carriage_parts(s, at, yaw=0)         the gun carriage taken apart: wheels, cheeks, axle, trail, bucket, rammer, chain
breakfast(s, at, yaw=0, n=9) -> b    the Spartans' table: b.seats [(x, y, z, yaw)] on both benches, b.chop the place of the chop, b.length
camp(s, tents=22, fires=5)           red tents, fires and stacked shields          campfires(s, places)     only the fires
climb(u) -> (x, y, z, yaw)           a place on the way of the cannons: 0 foot, 0.57 crest, 1 ledge. The snow is 14 wide; in the east it breaks off
                                     into the gully 9 studs from the middle, in the west it slopes away
wind(s, power=1)                     blowing snow round the camera and along the ridge"""

import math
import random
from math import atan2, cos, pi, radians, sin, sqrt, tau
from types import SimpleNamespace

import bpy
import numpy as np
from mathutils import Euler, Matrix, noise
from mathutils import Vector as V

from engine.anim import R, T, empty, key, linear, object_in
from engine.colour import linear_rgb
from engine.mesh import Mesh, many, material
from engine.nodes import Net
from films.spartans.stage import fleet
from films.spartans.stage import ground as G
from films.spartans.stage.ground import CAMP, PATH, ROUTE, SEA, cells, coast, fbm, ground, height, step
from library.armies import soldiers
from library.armies.loops import loop
from library.effects import fire
from library.nature.snow import flakes, gust

BRASS, WOOD, WOOD2, INK = "#f0b13c", "#a8692f", "#7a4820", "#17120f"


def tint(c, k):
    r = c if isinstance(c, tuple) else tuple(int(c[i : i + 2], 16) / 255 for i in (1, 3, 5))
    return tuple(max(0, min(1, x * k)) for x in r)


def blend(a, b, t):
    t = max(0, min(1, t))
    a, b = tint(a, 1), tint(b, 1)
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def n3(x, y=0.0, z=0.0):
    return noise.noise(V((x, y, z)))


def stuff(
    name, grain=(1.6, 0.25, 1.6), amount=0.3, rough=0.7, bump=0.2, fine=1.0, spec=0.3, sheen=0.0, metal=0.0, under=0.0
):
    """The painted colours of the mesh plus a grain in the thing's own space. grain: stretch along x, y, z."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = material().copy()
    m.name = name
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N = Net(nt)
    src = b.inputs["Base Color"].links[0].from_socket
    p = N.n("TexCoord").outputs["Object"]
    a = N.noise(N.v("MULTIPLY", p, tuple(fine * g for g in grain)), 1.0, 6, 0.62, 0.6)
    nt.links.new(
        N.mix(1.0, src, N.mix(N.step(a, 0.30, 0.70), (1 - amount,) * 3, (1 + amount * 0.45,) * 3), "MULTIPLY"),
        b.inputs["Base Color"],
    )
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Metallic"].default_value = metal
    if under:
        b.inputs["Subsurface Weight"].default_value = under
        b.inputs["Subsurface Radius"].default_value = (0.10, 0.05, 0.03)
    if sheen:
        b.inputs["Coat Weight"].default_value = sheen
        b.inputs["Coat Roughness"].default_value = 0.12
    bp = N.n("Bump")
    bp.inputs["Strength"].default_value = 0.55
    bp.inputs["Distance"].default_value = bump * 0.12
    nt.links.new(a, bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def timber():
    return stuff("Prop timber", (5.0, 0.5, 5.0), 0.34, 0.62, 0.35)


def bronze():
    return stuff("Prop bronze", (2.0, 2.0, 2.0), 0.16, 0.30, 0.10, 1.0, 0.5, 0, 0.72)


def hemp():
    return stuff("Prop hemp", (9, 9, 9), 0.30, 0.95, 0.5)


def clay():
    return stuff("Prop clay", (3, 3, 9), 0.16, 0.72, 0.25)


def crust():
    return stuff("Prop crust", (5, 5, 5), 0.34, 0.78, 0.6, 1.0, 0.25, 0, 0, 0.06)


def surf(g, P, nu, nv, col, closed=False, smooth=True, flip=False):
    """A smooth skin P(u, v), u and v from 0 to 1. col: a colour or f(u, v)."""
    s0 = g.verts([P(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + (0 if closed else 1))])
    w = nu if closed else nu + 1
    for j in range(nv):
        for i in range(nu):
            k = (i + 1) % w
            q = [j * w + i, j * w + k, (j + 1) * w + k, (j + 1) * w + i]
            g.face(
                q[::-1] if flip else q, col((i + 0.5) / nu, (j + 0.5) / nv) if callable(col) else col, s0, smooth=smooth
            )


def rope(g, pts, r=0.10, c=("#c9a66b", "#9c7a45"), n=8, seg=None, turns=3.2):
    """A twisted rope through the points."""
    P = (
        G.curve([tuple(p) for p in pts], seg or 6)
        if len(pts) > 2
        else np.array([tuple(V(pts[0]).lerp(V(pts[1]), i / 6)) for i in range(7)])
    )
    P = [V(p) for p in P]
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    F = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(0, i - 1)]).normalized()
        u = d.cross(V((0, 0, 1))) if abs(d.z) < 0.95 else d.cross(V((1, 0, 0)))
        u.normalize()
        F.append((p, u, u.cross(d)))
    m = max(8, int(L[-1] / (r * 2.2)))
    m = min(m, 420)

    def at(t):
        x = t * L[-1]
        i = min(len(L) - 2, max(0, int(np.searchsorted(L, x)) - 1))
        k = (x - L[i]) / max(1e-6, L[i + 1] - L[i])
        return [a.lerp(b, k) for a, b in zip(F[i], F[i + 1])]

    def Q(u, v):
        p, a, b = at(v)
        w = u * tau + turns * v * L[-1] / (r * 6)
        q = r * (1 + 0.16 * abs(sin(1.5 * u * tau)))
        return p + (a * cos(w) + b * sin(w)) * q

    surf(g, Q, n, m, lambda u, v: c[int(u * 3) % 3 == 0], True)


def climb(u):
    """A place on the way of the cannons: u 0 at its foot, 0.57 on the crest, 1 at the ledge -> (x, y, z, yaw uphill)."""
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ROUTE[:, :2], axis=0).T))])
    at = lambda d: [float(np.interp(d, L, ROUTE[:, k])) for k in (0, 1)]
    d = u * L[-1]
    a, b = at(d - 3), at(d + 3)
    x, y = at(d)
    return x, y, ground(x, y), atan2(b[0] - a[0], -(b[1] - a[1]))


def wind(s, power=1.0, at=None, way=(1.0, 0.25), flakes_=True, r=24):
    """Snow in the air round the first camera (or at) and snow smoke along the ridge."""
    eyes = [at] if at else [m[1] for m in s.marks][:1]
    w = (1.05 * power * way[0], 1.05 * power * way[1], -0.24)
    for e in eyes:
        if flakes_:
            flakes(
                s,
                (e[0] - r, e[0] + r, e[1] - r, e[1] + r, e[2] - r * 0.7, e[2] + r * 0.8),
                int(2600 * power),
                kind="blizzard",
                wind=w,
                lens=0,
            )
    P = [climb(u) for u in np.linspace(0.18, 0.72, int(9 * power) + 3)]
    gust(
        s,
        [(x - 6 * cos(a) - 4, y - 6 * sin(a), z + 0.6) for x, y, z, a in P],
        wind=(0.85 * way[0], 0.85 * way[1], 0.05),
        size=5.5,
        density=0.30 * power,
    )


def put(o, dad, at=(0, 0, 0), rot=(0, 0, 0)):
    o.parent = dad
    o.location = at
    o.rotation_euler = rot
    return o


def slope_frame(x, y, yaw, d=2.6, gd=None):
    """Matrix of a thing that lies on the ground: -Y ahead, tipped with the slope."""
    gd = gd or ground
    f = V((sin(yaw), -cos(yaw), 0))
    r = V((cos(yaw), sin(yaw), 0))
    z = lambda p: gd(p.x, p.y)
    p = V((x, y, 0))
    a = V((*(f * 2 * d).xy, z(p + f * d) - z(p - f * d))).normalized()
    b = V((*(r * 2 * d * 0.5).xy, z(p + r * d * 0.5) - z(p - r * d * 0.5))).normalized()
    up = b.cross(a) if b.cross(a).z > 0 else a.cross(b)
    up.normalize()
    b = (-a).cross(up)
    M = Matrix((b, -a, up)).transposed().to_4x4()
    M.translation = V((x, y, (z(p + f * d) + z(p - f * d) + z(p)) / 3))
    return M


# ================================================================ the field table and its map
MX, MY, MS, MZ = (-288.0, 106.0), (-206.0, 158.0), 0.0122, 0.0060  # the piece of land on the table, scale along and up
TOPZ = 2.5


def _mx(x, y):
    return (x - (MX[0] + MX[1]) / 2) * MS + 1.35, (y - (MY[0] + MY[1]) / 2) * MS


def _mz(x, y):
    z = ground(x, y)
    return TOPZ + 0.34 + (max(z, SEA + 1.0) - SEA) * MZ


def _relief():
    """The model: carved and painted wood. Heights come from the real land."""
    if "Relief map" in bpy.data.meshes:
        return bpy.data.meshes["Relief map"]
    xs, ys = np.arange(MX[0], MX[1] + 0.1, 1.35), np.arange(MY[0], MY[1] + 0.1, 1.35)
    X, Y = np.meshgrid(xs, ys)
    Z = height(X, Y, False)
    wet = coast(X, Y) > 0
    gy, gx = np.gradient(Z, 1.35)
    st = np.hypot(gx, gy)
    d = cells(X * 0.11, Y * 0.11, Z * 0.05, 5)
    cut = np.where(wet, 0, step(0.5, 1.4, st))
    Z2 = Z + cut * (5.0 * (d[2] - 0.5) - 2.4 * step(0.10, 0, d[1] - d[0]))
    T_ = 9.0
    q = Z2 / T_
    Z2 = np.where(
        cut > 0, Z2 * (1 - 0.35 * cut) + (np.floor(q) + step(0.25, 0.75, q - np.floor(q))) * T_ * 0.35 * cut, Z2
    )  # the marks of the chisel
    Zs = np.where(wet, SEA + 0.6, np.maximum(Z2, SEA + 2.4))
    U, W = (X - (MX[0] + MX[1]) / 2) * MS + 1.35, (Y - (MY[0] + MY[1]) / 2) * MS
    H = TOPZ + 0.34 + (Zs - SEA) * MZ
    c_ = lambda h: np.array(linear_rgb(h))
    mix = lambda p, q, t: p + (q - p) * np.clip(t, 0, 1)[..., None]
    br = fbm(X * 0.05, Y * 0.25, 0, 3, 5)
    b2 = fbm(X * 0.3, Y * 0.09, 0, 2, 6)
    col = np.broadcast_to(c_("#93a04c"), X.shape + (3,))
    col = mix(col, c_("#b9ad5c"), 0.5 + 1.6 * br)
    col = mix(col, c_("#6f8238"), step(0.1, 0.4, b2))
    road = step(26, 21, np.abs(X + 1)) * step(112, 92, np.abs(Y)) + step(50, 40, np.abs(X + 1)) * step(
        92, 112, np.abs(Y)
    ) * step(200, 150, np.abs(Y))
    col = mix(col, c_("#e6cf9a"), road)
    rock = mix(np.broadcast_to(c_("#b9a88a"), X.shape + (3,)), c_("#8f8272"), 0.5 + 2.0 * br)
    rock = mix(rock, c_("#d9c8a4"), step(0.15, 0.45, b2))
    col = mix(col, rock, step(0.55, 1.0, st) * (Z > 5))
    col = mix(col, c_("#6b5d50"), 0.8 * cut * step(0.09, 0.0, d[1] - d[0]))
    col = mix(col, c_("#f7f6f0"), step(G.SNOWLINE - 6, G.SNOWLINE + 8, Z + 22 * br))
    dp = G.line_dist(X, Y, PATH)[0]
    col = mix(col, c_("#fff0c4"), step(5.6, 4.2, dp) * (Z > -2))
    c = coast(X, Y)
    sea = mix(np.broadcast_to(c_("#1f93a8"), X.shape + (3,)), c_("#0e5c86"), step(12, 80, c + 10 * br))
    w = np.sin(c * 0.55 + 4 * fbm(X * 0.03, Y * 0.03, 0, 2, 9))
    sea = mix(sea, c_("#d8f2ee"), 0.65 * step(0.80, 0.97, w) * step(34, 6, c))
    sea = mix(sea, c_("#eafaf6"), step(2.4, 0.8, c))
    col = np.where(wet[..., None], sea, col)
    r, k = X.shape
    P = np.stack([U, W, H], -1).reshape(-1, 3)
    i = np.arange(r * k).reshape(r, k)
    F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    ring = np.concatenate([i[0, :-1], i[:-1, -1], i[-1, :0:-1], i[:0:-1, 0]])
    base = P[ring].copy()
    base[:, 2] = TOPZ + 0.05
    b0 = len(P)
    n_ = len(ring)
    P = np.concatenate([P, P[ring], base])
    q = np.arange(n_)
    q2 = (q + 1) % n_
    F = np.concatenate([F, np.stack([b0 + n_ + q, b0 + n_ + q2, b0 + q2, b0 + q], -1)])
    me = bpy.data.meshes.new("Relief map")
    me.from_pydata(P.tolist(), [], F.tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    me.set_sharp_from_angle(angle=radians(38))
    me.color_attributes.new("Tone", "FLOAT_COLOR", "POINT").data.foreach_set(
        "color",
        np.concatenate(
            [
                np.concatenate([col.reshape(-1, 3), np.tile(c_("#c79a62"), (2 * n_, 1))]),
                np.concatenate([wet.reshape(-1, 1).astype(float), np.zeros((2 * n_, 1))]),
            ],
            1,
        )
        .astype(np.float32)
        .ravel(),
    )
    m = bpy.data.materials.new("Painted relief")
    m.use_nodes = True
    nt = m.node_tree
    N = Net(nt)
    b = nt.nodes["Principled BSDF"]
    a = N.n("Attribute")
    a.attribute_name = "Tone"
    p = N.n("TexCoord").outputs["Object"]
    g1, g2 = N.noise(N.v("MULTIPLY", p, (7, 26, 26)), 1.0, 5, 0.6), N.noise(p, 9.0, 4, 0.6)
    col = N.mix(
        1.0, a.outputs["Color"], N.mix(N.step(g1, 0.3, 0.7), (0.84, 0.83, 0.82), (1.10, 1.09, 1.07)), "MULTIPLY"
    )
    worn = N.m("MULTIPLY", N.step(g2, 0.66, 0.72), N.m("SUBTRACT", 1.0, a.outputs["Alpha"]))
    col = N.mix(N.m("MULTIPLY", worn, 0.45), col, linear_rgb("#c79a62"))
    nt.links.new(col, b.inputs["Base Color"])
    N.put(
        b.inputs["Roughness"],
        N.mix_f(a.outputs["Alpha"], 0.62, 0.14)
        if hasattr(N, "mix_f")
        else N.m("SUBTRACT", 0.62, N.m("MULTIPLY", a.outputs["Alpha"], 0.48)),
    )
    bp = N.n("Bump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(g1, bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    me.materials.append(m)
    return me


def field_table(s, at, yaw=0.0, gd=None, extras=True):
    z = at[2] if len(at) > 2 else (gd or ground)(*at[:2])
    root = empty("Field table", (at[0], at[1], z), yaw)
    g = Mesh()
    W, D = 4.35, 2.62
    for i in range(7):
        y = -D + 2 * D * (i + 0.5) / 7
        g.box(
            (0, y, TOPZ - 0.09),
            (2 * W, 2 * D / 7 - 0.018, 0.18),
            tint(WOOD, (0.92, 1.05, 0.86, 1.0, 0.95, 1.08, 0.9)[i]),
            0.02,
        )
    for h in (-1, 1):
        g.box((h * (W - 0.10), 0, TOPZ - 0.26), (0.22, 2 * D - 0.1, 0.18), WOOD2, 0.03)
        g.box((0, h * (D - 0.14), TOPZ - 0.27), (2 * W - 0.4, 0.16, 0.20), WOOD2, 0.03)
    for h in (-1, 1):  # crossed legs that fold, brass bolts, a rail
        for e, yy in ((-1, 0.09), (1, -0.09)):
            g.beam(
                (h * (W - 0.75) + yy, e * (D - 0.35), 0.0),
                (h * (W - 0.75) + yy, -e * (D - 0.35), TOPZ - 0.2),
                0.20,
                0.17,
                tint(WOOD, 0.95 if e < 0 else 0.82),
                0.03,
            )
        g.tube(
            (h * (W - 0.75) - 0.2, 0, (TOPZ - 0.2) / 2), (h * (W - 0.75) + 0.2, 0, (TOPZ - 0.2) / 2), 0.09, BRASS, 12
        )
    g.beam((-(W - 0.75), 0, (TOPZ - 0.2) / 2), (W - 0.75, 0, (TOPZ - 0.2) / 2), 0.12, 0.12, WOOD2, 0.02)
    put(g.finish("Table wood", mat=timber()), root)
    g = Mesh()
    for h in (-1, 1):
        for e in (-1, 1):
            g.box((h * (W - 0.15), e * (D - 0.15), TOPZ - 0.09), (0.36, 0.36, 0.215), BRASS, 0.02)
            [
                g.ball((h * (W - 0.15 + a), e * (D - 0.15 + b), TOPZ + 0.02), (0.035, 0.035, 0.02), "#fff0b0", 8)
                for a, b in ((0.09, 0.09), (-0.09, 0.09), (0.09, -0.09), (-0.09, -0.09))
            ]
    put(g.finish("Table brass", mat=bronze()), root)
    x0, y0 = _mx(MX[0], MY[0])
    x1, y1 = _mx(MX[1], MY[1])
    g = Mesh()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hh = 0.50
    f = 0.15  # the tray
    for h in (-1, 1):
        g.box(
            (cx, cy + h * ((y1 - y0) / 2 + f / 2), TOPZ + hh / 2), (x1 - x0 + 2 * f, f, hh), tint("#6b3a22", 1.05), 0.03
        )
        g.box((cx + h * ((x1 - x0) / 2 + f / 2), cy, TOPZ + hh / 2), (f, y1 - y0, hh), tint("#6b3a22", 0.92), 0.03)
    g.box((cx, cy, TOPZ + 0.08), (x1 - x0, y1 - y0, 0.14), "#8a5a34")
    put(g.finish("Map tray", mat=timber()), root)
    g = Mesh()
    for h in (-1, 1):
        for e in (-1, 1):
            g.box(
                (cx + h * ((x1 - x0) / 2 + f / 2), cy + e * ((y1 - y0) / 2 + f / 2), TOPZ + hh / 2),
                (0.30, 0.30, hh + 0.03),
                BRASS,
                0.02,
            )
    put(g.finish("Tray brass", mat=bronze()), root)
    put(object_in("Relief map", _relief()), root)
    g = Mesh()
    q = random.Random(4)  # little trees on pins
    for _ in range(900):
        x, y = q.uniform(MX[0] + 8, MX[1] - 8), q.uniform(MY[0] + 6, MY[1] - 6)
        z_ = ground(x, y)
        if (
            coast(x, y) > -9
            or z_ > 95
            or abs(x) < 46
            and abs(y) < 130
            or abs(ground(x + 4, y) - z_) + abs(ground(x, y + 4) - z_) > 6
            or G.line_dist(np.array([x]), np.array([y]), PATH)[0][0] < 9
            or q.random() < 0.35
        ):
            continue
        u, v = _mx(x, y)
        h = _mz(x, y)
        k = q.uniform(0.7, 1.15)
        with g.at(T((u, v, h))):
            g.turned([(-0.02, 0.010), (0.045 * k, 0.010)], "#6b4526", 5)
            if q.random() < 0.4:
                g.turned(
                    [(0.03 * k, 0.036 * k), (0.06 * k, 0.040 * k), (0.22 * k, 0.004)],
                    tint("#2f5a30", q.uniform(0.8, 1.25)),
                    12,
                )
            else:
                g.ball((0, 0, 0.075 * k), (0.052 * k, 0.052 * k, 0.045 * k), tint("#6f8a3c", q.uniform(0.8, 1.25)), 12)
    put(g.finish("Map trees", mat=stuff("Toy paint", (9, 9, 9), 0.18, 0.5, 0.2, sheen=0.3)), root)
    if extras:  # what lies beside the map
        g = Mesh()
        [
            surf(
                g,
                lambda u, v, y=y, r=r, z=z: V((-3.95 + 1.75 * v, y + r * cos(u * tau), z + r * sin(u * tau))),
                14,
                4,
                lambda u, v: "#efe3c2" if 0.2 < v < 0.8 else "#e2d2a8",
                True,
            )
            for y, r, z in ((1.75, 0.16, TOPZ + 0.16), (2.08, 0.14, TOPZ + 0.14), (1.92, 0.13, TOPZ + 0.41))
        ]
        [
            g.tube((-3.15, y, z), (-3.05, y, z), r + 0.012, "#b8202c", 14)
            for y, r, z in ((1.75, 0.16, TOPZ + 0.16), (2.08, 0.14, TOPZ + 0.14), (1.92, 0.13, TOPZ + 0.41))
        ]
        put(g.finish("Rolled maps", mat=stuff("Paper roll", (6, 2, 6), 0.10, 0.85, 0.05)), root)
        g = Mesh()
        a = T((-2.55, 1.30, TOPZ + 0.13)) @ R("Z", 0.35) @ R("Y", pi / 2)
        with g.at(a):
            g.turned([(-0.70, 0.12), (-0.62, 0.135), (-0.60, 0.12)], BRASS, 16)
            g.turned([(-0.60, 0.115), (0.02, 0.115)], "#1f2f5c", 16)
            g.turned(
                [
                    (0.02, 0.10),
                    (0.05, 0.12),
                    (0.10, 0.12),
                    (0.12, 0.095),
                    (0.52, 0.095),
                    (0.54, 0.11),
                    (0.60, 0.11),
                    (0.62, 0.06),
                ],
                BRASS,
                16,
            )
        put(g.finish("Spyglass", mat=bronze()), root)
    M = Matrix.LocRotScale(root.location, Euler((0, 0, yaw)), None)
    return SimpleNamespace(
        root=root,
        M=M,
        spot=lambda x, y, up=0.0: M @ V((*_mx(x, y), _mz(x, y) + up)),
        plate_at=M @ V((-2.92, -1.15, TOPZ)),
        free=M @ V((-3.0, 0.4, TOPZ)),
        yaw=yaw,
    )


PAINT = dict(blue="#2450b8", red="#c21f26", white="#f3ecd8", purple="#6d2a96", gold=BRASS)


def _block(color, size):
    n = f"Block {color} {size:g}"
    if n in bpy.data.meshes:
        return bpy.data.meshes[n]
    g = Mesh()
    k = 1.0 if size == 1 else 0.62 + 0.38 * size
    w, d, h = 0.52 * k, 0.24 * k, 0.24 * k
    g.box((0, 0, h / 2), (w, d, h), PAINT[color], 0.022 * k, 3)
    for h_ in (-1, 1):
        g.box(
            (h_ * w / 2 * 0.998, 0, h / 2), (0.012, d * 0.72, h * 0.70), "#d6a566", 0.004
        )  # bare wood where the paint is rubbed off
    g.box((0, 0, h + 0.001), (w * 0.72, 0.022 * k, 0.012), BRASS if color != "gold" else "#fff0b0", 0.003)
    g.tube((0, 0, h), (0, 0, h + 0.09 * k), 0.028 * k, BRASS, 12)
    g.ball((0, 0, h + 0.12 * k), (0.052 * k,) * 3, BRASS, 14)
    return _own(g, n, stuff("Toy paint", (9, 9, 9), 0.18, 0.5, 0.2, sheen=0.3))


def _own(g, n, mat):
    o = g.finish(n, mat=mat)
    me = o.data
    me.name = n
    bpy.data.objects.remove(o)
    return me


def _lie(x, y, yaw, half):
    """Tilt of a thing that lies on the model."""
    d = V((cos(yaw), sin(yaw)))
    e = V((-d.y, d.x))
    w = half / MS
    z = lambda p: _mz(p.x, p.y)
    p = V((x, y))
    a = V((*(d * 2 * half), z(p + d * w) - z(p - d * w))).normalized()
    b = V((*(e * half), z(p + e * w * 0.5) - z(p - e * w * 0.5))).normalized()
    up = a.cross(b).normalized()
    b = up.cross(a)
    M = Matrix((a, b, up)).transposed()
    return M.to_euler(), max(z(p), (z(p + d * w) + z(p - d * w)) / 2)


def block(t, x, y, color="blue", size=1, yaw=0.0):
    o = object_in(f"Block {color}", _block(color, size))
    o.parent = t.root
    k = 1.0 if size == 1 else 0.62 + 0.38 * size
    r, z = _lie(x, y, yaw, 0.20 * k)
    o.location = (*_mx(x, y), z)
    o.rotation_euler = r
    o["half"], o["yaw"] = 0.20 * k, yaw
    return o


def toy_ship(t, x, y, yaw=0.0, tilt=0.0, k=1.0):
    n = "Toy trireme"
    if n not in bpy.data.meshes:
        H, (m, c) = fleet.hull(1, False, 1), fleet.rig(1, 0)
        for part in (m, c):
            b = len(H.v)
            H.v += part.v
            H.f += [tuple(i + b for i in q) for q in part.f]
            H.col += part.col
            H.uv += part.uv
            H.smooth += part.smooth
        _own(H, n, stuff("Toy paint", (9, 9, 9), 0.18, 0.5, 0.2, sheen=0.3))
    e = empty("Toy ship", (*_mx(x, y), _mz(x, y)), yaw, t.root)
    o = object_in(n, bpy.data.meshes[n])
    K = 0.0105 * k
    a = radians(tilt)
    put(o, e, (0, 0, K * (6.5 * abs(sin(a)) + 1.5 * cos(a))), (0, a, 0))
    o.scale = (K,) * 3
    return e


# ================================================================ chair, plate, chop
SEAT_H = 0.95


def camp_chair(s, at, yaw=0.0, cloth="#24479c", gd=None):
    z = at[2] if len(at) > 2 else (gd or ground)(*at[:2])
    root = empty("Camp chair", (at[0], at[1], z), yaw)
    root["seat"] = SEAT_H
    g = Mesh()
    W = 1.42
    for y in (-0.98, 1.10):
        for h in (-1, 1):
            g.beam(
                (h * W, y + 0.08 * h, 0.03),
                (-h * W, y + 0.08 * h, SEAT_H - 0.05),
                0.17,
                0.13,
                tint(WOOD, 1.0 if h > 0 else 0.8),
                0.03,
            )
    for h in (-1, 1):
        g.beam((h * W, -1.18, SEAT_H - 0.02), (h * W, 1.30, SEAT_H - 0.02), 0.18, 0.16, WOOD, 0.04)
        g.beam((h * (W - 0.02), 1.20, 0.0), (h * (W + 0.04), 1.66, 3.55), 0.18, 0.16, WOOD, 0.04)
        g.beam((h * (W + 0.02), 1.48, 2.10), (h * (W + 0.06), -0.95, 2.02), 0.15, 0.20, WOOD, 0.04)
        g.beam((h * (W + 0.03), -0.86, SEAT_H), (h * (W + 0.05), -0.92, 1.98), 0.14, 0.14, WOOD2, 0.03)
    put(g.finish("Chair wood", mat=timber()), root)
    g = Mesh()
    for h in (-1, 1):
        g.ball((h * (W + 0.04), 1.68, 3.64), (0.14, 0.14, 0.14), BRASS, 14)
        g.tube((h * (W + 0.05) - 0.1, -0.95, 2.03), (h * (W + 0.05) + 0.1, -0.95, 2.03), 0.12, BRASS, 14)
        for y in (-0.98, 1.10):
            g.tube((0, y - 0.16, SEAT_H / 2), (0, y + 0.16, SEAT_H / 2), 0.09, BRASS, 12)
    put(g.finish("Chair brass", mat=bronze()), root)
    g = Mesh()
    hem = lambda c, e: lambda u, v: BRASS if min(v, 1 - v) < e else c
    for off, fl in ((0.03, False), (-0.03, True)):
        surf(
            g,
            lambda u, v: V((-W + 2 * W * u, -1.10 + 2.32 * v, SEAT_H + 0.05 + off - 0.16 * (1 - (2 * u - 1) ** 2))),
            14,
            16,
            hem(cloth, 0.06),
            smooth=True,
            flip=fl,
        )
        surf(
            g,
            lambda u, v: V(
                (
                    -W + 2 * W * u,
                    1.38 + 0.13 * (2.1 + 1.3 * v) / 1.0 * 0.6 + off + 0.15 * (1 - (2 * u - 1) ** 2),
                    2.12 + 1.30 * v,
                )
            ),
            14,
            12,
            hem(cloth, 0.08),
            smooth=True,
            flip=not fl,
        )
    put(g.finish("Chair cloth", mat=stuff("Prop canvas", (14, 14, 14), 0.14, 0.92, 0.2)), root)
    return root


def _dish(clay_):
    g = Mesh()
    if clay_:
        g.turned(
            [
                (0.0, 0.02),
                (0.0, 0.62),
                (0.06, 0.66),
                (0.10, 1.10),
                (0.24, 1.62),
                (0.29, 1.66),
                (0.31, 1.60),
                (0.20, 1.22),
                (0.13, 0.95),
                (0.12, 0.02),
            ],
            "#b27050",
            48,
        )
        g.turned([(0.262, 1.625), (0.315, 1.625), (0.318, 1.585)], "#1c1614", 48, True, False)
        g.turned([(0.155, 1.04), (0.172, 1.11)], "#1c1614", 48, True, False)
        for i in range(26):  # running waves round the rim
            a = i * tau / 26
            with g.at(R("Z", a) @ T((1.38, 0, 0.253)) @ R("Y", -0.42)):
                g.box((0, 0, 0), (0.17, 0.17, 0.012), "#1c1614")
                g.box((0.0, 0.02, 0.006), (0.08, 0.10, 0.012), "#b27050")
    else:
        g.turned(
            [
                (0.0, 0.02),
                (0.0, 0.58),
                (0.05, 0.62),
                (0.07, 0.95),
                (0.18, 1.42),
                (0.205, 1.44),
                (0.21, 1.41),
                (0.115, 0.98),
                (0.085, 0.88),
                (0.075, 0.02),
            ],
            "#fbf8ef",
            56,
        )
        for r0, r1, c in ((1.40, 1.44, BRASS), (1.24, 1.33, "#23499e"), (1.19, 1.215, BRASS)):
            zz = lambda r: 0.115 + (r - 0.98) * (0.095 / 0.43) + 0.004
            g.turned([(zz(r1), r1), (zz(r0), r0)], c, 56, True, False)
    return g


def _cutlery():
    g = Mesh()
    SI = "#dfe6f0"
    # fork on the left
    P = [(-1.95, -1.05, 0.05), (-1.95, 0.15, 0.09), (-1.95, 0.45, 0.06)]
    g.beam(P[0], P[1], 0.09, 0.05, SI, 0.02)
    g.ball((-1.95, -1.05, 0.05), (0.085, 0.13, 0.04), SI, 12)
    surf(
        g,
        lambda u, v: V(
            (-1.95 + (2 * u - 1) * (0.05 + 0.10 * min(1, v * 2)), 0.15 + 0.35 * v, 0.10 - 0.05 * sin(pi * v))
        ),
        8,
        6,
        SI,
    )
    for i in range(4):
        x = -1.95 + (i - 1.5) * 0.068
        g.tube((x, 0.47, 0.09), (x, 0.98, 0.10), 0.019, SI, 7, 0.010)
    # knife on the right
    g.tube((1.95, -1.05, 0.06), (1.95, -0.10, 0.06), 0.07, "#f4ead2", 12, 0.06)
    g.tube((1.95, -0.10, 0.06), (1.95, -0.02, 0.06), 0.075, BRASS, 12)
    g.loft(
        [
            [(1.90, -0.02, 0.035), (2.01, -0.02, 0.05), (2.01, -0.02, 0.07), (1.90, -0.02, 0.075)],
            [(1.86, 0.6, 0.035), (2.01, 0.6, 0.05), (2.01, 0.6, 0.065), (1.86, 0.6, 0.07)],
            [(1.93, 1.0, 0.045), (2.0, 1.0, 0.05), (2.0, 1.0, 0.058), (1.93, 1.0, 0.06)],
        ],
        SI,
    )
    return g


def _meat():
    m = bpy.data.materials.get("Roast meat")
    if m:
        return m
    m = material().copy()
    m.name = "Roast meat"
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N = Net(nt)
    src = b.inputs["Base Color"].links[0].from_socket
    p = N.n("TexCoord").outputs["Object"]
    a, c, f = (
        N.noise(p, 5.0, 6, 0.65, 0.8),
        N.noise(p, 22.0, 4, 0.6),
        N.noise(N.v("MULTIPLY", p, (3, 16, 16)), 1.0, 4, 0.6, 0.5),
    )
    col = N.mix(1.0, src, N.mix(N.step(a, 0.30, 0.68), (0.50, 0.42, 0.36), (1.22, 1.14, 1.0)), "MULTIPLY")
    col = N.mix(1.0, col, N.mix(N.step(c, 0.35, 0.62), (0.78, 0.72, 0.68), (1.12, 1.1, 1.05)), "MULTIPLY")
    nt.links.new(col, b.inputs["Base Color"])
    N.put(b.inputs["Roughness"], N.m("ADD", 0.26, N.m("MULTIPLY", N.step(c, 0.35, 0.65), 0.34)))
    b.inputs["Coat Weight"].default_value = 0.45
    b.inputs["Coat Roughness"].default_value = 0.22
    b.inputs["Subsurface Weight"].default_value = 0.10
    b.inputs["Subsurface Radius"].default_value = (0.12, 0.04, 0.02)
    bp = N.n("Bump")
    bp.inputs["Strength"].default_value = 0.8
    bp.inputs["Distance"].default_value = 0.03
    nt.links.new(N.m("ADD", N.m("ADD", a, N.m("MULTIPLY", c, 0.5)), N.m("MULTIPLY", f, 0.5)), bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def _chop():
    """Meat, fat rim and herbs in one mesh; the bone in another."""
    g = Mesh()

    def edge(a):
        return V(
            (0.92 * cos(a) + 0.16 * cos(2 * a), 0.70 * sin(a) + 0.10 * sin(2 * a + 0.6))
        )  # the eye of the loin, seen from above

    def skin(u, v):  # v from the lower middle over the side to the upper middle
        a = u * tau
        e = edge(a)
        w = 2 * v - 1
        r = min(1, (1 - abs(w)) / 0.42)
        r = sin(r * pi / 2) ** 0.55 if abs(w) > 0.58 else 1.0
        side_ = max(-1, min(1, w / 0.58))
        z = 0.19 * (abs(side_) ** 0.8 * math.copysign(1, side_)) + (0.07 * (1 - r) if w > 0 else 0)
        q = 1 + 0.05 * n3(cos(a) * 2, sin(a) * 2, 3) + 0.02 * n3(a * 9, w * 2, 1)
        return V((e.x * r * q, e.y * r * q, 0.21 + z + 0.035 * n3(e.x * r * 3, e.y * r * 3, w) * (1 if w > 0 else 0.2)))

    def tone(u, v):
        a = u * tau
        w = 2 * v - 1
        fat = max(0, cos(a + 1.05)) ** 0.7
        if abs(w) < 0.58:
            c = blend("#94614a", "#6d4030", 0.5 + 0.8 * n3(a * 2, w * 3, 2))
            c = blend(c, "#ecd2a0", 1.7 * fat - 0.25)
            return blend(c, "#5a2a16", 0.55 * max(0, abs(w) / 0.58 - 0.55) / 0.45)
        r = (1 - abs(w)) / 0.42
        e = edge(a) * r
        c = blend("#7c4a30", "#a06a40", 0.5 + 0.9 * n3(e.x * 4, e.y * 4, 5))
        c = blend(c, "#5a2410", 1.2 * (1 - r) * 0 + max(0, r - 0.80) * 2.2)
        c = blend(c, "#e6c288", (fat * 1.7 - 0.25) * max(0, (r - 0.72) / 0.28))
        line = abs(((e.x * 0.75 + e.y * 0.66) / 0.34 + 0.25) % 1 - 0.5)
        return blend(c, "#2c120a", 0.85 * (1 if line < 0.14 else max(0, 1 - (line - 0.14) / 0.10)) * (w > 0))

    surf(g, skin, 96, 64, tone, True)
    q = random.Random(3)
    for _ in range(46):  # salt and cracked pepper
        a, r = q.uniform(0, tau), sqrt(q.random()) * 0.85
        e = edge(a) * r
        k = q.uniform(0.010, 0.022)
        g.box((e.x, e.y, 0.43 + k * 0.4), (k * 1.6, k * 1.4, k * 1.3), "#fff8ea" if q.random() < 0.55 else "#241a16")
    g2 = Mesh()  # the rib: a long curved bone, clean at the end
    B = [
        V(p)
        for p in (
            (-0.72, 0.12, 0.23),
            (-1.05, 0.30, 0.25),
            (-1.42, 0.42, 0.29),
            (-1.85, 0.44, 0.36),
            (-2.22, 0.36, 0.45),
        )
    ]
    C = [V(p) for p in G.curve([tuple(p) for p in B], 8)]

    def bone(u, v):
        i = min(len(C) - 2, int(v * (len(C) - 1)))
        k = v * (len(C) - 1) - i
        p = C[i].lerp(C[i + 1], k)
        d = (C[i + 1] - C[i]).normalized()
        s_ = d.cross(V((0, 0, 1))).normalized()
        t_ = s_.cross(d)
        w = 0.150 - 0.035 * v + 0.05 * max(0, (v - 0.86) / 0.14) ** 0.5 * (1 if v < 0.97 else 0.75)
        w *= 1 + 0.06 * n3(v * 7, cos(u * tau), sin(u * tau))
        return p + s_ * cos(u * tau) * w * 1.25 + t_ * sin(u * tau) * w * 0.85

    surf(
        g2,
        bone,
        32,
        70,
        lambda u, v: (
            blend("#a8683a", "#f3e2bd", (v - 0.10) * 5 + 0.6 * n3(v * 9, u * 5))
            if v < 0.93
            else blend("#f3e2bd", "#c99a62", (v - 0.93) * 9)
        ),
        True,
    )
    e = C[-1]
    g2.ball(tuple(e + V((0.02, 0, 0))), (0.05, 0.13, 0.09), "#8a4a2c", 14)
    g3 = Mesh()  # rosemary, a wedge of lemon, juices
    P = [V((-0.35, -0.62, 0.42)), V((0.05, -0.42, 0.50)), V((0.50, -0.12, 0.50)), V((0.92, 0.10, 0.42))]
    S = [V(p) for p in G.curve([tuple(p) for p in P], 10)]
    [g3.tube(a, b, 0.017, "#6b5a30", 6) for a, b in zip(S, S[1:])]
    for i, p in enumerate(S[1:]):
        d = (S[min(len(S) - 1, i + 2)] - S[i]).normalized()
        for j in range(4):
            a = j * pi / 2 + i * 0.8
            n_ = d.cross(V((0, 0, 1))).normalized() * cos(a) + V((0, 0, 1)) * sin(a) * 0.8
            e = p + (d * 0.75 + n_).normalized() * q.uniform(0.13, 0.19)
            g3.beam(p, e, 0.024, 0.010, q.choice(("#4d6b34", "#5f8040", "#3d5a2c", "#7c9a58")))
    with g3.at(T((0.95, 0.88, 0.17)) @ R("Z", 0.5) @ R("X", -0.5)):
        surf(
            g3,
            lambda u, v: V((0.36 * cos(pi * u), 0.17 * (2 * v - 1) * sin(pi * u) ** 0.5, 0.36 * sin(pi * u) - 0.02)),
            22,
            6,
            "#f2cf32",
        )
        for h in (-1, 1):
            Q = lambda u, v, h=h: V(
                (0.355 * v * cos(pi * u), h * 0.17 * sin(pi * u) ** 0.5 * v, 0.355 * v * sin(pi * u) - 0.02)
            )
            surf(
                g3,
                Q,
                24,
                6,
                lambda u, v: "#fbf3c8" if v > 0.86 or abs((u * 5) % 1 - 0.5) > 0.44 else "#f6dc5e",
                flip=h < 0,
            )
    g4 = Mesh()
    surf(
        g4,
        lambda u, v: V(
            (
                (1.02 + 0.12 * sin(3 * u * tau) + 0.09 * sin(5 * u * tau + 1)) * v * cos(u * tau) * 1.05 + 0.1,
                (0.86 + 0.13 * sin(4 * u * tau + 2)) * v * sin(u * tau) - 0.02,
                0.150 + 0.012 * (1 - v**6),
            )
        ),
        60,
        8,
        lambda u, v: blend("#6a2c10", "#a8581c", v),
        True,
    )
    return g, g2, g3, g4


def plate(s, at, yaw=0.0, food=None, clay=False, cutlery=True, k=1.0, parent=None):
    """at: a world point (z = the table top). About 3 studs across; k scales it."""
    e = empty("Plate", at, yaw, parent)
    e.scale = (0.62 * k,) * 3
    n = "Clay dish" if clay else "China plate"
    o = object_in(
        n,
        bpy.data.meshes[n]
        if n in bpy.data.meshes
        else _own(
            _dish(clay),
            n,
            stuff("Prop glaze", (3, 3, 3), 0.05 if not clay else 0.12, 0.16 if not clay else 0.45, 0.02, 1, 0.5),
        ),
    )
    put(o, e)
    if cutlery and not clay:
        put(
            object_in(
                "Cutlery",
                bpy.data.meshes["Cutlery"]
                if "Cutlery" in bpy.data.meshes
                else _own(_cutlery(), "Cutlery", stuff("Prop silver", (4, 4, 4), 0.06, 0.20, 0.02, 1, 0.6, 0, 0.85)),
            ),
            e,
        )
    if food == "chop":
        d = empty("Lamb chop", (0.12, 0, 0.0), 0.35, e)
        for g, nm, m in zip(
            _chop(),
            ("Chop meat", "Chop bone", "Chop herbs", "Chop juice"),
            (
                _meat(),
                stuff("Prop bone", (4, 4, 4), 0.14, 0.42, 0.15, 1, 0.4, 0, 0, 0.1),
                stuff("Prop herbs", (6, 6, 6), 0.2, 0.6, 0.1),
                stuff("Prop juice", (3, 3, 3), 0.2, 0.08, 0.03, 1, 0.6, 0.6),
            ),
        ):
            o = put(g.finish(nm, mat=m), d)
            o.location.z = 0.0
    return e


# ================================================================ the barrel in the hollow trunk
def _barrel(L=6.4, r=0.52):
    """A bronze barrel along Y, muzzle to -Y, its axis at z 0."""
    g = Mesh()
    A = [
        (-0.5, 0.02),
        (-0.46, 0.12),
        (-0.38, 0.17),
        (-0.30, 0.12),
        (-0.24, 0.10),
        (-0.18, 0.16),
        (-0.06, 1.0 * r),
        (0.0, 1.10 * r),
        (0.22, 1.10 * r),
        (0.24, 1.0 * r),
        (0.9, 0.98 * r),
        (0.92, 1.05 * r),
        (1.02, 1.05 * r),
        (1.04, 0.97 * r),
        (2.5, 0.90 * r),
        (2.52, 0.98 * r),
        (2.64, 0.98 * r),
        (2.66, 0.86 * r),
        (5.35, 0.70 * r),
        (5.37, 0.78 * r),
        (5.47, 0.78 * r),
        (5.49, 0.70 * r),
        (6.0, 0.80 * r),
        (6.22, 0.98 * r),
        (6.36, 0.98 * r),
        (6.40, 0.90 * r),
        (6.40, 0.46 * r),
    ]
    with g.at(T((0, L / 2, 0)) @ R("X", pi / 2)):
        g.turned(A, "#e2a848", 32)
        g.turned([(6.405, 0.46 * r), (5.9, 0.44 * r), (5.9, 0.02)], "#17120f", 24, True, False)
        g.tube((-1.02, 0, 2.95), (1.02, 0, 2.95), 0.19, "#d49a3c", 18)
        for h in (-1, 1):  # the two handles
            P = [
                V((h * 0.17, 0.80 * r + 0.0, 2.35)),
                V((h * 0.17, 0.86 * r + 0.26, 2.55)),
                V((h * 0.17, 0.86 * r + 0.30, 2.95)),
                V((h * 0.17, 0.80 * r, 3.25)),
            ]
            [g.tube(a, b + (b - a) * 0.1, 0.075, "#f0bc58", 10) for a, b in zip(P, P[1:])]
        for i in range(7):
            a = pi / 2 + (i - 3) * 0.12
            g.box(
                (cos(a) * 0.985 * r, sin(a) * 0.985 * r, 1.65), (0.035, 0.035, 0.32 - 0.05 * abs(i - 3)), "#fbd27c"
            )  # a wreath with an N
        for a, b in (((-0.10, 1.95), (-0.10, 2.25)), ((-0.10, 2.25), (0.10, 1.95)), ((0.10, 1.95), (0.10, 2.25))):
            g.beam((a[0], 0.945 * r, a[1]), (b[0], 0.945 * r, b[1]), 0.05, 0.05, "#fbd27c")
    return g


def _trunk(L=8.6, r=1.06):
    """Half a tree, hollowed out: bark outside, pale fresh wood inside, front end cut like the nose of a sledge."""
    g = Mesh()
    nose = lambda v: max(0.0, (0.20 - v) / 0.20)
    lift = lambda v: 1.05 * nose(v) ** 2.0
    wob = lambda a, v: 1 + 0.045 * sin(a * 5 + 3 * v) + 0.05 * n3(cos(a) * 1.4, v * 3, sin(a) * 1.4)

    def bark(u, v):
        a = pi + pi * u
        ridg = 0.075 * abs(sin(a * 11 + 2.2 * n3(v * 7, a * 1.5))) + 0.05 * n3(a * 7, v * 22, 3)
        q = r * wob(a, v) + ridg
        return V((cos(a) * q, -L / 2 + L * v, sin(a) * q * (1 - 0.35 * nose(v)) + r + lift(v)))

    def hollow(u, v):
        a = pi + pi * u
        q = r * wob(a, v) * 0.72 + 0.03 * n3(a * 5, v * 14, 9)
        return V((cos(a) * q, -L / 2 + 0.03 + (L - 0.06) * v, sin(a) * q * (1 - 0.3 * nose(v)) + r + lift(v)))

    surf(
        g,
        bark,
        66,
        60,
        lambda u, v: blend(
            blend("#5a3f2c", "#87674a", 0.5 + 0.9 * n3(u * 22, v * 14, 1)),
            "#6f7d42",
            1.6 * max(0, n3(u * 5, v * 5, 7) - 0.18) * 1.5,
        ),
        flip=False,
    )
    surf(g, hollow, 40, 50, lambda u, v: blend("#e0b478", "#b98548", 0.5 + 0.9 * n3(u * 30, v * 3, 4)), flip=True)
    for h in (0, 1):  # the sawn edges along the top and at the ends
        surf(
            g,
            lambda u, v: bark(h, v).lerp(hollow(h, v), u) + V((0, 0, 0.02)),
            3,
            60,
            lambda u, v: blend("#edc88e", "#cf9d5c", 0.5 + n3(v * 40, u * 3, 2)),
            flip=h == 1,
        )
        surf(
            g,
            lambda u, v: bark(u, h).lerp(hollow(u, h), v),
            40,
            4,
            lambda u, v: blend("#e9c388", "#b98548", 0.5 + 0.5 * sin(v * 22)),
            flip=h == 1,
        )
    for y, a, k in ((1.6, 0.35, 0.20), (-1.2, -0.5, 0.16), (2.9, -0.2, 0.13)):
        c = pi * 1.5 + a
        p = V((cos(c) * r, y, sin(c) * r + r))
        d = V((cos(c), 0, sin(c)))
        g.tube(p - d * 0.1, p + d * 0.20, k, "#5a3f2c", 10, k * 0.8)
        g.tube(p + d * 0.20, p + d * 0.215, k * 0.75, "#dfb77c", 10)
    return g


def _lash(g, y, r=1.06):
    """A rope round the barrel and the trunk."""
    P = [
        V(
            (
                sin(a) * (r + 0.13),
                y + 0.05 * sin(a * 3),
                r + cos(a) * (r + 0.13) if cos(a) < 0 else r + cos(a) * 0.30 + 0.16,
            )
        )
        for a in [i * tau / 24 for i in range(25)]
    ]
    for d in (-0.13, 0.0, 0.13):
        rope(g, [p + V((0, d, 0)) for p in P], 0.075, seg=3)


def sledge(s, at=(0, 0), yaw=0.0, flat=False, gd=None, snow=0):
    M = slope_frame(at[0], at[1], yaw, gd=gd) if not flat else T((*at[:2], at[2] if len(at) > 2 else 0)) @ R("Z", yaw)
    root = empty("Gun sledge")
    root.matrix_world = M
    g = lambda n, f, m: object_in(n, bpy.data.meshes[n] if n in bpy.data.meshes else _own(f(), n, m))
    put(g("Hollow trunk", _trunk, stuff("Prop bark", (3, 1.2, 3), 0.30, 0.86, 0.6)), root)
    put(g("Bronze barrel", _barrel, bronze()), root, (0, 0.1, 1.06))

    def ropes():
        q = Mesh()
        for y in (-2.2, 0.4, 2.6):
            _lash(q, y)
        for h in (-1, 1):
            rope(
                q,
                [(h * 0.92, 1.6, 1.42), (h * 1.28, -0.6, 1.30), (h * 1.18, -2.8, 1.40), (h * 0.80, -4.1, 1.95)],
                0.085,
            )
            q.ball((h * 0.80, -4.1, 1.95), (0.17, 0.17, 0.17), "#a98450", 10)
        for y in (1.2, 3.3):
            q.beam((-0.95, y, 1.30), (-0.45, y, 1.02), 0.28, 0.34, "#a8692f", 0.03)
            q.beam((0.95, y, 1.30), (0.45, y, 1.02), 0.28, 0.34, "#a8692f", 0.03)  # wedges
        return q

    put(g("Sledge ropes", ropes, hemp()), root)
    bpy.context.view_layer.update()
    return root


def _hauler(army, phase, hero=True, side=1, seed=0):
    """A man who leans into the rope: both hands at his shoulder, legs of the march."""
    r, l = ((-0.75, -0.98, 1.62), (0.35, -0.95, 1.30)) if side > 0 else ((-0.35, -0.95, 1.30), (0.75, -0.98, 1.62))
    arms = soldiers.arms_to(army, r, l, pole=lambda h, H: (h * 0.9, 0.3, -0.7))
    lean, twist, nod = (
        0.40 + 0.05 * sin(phase * tau * 2),
        0.05 * sin(phase * tau),
        -0.16 + 0.05 * sin(phase * tau * 2 + 1),
    )
    return soldiers.soldier(army, hero, phase, "march", stance=soldiers.Stance(arms, lean=lean, twist=twist, nod=nod))


def haul(s, at, yaw=0.0, n=12, army="French", speed=0.10, hero=True, start=1, stop=None, gd=None, gap=3.5, seed=2):
    """at: where the sledge is at frame 1. The men go ahead of it (to -Y of its yaw), n/2 on each rope."""
    gd = gd or ground
    d = V((sin(yaw), -cos(yaw), 0))
    w = V((cos(yaw), sin(yaw), 0))
    q = random.Random(seed)
    root = empty("Hauling party", (*at[:2], gd(*at[:2])))
    o0 = V(root.location)
    bpy.context.view_layer.update()
    inv = Matrix.Translation(-o0)
    sl = sledge(s, at, yaw, gd=gd)
    sl.parent = root
    sl.matrix_parent_inverse = inv
    men, hold = [], {-1: [], 1: []}
    bpy.context.view_layer.update()
    M = sl.matrix_world.copy()
    for i in range(n):
        h = 1 if i % 2 else -1
        j = i // 2
        p = (
            V((*at[:2], 0))
            + d * (7.8 + gap * j + (0.6 if h > 0 else 0) + q.uniform(-0.2, 0.2))
            + w * h * (1.75 + 0.10 * j)
        )
        men.append((p.x, p.y, gd(p.x, p.y), yaw, h, q.randrange(28)))
    for i, (x, y, z, a, h, _ph) in enumerate(men):
        hold[h].append(V((x, y, z + 3.62)) - w * h * 0.95 - d * 0.15)
    period = 28
    for h in (-1, 1):
        P = [m for m in men if m[4] == h]
        o = loop(
            f"Haulers {army} {h}",
            lambda p, h=h: _hauler(army, p / period, hero, -h),
            period,
            [(x - o0.x, y - o0.y, z - o0.z, a, ph) for x, y, z, a, _, ph in P],
        )
        o.parent = root
        g = Mesh()
        L = [M @ V((h * 0.80, -4.1, 1.95)), *hold[h]]
        L.append(L[-1] + d * 0.9 - V((0, 0, 0.5)))
        pts = []
        for a, b in zip(L, L[1:]):
            pts += [a, a.lerp(b, 0.5) - V((0, 0, 0.16))]
        pts.append(L[-1])
        pts.append(L[-1] + d * 0.2 - V((0, 0, 1.6)))
        rope(g, [p - o0 for p in pts], 0.085, seg=4)
        r = g.finish("Hauling rope", mat=hemp())
        r.parent = root
    stop = stop or s.n + 2
    dz = gd(*(V(at[:2]) + d.xy * 14)) - gd(*(V(at[:2]) + d.xy * 2))
    v = V((d.x, d.y, dz / 12)) * speed
    for f in range(1, s.n + 3):
        t = max(0, min(f, stop) - start)
        jerk = 0.10 * speed * 10 * sin(max(0, min(f, stop) - start) / period * tau * 2)
        key(root, f, location=o0 + v * (t + jerk * 0.6))
    linear(root)
    return SimpleNamespace(root=root, sledge=sl, men=men, yaw=yaw)


# ================================================================ the carriage taken apart
def _wheel():
    g = Mesh()
    RW = 1.75
    BL, IR = "#3e66b4", "#2a2c36"
    N = 48
    with g.at(R("Y", pi / 2)):
        g.turned(
            [(-0.15, RW - 0.30), (-0.15, RW - 0.05), (0.15, RW - 0.05), (0.15, RW - 0.30), (-0.15, RW - 0.30)],
            BL,
            N,
            False,
            False,
        )
        g.turned([(-0.17, RW - 0.05), (-0.17, RW + 0.04), (0.17, RW + 0.04), (0.17, RW - 0.05)], IR, N, False, False)
        g.turned(
            [
                (-0.42, 0.02),
                (-0.42, 0.20),
                (-0.34, 0.25),
                (-0.16, 0.36),
                (0.16, 0.36),
                (0.34, 0.25),
                (0.42, 0.20),
                (0.42, 0.02),
            ],
            BL,
            20,
        )
        g.turned([(-0.36, 0.275), (-0.26, 0.31)], IR, 20, False, False)
        g.turned([(0.26, 0.31), (0.36, 0.275)], IR, 20, False, False)
        g.turned([(-0.425, 0.02), (-0.425, 0.11)], INK, 14)
        g.turned([(0.425, 0.11), (0.425, 0.02)], INK, 14)
    for i in range(12):
        a = i * tau / 12
        d = V((0, cos(a), sin(a)))
        g.beam(d * 0.32, d * (RW - 0.24), 0.17, 0.22, BL, 0.03)
        g.tube(
            (-0.18, d.y * (RW - 0.17), d.z * (RW - 0.17)), (0.18, d.y * (RW - 0.17), d.z * (RW - 0.17)), 0.045, IR, 6
        )
    return g


def carriage_parts(s, at, yaw=0.0, snow=False, gd=None):
    gd = gd or ground
    z = at[2] if len(at) > 2 else gd(*at[:2])
    root = empty("Carriage in pieces", (at[0], at[1], z), yaw)
    BL, IR = "#3e66b4", "#2a2c36"
    F = lambda x, y: (lambda p: gd(p.x, p.y) - z)(
        V((at[0], at[1])) + V((x * cos(yaw) - y * sin(yaw), x * sin(yaw) + y * cos(yaw)))
    )
    me = lambda: (
        bpy.data.meshes["Gun wheel"] if "Gun wheel" in bpy.data.meshes else _own(_wheel(), "Gun wheel", timber())
    )

    def cheek(g):  # one side of the carriage with its iron
        P = [
            (-3.4, 0.10),
            (-3.1, 0.62),
            (-0.6, 0.95),
            (1.3, 1.45),
            (2.6, 1.40),
            (3.0, 0.95),
            (2.6, 0.45),
            (0.2, 0.18),
            (-2.8, -0.12),
            (-3.3, -0.12),
        ]
        n = len(P)
        a = g.verts([(-0.16, y, z_) for y, z_ in P])
        b = g.verts([(0.16, y, z_) for y, z_ in P])
        g.face(range(n), BL, a)
        g.face(range(n)[::-1], tint(BL, 0.9), b)
        for i in range(n):
            g.face([a + i, b + i, b + (i + 1) % n, a + (i + 1) % n], tint(BL, 0.85 + 0.2 * (i % 2)))
        for y in (-2.4, -0.2, 1.9):
            g.box((0, y, 0.66 + 0.10 * y), (0.37, 0.24, 1.10), IR, 0.02)
        g.tube((-0.20, 2.2, 1.44), (0.20, 2.2, 1.44), 0.24, IR, 16)

    for i, (x, y, yw, tilt) in enumerate(((0.3, 0.2, 0.12, 1.50), (0.7, 0.7, -0.20, 1.42))):
        g = Mesh()
        cheek(g)
        o = put(g.finish("Carriage cheek", mat=timber()), root, (x, y, F(x, y) + 0.20 + 0.36 * i))
        o.rotation_euler = (0.03, tilt, yw)
    o = put(object_in("Gun wheel", me()), root)
    o.matrix_local = T((3.3, -0.6, F(3.3, -0.6))) @ R("Z", 0.25) @ R("Y", -0.42) @ T((0, 0, 1.76))
    o = put(object_in("Gun wheel", me()), root)
    o.matrix_local = T((4.2, -0.4, F(4.2, -0.4))) @ R("Z", 0.12) @ R("Y", -0.36) @ T((0, 0, 1.76))
    g = Mesh()
    g.beam((-3.5, -1.5, 0.28), (0.9, -2.2, 0.28), 0.42, 0.42, BL, 0.04)
    g.tube((-3.9, -1.44, 0.28), (-3.4, -1.52, 0.28), 0.14, IR, 12)
    g.tube((0.8, -2.18, 0.28), (1.3, -2.26, 0.28), 0.14, IR, 12)  # axle
    g.beam((-3.4, 1.6, 0.22), (-0.8, 3.3, 0.22), 0.16, 0.16, "#8a5228", 0.02)
    g.tube((-3.55, 1.5, 0.24), (-3.0, 1.86, 0.24), 0.30, "#efe6d2", 12)  # rammer
    with g.at(T((-1.9, 0.6, F(-1.9, 0.6)))):
        g.turned([(0, 0.02), (0, 0.42), (0.85, 0.50), (0.85, 0.44), (0.12, 0.38), (0.12, 0.02)], "#8a5a34", 18, False)
        for z_ in (0.10, 0.62):
            g.turned([(z_, 0.44 + 0.095 * z_), (z_ + 0.09, 0.455 + 0.095 * z_)], IR, 18, False, False)
        P = [V((-0.48 * cos(pi * i / 8), 0, 0.85 + 0.5 * sin(pi * i / 8))) for i in range(9)]
        [g.tube(a, b, 0.035, IR, 6) for a, b in zip(P, P[1:])]
    put(g.finish("Carriage bits", mat=timber()), root)
    g = Mesh()
    P = [(1.6 + 0.5 * cos(i * 0.9), -1.0 + 0.6 * sin(i * 0.7) - 0.05 * i, 0.10 + 0.03 * (i % 2)) for i in range(16)]
    [g.beam(a, V(a).lerp(V(b), 1.15), 0.13, 0.07, IR, 0.02) for a, b in zip(P, P[1:])]
    put(g.finish("Chain", mat=bronze()), root)
    g = Mesh()
    for k in range(3):
        rope(
            g,
            [
                (
                    (0.62 + 0.03 * k) * cos(i * tau / 16) - 2.9,
                    (0.62 + 0.03 * k) * sin(i * tau / 16) - 0.4,
                    0.12 + 0.13 * k,
                )
                for i in range(17)
            ],
            0.085,
            seg=2,
        )
    put(g.finish("Coil of rope", mat=hemp()), root)
    return root


# ================================================================ breakfast
def _loaf(i):
    g = Mesh()
    L, w = (0.62, 0.62) if i % 2 == 0 else (0.95, 0.42)

    def P(u, v):
        a, b = u * tau, pi * (v - 0.5)
        r = cos(b) ** 0.62 if abs(v - 0.5) < 0.4999 else 0
        x, y = L * r * cos(a), w * r * sin(a)
        z = 0.36 * math.copysign(abs(sin(b)) ** 0.8, sin(b)) * (1.0 if b > 0 else 0.42) + 0.15
        q = 1 + 0.07 * n3(x * 2 + i * 3, y * 2, z * 2)
        s_ = 0.0
        if b > 0.3:
            s_ = (
                max(0, 1 - abs(((x * (1.0 if i % 2 else 0.7) + y * (0.5 if i % 2 else 0.7)) / 0.36) % 1 - 0.5) / 0.15)
                if i % 2
                else max(0, 1 - min(abs(x), abs(y)) / 0.06)
            )
        return V((x * q, y * q, z * q - 0.055 * s_))

    def c(u, v):
        p = P(u, v)
        b = pi * (v - 0.5)
        t = blend("#a8602a", "#d9953f", 0.5 + 0.9 * n3(p.x * 3, p.y * 3, i))
        t = blend(t, "#e8c078", 0.7 * (b < -0.2))
        sc = (
            max(0, 1 - abs(((p.x + p.y * 0.5) / 0.36) % 1 - 0.5) / 0.15)
            if i % 2
            else max(0, 1 - min(abs(p.x), abs(p.y)) / 0.07)
        )
        t = blend(t, "#f3dcaa", sc * (b > 0.3))
        return blend(t, "#fff4dc", 0.55 * max(0, n3(p.x * 5, p.y * 5, 9 + i)) * (b > 0.4))

    surf(g, P, 56, 30, c, True)
    return g


def _torn():
    g = Mesh()
    surf(
        g,
        lambda u, v: V(
            (0.34 * v * cos(u * tau), 0.26 * v * sin(u * tau), 0.13 + 0.07 * n3(u * 6, v * 3) * (v < 0.9) - 0.12 * v**5)
        ),
        26,
        8,
        lambda u, v: blend("#fbeccb", "#d9953f", (v - 0.75) * 4 + 0.4 * n3(u * 9, v * 5)),
        True,
    )
    surf(
        g,
        lambda u, v: V((0.34 * cos(u * tau) * (1 - 0.2 * v), 0.26 * sin(u * tau) * (1 - 0.2 * v), 0.02 - 0.02 * v)),
        26,
        2,
        "#b0682e",
        True,
        flip=True,
    )
    return g


def _bowl(what):
    g = Mesh()
    q = random.Random(len(what))
    C = "#a46444" if what != "figs" else "#2a211e"
    g.turned(
        [
            (0, 0.02),
            (0, 0.24),
            (0.05, 0.28),
            (0.14, 0.46),
            (0.34, 0.60),
            (0.37, 0.60),
            (0.36, 0.56),
            (0.18, 0.42),
            (0.12, 0.25),
            (0.11, 0.02),
        ],
        C,
        30,
    )
    g.turned([(0.27, 0.560), (0.31, 0.590)], "#1c1614" if what != "figs" else "#b27050", 30, True, False)
    if what in ("olives", "black"):
        for i in range(60):
            a = i * 2.4
            r = 0.43 * sqrt((i % 30) / 30)
            z = 0.25 + (0.075 if i < 30 else 0.145)
            with g.at(T((r * cos(a), r * sin(a), z)) @ R("Z", q.uniform(0, 6)) @ R("X", q.uniform(-0.4, 0.4))):
                c_ = q.choice(
                    ("#6b7034", "#7f8444", "#585c2a", "#8d8a4c", "#6a5f3c")
                    if what == "olives"
                    else ("#33232a", "#432e33", "#261c20", "#553a3c")
                )
                g.ball((0, 0, 0), (0.050, 0.080, 0.050), c_, 11)
                g.ball((0, -0.079, 0), (0.013, 0.006, 0.013), "#3a2c1c", 6)
    elif what == "figs":
        for i in range(13):
            a = i * 2.4
            r = 0.36 * sqrt((i % 8) / 8)
            z = 0.30 + (0.18 if i > 7 else 0)
            g.ball((r * cos(a), r * sin(a), z), (0.13, 0.13, 0.13), q.choice(("#5b2f58", "#6d3a5c", "#472848")), 12)
            g.tube(
                (r * cos(a), r * sin(a), z + 0.10), (r * cos(a) * 1.04, r * sin(a), z + 0.20), 0.035, "#7c8a4c", 7, 0.02
            )
    else:  # barley porridge
        surf(
            g,
            lambda u, v: V(
                (
                    0.50 * v * cos(u * tau),
                    0.50 * v * sin(u * tau),
                    0.27 + 0.03 * n3(v * 5 * cos(u * tau), v * 5 * sin(u * tau)),
                )
            ),
            30,
            8,
            lambda u, v: blend("#d9bd86", "#f0dcae", 0.5 + n3(u * 20, v * 9)),
            True,
        )
        g.tube((0.1, 0.1, 0.28), (0.52, 0.46, 0.66), 0.04, "#8a5a34", 8)
    return g


def _cheese():
    g = Mesh()
    a0 = 0.85
    n = 40
    q = lambda a, r, z: V((r * cos(a), r * sin(a), z))
    H = 0.42
    R0 = 0.78
    surf(
        g,
        lambda u, v: q(a0 + (tau - a0) * u, R0 * (1 + 0.03 * sin(pi * v)), H * v),
        n,
        6,
        lambda u, v: blend("#c99a4c", "#e2ba68", 0.5 + n3(u * 30, v * 4)),
    )
    surf(
        g,
        lambda u, v: q(a0 + (tau - a0) * u, R0 * v, H + 0.01 * n3(u * 9, v * 5)),
        n,
        5,
        lambda u, v: blend("#e2ba68", "#c99a4c", 0.5 + n3(u * 20, v * 6)),
    )
    for a, fl in ((a0, True), (0.0, False)):
        surf(
            g,
            lambda u, v: q(a, R0 * u, H * v),
            8,
            5,
            lambda u, v: "#fff1c4" if 0.12 < v < 0.9 and u < 0.94 else "#e2ba68",
            flip=not fl,
        )
    with g.at(T((0.98, 0.34, 0)) @ R("Z", 0.7)):
        surf(g, lambda u, v: V((0.62 * u, (0.16 * u) * (2 * v - 1), H)), 6, 4, "#e2ba68")
        for h in (-1, 1):
            surf(g, lambda u, v, h=h: V((0.62 * u, h * 0.16 * u, H * v)), 6, 4, lambda u, v: "#fff1c4", flip=h > 0)
        surf(g, lambda u, v: V((0.62, 0.16 * (2 * u - 1), H * v)), 4, 4, "#c99a4c", flip=False)
    g.box((0.15, 0, -0.045), (2.5, 1.9, 0.09), "#8a5a34", 0.03)
    return g


def _cup():
    g = Mesh()
    g.turned(
        [
            (0, 0.02),
            (0, 0.17),
            (0.05, 0.19),
            (0.08, 0.13),
            (0.14, 0.20),
            (0.34, 0.28),
            (0.56, 0.27),
            (0.60, 0.29),
            (0.60, 0.25),
            (0.34, 0.24),
            (0.18, 0.02),
        ],
        "#b27050",
        26,
    )
    g.turned([(0.40, 0.283), (0.46, 0.281)], "#1c1614", 26, True, False)
    g.turned([(0.50, 0.255), (0.50, 0.02)], "#4a1626", 22, False, False)
    P = [V((0.27 + 0.19 * sin(pi * i / 7), 0, 0.20 + 0.32 * i / 7)) for i in range(8)]
    for a, b in zip(P, P[1:]):
        g.tube(a, b, 0.038, "#a46444", 8)
    return g


def _jug():
    g = Mesh()
    g.turned(
        [
            (0, 0.02),
            (0, 0.30),
            (0.06, 0.32),
            (0.12, 0.27),
            (0.45, 0.52),
            (0.85, 0.60),
            (1.20, 0.46),
            (1.42, 0.22),
            (1.75, 0.20),
            (1.95, 0.32),
            (2.0, 0.33),
            (1.98, 0.26),
            (1.7, 0.15),
        ],
        "#b27050",
        32,
    )
    for z0, r0, z1, r1 in ((0.30, 0.415, 0.36, 0.460), (1.02, 0.555, 1.18, 0.475), (1.96, 0.335, 2.01, 0.335)):
        g.turned([(z0, r0), (z1, r1)], "#1c1614", 32, True, False)
    for i in range(20):
        a = i * tau / 20
        if i % 2:
            g.box((0.605 * cos(a), 0.605 * sin(a), 0.80), (0.05, 0.10, 0.16), "#1c1614")
    for h in (-1, 1):
        P = [V((h * (0.20 + 0.40 * sin(pi * i / 8) + 0.26 * i / 8), 0, 1.80 - 0.68 * i / 8)) for i in range(9)]
        [g.tube(a, b, 0.055, "#a46444", 8) for a, b in zip(P, P[1:])]
    return g


def _pot():
    g = Mesh()
    g.turned(
        [
            (0, 0.02),
            (0, 0.34),
            (0.10, 0.56),
            (0.40, 0.72),
            (0.66, 0.66),
            (0.78, 0.56),
            (0.86, 0.60),
            (0.86, 0.54),
            (0.70, 0.50),
            (0.60, 0.02),
        ],
        "#3a2b26",
        30,
    )
    surf(
        g,
        lambda u, v: V((0.52 * v * cos(u * tau), 0.52 * v * sin(u * tau), 0.72 + 0.02 * n3(u * 8, v * 6))),
        24,
        6,
        lambda u, v: blend("#3a1a14", "#6a2c1c", 0.5 + n3(u * 14, v * 7)),
        True,
    )
    g.tube((0.1, 0, 0.7), (0.75, 0.2, 1.35), 0.05, "#8a5a34", 8)
    return g


def breakfast(s, at=(-8.0, 134.0), yaw=0.0, n=9, steam=True, chop=None, gd=None, benches=True, seed=5, bare=0):
    """n places on each side, 3.4 studs a man. The table runs along X at yaw 0. chop: number of the place that has the good plate (default: the middle, on the -Y side)."""
    gd = gd or ground
    z = at[2] if len(at) > 2 else max(gd(at[0] + d * cos(yaw), at[1] + d * sin(yaw)) for d in (-n * 1.7, 0, n * 1.7))
    root = empty("Breakfast table", (at[0], at[1], z), yaw)
    L = n * 3.4 + 1.2
    D = 1.75
    H = 2.42
    q = random.Random(seed)
    g = Mesh()
    for i in range(5):
        y = -D + 2 * D * (i + 0.5) / 5
        for j in range(3):
            g.box(
                (-L / 2 + L * (j + 0.5) / 3, y, H - 0.13),
                (L / 3 - 0.03, 2 * D / 5 - 0.03, 0.26),
                tint("#93704e", q.uniform(0.78, 1.10)),
                0.03,
            )
    for i in range(max(2, int(n / 2))):
        x = -L / 2 + 1.6 + (L - 3.2) * i / max(1, int(n / 2) - 1)
        for h in (-1, 1):
            g.beam((x - 0.75, h * 1.35, 0), (x, h * 0.95, H - 0.4), 0.26, 0.24, "#7a4a2a", 0.03)
            g.beam((x + 0.75, h * 1.35, 0), (x, h * 0.95, H - 0.4), 0.26, 0.24, "#6b4024", 0.03)
        g.beam((x, -1.6, H - 0.36), (x, 1.6, H - 0.36), 0.30, 0.26, "#7a4a2a", 0.03)
        g.beam((x, -1.1, 0.9), (x, 1.1, 0.9), 0.16, 0.16, "#6b4024", 0.02)
    seats = []
    for h in (-1, 1):
        y = h * (D + 1.35)
        if benches:
            g.box((0, y, 1.14), (L, 1.10, 0.24), tint("#8a5630", 1.0 + 0.06 * h), 0.04)
            [
                g.box((x, y, 0.52), (0.30, 0.95, 1.04), "#6b4024", 0.03)
                for x in [-L / 2 + 1.0 + (L - 2.0) * i / 3 for i in range(4)]
            ]
        for i in range(n):
            x = -L / 2 + 0.6 + 3.4 * (i + 0.5)
            seats.append((x, y, h))
    put(g.finish("Table and benches", mat=timber()), root)
    made = {}

    def lay(kind, make, mat, x, y, a=0.0, k=1.0):
        made.setdefault(kind, (make, mat, []))[2].append((x, y, H, a, k))

    choice = chop if chop is not None else n // 2
    for j, (x, y, h) in enumerate(seats):
        i = j % n
        e = h * (D - 0.62)
        good = h < 0 and i == choice
        if bare and h > 0 and i == choice:
            continue
        if not good:
            lay(
                "Bowl of barley" if (i + (h > 0)) % 3 else "Clay plate",
                lambda m=(i + (h > 0)) % 3: _bowl("barley") if m else _dish(True),
                clay(),
                x + q.uniform(-0.15, 0.15),
                e,
                q.uniform(0, 6),
                0.92 if (i + (h > 0)) % 3 else 0.42,
            )
        lay(
            "Clay cup",
            _cup,
            clay(),
            x + 0.95 + q.uniform(-0.1, 0.1),
            h * (D - 0.55) - h * q.uniform(0.0, 0.35),
            q.uniform(0, 6),
            1.0,
        )
        lay(
            "Torn bread",
            _torn,
            crust(),
            x - 0.85 + q.uniform(-0.1, 0.1),
            h * (D - 0.5) - h * q.uniform(0, 0.3),
            q.uniform(0, 6),
            q.uniform(0.9, 1.2),
        )
    row = [
        ("Round loaf", lambda: _loaf(0), crust(), 1.25),
        ("Bowl of olives", lambda: _bowl("olives"), clay(), 1.1),
        ("Long loaf", lambda: _loaf(1), crust(), 1.25),
        ("Cheese", _cheese, crust(), 0.92),
        ("Jug", _jug, clay(), 1.0),
        ("Black olives", lambda: _bowl("black"), clay(), 1.1),
        ("Bowl of figs", lambda: _bowl("figs"), clay(), 1.15),
        ("Soup pot", _pot, clay(), 0.95),
        ("Round loaf", lambda: _loaf(0), crust(), 1.1),
        ("Long loaf", lambda: _loaf(1), crust(), 1.35),
    ]
    m = int(L / 1.45)
    steamy = []
    for i in range(m):
        nm, mk, mt, k = row[(i * 3 + i // 10) % 10]
        x, y, a = (
            -L / 2 + 0.9 + (L - 1.8) * i / (m - 1),
            0.34 * (1 if i % 2 else -1) + q.uniform(-0.12, 0.12),
            q.uniform(-0.5, 0.5),
        )
        if bare and abs(x - (-L / 2 + 0.6 + 3.4 * (choice + 0.5))) < bare:
            continue
        lay(nm, mk, mt, x, y, a if nm != "Cheese" else a * 0.4, k * q.uniform(0.94, 1.06))
        cxx = -L / 2 + 0.6 + 3.4 * (choice + 0.5)
        if abs(x - cxx) < 1.75:
            made[nm][2].pop()
            y = 0.62 if nm != "Jug" else 0.8
            made[nm][2].append(
                (x + (0.25 if x > cxx else -0.25), y, H, a if nm != "Cheese" else a * 0.4, k * 0.95)
            )  # room for the good plate
        if nm == "Soup pot":
            steamy.append((x, y, H + 0.95))
    for nm, (mk, mt, P) in made.items():
        o = many(nm, bpy.data.meshes[nm] if nm in bpy.data.meshes else _own(mk(), nm, mt), P)
        o.parent = root
    M = Matrix.LocRotScale(root.location, Euler((0, 0, yaw)), None)
    cx = -L / 2 + 0.6 + 3.4 * (choice + 0.5)
    pl = plate(s, (cx, -(D - 0.80), H), 0.0, "chop", clay=True, k=1.0, parent=root)
    if steam:
        S = (
            [M @ V(p) for p in steamy]
            + [
                M @ V((x + q.uniform(-0.1, 0.1), h * (D - 0.62), H + 0.5))
                for j, (x, y, h) in enumerate(seats)
                if j % 3 == 0
            ]
            + [M @ V((cx, -(D - 0.80), H + 0.4))]
        )
        s.dust(
            lambda f: [tuple(p) for i, p in enumerate(S) if (f + 5 * i) % 9 == 0],
            0.34,
            -30,
            s.n,
            rise=0.030,
            drift=(0.006, 0.002),
            color=(1.0, 1.0, 1.02),
            n=1,
            seed=7,
            density=0.20,
            grow=2.8,
            life=40,
        )
    return SimpleNamespace(
        root=root,
        seats=[(*(M @ V((x, y, 0))).xy, z, yaw + (pi if h < 0 else 0)) for x, y, h in seats],
        chop=M @ V((cx, -(D - 0.80), H + 0.3)),
        length=L,
        top=z + H,
        plate=pl,
    )


# ================================================================ the Spartan camp
def _greek_tent(seed=0):
    """A ridge tent of red cloth with a cream band, sagging a little, one flap open. 12 long, 10 wide, front to -Y."""
    g = Mesh()
    L, W, H = 6.2, 4.7, 6.6
    ro = lambda v: H - 0.55 * sin(pi * v) - 0.2 * sin(pi * 3 * v) * 0.4
    for h in (-1, 1):

        def P(u, v):
            return V(
                (
                    h * (0.12 + (W - 0.12) * u + 0.35 * sin(pi * v * 3) ** 2 * u * (1 - u)),
                    -L + 2 * L * v,
                    ro(v) * (1 - u) ** 1.10 + 0.55 * u * (1 - u) * -1.3 + 0.10 * sin(v * 24 + u * 4) * u,
                )
            )

        for fl in (False, True):
            surf(
                g,
                lambda u, v: P(u, v) - V((0, 0, 0.06 if fl else 0)),
                12,
                34,
                lambda u, v: (
                    "#ead9b4"
                    if 0.80 < u < 0.90 or v < 0.03 or v > 0.97
                    else blend("#a81f24", "#8a171d", 0.5 + 0.8 * n3(u * 4, v * 9, seed))
                ),
                flip=(h > 0) == fl,
            )
        for e, y in ((-1, -L + 0.12), (1, L - 0.12)):  # ends: closed behind, a flap in front
            for fl in (0, 1):
                surf(
                    g,
                    lambda u, v: V(
                        (
                            h * (W - 0.35) * u * (1 - v) * (1.0) + (h * 1.5 * (1 - v) * (1 - u) if e < 0 else 0),
                            y + (0.5 * sin(u * 9) * 0.12) + (-0.9 * (1 - u) * (1 - v) if e < 0 else 0),
                            (H - 0.7) * v,
                        )
                    ),
                    8,
                    8,
                    "#96191f",
                    flip=fl == 1,
                )
    for y in (-L - 0.1, L + 0.1):
        g.tube((0, y, -0.4), (0, y, H + 0.9), 0.16, "#7a4a2a", 8, 0.12)
        g.ball((0, y, H + 1.0), (0.22, 0.22, 0.30), BRASS, 10)
    for h in (-1, 1):
        for i in range(5):
            y = -L + 2 * L * i / 4
            g.beam((h * W, y, 0.25), (h * (W + 1.7), y * 1.06, 0.05), 0.07, 0.07, "#c9a66b")
            g.beam((h * (W + 1.7), y * 1.06, -0.2), (h * (W + 1.9), y * 1.06, 0.55), 0.14, 0.14, "#6b4024")
    return g


def _stack(seed=0):
    """Spears leaning together, round shields with a red Lambda against them."""
    g = Mesh()
    for i in range(7):
        a = i * tau / 7
        g.tube((1.5 * cos(a), 1.5 * sin(a), 0), (-0.35 * cos(a), -0.35 * sin(a), 9.0), 0.07, "#8a5a34", 6)
        d = V((-1.85 * cos(a), -1.85 * sin(a), 9)).normalized()
        p = V((-0.35 * cos(a), -0.35 * sin(a), 9.0))
        g.tube(p, p + d * 0.9, 0.13, "#dfe6f0", 6, 0.01)
    for i in range(4):
        a = i * tau / 4 + 0.5
        with g.at(R("Z", a) @ T((0, -1.95, 1.35)) @ R("X", -0.24)):
            with g.at(R("X", pi / 2)):
                g.turned(
                    [(0.0, 1.36), (0.08, 1.40), (0.14, 1.34), (0.16, 1.16), (0.36, 0.60), (0.42, 0.02)], "#d9a03a", 30
                )
                g.turned([(0.0, 1.38), (-0.05, 0.02)], "#6b4024", 20)
            for h in (-1, 1):
                g.beam((h * 0.62, -0.30, -0.62), (0, -0.42, 0.66), 0.24, 0.10, "#a81f24")
    return g


def camp(s, tents=22, fires=5, seed=2, clear=(), light=1.0):
    """Tents in two bows round the open place where the table stands, fires, stacked arms, baggage."""
    q = random.Random(seed)
    cx, cy = CAMP[:2]
    P = []
    free = lambda x, y, m=8: (
        coast(x, y) < -m
        and abs(ground(x + 4, y) - ground(x - 4, y)) < 3.0
        and abs(ground(x, y + 4) - ground(x, y - 4)) < 3.0
        and G.line_dist(np.array([x]), np.array([y]), PATH)[0][0] > 9
        and not any(a < x < b and c < y < d for a, b, c, d in clear)
    )
    for ring, n in ((36, 9), (54, 13), (74, 17)):
        for i in range(n):
            a = -0.5 + (pi + 1.0) * i / (n - 1) + (0.1 if ring == 54 else 0)
            x, y = cx + ring * cos(a) * 1.06, cy + 2 + ring * sin(a) * 0.86
            if len(P) < tents and free(x, y):
                P.append(
                    (x, y, ground(x, y), atan2(x - cx, -(y - cy)) + pi + q.uniform(-0.14, 0.14), q.uniform(0.92, 1.08))
                )
    for k in range(3):
        many(
            f"Red tents {k}",
            bpy.data.meshes[f"Greek tent {k}"]
            if f"Greek tent {k}" in bpy.data.meshes
            else _own(_greek_tent(k), f"Greek tent {k}", stuff("Tent cloth", (5, 5, 5), 0.16, 0.92, 0.3)),
            P[k::3],
        )
    A = [(x, y) for x, y in ((-27, 132), (14, 129), (-30, 152), (18, 150), (-12, 171), (6, 168)) if free(x, y, 5)]
    many(
        "Stacked arms",
        _own(_stack(), "Stacked arms", bronze()),
        [(x, y, ground(x, y), q.uniform(0, 6), 1.0) for x, y in A],
    )
    F = [(x, y) for x, y in ((-20, 143), (9, 141), (-8, 156), (-24, 162), (12, 160)) if free(x, y, 5)][:fires]
    campfires(s, F, light)
    return P


def _hearth():
    g = Mesh()
    q = random.Random(3)
    for i in range(6):
        a = i * tau / 6 + 0.2
        g.tube((1.15 * cos(a), 1.15 * sin(a), 0.15), (-0.2 * cos(a), -0.2 * sin(a), 0.75), 0.16, "#3a2820", 8, 0.13)
        g.tube((1.15 * cos(a), 1.15 * sin(a), 0.15), (1.25 * cos(a), 1.25 * sin(a), 0.10), 0.165, "#c99a62", 8)
    for i in range(9):
        a = i * tau / 9
        g.ball((1.55 * cos(a), 1.55 * sin(a), 0.10), (0.36, 0.30, 0.26), q.choice(("#8c7f6c", "#a0917a", "#766a5a")), 7)
    g.ball((0, 0, 0.05), (1.1, 1.1, 0.14), "#1c1412", 10)
    return g


def campfires(s, places, light=1.0, size=1.0):
    many(
        "Hearths",
        bpy.data.meshes["Hearth"] if "Hearth" in bpy.data.meshes else _own(_hearth(), "Hearth", timber()),
        [(x, y, ground(x, y), x, size) for x, y in places],
    )
    fire.fire(s, [(x, y, ground(x, y) + 0.35, 1.5 * size, 3.4 * size) for x, y in places], wind=(0.12, 0))
    q = random.Random(4)
    for x, y in places:
        d = bpy.data.lights.new("Camp fire", "POINT")
        d.color, d.shadow_soft_size, d.use_shadow = (1, 0.42, 0.12), 0.8, len(places) < 4
        o = object_in("Camp fire", d)
        o.location = (x, y, ground(x, y) + 2.4)
        for f in range(1, s.n + 4, 3):
            key(d, f, energy=2600 * light * size * q.uniform(0.8, 1.15))
    s.dust(
        lambda f: [
            (x + 0.2 * sin(f), y, ground(x, y) + 4.0) for i, (x, y) in enumerate(places) if (f + 4 * i) % 8 == 0
        ],
        0.9,
        -30,
        s.n,
        rise=0.10,
        drift=(0.03, 0.01),
        color=(0.55, 0.55, 0.60),
        density=0.20,
        grow=3.2,
        life=46,
    )
