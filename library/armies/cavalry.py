"""Horses, French cuirassiers and the Old Guard.

    s.troops("Guard", 200, ...)                      the Old Guard on foot, like any other army
    ride(s, napoleon, passenger=kid, at=(0, 5), mode="gallop")      Napoleon on his grey horse, somebody behind him
    squadron([(x, y, z, yaw), ...], "trooper", "gallop")            riders at given places
    trooper(hero=True, phase=0.3, mode="gallop").finish("Rider")    one mesh of one moment, to place yourself

For a crowd in which everyone goes his own way use library/armies/herd.py with the army "Cuirassier".
Everybody faces -Y with the origin on the ground under the middle of the body. LOOP: frames of one stride,
TRAVEL: studs moved in it, so ground speed = TRAVEL / LOOP."""

from math import atan2, cos, pi, radians, sin, sqrt, tau

import bpy
from mathutils import Matrix
from mathutils import Vector as V

from engine.anim import R, T, fcurves, object_in
from engine.colour import rgb
from engine.mesh import Mesh as Mesh_
from engine.mesh import material
from library.armies import soldiers
from library.armies.crowd import pose_graph
from library.armies.palette import GOLD, INK, SKINS
from library.armies.soldiers import WHITE, WOOD, body_part, cockade, part_between, read_body

# Frames in one loop at 24 fps, and studs travelled in it. Move the carrier by exactly TRAVEL per LOOP.
LOOP = {"gallop": 16, "walk": 24, "stand": 48, "march": 20, "charge": 14}
TRAVEL = {"gallop": 17.0, "walk": 7.0, "stand": 0.0, "march": 3.16, "charge": 4.26}

NAVY, NAVY_D, BLUE, RED, RED_D = "#16296e", "#0f1c4c", "#1d4fbd", "#e3202f", "#a5172c"
BRASS, BRASS_D, HONEY = "#f0a01c", "#b06a1c", "#ffcb52"
LEATHER, LEATHER_D = "#6b3220", "#3c1d1a"
FUR, FUR_L = "#1d1a26", "#35303f"
BLADE = "#dbe6f2"
CRIMSON, CRIMSON_D = "#c5142f", "#7f0f25"
#            body       under      points     mane       muzzle     hoof       markings
COATS = {
    "bay": ("#a5552a", "#7c3a1f", "#2d1c20", "#241820", "#40262a", "#2b2430", ("blaze", "hind")),
    "dark": ("#693b27", "#4a2720", "#271a20", "#1d151d", "#34222a", "#2b2430", ("star",)),
    "black": ("#393648", "#272432", "#1e1b28", "#161420", "#2a2632", "#3a3440", ("blaze", "all")),
    "chestnut": ("#c36c2f", "#96481f", "#7d3a1e", "#e3a259", "#6b3a2e", "#4a3436", ("blaze", "hind")),
    "grey": ("#dfe2ea", "#9da3b6", "#4a4c5e", "#5b5f74", "#6c6a7c", "#2f2b38", ()),
}
COAT_NAMES = ("bay", "dark", "black", "chestnut")


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    t = min(1, max(0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def shiny():
    """The regimental paint with a polished finish, for steel and brass."""
    if m := bpy.data.materials.get("Regimental steel"):
        return m
    m = material().copy()
    m.name = "Regimental steel"
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Metallic"].default_value = 0.5
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Specular IOR Level"].default_value = 0.6
    return m


class Mesh(Mesh_):
    """geom.Mesh plus chamfered lofts, colour per vertex, a polished second material and soft bevels."""

    def __init__(self, hero=False):
        super().__init__()
        self.hero = hero
        self.polish = set()
        self.shine = False

    def face(self, *a, **k):
        if self.shine:
            self.polish.add(len(self.f))
        super().face(*a, **k)

    def hull(self, rings, c, smooth=None, caps=True, over=None):
        """Loft closed rings. c is a colour or c(k, i, point). over = {ring index in the section: colour} per face strip."""
        smooth = self.hero if smooth is None else smooth
        n = len(rings[0])
        start = self.verts(p for r in rings for p in r)
        cols = [[rgb(c(k, i, V(p)) if callable(c) else c) for i, p in enumerate(r)] for k, r in enumerate(rings)]

        def put(ids, tint=None):
            self.face(ids, "#ffffff", start, smooth=smooth)
            self.col[-len(ids) :] = [(*(rgb(tint) if tint else cols[q // n][q % n]), 1.0) for q in ids]

        for k in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                put([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i], over(k, i) if over else None)
        if caps:
            put(list(range(n - 1, -1, -1)))
            m = len(rings) - 1
            put(list(range(m * n, m * n + n)))

    def bar(self, a, b, s0, s1, c, r=0.1, seg=None, soft=True, **kw):
        """Tapered chamfered block from a to b in the YZ plane family. s = (half width in X, half depth). Rounded ends in hero."""
        a, b = V(a), V(b)
        d = b - a
        L = d.length
        d.normalize()
        u = d.cross(V((1, 0, 0))).normalized()
        x = u.cross(d).normalized()  # right-handed with u and d, close to +X
        seg = (3 if self.hero else 0) if seg is None else seg
        st = [(0, *s0, 0), (L, *s1, 0)]
        if self.hero and soft and r:
            e = min(r, L * 0.3)
            st = []
            for q in range(3):
                t = q / 2 * pi / 2
                st.append((e * (1 - cos(t)), 0, 0, e * (1 - sin(t))))
            st = [(p, *[s0[z] + (s1[z] - s0[z]) * p / L for z in (0, 1)], k) for p, _, _, k in st] + [
                (L - p, *[s0[z] + (s1[z] - s0[z]) * (1 - p / L) for z in (0, 1)], k) for p, _, _, k in reversed(st)
            ]
        rings = [[a + d * p + x * i + u * j for i, j in outline(w - k, h - k, h - k, r, r, seg)] for p, w, h, k in st]
        self.hull(rings, c, **kw)

    def lock(self, pts, ws, ds, c, up=(0, 0, 1), seg=0, smooth=False, r=0.45):
        """A bent, tapering strand through pts. ws, ds: half width across and half depth along up at each point."""
        pts = [V(p) for p in pts]
        rings, m = [], len(pts)
        for k, p in enumerate(pts):
            d = (pts[min(m - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
            x = d.cross(V(up))
            x = x.normalized() if x.length > 1e-4 else V((1, 0, 0))
            u = x.cross(d).normalized()
            q = r * min(ws[k], ds[k]) * 2 if seg else 0
            rings.append([p + x * i + u * j for i, j in outline(ws[k], ds[k], ds[k], q, q, seg)])
        d = pts[1] - pts[0]
        n = sum(((rings[0][i]).cross(rings[0][(i + 1) % len(rings[0])]) for i in range(len(rings[0]))), V())
        if n.dot(d) < 0:
            rings = [q[::-1] for q in rings]
        self.hull(rings, c, smooth=smooth)

    def slab(self, outline_, y, t, c, lift=0.0):
        """Extruded silhouette in the XZ plane facing -Y. outline_ runs counter-clockwise seen from the front."""
        s = self.verts([(x, y, z) for x, z in outline_] + [(x, y + t, z) for x, z in outline_])
        n = len(outline_)
        self.face(range(n), c, s)
        for i in range(n):
            j = (i + 1) % n
            self.face((j, i, n + i, n + j), c, s)

    def finish(self, name, collection=None, mat=None):
        ob = super().finish(name, collection, mat)
        me = ob.data
        if self.polish and mat is None:
            me.materials.append(shiny())
            idx = [1 if i in self.polish else 0 for i in range(len(self.f))]
            me.polygons.foreach_set("material_index", idx)
        if self.hero and any(self.smooth):
            soften(me)
        me.update()
        return ob


def soften(me, limit=radians(50)):
    """Face-weighted normals: flat planes stay flat, bevels between them shade round."""
    lim = cos(limit)
    N = [p.normal.copy() for p in me.polygons]
    A = [p.area for p in me.polygons]
    S = [p.use_smooth for p in me.polygons]
    at = [[] for _ in me.vertices]
    for p in me.polygons:
        if S[p.index]:
            for v in p.vertices:
                at[v].append(p.index)
    out = [None] * len(me.loops)
    for p in me.polygons:
        for li, v in zip(p.loop_indices, p.vertices):
            if not S[p.index]:
                out[li] = N[p.index]
                continue
            n = V((0, 0, 0))
            for f in at[v]:
                if N[f].dot(N[p.index]) > lim:
                    n += N[f] * A[f]
            out[li] = n.normalized() if n.length > 1e-9 else N[p.index]
    me.normals_split_custom_set([tuple(n) for n in out])


def outline(w, top, bot, rt, rb, seg):
    """Rounded rectangle, counter-clockwise in (x, u): x to +-w, u from -bot to top. seg 0 is a plain box, 1 a chamfer."""
    if seg == 0:
        return [(w, -bot), (w, top), (-w, top), (-w, -bot)]
    lim = min(w, (top + bot) / 2) * 0.98
    rt, rb = min(rt, lim), min(rb, lim)
    out = []
    for cx, cu, r, a0 in (
        (w - rb, -bot + rb, rb, -pi / 2),
        (w - rt, top - rt, rt, 0),
        (-w + rt, top - rt, rt, pi / 2),
        (-w + rb, -bot + rb, rb, pi),
    ):
        for q in range(seg + 1):
            a = a0 + q / seg * pi / 2
            out.append((cx + r * cos(a), cu + r * sin(a)))
    return out


def section(st, y):
    """Interpolate a station list (first value is the position) at y."""
    st = sorted(st, key=lambda s: s[0])
    y = min(max(y, st[0][0]), st[-1][0])
    for a, b in zip(st, st[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0] or 1)
            return tuple(p + (q - p) * t for p, q in zip(a, b))


def bend(S, H, L1, L2, pole, stretch=1.17):
    """Two-bone joint: the middle point between S and H, on the side of pole. Grows a little rather than snapping straight."""
    S, H = V(S), V(H)
    d = H - S
    k = min(stretch, max(1.0, d.length / ((L1 + L2) * 0.995)))
    L1, L2 = L1 * k, L2 * k
    L = max(abs(L1 - L2) + 1e-3, min(d.length, (L1 + L2) * 0.9999))
    n = d.normalized()
    H = S + n * L
    a = (L1 * L1 - L2 * L2 + L * L) / (2 * L)
    h = sqrt(max(0, L1 * L1 - a * a))
    p = V(pole) - n * V(pole).dot(n)
    p = p.normalized() if p.length > 1e-6 else V((0, 0, 1))
    return S + n * a + p * h, H


# ------------------------------------------------------------------ gaits
def hermite(keys, u, m0=None, m1=None):
    """Smooth curve through (u, value) keys, with given end slopes."""
    n = len(keys)
    slope = []
    for i in range(n):
        if i == 0:
            slope.append(m0 if m0 is not None else (keys[1][1] - keys[0][1]) / (keys[1][0] - keys[0][0]))
        elif i == n - 1:
            slope.append(m1 if m1 is not None else (keys[-1][1] - keys[-2][1]) / (keys[-1][0] - keys[-2][0]))
        else:
            slope.append((keys[i + 1][1] - keys[i - 1][1]) / (keys[i + 1][0] - keys[i - 1][0]))
    for i in range(n - 1):
        a, b = keys[i], keys[i + 1]
        if u <= b[0] or i == n - 2:
            h = b[0] - a[0]
            t = (u - a[0]) / h
            return (
                (2 * t**3 - 3 * t * t + 1) * a[1]
                + (t**3 - 2 * t * t + t) * h * slope[i]
                + (-2 * t**3 + 3 * t * t) * b[1]
                + (t**3 - t * t) * h * slope[i + 1]
            )


PIVOT = {"front": (0.60, -1.62, 3.74), "hind": (0.64, 1.86, 3.72)}
# name, side, end, moment of landing in the loop
FEET = {
    "gallop": (("hind", 1, 0.02), ("hind", -1, 0.105), ("front", 1, 0.45), ("front", -1, 0.545)),
    "walk": (("hind", 1, 0.0), ("front", 1, 0.25), ("hind", -1, 0.5), ("front", -1, 0.75)),
}
DUTY = {"gallop": 0.205, "walk": 0.57}
# Toe positions relative to the leg's own pivot. land, then the swing: (u, y, height, hoof tilt in degrees, heel up positive)
SWING = {
    ("gallop", "front"): (
        -2.20,
        [(0.16, 0.55, 0.62, 78), (0.38, -0.35, 1.38, 104), (0.60, -1.55, 1.55, 78), (0.82, -2.86, 0.92, 20)],
    ),
    ("gallop", "hind"): (
        -2.15,
        [(0.16, 1.85, 0.62, 74), (0.38, 0.55, 1.22, 88), (0.62, -1.35, 1.00, 46), (0.84, -2.72, 0.46, 4)],
    ),
    ("walk", "front"): (-2.12, [(0.22, 1.30, 0.42, 62), (0.5, -0.35, 0.66, 58), (0.78, -1.95, 0.36, 10)]),
    ("walk", "hind"): (-2.16, [(0.22, 1.35, 0.34, 56), (0.5, -0.30, 0.46, 40), (0.78, -1.95, 0.24, 4)]),
}


def toe(mode, end, t):
    """Toe (y, z) relative to the pivot and the hoof tilt in radians. The planted foot moves back exactly with the ground."""
    D, trip = DUTY[mode], TRAVEL[mode]
    y0, keys = SWING[mode, end]
    y1 = y0 + trip * D
    roll = 38 if mode == "gallop" else 34
    if t < D:
        s = t / D
        return y0 + trip * t, 0.0, radians(roll) * ease((s - 0.55) / 0.45) ** 1.3
    u = (t - D) / (1 - D)
    v = trip * (1 - D)
    y = hermite([(0, y1)] + [(k[0], k[1]) for k in keys] + [(1, y0)], u, v * 0.55, v * 0.55)
    z = hermite([(0, 0.0)] + [(k[0], k[2]) for k in keys] + [(1, 0.0)], u, None, None)
    a = hermite([(0, roll)] + [(k[0], k[3]) for k in keys] + [(1, 0)], u, None, 0)
    return y, max(0.0, z), radians(a)


def carriage(mode, phase):
    """Everything about how the horse holds itself at this moment."""
    w = tau * phase
    p = dict(lift=0.0, pitch=0.0, tuck=0.0, neck=0.0, nod=0.0, stream=0.0, reach=0.0, lean=0.0, seat=0.0)
    if mode == "gallop":
        # Gathered in the air at 0.93, stretched in the air at 0.38. Nose up as the hind legs push.
        p.update(
            lift=-0.16 + 0.17 * cos(2 * (w - tau * 0.385)),
            pitch=radians(-6.4) * cos(w - tau * 0.24),
            tuck=radians(11.5) * cos(w - tau * 0.90),
            neck=radians(15 - 8 * cos(w - tau * 0.93)),
            nod=radians(33 + 8 * cos(w - tau * 0.86)),
            stream=1.0,
            reach=0.16 * -cos(w - tau * 0.90),
            lean=radians(15 + 4.5 * cos(w - tau * 0.12)),
            seat=0.055 + 0.055 * cos(2 * (w - tau * 0.45)),
        )
    elif mode == "walk":
        p.update(
            lift=-0.075 + 0.035 * cos(2 * w - 0.7),
            pitch=radians(0.9) * cos(2 * w + 0.6),
            neck=radians(1.0 + 3.4 * cos(2 * w + 1.2)),
            nod=radians(60 + 3.0 * cos(2 * w + 0.4)),
            stream=0.16,
            lean=radians(1.5 + 1.6 * cos(2 * w)),
        )
    else:
        p.update(
            neck=radians(-2 + 1.8 * sin(w)),
            nod=radians(66 + 3.2 * sin(w + 0.7)),
            lean=radians(0.5 * sin(w)),
            lift=0.012 * sin(w),
        )
    p["M"] = T((0, 0, UP)) @ (T((0, 0, p["lift"])) @ T((0, 0.2, 3.5)) @ R("X", p["pitch"]) @ T((0, -0.2, -3.5)))
    return p


# ------------------------------------------------------------------ the horse
# y, half width, top, bottom, top radius, bottom radius. Stacked from the tail to the chest.
BODY = [
    (2.74, 0.60, 4.14, 3.10, 0.40, 0.36),
    (2.46, 0.95, 4.50, 2.80, 0.52, 0.45),
    (1.72, 1.10, 4.76, 2.58, 0.56, 0.50),
    (0.75, 1.04, 4.54, 2.60, 0.48, 0.58),
    (-0.35, 1.04, 4.52, 2.36, 0.46, 0.60),
    (-1.25, 1.09, 4.74, 2.24, 0.50, 0.58),
    (-2.05, 1.08, 4.66, 2.36, 0.52, 0.54),
    (-2.58, 0.94, 4.36, 2.70, 0.48, 0.48),
    (-2.86, 0.62, 4.00, 3.06, 0.38, 0.38),
]
UP = 0.62  # the trunk and the riders stand this much higher than the numbers here say: long legs
BACK = 4.52  # top of the bare back under the saddle
SEAT = 4.74  # where a rider's hips rest
RIDER_Y = 0.30
NECK = [
    (-1.40, 3.80, 0.86, 1.10, 1.14),
    (-2.24, 4.74, 0.74, 0.96, 0.96),
    (-2.80, 5.62, 0.60, 0.74, 0.70),
    (-3.10, 6.36, 0.52, 0.54, 0.58),
]  # y, z, half width, crest side, throat side
NECK_BASE = V((0, -1.75, 3.95))
HEAD_SIZE = 1.16
HEAD = [  # y along the nose, half width, top, bottom, radius top, radius bottom
    (0.46, 0.36, 0.26, 0.34, 0.18, 0.18),
    (0.16, 0.55, 0.43, 0.70, 0.22, 0.26),
    (-0.52, 0.575, 0.46, 0.80, 0.21, 0.28),
    (-1.12, 0.455, 0.37, 0.53, 0.18, 0.20),
    (-1.66, 0.405, 0.30, 0.42, 0.17, 0.18),
    (-2.02, 0.455, 0.29, 0.46, 0.19, 0.20),
    (-2.34, 0.375, 0.19, 0.38, 0.17, 0.18),
]


class Pose:
    """The frames of a horse at one moment: M for the trunk and saddle, H for the head, legs in ground space."""

    def __init__(self, mode, phase):
        self.mode, self.phase, self.c = mode, phase, carriage(mode, phase)
        c = self.c
        self.M = c["M"]
        self.rear = T((0, 0.95, 4.1)) @ R("X", -c["tuck"]) @ T((0, -0.95, -4.1))
        N = T(NECK_BASE) @ R("X", c["neck"]) @ T(-NECK_BASE)
        self.neck = [N @ V((0, y, z)) + V((0, -c["reach"] * k / 3, 0)) for k, (y, z, *_) in enumerate(NECK)]
        poll = self.neck[-1]
        self.H = T(poll + V((0, 0.02, 0.10))) @ R("X", c["nod"] + c["pitch"] * -0.8) @ Matrix.Scale(HEAD_SIZE, 4)
        self.tail_drop = 0.0  # 1: the tail hangs, so that it does not hide a second rider
        self.monogram = True  # the N on the saddle cloth; off when the horse is mirrored

    def back(self, p):
        """Trunk space with the hindquarters curled under or stretched out."""
        p = V(p)
        t = ease((p.y - 0.55) / 1.3)
        return p.lerp(self.rear @ p, t)

    def leg(self, end, side, land):
        x, py, pz = PIVOT[end]
        P = V((side * x, py, pz))
        if self.mode == "stand":
            ty, tz, a = (-0.36, 0.0, 0.0) if end == "front" else (-0.02, 0.0, 0.0)
            if end == "front" and side == 1:
                ty -= 0.20
            if end == "hind" and side == -1:
                ty += 0.34
        else:
            ty, tz, a = toe(self.mode, end, (self.phase - land) % 1)
        # The shoulder blade and the hip swing a little with the foot.
        slide = 0.17 * (ty + 0.4)
        S = self.M @ (self.back(P + V((0, slide, 0))) if end == "hind" else P + V((0, slide, 0)))
        tip = V((side * (x + 0.02), py + ty, tz))
        ankle = tip + R("X", a) @ V((0, 0.40, 0.60))
        L = (2.05, 1.72) if end == "front" else (2.18, 1.90)
        if end == "hind" and self.mode != "stand":  # the stifle folds as the leg swings, which lifts the hock
            u = ((self.phase - land) % 1 - DUTY[self.mode]) / (1 - DUTY[self.mode])
            L = (L[0] * (1 - (0.21 if self.mode == "gallop" else 0.05) * (sin(pi * u) ** 2 if u > 0 else 0)), L[1])
        knee, hold = bend(S, ankle, *L, (0, -1, 0.02) if end == "front" else (0, 1, 0.02))
        return S, knee, ankle, tip, a


def horse(hero=False, phase=0.0, mode="stand", coat="bay", tack=True, g=None, pose=None):
    """tack: True or "french" (blue and gold), "marengo" (crimson and gold), False for a bare horse."""
    g = Mesh(hero) if g is None else g
    q = pose or Pose(mode, phase)
    body, under, points, mane, muzzle, hoof, marks = COATS[coat]
    seg = 3 if hero else 1
    M = q.M
    white = "#f6f1ea"

    # ---- trunk
    st = BODY if hero else [BODY[i] for i in (0, 2, 3, 5, 7)]
    if not hero:
        st = [
            (2.62, 0.84, 4.30, 2.86, 0.42, 0.4),
            *st[1:4],
            (-2.50, 0.84, 4.20, 2.80, 0.42, 0.4),
            (-2.80, 0.46, 3.84, 3.16, 0.24, 0.24),
        ]

    def hide(k, i, p):
        t = (p.z - 2.45) / 1.9
        return mix(under, body, 0.05 + 1.25 * t) if t < 0.8 else mix(body, "#ffffff", 0.10 * (t - 0.8) / 0.3)

    with g.at(M):
        rings = [
            [q.back((x, y, (a + b) / 2 + u)) for x, u in outline(hw, (a - b) / 2, (a - b) / 2, rt, rb, seg)]
            for y, hw, a, b, rt, rb in st
        ]
        g.hull(rings, hide)
        # ---- neck
        rings = []
        for k, (p, (_, _, hw, top, bot)) in enumerate(zip(q.neck, NECK)):
            a, b = q.neck[max(0, k - 1)], q.neck[min(3, k + 1)]
            d = (b - a).normalized()
            u = d.cross(V((1, 0, 0)))
            rings.append([p + V((x, 0, 0)) + u * j for x, j in outline(hw, top, bot, hw * 0.62, hw * 0.55, seg)])
        g.hull(rings, lambda k, i, p: mix(under, body, 0.62 + 0.16 * k + (0.25 if p.z > q.neck[k].z else -0.15)))
        _mane(g, q, mane, hero)
        _tail(g, q, mane, hero)
        with g.at(q.H):
            _head(g, q, hero, body, under, muzzle, mane, marks, coat)
            if tack:
                _bridle(g, hero, tack)
        if tack:
            _saddle(g, q, hero, tack)
            if hero:
                _straps(g, q, tack)
                if tack == "marengo":
                    _loose_reins(g, q)
    # ---- legs, in ground space so the hooves stay where they are planted
    if q.mode == "stand":
        feet = [(e, s, 0) for e in ("front", "hind") for s in (-1, 1)]
    else:
        feet = FEET[q.mode]
    for end, side, land in feet:
        S, K, A, tip, a = q.leg(end, side, land)
        sock = "all" in marks or ("hind" in marks and end == "hind")
        low = white if sock else points
        front = end == "front"
        knee = mix(body, points, 0.60)
        if hero:
            cannon = knee if sock else (lambda k, i, p: mix(knee, low, 0.35 + 0.13 * k))
            if front:
                _muscle(
                    g,
                    S,
                    K,
                    (
                        (-0.02, 0.28, 0.24, 0),
                        (0.05, 0.46, 0.56, 0),
                        (0.28, 0.54, 0.74, 0.03),
                        (0.60, 0.47, 0.56, 0),
                        (0.90, 0.385, 0.40, 0),
                        (1.02, 0.34, 0.34, 0),
                    ),
                    lambda t: mix(body, knee, ease((t - 0.55) / 0.45)),
                )
                d = (A - K).normalized()
                g.bar(K - d * 0.30, K + d * 0.32, (0.42, 0.44), (0.39, 0.40), knee, 0.13)
                g.bar(K + d * 0.05, A, (0.305, 0.315), (0.285, 0.295), cannon, 0.09)
            else:
                _muscle(
                    g,
                    S,
                    K,
                    (
                        (-0.09, 0.30, 0.42, 0),
                        (0.0, 0.48, 0.84, 0),
                        (0.24, 0.56, 1.02, 0.06),
                        (0.52, 0.50, 0.76, 0.10),
                        (0.80, 0.385, 0.45, 0.03),
                        (1.0, 0.33, 0.345, 0),
                    ),
                    lambda t: mix(mix(body, "#ffffff", 0.04 * (1 - t)), knee, ease((t - 0.55) / 0.45)),
                )
                d = (A - K).normalized()
                g.bar(K - d * 0.30, K + d * 0.38, (0.39, 0.45), (0.36, 0.38), knee, 0.19)
                g.bar(K + d * 0.08, A, (0.305, 0.32), (0.285, 0.295), cannon, 0.09)
            d = (A - K).normalized()
            g.bar(A - d * 0.52, A + d * 0.10, (0.345, 0.355), (0.40, 0.41), low, 0.09)
            for x_, L_ in ((-0.24, 0.50), (0.0, 0.62), (0.24, 0.50)):  # feathering behind the fetlock
                _tuft(
                    g,
                    A - d * 0.30 + V((x_, 0.24, 0)),
                    A - d * (0.30 - L_) + V((x_ * 1.25, 0.44, 0)),
                    0.17,
                    0.12,
                    mix(low, "#ffffff", 0.05 if x_ else 0.0),
                    0.25,
                    (0, 1, 0),
                    True,
                )
        else:
            if front:
                _thigh(g, S, K, ((0.06, 0.38, 0.34), (0.42, 0.45, 0.58), (1.0, 0.36, 0.37)), (body, body, knee))
            else:
                _thigh(
                    g,
                    S,
                    K,
                    ((-0.02, 0.40, 0.56), (0.34, 0.50, 0.90), (1.0, 0.35, 0.37)),
                    (mix(body, "#ffffff", 0.05), body, knee),
                )
            d = (A - K).normalized()
            g.bar(
                K - d * 0.16,
                A + d * 0.04,
                (0.345, 0.36),
                (0.31, 0.32),
                low if sock else (lambda k, i, p: knee if k == 0 else low),
            )
        # pastern, then the hoof: flat sole, sloping front
        with g.at(T(tip) @ R("X", a)):
            if hero:
                g.hull(
                    [
                        [(x, 0.41 + u, z) for x, u in outline(hw, dd, dd, 0.13, 0.13, 3)]
                        for hw, dd, z in (
                            (0.30, 0.31, 0.80),
                            (0.385, 0.40, 0.56),
                            (0.405, 0.42, 0.46),
                            (0.36, 0.38, 0.40),
                        )
                    ][::-1],
                    low,
                )
                g.hull(
                    [
                        [(x, 0.415 + u, z) for x, u in outline(hw, dd, dd, 0.15, 0.15, 3)]
                        for hw, dd, z in ((0.46, 0.46, 0.0), (0.50, 0.50, 0.05), (0.42, 0.43, 0.42), (0.37, 0.38, 0.45))
                    ],
                    lambda k, i, p: mix(hoof, "#8a7f8c", 0.0 if k < 2 else 0.35),
                )
            else:
                g.hull(
                    [
                        [(hw, 0.41 - dd, z), (hw, 0.41 + dd, z), (-hw, 0.41 + dd, z), (-hw, 0.41 - dd, z)]
                        for hw, dd, z in ((0.43, 0.43, 0.0), (0.35, 0.36, 0.50))
                    ],
                    hoof,
                )
    return g


def _thigh(g, a, b, st, cols):
    """Upper leg of the light horse: narrow where it leaves the trunk, full in the muscle, slim at the joint."""
    d = (b - a).normalized()
    x = V((1, 0, 0)) - d * d.x
    x.normalize()
    u = d.cross(x).normalized()
    g.hull(
        [[a.lerp(b, t) + x * i + u * j for i, j in outline(w, h, h, 0, 0, 0)] for t, w, h in st],
        lambda k, i, p: cols[k],
    )


def _muscle(g, a, b, st, col):
    """Upper leg of the hero horse as one rounded form. st: (t, half width, half depth, bulge towards the front)."""
    d = (b - a).normalized()
    x = (V((1, 0, 0)) - d * d.x).normalized()
    u = d.cross(x).normalized()
    if u.y > 0:
        fwd = -1
    else:
        fwd = 1
    rings = [
        [a.lerp(b, t) + x * i + u * (j + fwd * f) for i, j in outline(w, h, h, 0.42 * w, 0.42 * w, 3)]
        for t, w, h, f in st
    ]
    g.hull(rings, lambda k, i, p: col(max(0, st[k][0])))


def _tuft(g, a, b, w0, d0, c, tip=0.12, up=(0, 0, 1), hero=False):
    """One chunky lock of hair: thick at the root, bevelled, coming to a blunt point."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    x = d.cross(V(up))
    x = x.normalized() if x.length > 1e-4 else V((1, 0, 0))
    u = x.cross(d).normalized()
    st = ((0, 0.72), (0.28, 1.0), (0.68, 0.74), (1, tip)) if hero else ((0, 0.9), (0.4, 1.0), (1, tip))
    rings = [
        [a.lerp(b, t) + x * (w0 * k * i) + u * (d0 * k * j) for i, j in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
        for t, k in st
    ]
    # Orient outward: ring order must turn with d.
    if (rings[0][1] - rings[0][0]).cross(rings[0][2] - rings[0][1]).dot(d) < 0:
        rings = [r[::-1] for r in rings]
    g.hull(rings, c, smooth=False)


def _mane(g, q, c, hero):
    w = tau * q.phase
    s = q.c["stream"]
    n = 11 if hero else 5
    pts = q.neck
    for k in range(n):
        t = 0.30 + 0.70 * k / (n - 1)
        f = t * 3
        i = min(2, int(f))
        a = pts[i].lerp(pts[i + 1], f - i)
        d = (pts[i + 1] - pts[i]).normalized()
        u = d.cross(V((1, 0, 0)))
        crest = NECK[i][3] + (NECK[i + 1][3] - NECK[i][3]) * (f - i)
        root = a + u * (crest - 0.12)
        wave = sin(w * 1 - k * 0.9)
        size = 1.0 + 0.18 * sin(k * 2.4)
        flow = (
            V((0.10 * wave * (0.3 + s), 1.0 + 0.45 * s, 0.30 * s + 0.16 * s * sin(w * 2 - k * 1.1)))
            if s > 0.5
            else V((0.42 + 0.10 * wave, 0.62, -0.62))
        )
        L = (0.98 + 0.80 * s) * size
        _tuft(
            g,
            root,
            root + (u * 0.55 + flow).normalized() * L,
            0.19 if hero else 0.18,
            0.30 if hero else 0.34,
            mix(c, "#ffffff", 0.05 * (k % 2)),
            0.16,
            u,
            hero,
        )
        if hero and s < 0.5:  # locks lying over the near side when he is not running
            hw = NECK[i][2] + (NECK[i + 1][2] - NECK[i][2]) * (f - i)
            L = 1.30 + 0.26 * (k % 2)
            pts_ = [
                root + V((0.02, 0, 0.02)),
                a + u * (crest * 0.80) + V((hw * 0.80, 0.02, 0)),
                a + u * (crest * 0.80 - L * 0.55) + V((hw + 0.10, 0.05, 0)),
                a + u * (crest * 0.80 - L) + V((hw + 0.03, 0.02, 0)),
            ]
            g.lock(
                pts_,
                [0.18, 0.26, 0.23, 0.05],
                [0.10, 0.13, 0.11, 0.03],
                mix(c, "#ffffff", 0.03 + 0.05 * ((k + 1) % 2)),
                V((1, 0, 0.3)),
            )


def _tail(g, q, c, hero):
    w = tau * q.phase
    s = q.c["stream"]
    n = 9 if hero else 5
    root = q.back((0, 2.56, 4.26))
    drop = q.tail_drop
    p, pts, _ang = root, [], None
    L = 3.5 if s > 0.5 else 3.55
    for k in range(n):
        t = k / (n - 1)
        pts.append(p)
        if s > 0.5:
            a = radians(20) * (1 - t) - radians(16) * t + 0.42 * t * sin(w - 2.6 * t) * (1 - drop) + 0.14 - 0.95 * drop
        elif s > 0.05:
            a = radians(-38) - radians(46) * ease(t * 1.7) + 0.09 * sin(2 * w - 2 * t)
        else:
            a = radians(-40) - radians(47) * ease(t * 1.8)
        sway = (
            0.22 * sin(w - 2.2 * t) if s > 0.5 else (0.16 * sin(w - 1.6 * t) if s > 0.05 else 0.10 * sin(w - t))
        ) * t
        p = p + V((sway, cos(a), sin(a))).normalized() * (L / (n - 1))
    fat = [0.22, 0.32, 0.44, 0.53, 0.57, 0.54, 0.45, 0.30, 0.08] if hero else [0.23, 0.36, 0.45, 0.38, 0.07]
    rings = []
    for k, (p, r) in enumerate(zip(pts, fat)):
        d = (pts[min(n - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
        u = d.cross(V((1, 0, 0))).normalized()
        x = u.cross(d)
        rings.append([p + x * i + u * j for i, j in outline(r * 0.78, r, r, r * 0.45, r * 0.45, 1 if hero else 0)])
    g.hull(rings, lambda k, i, p: mix(c, "#ffffff", 0.04 + 0.07 * (i % 2)), smooth=False)
    if hero:  # two side locks break the outline
        for h, k0, k1, r in ((-1, 2, 6, 0.17), (1, 3, 7, 0.17), (-1, 4, 8, 0.13)):
            a, b = pts[k0] + V((h * 0.16, 0, 0.10)), pts[k1] + V((h * 0.40, 0, -0.20 if s > 0.5 else 0))
            _tuft(g, a, b, r, r * 1.3, mix(c, "#ffffff", 0.09), 0.15, (0, 0, 1) if s > 0.5 else (0, 1, 0), True)


def _head(g, q, hero, body, under, muzzle, mane, marks, coat):
    seg = 3 if hero else 1
    st = HEAD if hero else [HEAD[i] for i in (0, 2, 4, 6)]
    if not hero:
        st = [
            (0.36, 0.44, 0.34, 0.50, 0.18, 0.18),
            st[1],
            (-1.45, 0.43, 0.33, 0.46, 0.17, 0.18),
            (-2.30, 0.42, 0.24, 0.42, 0.17, 0.18),
        ]
    top = 2 * (seg + 1) - 1  # the strip along the bridge of the nose

    def hide(k, i, p):
        y = st[k][0]
        t = ease((-y - 1.35) / 0.65)
        base = mix(body, under, 0.55 if p.z < -0.15 else 0)
        return mix(base, muzzle, t if coat != "grey" else t * 0.75)

    def stripe(k, i):
        if i == top and "blaze" in marks:
            return "#f6f1ea" if (k < len(st) - 2 or not hero) and k > 0 else None

    rings = [[(x, y, u) for x, u in outline(hw, a, b, rt, rb, seg)] for y, hw, a, b, rt, rb in st]
    g.hull(rings, hide, over=stripe if marks and not hero else None)
    if hero and "blaze" in marks:
        path = [(0.12, 0.10), (-0.30, 0.20), (-0.60, 0.21), (-1.10, 0.13), (-1.62, 0.12), (-1.98, 0.17), (-2.16, 0.10)]
        rings = []
        for y, hw in path:
            z = section(HEAD, y)[2] + 0.018
            rings.append([(hw, y, z - 0.05), (hw, y, z), (-hw, y, z), (-hw, y, z - 0.05)])
        g.hull(rings, "#f6f1ea")
    if hero and "star" in marks:
        with g.at(T((0, -0.36, 0.45)) @ R("Z", pi / 4)):
            g.box((0, 0, 0), (0.24, 0.24, 0.07), "#f6f1ea", 0.02)
    flick = 0.12 * sin(tau * q.phase * (1 if q.mode != "walk" else 2))
    back = 0.62 if q.mode == "gallop" else -0.05
    for h in (-1, 1):
        # ears: laid half back at speed, pricked otherwise
        with g.at(T((h * 0.30, 0.14, 0.36)) @ R("X", -back - 0.45 + flick * h) @ R("Y", h * 0.20)):
            if hero:
                rings = [
                    [(x * k, 0.02 + u * k, z) for x, u in outline(0.20, 0.15, 0.15, 0.06, 0.06, 1)]
                    for z, k in ((-0.05, 0.9), (0.24, 1.12), (0.52, 0.80), (0.80, 0.22))
                ]
                g.hull(rings, lambda k, i, p: mix(body, under, 0.1 + 0.12 * k))
                g.hull(
                    [
                        [
                            (0.105 * k, -0.155 * m, z),
                            (0.105 * k, -0.155 * m + 0.03, z),
                            (-0.105 * k, -0.155 * m + 0.03, z),
                            (-0.105 * k, -0.155 * m, z),
                        ]
                        for z, k, m in ((0.05, 0.9, 1.03), (0.25, 1.1, 1.11), (0.58, 0.4, 0.80))
                    ],
                    "#c98d86" if coat != "black" else "#7a5a68",
                )
            else:
                rings = [
                    [
                        (0.19 * k, -0.15 * k, z),
                        (0.19 * k, 0.15 * k, z),
                        (-0.19 * k, 0.15 * k, z),
                        (-0.19 * k, -0.15 * k, z),
                    ]
                    for z, k in ((0.0, 1.0), (0.76, 0.2))
                ]
                g.hull(rings, body)
        # eyes: big, dark, boxy like the elephant's, with a heavy brow
        hw = section(HEAD, -0.40)[1]
        with g.at(T((h * (hw + 0.0), -0.44, 0.15)) @ R("Z", h * 0.30) @ Matrix.Scale(1.14, 4)):
            if hero:

                def disc(y, z, hy, hz, x0, x1, c_, r=0.45):
                    o_ = outline(hy, hz, hz, r * min(hy, hz) * 2, r * min(hy, hz) * 2, 4)
                    k = 0.88
                    rs = [
                        [(h * x0, y + h * a_, z + b_) for a_, b_ in o_],
                        [(h * (x1 - 0.015), y + h * a_, z + b_) for a_, b_ in o_],
                        [(h * x1, y + h * a_ * k, z + b_ * k) for a_, b_ in o_],
                    ]
                    g.hull(rs, c_)

                disc(0, 0, 0.245, 0.235, -0.10, 0.060, INK)
                disc(-0.012, -0.012, 0.195, 0.188, 0.0, 0.078, "#7a3d1c", 0.48)
                disc(-0.018, 0.012, 0.128, 0.142, 0.0, 0.092, "#150c12", 0.48)
                disc(-0.085, 0.080, 0.062, 0.062, 0.0, 0.106, WHITE, 0.48)
                disc(0.070, -0.082, 0.030, 0.030, 0.0, 0.100, "#ffd9a0", 0.48)
                lid = mix(body, under, 0.75) if coat != "grey" else mix(COATS[coat][2], body, 0.35)
                with g.at(R("X", -0.20)):  # heavy brow, set into the skull and lower at the front
                    g.lock(
                        [
                            (h * -0.08, -0.30, 0.17),
                            (h * 0.0, -0.17, 0.235),
                            (h * 0.02, 0.06, 0.262),
                            (h * -0.07, 0.28, 0.22),
                        ],
                        [0.07, 0.105, 0.11, 0.05],
                        [0.04, 0.072, 0.075, 0.035],
                        lid,
                        seg=2,
                        smooth=True,
                    )
            else:
                g.box((h * 0.0, 0, 0), (0.13, 0.44, 0.40), INK)
                x = h * 0.075
                pts = [(x, -0.20, 0.03), (x, -0.05, 0.03), (x, -0.05, 0.17), (x, -0.20, 0.17)]
                g.panel(pts if h == 1 else pts[::-1], WHITE)
        # nostrils and a firm mouth
        y = -2.10
        hw = section(HEAD, y)[1]
        if hero:
            with g.at(T((h * (hw - 0.062), y - 0.005, 0.045)) @ R("Z", h * 0.17) @ R("X", -0.42)):
                o_ = outline(0.150, 0.118, 0.118, 0.115, 0.115, 4)
                g.hull(
                    [
                        [(h * x, h * a_ * k, b_ * k) for a_, b_ in o_]
                        for x, k in ((-0.12, 1.08), (0.012, 1.0), (0.045, 0.80))
                    ],
                    mix(muzzle, WHITE, 0.09),
                )
                g.hull(
                    [
                        [(h * x, h * a_ * k + 0.01, b_ * k - 0.004) for a_, b_ in o_]
                        for x, k in ((-0.02, 0.70), (0.050, 0.68), (0.054, 0.60))
                    ],
                    "#0e0a10",
                )
            z_ = -0.205  # mouth: a dark line round the muzzle, corner turned down a little
            path = [
                (h * (section(HEAD, -1.72)[1] + 0.004), -1.70, z_ - 0.045),
                (h * (section(HEAD, -2.0)[1] + 0.006), -2.0, z_),
                (h * (section(HEAD, -2.18)[1] + 0.006), -2.19, z_ + 0.012),
                (h * 0.27, -2.342, z_ + 0.02),
                (0, -2.348, z_ + 0.02),
            ]
            for a_, b_ in zip(path, path[1:]):
                g.beam(a_, b_, 0.034, 0.034, "#120c12")
        else:
            x = h * (hw + 0.012)
            pts = [(x, y - 0.12, -0.06), (x, y + 0.10, -0.06), (x, y + 0.10, 0.10), (x, y - 0.12, 0.10)]
            g.panel(pts if h == 1 else pts[::-1], INK)
    # forelock
    s = q.c["stream"]
    wv = sin(tau * q.phase - 0.6)
    if hero:
        for x, L, dx in ((0.0, 0.80, 0.02), (-0.17, 0.62, -0.13), (0.18, 0.66, 0.14)):
            c_ = mix(mane, "#ffffff", 0.04 if x else 0.09)
            if s < 0.5:
                g.lock(
                    [
                        (x * 0.6, 0.26, 0.44),
                        (x, 0.05, 0.56),
                        (x + dx * 0.5, 0.05 - L * 0.55, 0.555),
                        (x + dx, 0.05 - L, 0.47),
                    ],
                    [0.10, 0.14, 0.115, 0.03],
                    [0.06, 0.08, 0.07, 0.025],
                    c_,
                )
            else:
                g.lock(
                    [
                        (x * 0.7, -0.02, 0.42),
                        (x, 0.06, 0.58),
                        (x + dx * 0.4, 0.06 + L * 0.5, 0.66 + 0.05 * wv),
                        (x + dx, 0.06 + L * 1.05, 0.72 + 0.10 * wv),
                    ],
                    [0.09, 0.14, 0.12, 0.03],
                    [0.05, 0.09, 0.08, 0.025],
                    c_,
                )
    else:
        _tuft(g, (0, 0.20, 0.42), (0, -0.40, 0.56) if s < 0.5 else (0, 0.10, 0.95), 0.17, 0.12, mane, 0.25)


def _collar(g, st, y0, y1, out, c, seg, bev=0.03):
    """A strap that goes right round a body part described by stations."""
    rings = []
    for y, o in ((y0, out - bev), (y0 + bev, out), (y1 - bev, out), (y1, out - bev)) if bev else ((y0, out), (y1, out)):
        _, hw, a, b, rt, rb = section(st, y)
        rings.append([(x, y, u) for x, u in outline(hw + o, a + o, b + o, rt, rb, seg)])
    g.hull(rings[::-1], c, caps=True)


def _bridle(g, hero, tack):
    royal = tack == "marengo"
    strap, stud = (GOLD, HONEY) if royal else (LEATHER_D, BRASS)
    if not hero:
        _collar(g, [HEAD[i] for i in (2, 4, 6)], -1.42, -1.20, 0.035, BRASS if not royal else GOLD, 1, 0)
        _collar(g, HEAD, 0.02, 0.18, 0.04, BRASS if not royal else GOLD, 1, 0)
        return
    _collar(g, HEAD, -1.46, -1.22, 0.05, strap, 3, 0.03)
    if not royal:
        g.shine = True
        for y in (-1.475, -1.215):
            _collar(g, HEAD, y - 0.02, y + 0.02, 0.055, BRASS, 3, 0.01)
        g.shine = False
    # browband, crownpiece and throat strap
    _collar(g, HEAD, 0.03, 0.22, 0.055, strap, 3, 0.03)
    g.shine = True
    for h in (-1, 1):
        x0, x1 = section(HEAD, -0.05)[1] + 0.045, section(HEAD, -1.34)[1] + 0.055
        g.shine = royal
        g.beam((h * x0, 0.10, 0.02), (h * x1, -1.34, -0.13), 0.075, 0.17, strap, 0.025)
        g.shine = True
        # rosette under the ear, buckles, and the big bit ring
        with g.at(T((h * (x0 + 0.05), 0.10, 0.10)) @ R("Z", h * pi / 2)):
            g.turned_y((0, 0, 0), ((0.0, 0.17), (0.06, 0.17), (0.09, 0.12)), BRASS, 14)
            g.turned_y((0, -0.08, 0), ((0.0, 0.10), (0.05, 0.08)), RED if not royal else CRIMSON, 12)
        g.box((h * (x0 - 0.015), -0.62, -0.055), (0.11, 0.13, 0.22), stud, 0.03)
        with g.at(T((h * (section(HEAD, -1.60)[1] + 0.07), -1.60, -0.20)) @ R("Y", pi / 2)):
            ring = [
                (r, z) for r, z in ((0.125, -0.035), (0.195, -0.035), (0.195, 0.035), (0.125, 0.035), (0.125, -0.035))
            ]
            g.turned([(z, r) for r, z in ring], stud, 16, False, False)
        g.beam(
            (h * (section(HEAD, -1.4)[1] + 0.06), -1.36, -0.16),
            (h * (section(HEAD, -1.6)[1] + 0.06), -1.54, -0.20),
            0.06,
            0.12,
            strap,
            0.02,
        )
    if royal:  # a gold pendant on the forehead
        with g.at(T((0, -0.10, section(HEAD, -0.10)[2] + 0.06)) @ R("Z", pi / 4)):
            g.box((0, 0, 0), (0.24, 0.24, 0.09), CRIMSON, 0.03)
            g.box((0, 0, -0.02), (0.32, 0.32, 0.07), GOLD, 0.02)
    g.shine = False


def _turned_y(self, p, prof, c, n):
    """A turned button facing -Y."""
    with self.at(T(p) @ R("X", pi / 2)):
        self.turned([(z, r) for z, r in prof], c, n, False)


Mesh.turned_y = _turned_y


def _shell(g, y0, y1, hw, z0, off, c, r=0.42, seg=2, tail=0.0, thick=0.05, q=None, hem=None):
    """A cloth over the back: down one side, across, down the other. tail drops the rear lower corner.
    With a pose q the cloth is cut in strips that ride on the rump as it curls. hem(y) is then its lower edge."""
    n = seg + 2
    rows = [y0, y1] if q is None else [y0 + (y1 - y0) * k / 9 for k in range(10)]

    def pt(i, y, o=0.0):
        side = 1 if i >= 0 else -1
        k = abs(i) - 1
        rise = max(0.0, section(BODY, y)[2] - BACK) if q else 0.0
        top, x = BACK + off + rise, hw + off
        if k == 0:
            px, pz = x + 0.03, (hem(y) if hem else z0 - (tail if y == y1 else 0))
        else:
            a = (k - 1) / seg * pi / 2
            px, pz = x - r + r * cos(a), top - r + r * sin(a) - (o if thick else 0)
        v = (side * (px - o), y, pz)
        return tuple(q.back(v)) if q else v

    order = [*range(1, n + 1), *range(-n, 0)]
    m, R_ = len(order), len(rows)
    s = g.verts([pt(i, y) for y in rows for i in order] + [pt(i, y, thick) for y in rows for i in order])
    at = lambda row, k, inner=0: (row + inner * R_) * m + k
    for row in range(R_ - 1):
        for k in range(m - 1):
            g.face((at(row, k), at(row, k + 1), at(row + 1, k + 1), at(row + 1, k))[::-1], c, s)
        for k in (0, m - 1):  # lower hems
            f = (at(row, k), at(row + 1, k), at(row + 1, k, 1), at(row, k, 1))
            g.face(f if k else f[::-1], c, s)
    for k in range(m - 1):  # front and rear edges
        g.face((at(0, k + 1), at(0, k), at(0, k, 1), at(0, k + 1, 1))[::-1], c, s)
        g.face((at(R_ - 1, k), at(R_ - 1, k + 1), at(R_ - 1, k + 1, 1), at(R_ - 1, k, 1))[::-1], c, s)


def _saddle(g, q, hero, tack):
    royal = tack == "marengo"
    cloth, dark, edge = (CRIMSON, CRIMSON_D, GOLD) if royal else (BLUE, NAVY, GOLD)
    if not hero:
        _shell(g, -0.92, 1.42, 1.09, 2.86, 0.05, edge, 0.46, 1, 0.12, 0.05)
        _shell(g, -0.76, 1.26, 1.09, 3.04, 0.085, cloth, 0.46, 1, 0.12, 0.03)
        g.box((0, 1.28, BACK + 0.24), (2.05, 0.52, 0.46), dark if not royal else RED_D)  # valise behind the saddle
        return
    if royal:  # a long housing that reaches over the rump, so a second rider sits on it too
        hem = lambda y, up=0.0: 2.70 + up + 0.05 * (y + 0.95) - (0.30 + up * 0.3) * ease((y - 0.9) / 1.35)
        for a, b, up, off, col in (
            (-0.95, 2.26, 0.0, 0.055, edge),
            (-0.80, 2.11, 0.16, 0.095, cloth),
            (-0.66, 1.97, 0.31, 0.115, edge),
            (-0.60, 1.91, 0.37, 0.13, cloth),
        ):
            _shell(g, a, b, 1.09, 0, off, col, 0.46, 4, 0, 0.05, q, lambda y, up=up: hem(y, up))
    else:
        _shell(g, -0.95, 1.52, 1.09, 2.74, 0.055, edge, 0.46, 4, 0.22, 0.06)
        _shell(g, -0.80, 1.36, 1.09, 2.90, 0.095, cloth, 0.46, 4, 0.22, 0.05)
        _shell(g, -0.66, 1.21, 1.09, 3.06, 0.115, edge, 0.46, 4, 0.20, 0.03)
        _shell(g, -0.60, 1.15, 1.09, 3.12, 0.13, cloth, 0.46, 4, 0.20, 0.03)
    # leather seat with a pommel and cantle, and a rolled valise strapped on behind
    lea = LEATHER if not royal else "#8e1f2c"
    g.hull(
        [
            [(x, y, z + u) for x, u in outline(hw, a, 0.32, 0.12, 0.05, 3)]
            for y, hw, z, a in (
                (1.02, 0.62, BACK + 0.16, 0.36 if not royal else 0.12),
                (0.84, 0.70, BACK + 0.16, 0.34 if not royal else 0.12),
                (0.55, 0.72, BACK + 0.14, 0.12),
                (-0.05, 0.62, BACK + 0.14, 0.12),
                (-0.42, 0.50, BACK + 0.17, 0.30),
                (-0.62, 0.40, BACK + 0.18, 0.34),
            )
        ],
        lea,
    )
    g.shine = True
    if not royal:
        g.box((0, 1.04, BACK + 0.50), (1.10, 0.09, 0.11), BRASS, 0.035)
    g.box((0, -0.64, BACK + 0.50), (0.62, 0.09, 0.11), BRASS, 0.035)
    g.shine = False
    if not royal:
        y, z = 1.48, BACK + 0.36
        g.tube((-1.12, y, z), (1.12, y, z), 0.31, cloth, 16, smooth=True)
        for h in (-1, 1):
            g.tube((h * 1.12, y, z), (h * 1.17, y, z), 0.33, GOLD, 16)
            g.tube((h * 1.17, y, z), (h * 1.20, y, z), 0.235, RED, 16)
            g.tube((h * 1.20, y, z), (h * 1.225, y, z), 0.11, GOLD, 12)
            g.tube((h * 0.50, y, z), (h * 0.66, y, z), 0.33, LEATHER_D, 14)
    for h in (-1, 1):
        if not royal:  # flaming grenade on the rear corner of the cloth
            with g.at(T((h * 1.285, 0.86, 3.42)) @ R("Z", h * pi / 2)):
                g.shine = True
                g.turned_y((0, 0.02, -0.03), ((0, 0.16), (0.05, 0.13)), GOLD, 14)
                for d, L in ((-0.42, 0.26), (0, 0.36), (0.42, 0.26)):
                    g.beam((0.08 * d, 0, 0.10), (sin(d) * L, 0, 0.10 + cos(d) * L), 0.085, 0.05, GOLD, 0.015)
                g.shine = False
            continue
        # crowned N on the rump, riding with the cloth
        letter = (
            (-0.17, -0.24, -0.17, 0.24, 0.10),
            (0.17, -0.24, 0.17, 0.24, 0.10),
            (-0.17, 0.22, 0.17, -0.22, 0.11),
            (-0.22, 0.40, 0.22, 0.40, 0.09),
            (-0.19, 0.42, -0.19, 0.58, 0.07),
            (0.0, 0.42, 0.0, 0.64, 0.07),
            (0.19, 0.42, 0.19, 0.58, 0.07),
        )
        c0, cy, cz = q.back((h * 1.235, 1.42, 3.46)), q.back((h * 1.235, 1.62, 3.46)), q.back((h * 1.235, 1.42, 3.66))
        ey, ez = (cy - c0).normalized(), (cz - c0).normalized()
        P = lambda a, b, o=0.02: (
            c0 + ey * a * h + ez * b + V((h * o, 0, 0))
        )  # a runs to the right as the viewer reads it
        g.shine = True
        for a0, b0, a1, b1, w_ in letter if q.monogram else ():
            u_, v_ = P(a0, b0), P(a1, b1)
            d_ = (v_ - u_).normalized()
            _tubeform(
                g,
                [(u_ - d_ * 0.03, d_, (1, 0, 0), 0.035, w_ / 2), (v_ + d_ * 0.03, d_, (1, 0, 0), 0.035, w_ / 2)],
                GOLD,
                0,
                0,
            )
        g.shine = False
        for k in range(17):  # gold fringe on the lower hem, like the elephants' blankets
            yy = -0.88 + k * 0.193
            a_, b_ = (
                q.back((h * 1.165, yy, hem(yy) + 0.03)),
                q.back((h * 1.18, yy + 0.02 * q.c["stream"], hem(yy) - 0.17)),
            )
            g.tube(a_, b_, 0.052, HONEY if k % 2 else GOLD, 6, 0.078)
        # pistol covers in front of the knee
        for j_, (w_, c_) in enumerate(((0.60, GOLD), (0.48, CRIMSON), (0.34, GOLD), (0.22, CRIMSON_D))):
            g.box((h * (1.13 + 0.035 * j_), -1.42, 4.02), (0.12, w_, w_ * 1.12), c_, 0.04)


def _loose_reins(g, q):
    """Nobody holds them: gold cords from the bit, along the neck, knotted on the pommel."""
    n = q.neck
    for h in (-1, 1):
        a = q.H @ V((h * (section(HEAD, -1.6)[1] + 0.09), -1.60, -0.20))
        side = lambda i, t, drop: (
            n[i].lerp(n[i + 1], t) + V((h * (NECK[i][2] * (1 - t) + NECK[i + 1][2] * t + 0.09), 0, -drop))
        )
        pts = [
            a,
            a.lerp(side(1, 0.6, 0.38), 0.55) + V((h * 0.05, 0, -0.16)),
            side(1, 0.6, 0.38),
            side(0, 0.75, -0.30),
            V((h * 0.62, -1.02, BACK + 0.30)),
            V((h * 0.14, -0.70, BACK + 0.58)),
        ]
        fine = []  # Catmull-Rom through the points
        for k in range(len(pts) - 1):
            p0, p1, p2, p3 = pts[max(0, k - 1)], pts[k], pts[k + 1], pts[min(len(pts) - 1, k + 2)]
            for t in (0, 0.33, 0.67):
                fine.append(
                    0.5
                    * (
                        2 * p1
                        + (p2 - p0) * t
                        + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                        + (3 * p1 - p0 - 3 * p2 + p3) * t**3
                    )
                )
        fine.append(pts[-1])
        for k, (x, y) in enumerate(zip(fine, fine[1:])):
            g.beam(x, y + (y - x) * 0.12, 0.075, 0.15, CRIMSON if k % 2 else GOLD, 0.02)


def _straps(g, q, tack):
    """Girth and breast collar."""
    royal = tack == "marengo"
    c = GOLD if royal else LEATHER_D
    y0, y1 = -0.60, -0.28
    _, hw, a, b, rt, rb = section(BODY, -0.44)
    mid, half = (a + b) / 2, (a - b) / 2
    ring = lambda y, o: [(x, y, mid + u) for x, u in outline(hw + o, half - 0.1, half + o, rt, rb, 3)]
    g.hull([ring(y1, 0.02), ring(y1 - 0.03, 0.055), ring(y0 + 0.03, 0.055), ring(y0, 0.02)], c)
    # breast collar: hugs the chest from saddle to saddle
    z = 3.62
    path = []
    for y in (-0.70, -1.25, -2.05, -2.52, -2.74):
        path.append(
            (section(BODY, y)[1] + (0.05 if y > -0.8 else 0.10), y - (0.035 if y < -2.6 else 0.03 if y < -2.4 else 0))
        )
    pts = [(x, y) for x, y in path] + [(-x, y) for x, y in path[::-1]]
    for _k, ((x0, ya), (x1, yb)) in enumerate(zip(pts, pts[1:])):
        zz = lambda y: z - 0.10 * (-y - 0.7) / 2.0
        if abs(ya - yb) > abs(x0 - x1):
            g.beam((x0, ya, zz(ya)), (x1, yb, zz(yb)), 0.20, 0.07, c, 0.02)
        else:
            g.beam((x0, ya, zz(ya)), (x1, yb, zz(yb)), 0.07, 0.20, c, 0.02)
    g.shine = True
    with g.at(T((0, -2.815, 3.50))):
        g.turned_y((0, 0.02, 0), ((0, 0.25), (0.07, 0.25), (0.10, 0.20)), GOLD, 18)
        g.turned_y((0, -0.08, 0), ((0, 0.16), (0.03, 0.14)), RED if not royal else CRIMSON, 16)
        g.turned_y((0, -0.11, 0), ((0, 0.075), (0.03, 0.06)), GOLD, 12)
    g.shine = False


# ------------------------------------------------------------------ the cuirassier
def _ik(S, H, L1, L2, pole):
    return bend(S, H, L1, L2, pole, 1.0)


def _tubeform(g, st, c, r=0.16, seg=3):
    """Loft of rounded rectangles. st: (centre, direction, x hint, half width, half depth). For sleeves and breeches."""
    rings = []
    for p, d, x, w, h in st:
        d = V(d).normalized()
        x = V(x)
        x = (x - d * x.dot(d)).normalized()
        u = d.cross(x)
        rings.append([V(p) + x * i + u * j for i, j in outline(w, h, h, r, r, seg)])
    n = len(rings[0])
    m = sum(rings[-1], V()) / n - sum(rings[0], V()) / n
    if sum((rings[0][i].cross(rings[0][(i + 1) % n]) for i in range(n)), V()).dot(m) < 0:
        rings = [k[::-1] for k in rings]
    g.hull(rings, c)


def _sleeve(g, S, E, H, w, c, side):
    """Upper arm and forearm that share one hinge, so the elbow bends clean in any direction."""
    d1, d2 = (E - S).normalized(), (H - E).normalized()
    n = d1.cross(d2)
    n = n.normalized() if n.length > 0.05 else V((1, 0, 0))
    if n.x < 0:
        n = -n
    h = w / 2
    top = S + V((0, 0, 0.16))
    _tubeform(
        g,
        [
            (top, d1, n, h * 0.86, h * 0.86),
            (S.lerp(E, 0.02), d1, n, h * 0.985, h * 0.985),
            (S.lerp(E, 0.22), d1, n, h, h),
            (E, d1, n, h, h),
            (E + d1 * h * 0.55, d1, n, h, h * 0.80),
            (E + d1 * h * 0.93, d1, n, h * 0.94, h * 0.45),
        ],
        c,
        0.20,
        4,
    )
    _tubeform(
        g,
        [
            (E - d2 * h * 0.93, d2, n, h * 0.94, h * 0.45),
            (E - d2 * h * 0.55, d2, n, h * 0.995, h * 0.80),
            (E, d2, n, h * 0.995, h * 0.995),
            (H, d2, n, h * 0.96, h * 0.96),
        ],
        c,
        0.20,
        4,
    )
    return n


def _plume(g, pts, rs, c=RED, seed=2):
    """An upright feather plume: a core with rows of pointed barbs."""
    import random

    q = random.Random(seed)
    pts = [V(p) for p in pts]
    g.lock(pts, [r * 0.82 for r in rs], [r * 0.82 for r in rs], mix(c, RED_D, 0.45), (0, 1, 0), seg=1)
    n = len(pts)
    for lev in range(2 * n - 1):
        f = lev / 2
        i = min(n - 2, int(f))
        p = pts[i].lerp(pts[i + 1], f - i)
        r = rs[i] + (rs[i + 1] - rs[i]) * (f - i)
        d = pts[i + 1] - pts[i]
        for j in range(8):
            a = tau * (j + 0.5 * (lev % 2)) / 8 + q.uniform(-0.12, 0.12)
            o = V((cos(a), sin(a), 0))
            t = V((-sin(a), cos(a), 0))
            root, tip = p + o * r * 0.70, p + o * r * q.uniform(1.12, 1.30) + d.normalized() * q.uniform(0.20, 0.29)
            w = r * 0.42
            s0 = g.verts([root - t * w, root + t * w, tip, root + o * r * 0.42 + d.normalized() * 0.05])
            col = mix(mix(c, RED_D, 0.35), "#f0343a", q.uniform(0.0, 1.0))
            for f_ in ((0, 3, 2), (3, 1, 2), (0, 1, 3)):
                g.face(f_, col, s0)


def _moustache(g, k=1.0, c="#3a211f"):
    """Origin is the centre of the head."""
    for h in (-1, 1):
        g.lock(
            [
                (h * -0.01, -0.622, -0.235),
                (h * 0.12 * k, -0.645, -0.272),
                (h * 0.26 * k, -0.622, -0.292),
                (h * 0.38 * k, -0.585, -0.248),
                (h * 0.455 * k, -0.555, -0.155),
            ],
            [0.058, 0.066, 0.060, 0.045, 0.012],
            [0.052 * k, 0.082 * k, 0.074 * k, 0.050 * k, 0.012],
            c,
            seg=2,
            smooth=True,
        )


def _chin_scales(g, x, top=0.12, drop=0.66):
    for h in (-1, 1):
        a, b = V((h * x, -0.08, top)), V((h * (x - 0.03), -0.40, top - drop))
        for j in range(7):
            p = a.lerp(b, j / 6.4)
            q = p + (b - a).normalized() * 0.15 + V((h * 0.028, 0, 0))
            g.beam(p, q, 0.065, 0.215, BRASS if j % 2 else HONEY, 0.022)


def _cuirass_helmet(g, hero, phase, s):
    """Origin is the centre of the head. s: how hard the wind blows the horsehair, 0..1."""
    n = 24 if hero else 8
    w = tau * phase
    g.shine = True
    g.turned(
        [(0.20, 0.80), (0.42, 0.82), (0.70, 0.72), (0.94, 0.47), (1.04, 0.20)]
        if hero
        else [(0.20, 0.82), (0.60, 0.79), (0.92, 0.52), (1.05, 0.16)],
        "#b4c4d8",
        n,
    )
    g.shine = False
    # dark fur band, peak and brass edge
    g.turned(
        [(0.17, 0.845), (0.25, 0.885), (0.42, 0.875), (0.48, 0.83)] if hero else [(0.16, 0.87), (0.45, 0.87)], FUR, n
    )
    if hero:
        g.hull(
            [
                [
                    (x, y, z)
                    for x, y in (
                        (0.60 * k, -0.62),
                        (0.60 * k, -0.62 - 0.34 * m),
                        (0.30 * k, -0.62 - 0.52 * m),
                        (-0.30 * k, -0.62 - 0.52 * m),
                        (-0.60 * k, -0.62 - 0.34 * m),
                        (-0.60 * k, -0.62),
                    )
                ][::-1]
                for z, k, m in ((0.205, 1.0, 1.0), (0.275, 1.02, 0.96))
            ],
            INK,
            smooth=False,
        )
        g.shine = True
        g.beam((-0.33, -1.115, 0.235), (0.33, -1.115, 0.235), 0.075, 0.095, BRASS, 0.025)
        g.shine = False
    else:
        g.box((0, -0.86, 0.23), (1.02, 0.42, 0.075), INK)
    # brass comb over the crown
    st = [
        (-0.66, 0.60, 0.92),
        (-0.60, 0.72, 1.30),
        (-0.30, 0.95, 1.50),
        (0.12, 1.00, 1.52),
        (0.52, 0.80, 1.34),
        (0.80, 0.50, 0.98),
    ]
    if not hero:
        st = [(-0.74, 0.50, 1.16), (-0.52, 0.55, 1.44), (0.05, 0.90, 1.56), (0.66, 0.60, 1.16)]
    g.shine = True
    rings = [
        [(hw, y, a), (hw * 0.6, y, b), (-hw * 0.6, y, b), (-hw, y, a)][::-1]
        for (y, a, b), hw in zip(st, [0.115] * len(st))
    ]
    g.hull(rings, BRASS, smooth=False)
    if hero:
        for h in (-1, 1):
            for j in range(5):
                a = -0.95 + j * 0.42
                g.ball((h * 0.10, 1.13 * sin(a) * 0.62 + 0.06, 0.66 + 0.62 * cos(a)), (0.05, 0.055, 0.055), HONEY, 8)
            with g.at(T((h * 0.83, 0.0, 0.36)) @ R("Z", h * pi / 2)):
                g.turned_y((0, 0, 0), ((0, 0.15), (0.07, 0.13), (0.10, 0.07)), BRASS, 14)
        _chin_scales(g, 0.645)
        g.box((0, -0.80, 0.62), (0.42, 0.10, 0.34), BRASS, 0.05)
        g.box((0, -0.845, 0.62), (0.26, 0.05, 0.20), HONEY, 0.03)
    g.shine = False
    # black tuft in front, long horsehair streaming from the comb
    if hero:
        for x, y, L in ((-0.15, -0.60, 0.26), (0.15, -0.60, 0.26), (0.0, -0.78, 0.24), (0.0, -0.56, 0.36)):
            _tuft(
                g,
                (x * 0.4, -0.50, 1.24),
                (x, y + 0.14 * s, 1.36 + L),
                0.105,
                0.13,
                mix(FUR_L, FUR, 0.5 * (x == 0)),
                0.22,
                (0, 1, 0),
                True,
            )
    else:
        _tuft(g, (0, -0.56, 1.22), (0, -0.70, 1.70), 0.13, 0.17, FUR_L, 0.6, (0, 1, 0), hero)
    m = 7 if hero else 4
    p, pts = (
        V((0, 0.30, 1.40) if hero else (0, 0.36, 1.20)),
        [],
    )  # the crowd tail starts deep in the comb, or it reads as a floating hat
    for k in range(m):
        t = k / (m - 1)
        pts.append(p)
        a = (
            (0.12 - 0.22 * (not hero) - 0.75 * t + 0.38 * t * sin(w - 2.4 * t + 0.8))
            if s > 0.5
            else (-0.15 - 1.55 * ease(t * 1.6) + 0.05 * sin(w - t))
        )
        p = p + V((0.10 * sin(w - 2 * t) * t, cos(a), sin(a))) * (2.0 / (m - 1))
    fat = [0.17, 0.25, 0.29, 0.30, 0.27, 0.20, 0.05] if hero else [0.30, 0.34, 0.25, 0.05]
    rings = []
    for k, (p, r) in enumerate(zip(pts, fat)):
        d = (pts[min(m - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
        u = d.cross(V((1, 0, 0))).normalized()
        x = u.cross(d)
        rings.append([p + x * i + u * j for i, j in outline(r * 0.72, r, r, r * 0.4, r * 0.4, 1 if hero else 0)])
    g.hull(rings, lambda k, i, p: mix(FUR, FUR_L, 0.9 * (i % 2)), smooth=False)
    if hero:
        for h in (-1, 1):
            _tuft(
                g,
                pts[1] + V((h * 0.10, 0, 0)),
                pts[5] + V((h * 0.26, 0, -0.10)),
                0.11,
                0.14,
                FUR_L,
                0.2,
                (0, 0, 1),
                True,
            )
    # red plume on the left
    if hero:
        _plume(
            g,
            [(0.88 + 0.015 * k, 0.03 + (0.02 + 0.05 * s) * k * k * 0.5, 0.56 + 0.235 * k) for k in range(5)],
            (0.10, 0.17, 0.19, 0.17, 0.07),
        )
        g.tube((0.86, 0.03, 0.40), (0.88, 0.04, 0.60), 0.075, BRASS, 8)
    else:
        g.beam((0.86, 0.02, 0.45), (0.92, 0.10, 1.42), 0.26, 0.26, RED)


def _cuirass(g, hero):
    """Polished breast and back plate over the coat, in torso space."""
    if not hero:
        st = [(0.36, 0.94, 0.56, 0.54), (0.98, 1.025, 0.78, 0.62), (1.72, 1.0, 0.70, 0.60), (1.98, 0.74, 0.54, 0.54)]
        g.shine = True
        g.hull(
            [
                [
                    (x, -0.02 - u if u > 0 else -u, z)
                    for x, u in ((hw, -b), (hw, f * 0.55), (0, f), (-hw, f * 0.55), (-hw, -b))
                ][::-1]
                for z, hw, f, b in st
            ],
            lambda k, i, p: mix("#7288a6", "#cddaea", k / 2.2),
        )
        g.shine = False
        g.box((0, 0, 0.30), (2.0, 1.16, 0.17), RED)
        for h in (-1, 1):
            g.beam((h * 0.62, -0.60, 1.60), (h * 0.62, 0.02, 2.05), 0.22, 0.09, BRASS)
        return
    st = [
        (0.30, 0.955, 0.565, 0.56),
        (0.36, 0.985, 0.60, 0.585),
        (0.62, 0.985, 0.66, 0.60),
        (1.00, 1.025, 0.80, 0.665),
        (1.40, 1.03, 0.83, 0.685),
        (1.72, 1.0, 0.745, 0.65),
        (1.90, 0.86, 0.64, 0.60),
        (1.98, 0.66, 0.565, 0.56),
    ]
    n = 7

    def ring(z, hw, f, b, o=0.0):
        pts = []
        for sgn, d in ((-1, f), (1, b)):
            for k in range(n):
                x = 1 - 2 * k / (n - 1)
                a = abs(x)
                prow = 0.07 * (1 - a) if sgn < 0 else 0  # a keel down the breast
                depth = 0.42 + (d - 0.42) * (1 - a**2.6) + prow
                pts.append((-sgn * x * (hw + o) * (0.93 if a == 1 else 1), sgn * (depth + o), z))
        return pts

    g.shine = True
    g.hull(
        [ring(*s) for s in st],
        lambda k, i, p: mix("#5d7597", "#cbd9ea", 0.15 + 0.80 * ease((p.z - 0.3) / 1.3) + 0.12 * (1 - abs(p.x))),
    )
    g.shine = False
    # red scalloped lining at the neck and hem, and a white belt
    g.hull(
        [
            ring(z, hw, f, b)
            for z, hw, f, b in (
                (0.16, 1.0, 0.60, 0.58),
                (0.20, 1.03, 0.635, 0.61),
                (0.33, 1.03, 0.635, 0.61),
                (0.37, 0.99, 0.60, 0.58),
            )
        ],
        RED,
    )
    g.hull(
        [
            ring(z, hw, f, b)
            for z, hw, f, b in ((1.94, 0.78, 0.60, 0.58), (2.00, 0.72, 0.585, 0.57), (2.06, 0.66, 0.565, 0.555))
        ],
        RED,
    )
    g.shine = True
    for h in (-1, 1):
        # brass scale shoulder straps ending in lion buttons
        prev = None
        for k in range(9):
            t = k / 8
            a = pi * (0.10 + 0.80 * t)
            p = V((h * (0.66 - 0.03 * sin(a)), -0.10 - 0.62 * cos(a), 1.60 + 0.52 * sin(a) ** 0.8))
            if prev is not None:
                g.beam(prev, p, 0.25, 0.07, BRASS if k % 2 else HONEY, 0.025)
            prev = p
        g.ball((h * 0.655, -0.755, 1.62), (0.13, 0.07, 0.13), HONEY, 12)
        for j in range(4):  # rivets along the edges
            g.ball((h * 0.90, -0.585 - 0.055 * sin(j * 0.9), 0.55 + j * 0.30), (0.05, 0.05, 0.05), BRASS, 8)
        for j in range(3):
            g.ball((h * (0.22 + 0.24 * j), -0.700 + 0.028 * j, 0.47), (0.045, 0.045, 0.045), BRASS, 8)
    g.shine = False


def _sabre(g, hero):
    """Hilt at the origin, blade along +Z, edge towards -Y."""
    if not hero:
        g.hull(
            [
                [(0.05, -0.12 * k + b, z), (0.05, 0.12 * k + b, z), (-0.05, 0.12 * k + b, z), (-0.05, -0.12 * k + b, z)]
                for z, k, b in ((0.35, 1, 0), (2.4, 1, 0.02), (3.35, 0.15, 0.16))
            ],
            BLADE,
        )
        g.box((0, 0, 0.36), (0.30, 0.66, 0.12), BRASS)
        return
    g.shine = True
    rings = []
    for z, k, b in (
        (0.42, 1.0, 0.0),
        (1.2, 1.0, 0.0),
        (2.2, 0.95, 0.02),
        (3.0, 0.82, 0.07),
        (3.42, 0.50, 0.13),
        (3.62, 0.08, 0.20),
    ):
        e = 0.135 * k
        rings.append(
            [
                (0, -e + b, z),
                (0.045 * k, -0.03 + b, z),
                (0.05 * k, e + b, z),
                (-0.05 * k, e + b, z),
                (-0.045 * k, -0.03 + b, z),
            ]
        )
    g.hull(rings, lambda k, i, p: "#ffffff" if i == 0 else BLADE, smooth=False)
    g.box((0, 0, 0.42), (0.34, 0.66, 0.10), BRASS, 0.04)
    # four-branch guard over the knuckles
    for x, y in ((0, -1), (0.62, -0.75), (-0.62, -0.75)):
        prev = None
        for k in range(7):
            a = pi * k / 6
            r = 0.30 + 0.40 * sin(a)
            p = V((x * r * 0.62, y * r, 0.42 - 1.0 * (k / 6)))
            if prev is not None:
                g.tube(prev, p, 0.045, BRASS if k % 2 else HONEY, 6)
            prev = p
    g.ball((0, -0.26, -0.60), (0.13, 0.16, 0.10), BRASS, 10)
    g.shine = False
    g.tube((0, 0, -0.58), (0, 0, 0.40), 0.105, INK, 10)


THIGH, SHIN = 1.42, 1.42
LEFT_HAND = V((0.62, -1.02, 0.98))


def rider(g, hero, phase, mode, standard, q):
    """A cuirassier astride, in saddle space. g is already in the horse's trunk frame."""
    if hero:
        read_body()
    c = q.c
    s = c["stream"]
    skin = SKINS[1]
    coat, _dark = BLUE, NAVY
    w = tau * phase
    bounce = c["seat"]
    with g.at(T((0, RIDER_Y, SEAT))):
        # ---- legs stay glued to the saddle
        for h, side in ((-1, "Right"), (1, "Left")):
            hip = V((h * 0.50, 0.02, 0.38 + bounce))
            knee = V((h * 1.56, -0.86, -0.42))
            ankle = V((h * 1.66, -0.40, -1.80))
            if hero:
                d = (knee - hip).normalized()
                X_ = V((1, 0, 0))
                _tubeform(
                    g,
                    [
                        (hip - d * 0.06 + V((0, 0, -0.10)), d, X_, 0.40, 0.34),
                        (hip + d * 0.10, d, X_, 0.49, 0.46),
                        (hip + d * 0.40, d, V((0.75, 0.5 * h, 0.1 * h)), 0.515, 0.50),
                        (knee - d * 0.10, d, V((0.6, 0.75 * h, 0.1 * h)), 0.475, 0.475),
                        (knee + d * 0.12, d, V((0.6, 0.75 * h, 0.1 * h)), 0.42, 0.42),
                    ],
                    "#fff2dc",
                    0.22,
                    4,
                )
                part_between(g, side + "LowerLeg", ankle, knee, 0.93, 0.97, "#262539", 0.12)
                d = (ankle - knee).normalized()
                # stiff cuff of the riding boot rising over the knee
                g.bar(knee - d * 0.44 + V((0, -0.03, 0)), knee + d * 0.34, (0.555, 0.60), (0.50, 0.53), "#1b1a2b", 0.10)
                g.bar(
                    knee - d * 0.47 + V((0, -0.03, 0)),
                    knee - d * 0.36 + V((0, -0.03, 0)),
                    (0.575, 0.62),
                    (0.575, 0.62),
                    "#3c3a55",
                    0.05,
                )
                with g.at(T(ankle + V((0, -0.12, -0.30))) @ R("X", -0.10) @ R("Z", h * 0.10)):
                    body_part(g, side + "Foot", (0, -0.04, 0.02), (0.95, 1.18, 0.38), "#262539")
                    g.box((0, -0.04, -0.17), (0.98, 1.22, 0.11), "#111020", 0.04)
                    g.shine = True
                    # stirrup iron and spur
                    g.box((0, -0.18, -0.265), (1.14, 0.42, 0.09), BRASS, 0.03)
                    for k in (-1, 1):
                        g.beam((k * 0.545, -0.18, -0.26), (k * 0.545, -0.12, 0.42), 0.075, 0.20, BRASS, 0.025)
                    g.box((0, -0.12, 0.44), (1.16, 0.20, 0.09), BRASS, 0.03)
                    g.beam((0, 0.52, 0.06), (0, 0.80, 0.10), 0.12, 0.10, BRASS, 0.03)
                    g.ball((0, 0.86, 0.11), (0.05, 0.12, 0.12), HONEY, 8)
                    g.shine = False
                g.beam((h * 1.20, -0.36, -0.10), (h * 1.36, -0.50, -1.72), 0.07, 0.20, LEATHER_D, 0.02)
            else:
                d = (knee - hip).normalized()
                _tubeform(
                    g,
                    [
                        (hip + V((0, -0.10, -0.08)), d, (1, 0, 0), 0.42, 0.34),
                        (knee, d, (0.6, 0.75 * h, 0.1 * h), 0.45, 0.46),
                    ],
                    "#fff7e2",
                    0,
                    0,
                )
                g.beam(ankle + V((0, 0, -0.10)), knee + V((0, 0.0, 0.22)), 0.95, 0.99, "#22213a")
                g.box((h * 1.66, -0.52, -2.08), (0.95, 1.16, 0.36), "#1a192c")
        # ---- trunk leans with the horse, hips stay in the seat
        with g.at(T((0, 0, bounce + 0.02)) @ R("X", c["lean"]) @ R("Z", 0.03 * sin(w))):
            if hero:
                for name in ("UpperTorso", "LowerTorso"):
                    verts, faces, normals = soldiers.R15[name]
                    g.solid([(v.x * 0.985, v.y * 0.985, v.z) for v in verts], faces, normals, coat, bounds=(2, 1, 2))
                g.box((0, 0, 0.12), (2.03, 1.06, 0.25), "#fff7e2", 0.05)
                # short coat tails with red turnbacks, lifted by the wind
                for h in (-1, 1):
                    k = 0.42 * s + 0.07 * sin(w - 1.2 + h * 0.5)
                    a, b = V((h * 0.50, 0.46, 0.22)), V((h * 0.58, 1.02 + 0.30 * s, -0.42 + k))
                    g.bar(a, b, (0.46, 0.09), (0.40, 0.07), coat, 0.04)
                    g.bar(
                        a.lerp(b, 0.45) + V((h * -0.26, 0.02, 0.09)),
                        b + V((h * -0.24, 0.02, 0.085)),
                        (0.13, 0.03),
                        (0.15, 0.03),
                        RED,
                        0.015,
                    )
                g.box((0, 0, 2.02), (1.32, 1.00, 0.16), RED, 0.05)
            else:
                g.box((0, 0, 1), (1.9, 0.96, 2), coat)
            _cuirass(g, hero)
            with g.at(T((0, 0, 2.60)) @ R("X", -c["lean"] * 0.75 - 0.02)):
                g.box(
                    (0, 0, 0),
                    (1.2, 1.2, 1.2),
                    skin,
                    0.3 if hero else 0.266,
                    8 if hero else 1,
                    front=("head", "French"),
                    smooth=hero,
                )
                if hero:
                    g.box((0, 0.36, 0.0), (1.246, 0.561, 0.80), "#3b2530", 0.18, 3)
                    for h in (-1, 1):
                        g.box((h * 0.574, 0.06, 0.04), (0.15, 0.50, 0.50), "#482a29", 0.066)
                    _moustache(g, 0.88)
                _cuirass_helmet(g, hero, phase, s)
            for h, side in ((-1, "Right"), (1, "Left")):
                S = V((h * 1.526, 0, 1.62))
                if h == 1:
                    H = LEFT_HAND + V((0, 0.05 * sin(w), 0.03 * cos(w)))
                    pole = (0.45, 0.5, -0.8)
                elif standard:
                    H, pole = V((-1.62, -0.92, 1.00)), (-0.5, 0.6, -0.6)
                elif mode == "gallop":
                    H, pole = V((-1.40, -1.50, 1.98 + 0.05 * sin(w))), (-0.4, 0.2, -0.9)
                else:
                    H, pole = V((-1.62, -0.98, 1.16)), (-0.45, 0.7, -0.6)
                E, H = _ik(S, H, 0.74, 0.90, pole)
                d = (E - S).normalized()
                if not hero:
                    g.box((h * 1.526, 0, 1.64), (0.97, 0.985, 0.66), coat)
                d = (H - E).normalized()
                if hero:
                    n = _sleeve(g, S, E, E.lerp(H, 0.84), 0.965, coat, side)
                    # red cuff with a gold edge, then the flared cream gauntlet and the fist, all on the forearm's hinge

                    def f(t0, t1, w_, col, r=0.13, w1=None):
                        w1, L_ = w1 or w_, (H - E).length
                        e_ = min(0.035, (t1 - t0) * L_ * 0.3) / L_
                        _tubeform(
                            g,
                            [
                                (E.lerp(H, t), d, n, k / 2, k / 2)
                                for t, k in ((t0, w_ - 0.06), (t0 + e_, w_), (t1 - e_, w1), (t1, w1 - 0.06))
                            ],
                            col,
                            r,
                        )

                    f(0.50, 0.78, 1.045, RED)
                    f(0.46, 0.52, 1.075, GOLD)
                    f(0.76, 0.96, 1.07, "#fff2d4", w1=1.0)
                    f(0.94, 1.30, 0.93, "#f6e3bd", 0.20, 0.90)
                else:
                    d1 = (E - S).normalized()
                    n = d1.cross(d).normalized()
                    n = -n if n.x < 0 else n
                    _tubeform(g, [(S, d1, (1, 0, 0), 0.47, 0.47), (E + d1 * 0.30, d1, n, 0.48, 0.48)], coat, 0, 0)
                    for a_, b_, dd, k, c_ in (
                        (E - d * 0.30, E.lerp(H, 0.6), d, 0.478, coat),
                        (E.lerp(H, 0.55), H + d * 0.05, d, 0.505, RED),
                        (H - d * 0.02, H + d * 0.28, d, 0.46, "#fff2d4"),
                    ):
                        _tubeform(g, [(a_, dd, n, k, k), (b_, dd, n, k, k)], c_, 0, 0)
                # epaulettes: red, fringed
                if hero:
                    x = h * 1.50
                    g.box((x, 0, 2.00), (1.04, 1.08, 0.17), RED, 0.055)
                    g.box((x, 0, 2.095), (0.80, 0.86, 0.07), "#ee2a34", 0.03)
                    for k in range(8):
                        g.tube(
                            (x + h * 0.49, k * 0.128 - 0.448, 1.70),
                            (x + h * 0.49, k * 0.128 - 0.448, 1.97),
                            0.070,
                            RED if k % 2 else "#c81c2b",
                            7,
                        )
                    for k in range(7):
                        for y in (-0.51, 0.51):
                            g.tube(
                                (x + h * (0.42 - k * 0.13), y, 1.74),
                                (x + h * (0.42 - k * 0.13), y, 1.97),
                                0.066,
                                "#c81c2b" if k % 2 else RED,
                                6,
                            )
                    g.shine = True
                    g.box((x - h * 0.02, 0, 2.03), (1.075, 1.115, 0.05), GOLD, 0.02)
                    g.shine = False
                else:
                    g.box((h * 1.52, 0, 1.95), (1.05, 1.08, 0.26), RED)
                if h == -1:
                    if standard:
                        up = R("X", -c["lean"] - c["pitch"])
                        with g.at(T(H + V((0, -0.10, 0))) @ up):
                            g.tube((0, 0, -2.75), (0, 0, 7.10), 0.115, WOOD, 10 if hero else 6)
                            with g.at(T((0, 0, 7.10)) @ R("Z", radians(66 + 6 * sin(w)) if s > 0.5 else radians(22))):
                                soldiers.flag(g, "French", 4.9, 3.55, phase)
                    else:
                        if mode == "gallop":
                            turn = R("X", pi / 2 - c["lean"] - 0.16 + 0.05 * sin(w - 0.8)) @ R("Z", 0.0)
                        else:
                            turn = R("X", -c["lean"] + 0.10) @ R("Y", 0.05)
                        with g.at(T(H + d * (0.10 if hero else 0.06)) @ turn):
                            _sabre(g, hero)
    # ---- reins from the bit to the left hand
    hand = T((0, RIDER_Y, SEAT)) @ T((0, 0, bounce + 0.02)) @ R("X", c["lean"]) @ (LEFT_HAND + V((-0.12, -0.10, 0.0)))
    for h in (-1, 1):
        a = q.H @ V((h * (section(HEAD, -1.6)[1] + 0.09), -1.60, -0.20))
        b = V((h * 0.72, -1.95 if q.mode != "gallop" else -2.2, 5.15 if q.mode != "gallop" else 5.0))
        e = hand + V((h * 0.10 if h == 1 else -0.30, 0, 0))
        pts = [a, a.lerp(e, 0.5) + V((h * 0.16, 0, -0.12)), e]
        for x, y in zip(pts, pts[1:]):
            if hero:
                g.beam(x, y, 0.06, 0.15, LEATHER_D, 0.02)
            else:
                g.panel(
                    [x + V((0, 0, -0.07)), y + V((0, 0, -0.07)), y + V((0, 0, 0.07)), x + V((0, 0, 0.07))], LEATHER_D
                )
    return g


def trooper(hero=False, phase=0.0, mode="gallop", standard=False, coat="dark"):
    """French cuirassier and horse in one mesh. coat names the horse's colour: bay, dark, black, chestnut or grey."""
    g = Mesh(hero)
    q = Pose(mode, phase)
    horse(hero, phase, mode, coat, "french", g, q)
    with g.at(q.M):
        rider(g, hero, phase, mode, standard, q)
    return g


# ------------------------------------------------------------------ the Old Guard
def _bearskin(g, hero, phase):
    """Origin is the centre of the head."""
    if not hero:
        g.hull(
            [
                [(r * cos(tau * i / 8 + 0.39) * 1.0, r * 0.92 * sin(tau * i / 8 + 0.39) + dy, z) for i in range(8)]
                for z, r, dy in ((0.20, 0.85, 0), (0.72, 0.98, 0), (1.60, 0.92, 0.02), (1.98, 0.54, 0.04))
            ],
            lambda k, i, p: mix(FUR, FUR_L, (0.1, 0.4, 0.9, 1.3)[k]),
            smooth=False,
        )
        g.panel([(-0.40, -0.93, 0.34), (0.40, -0.93, 0.34), (0.28, -0.95, 0.98), (-0.28, -0.95, 0.98)], BRASS)
        g.beam((0.80, -0.10, 0.75), (0.86, -0.06, 2.12), 0.30, 0.30, RED)
        return
    import random

    r_ = random.Random(5)
    prof = ((0.20, 0.80), (0.30, 0.87), (0.72, 0.97), (1.18, 0.97), (1.55, 0.88), (1.80, 0.66), (1.92, 0.30))
    g.hull(
        [[(r * cos(tau * i / 24), r * 0.94 * sin(tau * i / 24) + 0.02 * z, z) for i in range(24)] for z, r in prof],
        lambda k, i, p: mix(FUR, FUR_L, 0.12 * k),
    )
    # fur: rows of short pointed locks combed downwards
    for row, (z, r) in enumerate(
        ((0.44, 0.93), (0.68, 0.985), (0.93, 1.0), (1.18, 0.985), (1.42, 0.945), (1.64, 0.83), (1.82, 0.58))
    ):
        m = 20 if r > 0.9 else 16 if r > 0.7 else 11
        for i in range(m):
            a = tau * (i + 0.5 * (row % 2)) / m + r_.uniform(-0.06, 0.06)
            if -pi / 2 - 0.46 < (a if a < pi else a - tau) < -pi / 2 + 0.46 and z < 1.1:
                continue
            n = V((cos(a), sin(a) * 0.94, 0))
            p = n * (r - 0.03) + V((0, 0.02 * z, z + 0.10))
            e = (
                p
                + n * r_.uniform(0.07, 0.13)
                + V((r_.uniform(-0.05, 0.05), r_.uniform(-0.04, 0.04), -r_.uniform(0.30, 0.40)))
            )
            t = V((-sin(a), cos(a), 0))
            wd = 0.155 * r / 0.95
            s = g.verts([p - t * wd, p + t * wd, e, p + n * 0.055 + V((0, 0, 0.02))])
            col = mix(FUR, FUR_L, r_.uniform(0.15, 1.35))
            g.face((0, 2, 3), mix(col, FUR, 0.25), s)
            g.face((3, 2, 1), col, s)
            g.face((0, 3, 1), col, s)
    # brass plate with the eagle
    g.shine = True
    plate = [(-0.43, 0.30), (0.43, 0.30), (0.49, 0.58), (0.36, 0.92), (0.0, 1.10), (-0.36, 0.92), (-0.49, 0.58)]
    y_ = lambda x: -(0.985 - 0.32 * x * x)
    for o, c, sc in ((0.0, BRASS_D, 1.0), (0.03, BRASS, 0.90)):
        front = [(x * sc, y_(x * sc) - 0.035 - o, 0.66 + (z - 0.66) * sc) for x, z in plate]
        s = g.verts(front + [(x, y + 0.12, z) for x, y, z in front] + [(0, y_(0) - 0.075 - o, 0.66)])
        n = len(plate)
        for i in range(n):
            j = (i + 1) % n
            g.face((i, j, 2 * n), c, s)
            g.face((j, i, n + i, n + j), c, s)
    half = [
        (0.0, -0.17),
        (0.05, -0.15),
        (0.075, -0.03),
        (0.12, 0.02),
        (0.20, -0.01),
        (0.215, 0.07),
        (0.285, 0.06),
        (0.295, 0.145),
        (0.355, 0.15),
        (0.345, 0.24),
        (0.395, 0.27),
        (0.36, 0.40),
        (0.24, 0.345),
        (0.13, 0.23),
        (0.075, 0.235),
    ]
    with g.at(T((0, 0, 0.60))):
        for h in (-1, 1):  # wings bend round the plate
            g.slab(
                [(h * x, z) for x, z in half[::h]] if h == 1 else [(-x, z) for x, z in half[::-1]], -1.115, 0.10, HONEY
            )
        g.ball((0, -1.11, 0.10), (0.085, 0.045, 0.17), "#ffe08a", 10)
        g.ball((-0.015, -1.125, 0.315), (0.062, 0.05, 0.070), "#ffe08a", 10)
        g.beam((-0.05, -1.13, 0.315), (-0.13, -1.13, 0.285), 0.05, 0.05, HONEY, 0.015)
        g.beam((-0.17, -1.09, -0.205), (0.17, -1.09, -0.205), 0.06, 0.06, HONEY, 0.02)
    g.shine = False
    # white cords looped across the front, tassel on the right
    for z0, sag in ((1.32, 0.16), (1.24, 0.17)):
        prev = None
        for k in range(17):
            a = -pi / 2 + (k / 16 - 0.5) * 2.5
            p = V((1.045 * cos(a), 1.0 * sin(a), z0 - sag * sin(pi * k / 16) + 0.12 * (k / 16)))
            if prev is not None:
                g.tube(prev, p, 0.042, "#fff6de", 6)
            prev = p
    p = V((-0.99, -0.34, 1.28))
    g.ball(p, (0.09, 0.09, 0.09), "#fff6de", 8)
    for x in (-0.05, 0.05):
        g.tube(p + V((x, -0.02, 0)), p + V((x * 2, -0.06, -0.52)), 0.05, "#fff6de", 6, 0.085)
    # tall red plume on the left, cockade at its foot
    with g.at(T((0.90, -0.34, 0.98)) @ R("Z", 0.95)):
        cockade(g, (0, -0.05, 0), 0.19)
    _plume(
        g,
        [(0.93 + 0.012 * k, -0.24 + 0.018 * k, 1.05 + 0.255 * k) for k in range(6)],
        (0.12, 0.185, 0.21, 0.205, 0.175, 0.07),
    )
    # chin strap
    g.shine = True
    _chin_scales(g, 0.645)
    g.shine = False


def guard(hero=False, phase=0.0, mode="stand", standard=False, slope=0):
    """Grenadier of the Old Guard on the French soldier's body, gait and musket. Modes march, charge, stand,
    aim (stands, musket at the shoulder) and level (marches with the musket levelled)."""
    aims = mode in ("aim", "level") and not standard
    mode = {"aim": "stand", "level": "march"}.get(mode, mode)
    if hero:
        read_body()
    g = Mesh(hero)
    a = "French"
    coat, _dark, skin, white = NAVY, NAVY_D, SKINS[1], "#fffaf0"
    gaiter = "#22233b"
    stride, bob, run = soldiers.gait(phase, mode)
    hips = 2.035 + bob
    wave = cos(phase * tau) if stride else 0
    swing = sin(phase * tau) if stride else 0
    knees = {}
    # The same legs as soldiers.soldier, so guards and line infantry keep step.
    for h, side in ((-1, "Right"), (1, "Left")):
        t = (phase + (0.5 if h == 1 else 0)) % 1 * 2
        u = max(t - 1, 0)
        lift = sin(pi * u) ** 2
        z = (0.292 if not run else 0.653) * lift
        y = stride * (t - 0.5 - 2 * u * u * (3 - 2 * u))
        x = h * 0.532
        hip, ankle = V((x, 0, hips + 0.053)), V((x, y, z + 0.31))
        knee = V((x, y * 0.5 - 0.171 * lift, (hips + 0.31 + z) * 0.5))
        knees[h] = knee
        if hero:
            part_between(g, side + "UpperLeg", knee, hip, 0.998, 1, white, 0.132)
            part_between(g, side + "LowerLeg", ankle, knee, 0.996, 0.993, gaiter, 0.115)
            body_part(g, side + "Foot", (x, ankle[1] - 0.062, z + 0.171), (1, 1.145, 0.322), gaiter)
            g.box((x, ankle[1] - 0.067, z + 0.056), (1.022, 1.186, 0.109), "#111426", 0.041)
            g.beam(knee * 0.84 + ankle * 0.16, knee * 0.98 + ankle * 0.02, 1.024, 1.014, "#3a3850", 0.028)
            g.shine = True
            for k in range(4):  # gaiter buttons
                p = knee.lerp(ankle, 0.22 + 0.20 * k)
                g.ball((x + h * 0.505, p.y - 0.02, p.z), (0.035, 0.05, 0.05), BRASS, 7)
            g.shine = False
        else:
            g.beam(knee, hip, 0.997, 0.97, white)
            g.beam((x, ankle[1], z + 0.244), knee, 0.988, 0.989, gaiter)
            g.box((x, ankle[1] - 0.07, z + 0.135), (1, 1.15, 0.269), gaiter)
    if slope:
        g.v = [(x, y, z + slope * y * min(1, max(0, (hips - z) / 0.79))) for x, y, z in g.v]
    lean = 0.187 if run else (0.031 if stride else 0)
    with g.at(T((0, 0, hips)) @ R("X", lean) @ R("Z", 0.034 * wave)):
        # ---- long coat: skirts open in front over the white breeches, red turnbacks behind
        for h in (-1, 1):
            kick = (knees[h].y) * 0.42
            back = 0.10 + 0.13 * abs(swing) + (0.22 if run else 0) + max(0, kick) * 0.8
            fwd = min(0, knees[h].y * 1.22)
            low = -1.12 if not run else -0.98
            top_ = [(h * 0.50, -0.53, 0.28), (h * 1.045, -0.53, 0.28), (h * 1.045, 0.54, 0.28), (h * 0.02, 0.54, 0.28)]
            bot_ = [
                (h * 1.06, -0.60 + fwd, low + 0.16),
                (h * 1.19, -0.57 + fwd, low + 0.10),
                (h * 1.17, 0.66 + back, low),
                (h * 0.06, 0.68 + back, low),
            ]
            if hero:
                mid = [tuple(V(p).lerp(V(q_), 0.5) * 1.0 + V((h * 0.02, 0.0, 0))) for p, q_ in zip(top_, bot_)]
                loops = (top_, mid, bot_)
                for A, B in zip(loops, loops[1:]):
                    for i in range(3):
                        p, q_, r, s_ = V(A[i]), V(A[i + 1]), V(B[i + 1]), V(B[i])
                        nrm = (q_ - p).cross(s_ - p).normalized() * (0.05 * h)
                        out, inn = [p, q_, r, s_], [v - nrm * 1.6 for v in (p, q_, r, s_)]
                        s0 = g.verts(out + inn)
                        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7), (0, 4, 5, 1)):
                            g.face(f if h == -1 else f[::-1], coat, s0)

                # red turnbacks: the lower corners folded out and buttoned, front and rear
                def fold(edge, along, h0, w0):
                    """edge: (top, bottom) of the fold line; along: the other bottom corner."""
                    A_, B_ = V(edge[0]), V(edge[1])
                    C_ = B_.lerp(V(along), w0)
                    P_ = B_.lerp(A_, h0)
                    nrm = (A_ - B_).cross(C_ - B_).normalized()
                    if nrm.dot(V((h * 1.0, B_.y * 1.5, 0))) < 0:
                        nrm = -nrm
                    o_ = nrm * 0.112
                    tri = [B_ + o_, C_ + o_, P_ + o_]
                    if (tri[1] - tri[0]).cross(tri[2] - tri[0]).dot(nrm) < 0:
                        tri = tri[::-1]
                    s0 = g.verts(tri + [p_ - o_ * 0.6 for p_ in tri])
                    g.face((0, 1, 2), RED, s0)
                    for i_ in range(3):
                        g.face(((i_ + 1) % 3, i_, 3 + i_, 3 + (i_ + 1) % 3), RED_D, s0)
                    g.ball(P_.lerp((B_ + C_) / 2, 0.24) + o_ * 1.15, (0.055, 0.055, 0.055), GOLD, 8)

                fold((top_[1], bot_[1]), bot_[2], 0.62, 0.46)
                fold((top_[3], bot_[3]), bot_[2], 0.62, 0.52)
                for k in range(3):
                    p = V(top_[2]).lerp(V(bot_[2]), 0.18 + 0.22 * k)
                    g.ball((h * 1.10, p.y - 0.35, p.z), (0.04, 0.06, 0.06), GOLD, 8)
            else:
                for i in range(3):
                    pts = [top_[i], top_[i + 1], bot_[i + 1], bot_[i]]
                    g.panel(pts if h == -1 else pts[::-1], coat)
                pts = [
                    V(bot_[3]) + V((0, 0.02, 0)),
                    V(bot_[3]).lerp(V(bot_[2]), 0.38) + V((0, 0.02, 0)),
                    V(top_[3]).lerp(V(top_[2]), 0.2) + V((0, 0.02, -0.05)),
                ]
                g.panel(pts, RED, uv=((0, 0),) * 3)
        # ---- trunk
        if hero:
            for name in ("UpperTorso", "LowerTorso"):
                verts, faces, normals = soldiers.R15[name]
                g.solid([tuple(v) for v in verts], faces, normals, coat, bounds=(2, 1, 2))
            g.box((0, 0, 0.318), (2.07, 1.26, 0.255), white, 0.04)
            # white waistcoat, square lapels buttoned back in gold
            g.box((0, -0.495, 1.10), (0.46, 0.09, 1.62), "#fff4dc", 0.03)
            for k in range(5):
                g.ball((0, -0.548, 0.62 + k * 0.25), (0.045, 0.03, 0.045), GOLD, 8)
            for h in (-1, 1):
                prof = [(h * 0.20, 1.92), (h * 0.80, 1.92), (h * 0.86, 1.62), (h * 0.62, 0.60), (h * 0.24, 0.60)]
                pts = prof if h == 1 else prof
                f = [(x, -0.555, z) for x, z in pts]
                b = [(x, -0.49, z) for x, z in pts]
                s0 = g.verts(f + b)
                ids = tuple(range(5))
                g.face(ids[::-1] if h == 1 else ids, white, s0)
                for i in range(5):
                    j = (i + 1) % 5
                    q_ = (i, j, 5 + j, 5 + i)
                    g.face(q_ if h == 1 else q_[::-1], "#d9d6e4", s0)
                for k in range(5):
                    t = k / 4
                    g.ball((h * (0.735 - 0.17 * t), -0.572, 1.76 - 1.02 * t), (0.058, 0.035, 0.058), GOLD, 10)
                # crossed belts
                g.beam(
                    (h * 0.90, -0.592 + 0.012 * h, 1.97),
                    (-h * 0.80, -0.592 + 0.012 * h, 0.40),
                    0.23,
                    0.05,
                    "#ecd6a4",
                    0.022,
                )
                g.box((h * 0.875, 0, 2.015), (0.23, 1.20, 0.055), "#ecd6a4", 0.022)
                g.beam(
                    (h * 0.90, 0.552 - 0.012 * h, 1.97),
                    (-h * 0.80, 0.552 - 0.012 * h, 0.40),
                    0.23,
                    0.05,
                    "#ecd6a4",
                    0.022,
                )
            g.shine = True
            g.box((0, -0.655, 1.17), (0.36, 0.05, 0.36), BRASS, 0.03)
            g.ball((0, -0.685, 1.17), (0.10, 0.04, 0.12), HONEY, 10)
            g.shine = False
            # hide knapsack with the rolled greatcoat, and the cartridge box
            g.box((0, 0.86, 1.28), (1.46, 0.60, 1.10), "#a8662f", 0.10, 3)
            g.box((0, 0.90, 1.52), (1.50, 0.60, 0.62), "#8a4d24", 0.09, 3)
            g.tube((-0.86, 0.88, 1.98), (0.86, 0.88, 1.98), 0.235, NAVY_D, 14, smooth=True)
            for x in (-0.46, 0.46):
                g.box((x, 0.90, 1.30), (0.11, 0.66, 1.16), white, 0.03)
                g.tube((x - 0.07, 0.88, 1.98), (x + 0.07, 0.88, 1.98), 0.255, white, 14)
                g.box((x, 1.235, 1.22), (0.17, 0.05, 0.14), BRASS, 0.02)
            for h in (-1, 1):
                g.tube((h * 0.86, 0.88, 1.98), (h * 0.90, 0.88, 1.98), 0.16, "#3b57a8", 12)
            g.box((-0.42, 0.72, 0.30), (0.82, 0.36, 0.52), INK, 0.06)
            g.shine = True
            g.box((-0.42, 0.915, 0.34), (0.24, 0.04, 0.24), BRASS, 0.03)
            g.shine = False
            g.box((0, 0, 1.985), (1.36, 1.06, 0.21), RED, 0.055)
        else:
            g.box((0, 0, 1), (2, 1, 2), coat)
            F = -0.512
            g.panel([(-0.20, F, 0.30), (0.20, F, 0.30), (0.20, F, 1.93), (-0.20, F, 1.93)], "#fff4dc")
            for h in (-1, 1):
                pts = [(h * 0.20, F, 0.55), (h * 0.62, F, 0.55), (h * 0.86, F, 1.93), (h * 0.20, F, 1.93)]
                g.panel(pts if h == 1 else pts[::-1], white)
                for yy, sgn in ((F - 0.012, -1), (0.512, 1)):
                    pts = [(h * 0.72, yy, 1.98), (h * 0.98, yy, 1.98), (-h * 0.74, yy, 0.36), (-h * 0.98, yy, 0.36)]
                    g.panel(pts if h * sgn < 0 else pts[::-1], "#d9bd83" if h == 1 else "#e6cf9c")
            g.box((0, 0.82, 1.32), (1.40, 0.62, 1.10), "#9a5a2a")
            g.box((0, 0.84, 1.98), (1.66, 0.42, 0.36), NAVY_D)
        # ---- head
        with g.at(T((0, 0, 2.60)) @ R("X", -lean * 0.55) @ R("Z", -0.025 * wave)):
            g.box(
                (0, 0, 0),
                (1.2, 1.2, 1.2),
                skin,
                0.3 if hero else 0.266,
                8 if hero else 1,
                front=("head", a),
                smooth=hero,
            )
            if hero:
                g.box((0, 0.36, 0.065), (1.246, 0.561, 0.91), "#3b2530", 0.18, 3)
                for h in (-1, 1):
                    g.box((h * 0.574, 0.03, 0.03), (0.15, 0.55, 0.60), "#482a29", 0.066)
                    g.shine = True
                    g.tube(
                        (h * 0.60, -0.10, -0.16), (h * 0.66, -0.10, -0.16), 0.07, GOLD, 10
                    )  # the Guard's gold earring
                    g.shine = False
                _moustache(g, 1.08)
                # powdered queue
                g.beam((0, 0.62, -0.10), (0, 0.72, -0.62), 0.22, 0.20, "#d8d2cf", 0.06)
                g.box((0, 0.645, -0.24), (0.27, 0.25, 0.12), INK, 0.03)
            else:
                g.box((0, 0.365, 0.037), (1.18, 0.535, 0.792), "#3b2530")
            _bearskin(g, hero, phase)
        # ---- arms, the same swing as the line
        for h, side in ((-1, "Right"), (1, "Left")):
            carry = h == -1
            ang = -0.055 + h * 0.44 * wave if not carry else -0.243 + h * 0.038 * wave
            low = -1.32 if carry else ang - 0.104
            if aims:
                ang, low = (-1.05, -1.72) if carry else (-1.30, -1.66)
            x = h * 1.526
            S = V((x, 0, 1.75))
            E = S + V((0, 0.72 * sin(ang), -0.72 * cos(ang)))
            hand = E + V((0, 0.876 * sin(low), -0.876 * cos(low)))
            if hero:
                part_between(g, side + "UpperArm", E, S + V((0, 0, 0.193)), 0.985, 0.994, coat, 0.091)
                part_between(g, side + "LowerArm", hand, E, 0.987, 0.992, coat, 0.121)
                g.box(E, (1.004, 1.004, 1.004), coat, 0.105, 3)
                f = lambda t0, t1, w_, col, bev=0.04: g.beam(E.lerp(hand, t0), E.lerp(hand, t1), w_, w_, col, bev)
                f(0.56, 0.93, 1.045, RED)
                f(0.52, 0.58, 1.06, GOLD, 0.02)
                f(0.91, 0.97, 1.06, white, 0.02)
                d = (hand - E).normalized()
                u = d.cross(V((1, 0, 0)))
                for k in (-1, 0, 1):
                    g.ball(
                        E.lerp(hand, 0.75) - u * (0.54 if not carry else -0.54) + V((k * 0.24, 0, 0)),
                        (0.055, 0.055, 0.055),
                        GOLD,
                        8,
                    )
                with g.at(T(hand) @ R("X", -pi / 2 - lean if carry else low)):
                    body_part(g, side + "Hand", (0, 0, -0.086), (0.99, 0.994, 0.552 if carry else 0.381), skin)
                g.box((x, 0, 1.99), (1.03, 1.07, 0.17), RED, 0.055)
                g.box((x, 0, 2.085), (0.80, 0.86, 0.07), "#ee2a34", 0.03)
                for k in range(8):
                    g.tube(
                        (x + h * 0.49, k * 0.128 - 0.448, 1.70),
                        (x + h * 0.49, k * 0.128 - 0.448, 1.96),
                        0.070,
                        RED if k % 2 else "#c81c2b",
                        7,
                    )
                for k in range(7):
                    for y in (-0.51, 0.51):
                        g.tube(
                            (x + h * (0.42 - k * 0.13), y, 1.74),
                            (x + h * (0.42 - k * 0.13), y, 1.96),
                            0.066,
                            "#c81c2b" if k % 2 else RED,
                            6,
                        )
                g.shine = True
                g.box((x, 0, 2.02), (1.065, 1.105, 0.045), GOLD, 0.02)
                g.shine = False
            else:
                g.beam(E, (x, 0, 1.953), 0.98, 0.988, coat)
                g.box((x, 0, 1.94), (1.03, 1.05, 0.25), RED)
                g.beam(hand, E, 0.98, 0.989, coat)
                d = (hand - E).normalized()
                g.beam(hand - d * 0.40, hand - d * 0.02, 1.02, 1.02, RED)
                with g.at(T(hand) @ R("X", -pi / 2 - lean if carry else low)):
                    g.box((0, 0, -0.083), (0.98, 0.98, 0.523 if carry else 0.365), skin)
            if carry:
                with g.at(T(hand + V((0, -0.078, 0))) @ R("X", (pi / 2 if aims else 0) - lean + 0.024 * swing)):
                    if standard:
                        g.tube((0, 0, -2.54), (0, 0, 11.86), 0.114, WOOD, 10)
                        with g.at(T((0, 0, 11.86))):
                            soldiers.flag(g, a, 7.15, 5.27, phase)
                    else:
                        soldiers.weapon(g, a, hero)
    return g


# ------------------------------------------------------------------ crowds
def _riders(army, hero=False, phase=0, mode="stand", standard=False, slope=0):
    coat = army.partition(" ")[2] or "dark"
    return trooper(hero, phase, {"march": "walk", "charge": "gallop"}.get(mode, mode), standard, coat)


soldiers.enlist(
    "Guard",
    lambda army, *a, **k: guard(*a, **k),
    loops={"aim": 1, "level": 20},
    steps={"level": soldiers.STEP["march"]},
)
soldiers.enlist(
    "Cuirassier",
    _riders,
    loops=LOOP,
    steps={"gallop": TRAVEL["gallop"] / 2, "walk": TRAVEL["walk"] / 2},
    running=("gallop",),
)


def bank(what, mode, hero=False, standard=False, coat="dark"):
    """A collection with one mesh per frame of the loop. what: "trooper", "guard" or "horse". Built once per file."""
    period = LOOP[mode] if mode != "stand" else 1
    label = f"{what} {coat + ' ' if what != 'guard' else ''}{mode} {'hero' if hero else 'field'}{' colours' if standard else ''}"
    col = bpy.data.collections.get(label)
    if not col:
        col = bpy.data.collections.new(label)
        for k in range(period):
            t = k / period
            g = (
                guard(hero, t, mode, standard)
                if what == "guard"
                else trooper(hero, t, mode, standard, coat)
                if what == "trooper"
                else horse(hero, t, mode, coat)
            )
            g.finish(f"{label} {k:02d}", col)
    return col, period


def squadron(
    places,
    what="trooper",
    mode="gallop",
    hero=False,
    standard=False,
    coats=COAT_NAMES,
    name=None,
    collection=None,
    seed=3,
):
    """Instanced riders or guards on given places: a list of (x, y, z, yaw) or (x, y, z, yaw, phase in frames).
    Returns one carrier object per coat. Move the carriers TRAVEL[mode] studs per LOOP[mode] frames."""
    from random import Random

    r = Random(seed)
    groups = {}
    for p in places:
        coat = r.choice(coats) if what != "guard" else "dark"
        groups.setdefault(coat, []).append(p)
    out = []
    for coat, pts in groups.items():
        col, period = bank(what, mode, hero, standard, coat)
        me = bpy.data.meshes.new(name or col.name)
        me.from_pydata([p[:3] for p in pts], [], [])
        for key, vals in (
            ("heading", [p[3] for p in pts]),
            ("phase", [p[4] if len(p) > 4 else r.randrange(period) for p in pts]),
            ("dye", [r.uniform(-0.09, 0.09) for _ in pts]),
        ):
            me.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", vals)
        ob = object_in(me.name, me, collection)
        graph = bpy.data.node_groups.get("March • " + col.name) or pose_graph(col, period)
        ob.modifiers.new("Ranks", "NODES").node_group = graph
        out.append(ob)
    return out


# ------------------------------------------------------------------ Marengo and the people on him
NAP_Y, KID_Y = 0.05, 1.64  # where they sit along the horse's back


def _reel(name, make, period, beat, collection, parent=None):
    """One object that shows mesh number floor(beat.x) of a loop. beat is an empty whose x is keyed in frames of the loop."""
    bank_ = bpy.data.collections.new(name + " loop")
    for k in range(period):
        make(k / period, f"{name} {k:02d}", bank_)
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0, 0, 0)], [], [])
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    ob.parent = parent
    nt = bpy.data.node_groups.new(name + " loop", "GeometryNodeTree")
    nt.interface.new_socket(name="Point", in_out="INPUT", socket_type="NodeSocketGeometry")
    nt.interface.new_socket(name="Mesh", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = nt.nodes.new
    a, z, c, i, o, x, m = (
        N("NodeGroupInput"),
        N("NodeGroupOutput"),
        N("GeometryNodeCollectionInfo"),
        N("GeometryNodeInstanceOnPoints"),
        N("GeometryNodeObjectInfo"),
        N("ShaderNodeSeparateXYZ"),
        N("ShaderNodeMath"),
    )
    c.inputs["Collection"].default_value = bank_
    c.inputs["Separate Children"].default_value = c.inputs["Reset Children"].default_value = True
    i.inputs["Pick Instance"].default_value = True
    o.inputs["Object"].default_value = beat
    m.operation, m.inputs[1].default_value = "FLOORED_MODULO", period
    r = N("ShaderNodeMath")
    r.operation = "ROUND"
    L = nt.links.new
    L(o.outputs["Location"], x.inputs[0])
    L(x.outputs[0], r.inputs[0])
    L(r.outputs[0], m.inputs[0])
    L(m.outputs[0], i.inputs["Instance Index"])
    L(a.outputs[0], i.inputs["Points"])
    L(c.outputs[0], i.inputs["Instance"])
    L(i.outputs[0], z.inputs[0])
    for k, n in enumerate((a, o, x, r, m, c, i, z)):
        n.location = (k * 180, -120 * (k % 2))
    ob.modifiers.new("Loop", "NODES").node_group = nt
    return ob


def _legs(a, seat, plan, drop=None):
    """Sit an actor's own legs astride: every mesh on a leg is copied, thigh, shin and foot are carried to plan and hung on the seat.
    plan[h] = hip, knee, ankle in seat space and the turn of the foot. The standing legs leave the shot; the actor's file is untouched."""
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    W = a.mark.matrix_world.inverted()
    bone = lambda n: W @ a.arm.matrix_world @ a.arm.data.bones[n].head_local
    made = []
    for o in [o for o in a.col.all_objects if o.type == "MESH"]:
        side = "Right" if ("Right" in o.name or (o.parent_bone or "").startswith("Right")) else "Left"
        where = o.parent_bone if o.parent_type == "BONE" else o.name
        part = next((p for p in ("UpperLeg", "LowerLeg", "Foot") if p in where), None)
        if not part or "Arm" in where:
            continue
        h = -1 if side == "Right" else 1
        P = [bone(side + n) for n in ("UpperLeg", "LowerLeg", "Foot")]
        hip, knee, ankle, turn = plan[h]
        Q = [V(hip), V(knee), V(ankle)]

        def segment(i, hint):
            """Carries the rest segment i to its place, stretched between the joints only. What reaches past the far joint stays short."""
            d0, d1 = P[i + 1] - P[i], Q[i + 1] - Q[i]
            s = d1.length / d0.length
            f = lambda d, x: (lambda d, x: Matrix((x, d, x.cross(d))).transposed())(
                d.normalized(), (V(x) - d.normalized() * V(x).dot(d.normalized())).normalized()
            )
            F, B, L0, L1 = f(d1, hint), f(d0, (1, 0, 0)).transposed(), d0.length, d1.length

            def go(p):
                x, l, u = B @ (p - P[i])
                l = l if l < 0 else l * s if l < L0 else L1 + (l - L0) * (0.55 if i == 0 else 1)
                return Q[i] + F @ V((x, l, u))

            return go

        d = Q[1] - Q[0]
        carry = {
            "UpperLeg": segment(0, (-d.y * h, d.x * h, 0)),
            "LowerLeg": segment(1, (1, 0.12 * h, 0)),
            "Foot": lambda p, F=T(Q[2]) @ R("Z", turn[0] * h) @ R("X", turn[1]) @ T(-P[2]): F @ p,
        }
        e = o.evaluated_get(deps)
        pts = [W @ e.matrix_world @ v.co for v in e.data.vertices]
        me = o.data.copy()
        assert len(pts) == len(me.vertices), o.name
        kill = set()
        if drop and "gear" in o.name:  # his boots, spurs and coat skirts are one mesh: sort its loose pieces
            for isle in _islands(me):
                kind = drop([pts[i] for i in isle])
                if kind is None:
                    kill |= set(isle)
                else:
                    for i in isle:
                        pts[i] = carry[kind](pts[i])
        else:
            pts = [carry[part](p) for p in pts]
        for v, p in zip(me.vertices, pts):
            v.co = p
        if kill:
            import bmesh

            b = bmesh.new()
            b.from_mesh(me)
            b.verts.ensure_lookup_table()
            bmesh.ops.delete(b, geom=[b.verts[i] for i in kill], context="VERTS")
            b.to_mesh(me)
            b.free()
        if (
            drop and "gear" not in o.name and part != "Foot"
        ):  # the picture on his legs is painted for standing: breeches white, boots black
            got = _texels(o)[1]
            pick = (max if part == "UpperLeg" else min)(
                (c for c in got if got[c][0] > 0.04 * sum(q[0] for q in got.values())), key=sum
            )
            uv = me.uv_layers.active.data
            for u in uv:
                u.uv = got[pick][1]
        me.update()
        n = bpy.data.objects.new(o.name + " astride", me)
        for c in o.users_collection:
            c.objects.link(n)
        n.parent = seat
        made.append(n)
        bpy.data.objects.remove(o)
    return made


def _islands(me):
    par = list(range(len(me.vertices)))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    seen = {}
    for v in me.vertices:  # the parts are split along their seams: weld by position
        k = tuple(round(x, 4) for x in v.co)
        if k in seen:
            par[f(v.index)] = f(seen[k])
        else:
            seen[k] = v.index
    for e in me.edges:
        par[f(e.vertices[0])] = f(e.vertices[1])
    out = {}
    for v in me.vertices:
        out.setdefault(f(v.index), []).append(v.index)
    return list(out.values())


# hip, knee, ankle in the saddle's space (origin on the seat), then the foot's turn out and its pitch
NAP_LEGS = {
    h: ((h * 0.50, 0.0, -0.30), (h * 1.62, -1.02, -0.66), (h * 1.70, -0.66, -1.60), (0.16, 0.06)) for h in (-1, 1)
}
KID_LEGS = {
    h: ((h * 0.62, 0.0, -0.36), (h * 1.86, -0.62, -0.86), (h * 1.92, -0.20, -1.98), (0.22, 0.22)) for h in (-1, 1)
}


def _skirt(phase, mode, two):
    """The coat spread over his thighs and the saddle, as points in saddle space. Returns verts, faces."""
    w, s = tau * phase, 1.0 if mode == "gallop" else 0.2
    legs = [(V(NAP_LEGS[h][0]), V(NAP_LEGS[h][1])) for h in (-1, 1)]

    def ground(x, y):
        """Height of what lies under the cloth."""
        z = -3.0
        if abs(x) < 1.30:  # horse, housing and seat
            e = max(0.0, abs(x) - 0.76) / 0.54
            z = 0.10 + (max(0.0, y - 0.55) * 0.05) - 0.46 * (1 - sqrt(max(0.0, 1 - e * e)))
        for a, b in legs:
            d = b - a
            d2 = V((d.x, d.y))
            t = (V((x - a.x, y - a.y))).dot(d2) / d2.length_squared
            if -0.3 < t < 1.42:
                off = abs((x - a.x) * d2.y - (y - a.y) * d2.x) / d2.length
                if off < 0.62:
                    top = (
                        a.z
                        + d.z * min(t, 1.05)
                        + 0.57
                        - 0.42 * (1 - sqrt(max(0.0, 1 - (max(0, off - 0.30) / 0.32) ** 2)))
                        - max(0.0, t - 1.15) * 1.5
                    )
                    z = max(z, top)
        return z

    n, m, L = 40, 11, 1.62
    _top, rows = [], []
    for i in range(n + 1):
        a = radians(-34 + 248 * i / n)  # from his left front edge round the back to the right one, seen from above
        c_, s_ = cos(a), sin(a)
        k = (abs(c_ / 1.02) ** 6 + abs(s_ / 0.56) ** 6) ** (-1 / 6)
        p = V((c_ * k, s_ * k, 0.13))
        o = V((c_ / 1.02**2 * 0.9, s_ / 0.56**2 * 0.30, 0)).normalized()
        back = max(0.0, s_) ** 1.5
        ray = [p]
        for j in range(1, m + 1):
            u = j / m
            ds = L * (1 - 0.10 * abs(sin(a * 2)) - 0.30 * ease(0.5 - 1.4 * s_)) / m
            lift = 0.05
            if not two and back > 0:
                lift += back * s * u * u * (0.42 + 0.20 * sin(w - 2.6 * u - 0.6 * c_))
            elif s > 0.5:
                lift += 0.05 * u * (1 + sin(w - 2 * u + 3 * a))
            best = None
            for q_ in range(29):  # the steepest fall that stays above what is underneath
                th = radians(76 - 5 * q_)
                e = ray[-1] + (o * cos(th) - V((0, 0, 1)) * sin(th)) * ds
                if e.z >= ground(e.x, e.y) + lift:
                    best = e
                    break
            ray.append(best or ray[-1] + o * ds)
        rows.append(ray)
    for _ in range(2):  # cloth is stiff: relax the folds
        new = [[p.copy() for p in r] for r in rows]
        for i in range(len(rows)):
            for j in range(1, m + 1):
                near = [
                    rows[x][y] for x, y in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if 0 <= x <= n and y <= m
                ]
                q_ = rows[i][j].lerp(sum(near, V()) / len(near), 0.45)
                q_.z = max(q_.z, ground(q_.x, q_.y) + 0.035)
                new[i][j] = q_
        rows = new
    return rows


def _coat(phase, name, col, mode, two, mat, uv_out, uv_in):
    rows = _skirt(phase, mode, two)
    n, m = len(rows), len(rows[0])
    N = []
    for i in range(n):
        for j in range(m):
            du = rows[min(n - 1, i + 1)][j] - rows[max(0, i - 1)][j]
            dv = rows[i][min(m - 1, j + 1)] - rows[i][max(0, j - 1)]
            q = du.cross(dv)
            q = -q if q.z < 0 else q
            N.append(q.normalized() * 0.075)
    top = [p for r in rows for p in r]
    vs = top + [p - q for p, q in zip(top, N)]
    k = n * m
    fs, tint = [], []
    for i in range(n - 1):
        for j in range(m - 1):
            a, b, c, d = i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1
            f = (a, d, c, b) if (vs[d] - vs[a]).cross(vs[b] - vs[a]).z > 0 else (a, b, c, d)
            fs += [f, tuple(q + k for q in f[::-1])]
            tint += [0, 1]
    rim = (
        [(i * m + m - 1, (i + 1) * m + m - 1) for i in range(n - 1)]
        + [(j, j + 1) for j in range(m - 1)]
        + [((n - 1) * m + j, (n - 1) * m + j + 1) for j in range(m - 1)]
    )
    for a, b in rim:
        fs.append((a, b, b + k, a + k))
        tint.append(1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    uv = me.uv_layers.new(name="UVMap").data
    for p, t in zip(me.polygons, tint):
        p.use_smooth = len(p.vertices) == 4 and p.index < 2 * (n - 1) * (m - 1)
        for l in p.loop_indices:
            uv[l].uv = uv_in if t else uv_out
    col.objects.link(bpy.data.objects.new(name, me))


def _texels(o):
    """Colours used by a mesh with a palette picture: {colour: [area, a uv that has it]}."""
    me = o.data
    mat = me.materials[0]
    img = next(n.image for n in mat.node_tree.nodes if n.type == "TEX_IMAGE")
    W, H = img.size
    px, uv, got = img.pixels[:], me.uv_layers.active.data, {}
    for p in me.polygons:
        u = sum((uv[l].uv for l in p.loop_indices), V((0, 0))) / len(p.loop_indices)
        k = (int(u.y % 1 * H) * W + int(u.x % 1 * W)) * 4
        c = tuple(round(x, 2) for x in px[k : k + 3])
        got.setdefault(c, [0, tuple(u)])[0] += p.area
    return mat, got


def _cloth_uvs(o):
    """The coat's light and dark cloth in the palette picture of one of his gear meshes."""
    mat, got = _texels(o)
    cloth = sorted((c for c in got if c[2] > c[0] and 0.35 < sum(c) / 3 < 0.9), key=lambda c: -got[c][0])
    return mat, got[cloth[0]][1], got[min(cloth, key=sum)][1]


def _stirrups(g):
    for h in (-1, 1):
        a = V(NAP_LEGS[h][2])
        with g.at(T(a + V((h * 0.03, -0.20, -0.26))) @ R("Z", 0.16 * h) @ R("X", 0.10)):
            g.shine = True
            g.box((0, 0, -0.055), (1.26, 0.40, 0.09), GOLD, 0.03)
            for k in (-1, 1):
                g.beam((k * 0.60, 0, -0.05), (k * 0.60, 0.04, 0.60), 0.075, 0.19, GOLD, 0.025)
            g.box((0, 0.04, 0.62), (1.26, 0.19, 0.09), GOLD, 0.03)
            g.shine = False
        g.beam((h * 1.32, 0.02, -0.55), a + V((h * -0.42, -0.14, 0.42)), 0.07, 0.20, CRIMSON_D, 0.02)


def ride(
    s, napoleon=None, passenger=None, mode="gallop", at=(0, 0, 0), yaw=0, phase=None, coat="grey", peek=1, monogram=True
):
    """Napoleon on his horse Marengo, with a kid behind him if passenger is given.

    napoleon, passenger: actors already made with s.actor(...); None for napoleon makes him here.
    phase: None plays the loop from frame 1, a number starts it there (0..1), a function f -> loops ties it to the distance:
    phase=lambda f: distance(f) / TRAVEL["gallop"].
    monogram: False leaves the N off his saddle cloth (for a mirrored horse).
    peek: 1 the kid leans out and looks past his left shoulder, -1 the right one, 0 straight behind him.
    Returns root (the empty to key, on the ground under the horse), horse, saddle, seat (his), pillion (the kid's), napoleon, passenger."""
    from types import SimpleNamespace

    period, scene = LOOP[mode], s.s
    turn = phase if callable(phase) else (lambda f: (phase or 0) + (f - 1) / period)
    host = scene.collection

    def empty(name, parent=None, at_=(0, 0, 0)):
        e = bpy.data.objects.new(name, None)
        host.objects.link(e)
        e.empty_display_size, e.parent, e.location = 0.6, parent, at_
        return e

    root = empty("Marengo", None, at)
    root.rotation_euler.z = yaw
    beat = empty("Marengo beat")
    saddle, seat, pillion = empty("Saddle", root), empty("Napoleon's seat", root), empty("Pillion", root)
    a, kid = napoleon or s.actor("Napoleon", (0, 0, 0)), passenger
    first, last = scene.frame_start, scene.frame_end + 1

    # ---- how the saddle, his seat and the kid's seat move
    def frames(t):
        q = Pose(mode, t)
        c = q.c
        M = q.M @ T((0, NAP_Y, SEAT))
        # he gives with the horse: half its rocking, a hair of bounce
        up = 0.02 + 0.45 * c["seat"]
        S = T(M.translation + V((0, 0, up - 0.05))) @ R(
            "X", radians(3.5 if mode == "gallop" else 0.5) + c["pitch"] * 0.55
        )
        p, b = q.M @ q.back((0, KID_Y, BACK + 0.20)), q.M @ q.back((0, KID_Y + 0.4, BACK + 0.20))
        slope = atan2(b.z - p.z, b.y - p.y)
        K = (
            T(p + V((0.18 * peek, 0, 0.8 * c["seat"] - 0.03 * abs(peek))))
            @ R("X", radians(1.5) + 0.35 * slope)
            @ R("Y", radians(18) * peek)
        )
        return M, S, K

    def put(e, f, M):
        e.location, e.rotation_euler = M.translation, M.to_euler()
        e.keyframe_insert("location", frame=f)
        e.keyframe_insert("rotation_euler", frame=f)

    for f in range(first, last + 1):
        t = turn(f)
        k = round((t % 1) * period) % period
        beat.location = (k, 0, 0)
        beat.keyframe_insert("location", frame=f)
        for e, m_ in zip((saddle, seat, pillion), frames(k / period)):
            put(e, f, m_)
    for e, kind in ((beat, "CONSTANT"), (saddle, "LINEAR"), (seat, "LINEAR"), (pillion, "LINEAR")):
        for fc in fcurves(e):
            for p in fc.keyframe_points:
                p.interpolation = kind

    # ---- the horse
    def make(t, name, col):
        q = Pose(mode, t)
        q.tail_drop = 0.42 if kid and mode == "gallop" else 0.0
        q.monogram = monogram
        horse(True, t, mode, coat, "marengo", None, q).finish(name, col)

    animal = _reel("Marengo body", make, period if mode != "stand" else 1, beat, host, root)

    # ---- the riders: hips on the seat, their own legs astride
    def mount(actor, e, legs, on, drop=None):
        actor.mark.parent, actor.mark.rotation_euler = None, (0, 0, 0)
        actor.mark.matrix_parent_inverse = Matrix.Identity(4)
        actor.mark.location = (0, 0, 0)
        bpy.context.view_layer.update()
        hip = (actor.arm.matrix_world @ actor.arm.data.bones["LowerTorso"].head_local).z
        made = _legs(actor, on, legs, drop)
        actor.mark.parent, actor.mark.location = e, (0, 0, -hip)
        return made

    gear = next(o for o in a.col.all_objects if "gear" in o.name and "Left Leg" in o.name)
    mat, light, dark = _cloth_uvs(gear)

    def piece(pts):
        """Boot cuffs go with the shin, soles and spurs with the foot, coat skirts are made anew."""
        z0, z1 = min(p.z for p in pts), max(p.z for p in pts)
        return (
            None if z1 > 1.25 else "LowerLeg" if z0 > 0.6 else "Foot"
        )  # the pointed boot tops stay behind too: they stab the bent knee

    mount(a, seat, NAP_LEGS, saddle, piece)
    skirts = _reel(
        "Napoleon coat skirts",
        lambda t, name, col: _coat(t, name, col, mode, bool(kid), mat, light, dark),
        period if mode == "gallop" else 1,
        beat,
        a.col,
        saddle,
    )
    g = Mesh(True)
    _stirrups(g)
    irons = g.finish("Marengo stirrups", host)
    irons.parent = saddle
    if kid:
        croup = empty("Croup", pillion)
        kid.rig.stance = kid.rig.toe = 0
        kid.rig.pose(face=kid.rig.state.get("face"))
        mount(kid, pillion, KID_LEGS, croup)
        hold_on(kid, frames, peek)
    return SimpleNamespace(
        root=root,
        horse=animal,
        saddle=saddle,
        seat=seat,
        pillion=pillion,
        napoleon=a,
        passenger=kid,
        coat=skirts,
        beat=beat,
    )


def hold_on(kid, frames, peek=1):
    """Both arms round him, hands clamped on the outside of his arms, face turned out to where he can see what is coming.
    The grip is given in Napoleon's own space (origin at his hips), so it stays on him whichever way the kid leans."""
    near, far = V((2.62, -0.30, 0.80)), V((2.36, 0.30, 1.50))  # the arm on the side the kid leans to, and the other one
    if not peek:
        near = far = V((2.58, 0.05, 0.95))
    grip = {1: near, -1: V((-far.x, far.y, far.z))} if peek >= 0 else {1: far, -1: V((-near.x, near.y, near.z))}
    rig = kid.rig
    look = dict(head=(2, -9 * peek, 16 * peek), torso=(3, 0, 0), face=rig.state.get("face"))
    rig.pose(**look)
    _, S, K = frames(0.25)
    # from the kid's torso space to the horse's: seat of the kid, his floor mark, his scale
    own = K @ T(kid.mark.location) @ kid.root.matrix_basis @ kid.arm.matrix_parent_inverse @ rig.state["Mt"]
    aim = {h: own.inverted() @ S @ p for h, p in grip.items()}
    out = V((0.9, 0.3, -0.5))
    rig.pose(
        right_hand=tuple(aim[-1]),
        left_hand=tuple(aim[1]),
        right_pole=(-out.x, out.y, out.z),
        left_pole=tuple(out),
        **look,
    )
    return aim
