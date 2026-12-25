"""King Leonidas, King Xerxes and the golden throne.

leonidas(s, pos, yaw=0, mood=None, shield=True, spear=True)       moods: neutral, fierce, sly, shocked, shut
xerxes(s, pos, yaw=0, mood=None, staff=True, torch=False)         moods: neutral, arrogant, shocked, shut
    -> actors: s.gesture and s.face work, generals.act changes the face, the lips follow who = "Leonidas" or "Xerxes"
arms(s, a, right=(x, y, z), left=(x, y, z), f=1)        hands to a place in his own space (chest y -0.6, shoulders z 1.75, eyes z 2.7);
                                                        what he holds is put upright. Call it again for later frames
upright(s, a, "spear", (frame, direction), ...)         aims what he holds (x his left, y behind him, z up)
show(a, "shield", False)                                shield, spear, staff or torch in or out of the picture
breeze(s, a, power=0.16)                                wind in the cloak
throne(s, pos, yaw) -> root                             seated(s, a, root) puts him on it; afterwards move the throne, not him
fire(s, at, size)                                       the flame of a torch, with its light

With helmet_on=True the eyes of Leonidas are in deep shade: give him a lamp on the face, or push the helmet up when he talks."""

import random
from functools import lru_cache
from math import cos, pi, sin, tau
from types import SimpleNamespace

import bpy
from mathutils import Matrix
from mathutils import Vector as V

from engine.anim import R, T, empty, key, object_in
from engine.colour import rgb
from engine.mesh import cube
from library.armies.cavalry import mix, outline
from library.armies.crowd import pose_graph
from library.people import generals
from library.people.faces import SKIN
from library.people.greeks import men
from library.people.greeks.form import Fig, Oval, aim, lerp, smooth, spline
from library.people.greeks.gear import (
    aspis,
    black_beard,
    bracer,
    chest,
    cuirass,
    dory,
    fist,
    flames,
    greave,
    helmet,
    math_gauss,
    torch,
)
from library.people.greeks.men import _cloak, _strip, stance, strap_free

DROP = (
    "Cocked hat",
    "Hair",
    "Scarlet tunic",
    "Sash and tails",
    "Regimental cuff",
    "Sabre",
    "Collar",
    "UpperTorso",
    "LowerTorso",
    "Boot shaft",
    "Boot",
    "Epaulette",
    "LeftFoot",
    "RightFoot",
)
GOLD_, GOLD_D, GOLD_L = "#eda62e", "#8e5414", "#ffd873"


def hang(a, g, bone, name, collection=None):
    ob = g.finish(name)
    generals._hang(a, ob, bone, name)
    a.extra.setdefault(name, []).append(ob)
    return ob


def _rest(hips=(0, 0, 0)):
    """A frame in the rig's rest space, for the cloak and the skirt."""
    p = dict(stance("stand"))
    p.update(hips=hips, blow=0.05, sway=0.0)
    return SimpleNamespace(p=p, B=T(hips), back=V((0, 1, 0)), right=V((1, 0, 0)))


def _cape(a, L, tile, trim, floor, roll, disc, width=1.0, wind=0.55, name="cloak"):
    """A cloak with a shape for the wind: a.wind.value 0 to 1 (Leonidas and Xerxes keep it moving a little by themselves)."""

    def make(blow, phase):
        fr = _rest()
        fr.p["blow"] = blow
        g = Fig(True)
        _cloak(g, fr, True, phase, L, tile, width, trim, floor, roll, disc)
        return g

    g, w = make(0.05, 0.0), make(wind, 0.3)
    w2 = make(wind * 0.6, 0.75)
    ob = hang(a, g, "UpperTorso", name)
    ob.shape_key_add(name="Basis")
    for n, q in (("Wind", w), ("Gust", w2)):
        k = ob.shape_key_add(name=n)
        k.data.foreach_set("co", [x for v in q.v for x in v])
    a.wind, a.gust = ob.data.shape_keys.key_blocks["Wind"], ob.data.shape_keys.key_blocks["Gust"]
    return ob


def breeze(s, a, power=0.16, seed=1, period=34):
    """The cloak breathes in the wind for the whole shot. power 0 to 1."""
    for k, ph in ((a.wind, 0.0), (a.gust, 1.7)):
        for f in range(1, s.n + 8, 6):
            k.value = max(0.0, power * (0.55 + 0.45 * sin(f * tau / period + ph + seed)))
            k.keyframe_insert("value", frame=f)


def _apron(a, hero=True, n=13, cloth="kingcloak", tips=GOLD_L):
    """Leather strips and red cloth, one half on each thigh, so they follow the legs."""
    for h, side in ((-1, "Right"), (1, "Left")):
        g = Fig(True)
        o = Oval(1.09, 0.60, 6.0)

        def P(u, v, off=0.0):
            s_ = h * u * o.length
            x, y = o.at(s_)
            k = 1 + 0.10 * v + 0.022 * sin(u * 40) * v
            return V((x * k + off * x * 0.5, y * (k + 0.05 * v) + off * (1 if y > 0 else -1), 0.14 - 1.08 * v))

        g.sheet(
            lambda u, v: P(u, v),
            30,
            6,
            lambda u, v: mix("#9a8a92", "#ffffff", 0.5 + 0.5 * sin(u * 40)),
            cloth,
            lambda u, v: (0.12 + 0.76 * u, 0.40 - 0.39 * v),
            flip=h < 0,
        )
        for row, (L, off, k) in enumerate(((0.84, 0.05, 11), (0.46, 0.10, 11))):
            for i in range(k):
                u = (i + 0.5) / k
                p, q = P(u, 0, off), P(u, L / 1.08, off)
                e = P(min(1, u + 0.02), 0.3, off) - P(max(0, u - 0.02), 0.3, off)
                g.stamp(_strip(True, L, 0.255, row == 0), aim(p + V((0, 0, 0.0)), p - q, e * h))
        hang(a, g, side + "UpperLeg", "apron")


def _beard(rich=True):
    """Dark, full, pointed, the moustache one piece. Head space (middle of the head)."""
    g = Fig(True)
    r = random.Random(6)
    K, L_ = "#1c1210", "#4b3026"
    # what lies below: cheeks, jaw and chin in one dark block, with room for the lips
    rows = [
        (-0.475, 0.600, -0.648, -0.25),
        (-0.62, 0.585, -0.690, -0.18),
        (-0.74, 0.470, -0.745, -0.28),
        (-0.88, 0.330, -0.775, -0.42),
        (-1.02, 0.190, -0.770, -0.52),
        (-1.16, 0.060, -0.745, -0.62),
    ]
    g.hull(
        [
            [
                V((w * x, yf + (yb - yf) * t, z))
                for x, t in (
                    (-1, 0.75),
                    (-1, 0.30),
                    (-0.80, 0.06),
                    (-0.4, 0),
                    (0.4, 0),
                    (0.80, 0.06),
                    (1, 0.30),
                    (1, 0.75),
                    (0.7, 1),
                    (-0.7, 1),
                )
            ][::-1]
            for z, w, yf, yb in rows
        ][::-1],
        K,
        smooth=True,
    )
    for h in (-1, 1):
        g.hull(
            [
                [V((h * (0.615 - 0.03 * (j == 1)), y0 + (y1 - y0) * j, z)) for j in (0, 1)]
                + [V((h * 0.50, y0 + (y1 - y0) * j, z)) for j in (1, 0)]
                for z, y0, y1 in ((0.10, -0.44, -0.14), (-0.20, -0.60, -0.10), (-0.52, -0.66, -0.14))
            ],
            K,
            smooth=False,
        )
    tip = V((0.02, -0.86, -1.36))

    def strand(p, q, e, rad, c):
        g.cord(spline([p, q, e], 4), [rad * k for k in (0.35, 0.80, 1.05, 1.08, 1.0, 0.85, 0.62, 0.36, 0.06)], c, 6)

    for row in range(7):
        n = 19 - row * 2
        for i in range(n):
            t = (i + 0.5 * (row % 2) + 0.25) / n * 2 - 1
            w = 0.60 - 0.050 * row
            x = t * w
            z = -0.40 - 0.100 * row - 0.05 * (1 - abs(t))
            y = -0.660 - 0.030 * row + 0.16 * abs(t) ** 5
            if abs(x) < 0.27 and z > -0.545:
                continue  # the mouth
            p = V((x, y, z))
            e = p.lerp(tip, 0.60 + 0.06 * row) + V(
                (r.uniform(-0.02, 0.02), 0.02 * r.random() - 0.02, r.uniform(-0.05, 0.03))
            )
            e.y = min(e.y, y - 0.03)
            m = p.lerp(e, 0.5) + V((x * 0.12, -0.075, 0.0))
            strand(p, m, e, 0.062 - 0.004 * row, mix(K, L_, r.uniform(0, 1.0) ** 1.2))
    for h in (-1, 1):
        for i in range(6):
            z = 0.06 - 0.105 * i
            strand(
                V((h * 0.615, -0.50 - 0.02 * i, z)),
                V((h * 0.625, -0.58 - 0.02 * i, z - 0.12)),
                V((h * (0.60 - 0.02 * i), -0.60 - 0.025 * i, z - 0.26)),
                0.062,
                mix(K, L_, r.uniform(0, 0.8)),
            )
        for i in range(6):  # the moustache: strands from the middle out and down over the corners
            p = V((h * 0.028 * i, -0.685 - 0.012 * (i % 2), -0.268 + 0.012 * i))
            q = V((h * (0.17 + 0.030 * i), -0.722, -0.283 + 0.013 * i))
            e = V((h * (0.300 + 0.018 * i), -0.690, -0.470 + 0.016 * i))
            strand(p, q, e, 0.036, mix(K, L_, 0.10 + 0.16 * i))
    g.cord(
        [V((x, -0.695 - 0.02 * (1 - (x / 0.2) ** 2), -0.248 - 0.25 * x * x)) for x in (-0.20, -0.1, 0, 0.1, 0.2)],
        [0.034, 0.044, 0.046, 0.044, 0.034],
        K,
        8,
    )
    for i in range(3):
        strand(
            V(((i - 1) * 0.07, -0.70, -0.535)),
            V(((i - 1) * 0.06, -0.745, -0.60)),
            V(((i - 1) * 0.04, -0.76, -0.70)),
            0.045,
            mix(K, L_, 0.3),
        )
    return g


def _long_hair():
    """Black plaits of a Spartan over neck and shoulders. Head space."""
    g = Fig(True)
    r = random.Random(3)
    K, L_ = "#1a1110", "#4a2f26"
    g.rbox((0, 0.10, 0.44), (1.25, 1.10, 0.40), K, 0.18, 4)
    g.rbox((0, 0.36, 0.02), (1.27, 0.58, 1.12), K, 0.18, 4)
    o = Oval(0.655, 0.655, 3.6)
    for i in range(27):
        s_ = lerp(0.88, 2 * o.length - 0.88, i / 26)
        s_ = s_ if s_ <= o.length else s_ - 2 * o.length
        x, y = o.at(s_)
        L = 0.70 + 0.55 * smooth((y + 0.3) / 0.8) + r.uniform(-0.06, 0.06)
        c = mix(K, L_, r.uniform(0, 0.8))
        pts = [
            V((x * 0.75, y * 0.75, 0.55)),
            V((x, y, 0.36)),
            V((x * 1.05, y * 1.05, 0.0)),
            V((x * 1.03, y * 1.06, -0.30)),
        ]
        if y > -0.05:
            pts += [V((x * 1.0, y * 1.08 + 0.04, -0.55)), V((x * 0.98, y * 1.06 + 0.12, -0.55 - L * 0.45))]
        else:
            pts += [V((x * 1.02, y * 1.05, -0.50))]
        k = spline(pts, 5)
        g.cord(
            k,
            [
                0.085 * (0.8 + 0.28 * abs(sin(j * 0.95))) * (1 if j < len(k) - 4 else (len(k) - j) / 5 + 0.1)
                for j in range(len(k))
            ],
            c,
            7,
        )
    return g


def _gold_cuirass():
    """The king's cuirass: gilded, with a Greek key round the waist, scrolls on the chest and a sun."""
    g = Fig(True)
    g.stamp(cuirass(True, False, "#dd9630"))
    with g.metal():
        for s_ in (-1, 1):
            for _k, (cx, cz, r0, n) in enumerate(((0.47, 1.52, 0.24, 20), (0.80, 0.98, 0.15, 16))):
                g.cord(
                    [
                        chest(
                            s_ * (cx + (r0 - r0 * 0.85 * i / n) * cos(i * 0.50 + 1.2)),
                            cz + (r0 - r0 * 0.85 * i / n) * sin(i * 0.50 + 1.2),
                            0.012,
                        )
                        for i in range(n)
                    ],
                    0.022,
                    GOLD_L,
                    6,
                )
            g.cord(
                [
                    chest(s_ * (0.10 + 0.86 * t), 1.05 - 0.10 * sin(t * pi) + 0.42 * t * t * 0.3, 0.012)
                    for t in [i / 16 for i in range(17)]
                ],
                0.020,
                GOLD_L,
                6,
            )
            g.cord(
                [
                    chest(s_ * (0.98 - 0.06 * sin(t * pi * 2)), 0.40 + 1.3 * t, 0.012)
                    for t in [i / 16 for i in range(17)]
                ],
                0.020,
                GOLD_L,
                6,
            )
        c = chest(0, 1.66, 0.05)
        m = aim(c, (0, -1, 0.10))
        with g.at(m):
            g.turned([(-0.05, 0.25), (0.0, 0.25), (0.035, 0.22), (0.045, 0.10)], "#b8761e", 28)
            for t in [tau * i / 16 for i in range(16)]:
                g.hull(
                    [
                        [
                            V((q * cos(t) - w * sin(t), q * sin(t) + w * cos(t), z)),
                            V((q * cos(t) + w * sin(t), q * sin(t) - w * cos(t), z)),
                            V((q * cos(t), q * sin(t), z + 0.035)),
                        ]
                        for q, w, z in ((0.07, 0.030, 0.045), (0.235, 0.004, 0.030))
                    ],
                    GOLD_L,
                    smooth=False,
                )
            g.ball((0, 0, 0.055), (0.085, 0.085, 0.05), "#fff0b8", 14)
    # the key round the waist: red ground, gold lines
    pts = [chest(x, 0.36, 0.012) for x in [-0.97 + 1.94 * i / 24 for i in range(25)]]
    g.loft(
        [[p + V((0, 0, -0.13)), p + V((0, -0.035, -0.13)), p + V((0, -0.035, 0.13)), p + V((0, 0, 0.13))] for p in pts],
        "#7d0f18",
    )
    back = [V((x, 0.62 + 0.03, 0.36)) for x in (0.97, 0.5, 0, -0.5, -0.97)]
    g.loft(
        [
            [p, p + V((0, 0.06, 0)), p + V((0, 0.06, 0.26)), p + V((0, 0, 0.26))]
            for p in [q - V((0, 0, 0.13)) for q in back]
        ],
        "#7d0f18",
    )
    with g.metal():
        for z in (0.22, 0.50):
            g.cord(
                [chest(x, z, 0.03) for x in [-0.98 + 1.96 * i / 24 for i in range(25)]]
                + [V((1.10, 0.0, z))]
                + [V((x, 0.69, z)) for x in (0.95, 0.4, -0.4, -0.95)]
                + [V((-1.10, 0.0, z))],
                0.030,
                GOLD_L,
                6,
                closed=True,
            )
        n = 9
        w = 1.86 / n
        for i in range(n):
            x0 = -0.93 + i * w
            q = [(0, 1), (0, 0), (0.80, 0), (0.80, 0.72), (0.36, 0.72), (0.36, 0.34)]
            g.cord([chest(x0 + a * w, 0.275 + b * 0.165, 0.052) for a, b in q], 0.017, GOLD_L, 5)
            g.cord([chest(x0, 0.44, 0.052), chest(x0 + w, 0.44, 0.052)], 0.017, GOLD_L, 5)
    return g


def _limbs(a, metal="#dd9630", trim=GOLD_L):
    """Greaves, sandals, bracers, shoulder strips."""
    for h, side in ((-1, "Right"), (1, "Left")):
        g = Fig(True)
        g.stamp(greave(True, metal), T((h * 0.5, 0, -1.72)) @ Matrix.Diagonal((1.02, 1.02, 0.90, 1)))
        hang(a, g, side + "LowerLeg", "greaves")
        g = Fig(True)
        g.stamp(men._foot(True), T((h * 0.5, 0, -2.04)) @ Matrix.Diagonal((1.03, 1.03, 1.02, 1)))
        hang(a, g, side + "Foot", "sandals")
        g = Fig(True)
        g.stamp(bracer(True, metal, trim), T((h * 1.5, 0, 0.20)) @ Matrix.Diagonal((1.02, 1.02, 0.90, 1)))
        with g.metal():
            g.cord(
                [V((h * 1.5 + 0.10 * cos(t), -0.575, 0.48 + 0.10 * sin(t))) for t in [tau * i / 14 for i in range(14)]],
                0.022,
                trim,
                6,
                closed=True,
            )
        hang(a, g, side + "LowerArm", "bracers")
        g = Fig(True)
        with g.at(T((h * 1.5, 0, 1.98))):
            g.rbox((0, 0, -0.14), (1.06, 1.08, 0.40), "#f0e4e4", 0.14, 3, "cloak")
            for row, (L, o) in enumerate(((0.62, 0.0), (0.36, 0.045))):
                for j in range(5):
                    g.stamp(
                        _strip(True, L, 0.185, row == 0),
                        T((h * (0.55 + o), (j - 2) * 0.19, -0.12)) @ R("Y", -h * 0.10) @ R("Z", h * pi / 2),
                    )
                for x in (-0.36, -0.12, 0.12, 0.36):
                    for f in (-1, 1):
                        g.stamp(
                            _strip(True, L - 0.03, 0.215, row == 0),
                            T((x, f * (0.55 + o), -0.13)) @ R("X", f * 0.10) @ R("Z", 0 if f < 0 else pi),
                        )
            with g.metal():
                g.cord(
                    [
                        V((0.55 * cos(t) * k, 0.56 * sin(t) * k, -0.10))
                        for t, k in [
                            (tau * i / 32, (abs(cos(tau * i / 32)) ** 5 + abs(sin(tau * i / 32)) ** 5) ** (-1 / 5))
                            for i in range(32)
                        ]
                    ],
                    0.045,
                    trim,
                    7,
                    closed=True,
                )
        hang(a, g, side + "UpperArm", "shoulder strips")


# ================================================================ hands and what they hold
def bone_space(a, bone):
    """Rest space (origin between the hips, unscaled) as carried by a bone at the current frame -> world."""
    pb = a.arm.pose.bones[bone]
    return a.arm.matrix_world @ pb.matrix @ T((0, pb.bone.length, 0)) @ a.rest[bone]


def _hands(a, skin, rings=0):
    """Fists with fingers instead of the blocks. The bar they close round runs along Y when the arm hangs, so it is upright when the forearm points forward."""
    bpy.context.view_layer.update()
    a.palm = {}
    for h, side in ((-1, "Right"), (1, "Left")):
        o = next(o for o in a.col.all_objects if o.type == "MESH" and side + "Hand" in o.name)
        o.hide_render = True
        m = bone_space(a, side + "Hand").inverted() @ o.matrix_world
        q = [m @ v.co for v in o.data.vertices]
        c = sum(q, V()) / len(q)
        c.x = h * 1.5
        c.y = 0
        g = Fig(True)
        g.rbox(c + V((0, 0, 0.14)), (0.90, 0.90, 0.34), skin, 0.12, 3, "skin")
        fist(g, c + V((0, 0, -0.04)), (0, 1, 0), (0, 0, -1), skin)
        a.palm[side] = c + V((0, 0, -0.04))
        if rings:
            with g.metal():
                for i, gem in ((0, "#2f7fe0"), (2, "#e02a3c"), (3, "#35c26a")):
                    y = (i - 1.5) * 0.222
                    p = c + V((0, y, -0.24))
                    g.rbox(p + V((0, 0, 0.05)), (0.885, 0.085, 0.50), GOLD_L, 0.035, 2)
                    g.ball(p + V((-h * 0.0, 0, -0.215)), (0.075, 0.070, 0.045), gem, 10)
                    g.ball(p + V((h * 0.45, 0, 0.0)), (0.045, 0.070, 0.075), gem, 10)
        hang(a, g, side + "Hand", "fist")


def _give(a, g, name, side, bone=None):
    """A thing for the hand: its mesh stands along Z with the grip at the origin."""
    ob = g.finish(name)
    generals._hang(a, ob, bone or side + "Hand", name)
    a.extra[name] = [ob]
    a.things = getattr(a, "things", {})
    a.things[name] = (ob, side)
    ob.matrix_basis = T(a.palm[side]) @ R("X", pi / 2)
    return ob


def upright(s, a, name, *beats):
    """beats (frame, (x, y, z)): at these frames the thing points this way, whatever the arm does (x to his left, y behind him, z up). Shields: the way the face looks, y must be negative or positive, not 0."""
    ob, side = a.things[name]
    for f, d in beats:
        s.s.frame_set(f)
        B = bone_space(a, ob.parent_bone)
        U = bone_space(a, "LowerTorso")
        d = V(d)
        if name == "shield":
            W = U @ _shield_at(a, U, d)
        else:
            hand = U.inverted() @ (B @ a.palm[side])
            W = U @ aim(hand, d, (1, 0, 0))
        L = B.inverted() @ W
        ob.rotation_mode = "QUATERNION"
        q = L.to_quaternion()
        ob.location = L.to_translation()
        ob.rotation_quaternion = q
        key(ob, f, location=ob.location, rotation_quaternion=q)
    s.s.frame_set(1)


def _shield_at(a, U, d):
    hand = U.inverted() @ (bone_space(a, "LeftHand") @ a.palm["Left"])
    y = -d.normalized()
    x = y.cross(V((0, 0, 1))).normalized()
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = hand + d.normalized() * 0.52 + V((0, 0, -0.10))
    return m


def arms(s, a, right=None, left=None, f=1):
    """Hand places in rest space (chest y -0.6, shoulders z 1.75, eyes z 2.7); what he holds is put upright again."""
    if right:
        generals.hand_to(s, a, "Right", (f, right))
    if left:
        generals.hand_to(s, a, "Left", (f, left))
    for n, (_ob, _side) in a.things.items():
        upright(s, a, n, (f, a.aims.get(n, (0, 0, 1))))


def show(a, name, on=True):
    """Shield, spear, staff or torch in or out of the picture."""
    for o in a.extra.get(name, []):
        o.hide_render = o.hide_viewport = not on


# ================================================================ King Leonidas
def leonidas(s, pos, yaw=0, mood=None, shield=True, spear=True, helmet_on=False, wind=0.16):
    a, _ = generals._man(
        s,
        "Leonidas",
        pos,
        yaw,
        mood or "neutral",
        DROP,
        {k: SKIN["leonidas"] for k in ("red", "skin", "cream", "iron", "boot", "hide", "white", "gold")},
    )
    k = 1.18 / 1.22
    a.root.scale = [x * k for x in a.root.scale]
    a.root.location.z *= k
    g = Fig(True)
    g.stamp(_gold_cuirass())
    g.rbox((0, -0.02, 2.13), (0.66, 0.62, 0.30), "#e9b58a", 0.10, tile="skin")
    men._baldric(g, True)
    hang(a, g, "UpperTorso", "cuirass")
    _apron(a)
    _limbs(a)
    _hands(a, "#eec39c")
    _cape(a, 3.62, "kingcloak", "#c98a22", -1.93, ("#970c17", "#b51822"), "#ffd15c", 1.06)
    H = T((0, 0, 2.62))
    g = Fig(True)
    g.stamp(_beard(), H)
    hang(a, g, "Head", "moustache")
    if not helmet_on:
        g = Fig(True)
        g.stamp(_long_hair(), H)
        hang(a, g, "Head", "hair")
    g = Fig(True)
    g.stamp(
        helmet(True, "cross", True), H @ (T((0, 0.24, 0.43)) @ R("X", -0.93) if not helmet_on else T((0, 0, -0.09)))
    )
    hang(a, g, "Head", "helmet")
    g = Fig(True)
    g.stamp(aspis(True, True))
    _give(a, g, "shield", "Left", "LeftLowerArm")
    g = Fig(True)
    g.stamp(dory(True, 3.0, 9.2, True))
    _give(a, g, "spear", "Right")
    a.aims = dict(shield=(0.36, -1, 0.0), spear=(-0.03, -0.02, 1))
    show(a, "shield", shield)
    show(a, "spear", spear)
    arms(
        s,
        a,
        (-1.76, -0.88, 0.92) if spear else (-1.72, -0.10, 0.06),
        (1.42, -0.92, 0.80) if shield else (1.72, -0.10, 0.06),
    )
    breeze(s, a, wind)
    return a


# ================================================================ King Xerxes
_RO = Oval(1.07, 0.585, 4.6)


def _royal_skirt():
    g = Fig(True)
    n = 72
    seg = 6

    def P(u, v):
        x, y = _RO.at((u * 2 - 1) * _RO.length)
        w = sin(u * tau * 13 + 0.6)
        k = 1 + 0.30 * v + 0.028 * v * w
        d = 1 + 0.62 * v + 0.05 * v * w
        return V((x * k, y * d + 0.05 * v, lerp(0.42, -1.86, v**1.02) + 0.025 * w * v))

    def part(v0, v1, rows, tile):
        for i in range(n):
            s0 = (i * seg / n) % 1
            s1 = s0 + seg / n
            for j in range(rows):
                a, b = lerp(v0, v1, j / rows), lerp(v0, v1, (j + 1) / rows)
                q = [(i / n, b, s0), ((i + 1) / n, b, s1), ((i + 1) / n, a, s1), (i / n, a, s0)]
                st = g.verts(P(u, v) for u, v, _ in q)
                g.face((0, 1, 2, 3), "#ffffff", st, tile, [(s_, 1 - (v - v0) / (v1 - v0)) for _, v, s_ in q], True)
                g.col[-4:] = [
                    (*rgb(mix("#83789a", "#ffffff", 0.55 + 0.45 * sin(u * tau * 13 + 0.6) * min(1, v * 2.5))), 1.0)
                    for u, v, _ in q
                ]

    part(0, 0.5, 5, "royal")
    part(0.5, 1, 6, "royalhem")
    g.sheet(lambda u, v: P(u, 1).lerp(V((0, 0.05, -1.82)), v), n, 1, "#2a1238", flip=True)
    _front_band(g, lambda t: P(0.5, 0.05 + 0.90 * t) + V((0, -0.035, 0)), 6)
    return g


def _front_band(g, P, n, w=0.17):
    pts = [P(i / 14) for i in range(15)]
    strap_free(g, [p + V((0, 0, 0)) for p in pts], w, 0.035, "#9a1a30")
    with g.metal():
        for h in (-1, 1):
            g.cord([p + V((h * w, -0.03, 0)) for p in pts], 0.034, GOLD_L, 6)
        for i in range(n):
            _rosette(g, P((i + 0.5) / n) + V((0, -0.05, 0)), (0, -1, 0.05), 0.115)


def _rosette(g, p, n, r, gem="#e02a3c"):
    with g.metal(), g.at(aim(p, n)):
        g.turned([(-0.02, r), (0.015, r), (0.030, r * 0.86), (0.030, r * 0.5)], GOLD_, 16)
        for t in [tau * i / 8 for i in range(8)]:
            g.ball((r * 0.62 * cos(t), r * 0.62 * sin(t), 0.030), (r * 0.25, r * 0.25, 0.022), GOLD_L, 6)
        g.ball((0, 0, 0.035), (r * 0.30, r * 0.30, 0.035), gem, 8)


@lru_cache(None)
def crown():
    """Tall fluted gold crown. Head space."""
    g = Fig(True)
    n = 120
    F = 20

    def ring(z, r, d=0.045):
        return [
            V(
                (
                    (r + d * abs(cos(F / 2 * tau * i / n)) ** 0.7) * cos(tau * i / n),
                    (r + d * abs(cos(F / 2 * tau * i / n)) ** 0.7) * sin(tau * i / n),
                    z,
                )
            )
            for i in range(n)
        ]

    with g.metal():
        g.hull(
            [
                ring(z, r, d)
                for z, r, d in (
                    (0.36, 0.70, 0.0),
                    (0.62, 0.70, 0.0),
                    (0.64, 0.655, 0.06),
                    (1.2, 0.695, 0.065),
                    (1.66, 0.775, 0.07),
                    (1.68, 0.83, 0.0),
                    (1.84, 0.85, 0.0),
                    (1.85, 0.74, 0.0),
                    (1.60, 0.70, 0.0),
                )
            ],
            lambda k, i, p: (
                mix(GOLD_D, GOLD_L, 0.30 + 0.55 * abs(cos(F / 2 * tau * i / n)) ** 0.8) if 2 <= k <= 4 else "#f0ad35"
            ),
            smooth=True,
            caps=False,
        )
        for z, r in ((0.36, 0.72), (0.63, 0.725), (1.69, 0.845), (1.84, 0.855)):
            g.cord(
                [V((r * cos(tau * i / 48), r * sin(tau * i / 48), z)) for i in range(48)], 0.036, GOLD_L, 8, closed=True
            )
        for i in range(18):
            t = tau * i / 18
            g.ball((0.86 * cos(t), 0.86 * sin(t), 1.765), (0.05, 0.05, 0.05), "#fff3c8", 8)
    for i in range(14):
        t = tau * i / 14 - pi / 2
        _rosette(g, (0.715 * cos(t), 0.715 * sin(t), 0.495), (cos(t), sin(t), 0), 0.115, ("#2f7fe0", "#e02a3c")[i % 2])
    g.turned([(1.60, 0.70), (1.70, 0.55), (1.76, 0.02)], "#4a1670", 32)
    return g


def _curled_hair():
    """Rolled black curls round the back of the head, down to the shoulders. Head space."""
    g = Fig(True)
    K, L_ = "#15100f", "#3c2c28"
    g.rbox((0, 0.12, 0.10), (1.26, 1.06, 1.10), K, 0.2, 4)
    o = Oval(0.655, 0.655, 3.8)
    n0 = 22
    for row in range(8):
        k = 1.0 + 0.030 * row
        z = 0.30 - 0.142 * row
        for i in range(n0 - (row % 2)):
            s_ = lerp(0.86, 2 * o.length - 0.86, (i + 0.5 * (row % 2)) / (n0 - 1))
            s_ = s_ if s_ <= o.length else s_ - 2 * o.length
            x, y = o.at(s_)
            y2 = y * k + 0.05 * row * (y > 0)
            nrm = V((x if abs(x) > 0.60 else 0.3 * x, y if abs(y) > 0.60 else 0.2 * y, 0)).normalized()
            u = V((0, 0, 1)).cross(nrm)
            c = V((x * k, y2, z))
            g.cord(
                [
                    c
                    + (u * cos(q * 0.74 + i + row) + V((0, 0, 1)) * sin(q * 0.74 + i + row)) * 0.088 * (1 - q / 13)
                    + nrm * (0.035 + 0.006 * q)
                    for q in range(12)
                ],
                0.036,
                mix(K, L_, ((i * 5 + row * 3) % 7) / 6),
                5,
            )
    g.hull(
        [
            [V((x * w, 0.40 + y * d, z)) for x, y in outline(1, 1, 1, 0.5, 0.5, 3)]
            for z, w, d in ((-0.86, 0.56, 0.30), (-0.6, 0.66, 0.40), (0.1, 0.64, 0.33))
        ],
        K,
        smooth=True,
    )
    return g


def _royal_tunic():
    g = Fig(True)
    n = 60
    seg = 3
    zs = [-0.02 + 2.0 * k / 8 for k in range(9)]
    o = Oval(1.045, 0.565, 4.8)
    for i in range(n):
        s0 = (i * seg / n) % 1
        s1 = s0 + seg / n
        for a, b in zip(zs, zs[1:]):
            q = [(i, a, s0), (i + 1, a, s1), (i + 1, b, s1), (i, b, s0)]
            st = g.verts(
                V((*[c * (1 + 0.03 * smooth((z - 1.0) / 0.6)) for c in o.at((k / n * 2 - 1) * o.length)], z))
                for k, z, _ in q
            )
            g.face((0, 1, 2, 3), "#ffffff", st, "royal", [(s_, (z + 0.02) / 2.0) for _, z, s_ in q], True)
    g.hull(
        [
            [V((x * k, y * k, z)) for x, y in [o.at((i / 40 * 2 - 1) * o.length) for i in range(40)]]
            for z, k in ((1.97, 1.03), (2.05, 0.96), (2.10, 0.70))
        ],
        "#7a2a90",
        smooth=True,
    )
    _front_band(g, lambda t: V((0, -0.60, 0.46 + 1.05 * t)), 3)
    # broad gold collar in three rows, belt with a great rosette
    with g.metal():
        for k, (r, c) in enumerate(
            ((0.60, GOLD_L), (0.74, "#2f6fd0"), (0.88, GOLD_), (1.00, "#c4283a"), (1.10, GOLD_L))
        ):
            pts = [
                V(
                    (
                        min(0.98, r * 1.02) * sin(t),
                        (-0.60 - 0.02 if abs(t) < 1.2 else -0.50) * 1.0 if cos(t) > 0.25 else 0.60 * -cos(t) * 1.0,
                        2.10 - 0.055 * k - 0.62 * r * max(0, cos(t)) ** 1.3 * 0.9,
                    )
                )
                for t in [-1.32 + 2.64 * i / 40 for i in range(41)]
            ]
            g.cord(pts, 0.060, c, 7, flat=0.7)
        for i in range(13):
            t = -1.05 + 2.1 * i / 12
            g.ball(
                (1.10 * 0.94 * sin(t), -0.63, 1.86 - 0.62 * 1.10 * cos(t) ** 1.3 * 0.9 - 0.10),
                (0.055, 0.045, 0.075),
                GOLD_L,
                8,
            )
        ring = lambda z, k: [V((*(c * k for c in o.at((i / 48 * 2 - 1) * o.length)), z)) for i in range(48)]
        g.hull([ring(0.20, 1.06), ring(0.48, 1.06)], "#b0263a", smooth=True, caps=False)
        for z in (0.20, 0.48):
            g.cord(ring(z, 1.065), 0.040, GOLD_L, 7, closed=True)
    _rosette(g, (0, -0.655, 0.34), (0, -1, 0), 0.24, "#2f7fe0")
    for h in (-1, 1):
        for x in (0.42, 0.70, 0.95):
            _rosette(g, (h * x, -0.625, 0.34), (0, -1, 0), 0.10)
    return g


def _sleeves(a):
    for h, side in ((-1, "Right"), (1, "Left")):
        g = Fig(True)
        o = Oval(0.545, 0.55, 4.6)
        n = 36

        def tube_(z0, z1, k0, k1, tile, bend=1.0, seg=3):
            for i in range(n):
                s0 = (i * seg / n) % 1
                s1 = s0 + seg / n
                for j in range(4):
                    a_, b_ = j / 4, (j + 1) / 4
                    q = [(i, a_, s0), (i + 1, a_, s1), (i + 1, b_, s1), (i, b_, s0)]
                    st = g.verts(
                        V(
                            (
                                h * 1.5 + o.at((k / n * 2 - 1) * o.length)[0] * lerp(k0, k1, t**bend),
                                o.at((k / n * 2 - 1) * o.length)[1] * lerp(k0, k1, t**bend),
                                lerp(z0, z1, t),
                            )
                        )
                        for k, t, _ in q
                    )
                    g.face((0, 1, 2, 3), "#ffffff", st, tile, [(s_, t) for _, t, s_ in q], True)

        tube_(0.95, 2.02, 1.0, 1.0, "royal")
        g.hull(
            [
                [V((h * 1.5 + x * k, y * k, z)) for x, y in [o.at((i / 32 * 2 - 1) * o.length) for i in range(32)]]
                for z, k in ((2.0, 1.0), (2.08, 0.94), (2.12, 0.70))
            ],
            "#7a2a90",
            smooth=True,
        )
        with g.metal():
            for z, k in ((2.04, 1.0), (1.55, 1.01), (1.35, 1.01)):
                g.cord(
                    [V((h * 1.5 + x * k, y * k, z)) for x, y in [o.at((i / 32 * 2 - 1) * o.length) for i in range(32)]],
                    0.045,
                    GOLD_L,
                    7,
                    closed=True,
                )
        for x, y in (
            (h * 0.56, 0),
            (h * 0.56, 0.28),
            (h * 0.56, -0.28),
            (0, -0.57),
            (-0.28, -0.57),
            (0.28, -0.57),
            (0, 0.57),
        ):
            _rosette(g, (h * 1.5 + x, y, 1.45), (x, y, 0), 0.10)
        hang(a, g, side + "UpperArm", "sleeve")
        g = Fig(True)
        n = 36
        tube_(0.30, 1.12, 1.36, 1.0, "royalcuff", 0.6)
        g.sheet(
            lambda u, v: V(
                (
                    h * 1.5 + o.at((u * 2 - 1) * o.length)[0] * lerp(1.34, 0.8, v),
                    o.at((u * 2 - 1) * o.length)[1] * lerp(1.34, 0.8, v),
                    0.305 + 0.25 * v,
                )
            ),
            36,
            2,
            "#2a1238",
            flip=True,
        )
        with g.metal():
            g.cord(
                [
                    V((h * 1.5 + x * 1.36, y * 1.36, 0.30))
                    for x, y in [o.at((i / 36 * 2 - 1) * o.length) for i in range(36)]
                ],
                0.050,
                GOLD_L,
                8,
                closed=True,
            )
            for z, c in ((0.20, GOLD_), (0.30, "#2f7fe0")):
                g.cord(
                    [
                        V((h * 1.5 + x * 0.93, y * 0.93, z))
                        for x, y in [o.at((i / 32 * 2 - 1) * o.length) for i in range(32)]
                    ],
                    0.065,
                    c,
                    8,
                    closed=True,
                )
        hang(a, g, side + "LowerArm", "wide sleeve")
        g = Fig(True)
        with g.at(T((h * 0.5, 0, -2.04))):
            g.rbox((0, -0.10, 0.20), (0.98, 1.26, 0.38), "#d8941f", 0.14, 4, "goldwork")
            g.rbox((0, -0.10, 0.05), (1.02, 1.32, 0.10), "#5a1f6e", 0.04)
            g.cord([V((0, -0.60, 0.26)), V((0, -0.70, 0.32)), V((0, -0.68, 0.42))], [0.13, 0.09, 0.03], "#e0a030", 8)
        hang(a, g, side + "Foot", "shoes")


def _staff():
    g = Fig(True)
    L, up = 3.05, 3.35
    with g.metal():
        g.turned([(-L, 0.05), (-L + 0.10, 0.11), (-L + 0.5, 0.075), (up, 0.070)], GOLD_, 12)
        for z in (-2.0, -0.62, 0.62, 2.2, 3.1):
            g.turned([(z - 0.07, 0.075), (z, 0.13), (z + 0.07, 0.075)], GOLD_L, 14)
        g.turned([(up, 0.07), (up + 0.16, 0.19), (up + 0.30, 0.24), (up + 0.36, 0.17)], GOLD_L, 16)
        g.ball((0, 0, up + 0.62), (0.30, 0.30, 0.30), GOLD_, 20)
        for t in [tau * i / 8 for i in range(8)]:
            g.cord(
                [
                    V((0.305 * sin(q) * cos(t), 0.305 * sin(q) * sin(t), up + 0.62 + 0.305 * cos(q)))
                    for q in [pi * i / 14 for i in range(15)]
                ],
                0.022,
                GOLD_L,
                5,
            )
        g.ball((0, 0, up + 0.98), (0.10, 0.10, 0.12), "#e02a3c", 12)
    return g


def xerxes(s, pos, yaw=0, mood=None, staff=True, torch=False, wind=0.10):
    """torch=True: a burning torch in the right hand instead of the staff."""
    a, _ = generals._man(
        s,
        "Xerxes",
        pos,
        yaw,
        mood or "neutral",
        DROP,
        {k: SKIN["xerxes"] for k in ("red", "skin", "cream", "iron", "boot", "hide", "white", "gold")},
    )
    k = 1.25 / 1.22
    a.root.scale = [x * k for x in a.root.scale]
    a.root.location.z *= k
    g = Fig(True)
    g.stamp(_royal_tunic())
    g.rbox((0, -0.02, 2.13), (0.66, 0.62, 0.30), "#dcb088", 0.10, tile="skin")
    hang(a, g, "UpperTorso", "tunic")
    g = Fig(True)
    g.stamp(_royal_skirt())
    hang(a, g, "LowerTorso", "skirt")
    _sleeves(a)
    _hands(a, "#e2b78f", 1)
    _cape(a, 3.72, "royalhem", "#eda62e", -2.0, ("#6a1b7a", "#8a349c"), None, 1.16, 0.40, "cloak")
    H = T((0, 0, 2.60))
    g = Fig(True)
    g.stamp(black_beard(True, True), H)
    hang(a, g, "Head", "moustache")
    g = Fig(True)
    g.stamp(_curled_hair(), H)
    g.stamp(crown(), H @ T((0, 0.01, 0.0)))
    with g.metal():
        for h in (-1, 1):
            g.cord(
                [
                    V((h * 0.735, -0.34 + 0.10 * cos(t), 2.26 + 0.10 * sin(t)))
                    for t in [tau * i / 14 for i in range(14)]
                ],
                0.032,
                GOLD_L,
                7,
                closed=True,
            )
    hang(a, g, "Head", "crown")
    a.aims = dict(staff=(-0.02, -0.02, 1), torch=(-0.05, -0.18, 1))
    g = Fig(True)
    g.stamp(_staff())
    _give(a, g, "staff", "Right")
    g = Fig(True)
    g.stamp(kings_torch())
    t = _give(a, g, "torch", "Right")
    show(a, "staff", staff and not torch)
    show(a, "torch", torch)
    if torch:
        a.fire = fire(s, (0, 0, 1.45), 1.25, t)
    arms(
        s,
        a,
        (-1.72, -1.05, 1.75) if torch else (-1.74, -0.92, 0.95) if staff else (-1.74, -0.08, 0.06),
        (1.74, -0.08, 0.06),
    )
    breeze(s, a, wind, 3)
    return a


@lru_cache(None)
def kings_torch():
    g = Fig(True)
    g.stamp(torch(True))
    with g.metal():
        for z in (-0.9, -0.5, 0.45):
            g.turned([(z, 0.09), (z + 0.05, 0.13), (z + 0.10, 0.09)], GOLD_L, 12)
    return g


def fire(s, at=(0, 0, 0), size=1.0, parent=None, light=1.0, seed=0, period=20):
    """A burning flame with its light, looped. at: the mouth of the torch. Returns the carrier (a point object, can be parented)."""
    name = "Greek flame"
    col = bpy.data.collections.get(name)
    if not col:
        col = bpy.data.collections.new(name)
        for k in range(period):
            g = Fig(True)
            flames(g, (0, 0, 0), 1.0, k / period, 3)
            g.finish(f"{name} {k:02d}", col)
    me = bpy.data.meshes.new("Flame")
    me.from_pydata([(0, 0, 0)], [], [])
    for n, v in (("heading", 0.0), ("phase", float(seed * 7 % period)), ("dye", 0.0)):
        me.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", [v])
    o = object_in("Flame", me)
    o.modifiers.new("Ranks", "NODES").node_group = bpy.data.node_groups.get("March • " + name) or pose_graph(
        col, period
    )
    o.location = at
    o.scale = (size,) * 3
    o.parent = parent
    o.visible_shadow = False
    if light:
        d = bpy.data.lights.new("Torch light", "POINT")
        d.color = (1.0, 0.50, 0.16)
        d.shadow_soft_size = 0.35
        q = object_in("Torch light", d)
        q.parent = o
        q.location = (0, 0, 0.9)
        r = random.Random(seed)
        for f in range(1, s.n + 3, 3):
            d.energy = 420 * light * r.uniform(0.78, 1.18)
            d.keyframe_insert("energy", frame=f)
        o["light"] = q.name
    return o


# ================================================================ the golden throne
def throne(s, pos, yaw=0, step=True):
    """Gold throne of Persia with lion feet, a high back with the winged sun and a footstool. root["seat"]: height of the seat. sit(s, a, throne) puts a king in it."""
    root = empty("Golden throne", pos, yaw)
    Z = 2.25
    root["seat"] = Z
    g = Fig(True)
    W, D = 1.92, 1.45

    def rail(a, b, w, d, tile="goldwork", c="#ffffff"):
        with g.at(
            aim((V(a) + V(b)) / 2, V(b) - V(a), (1, 0, 0) if abs((V(b) - V(a)).normalized().x) < 0.9 else (0, 1, 0))
        ):
            g.solid(
                *cube((w, d, (V(b) - V(a)).length), 0.05, 3),
                c,
                bounds=(w, d, (V(b) - V(a)).length),
                tile=tile,
                smooth=True,
            )

    with g.metal():
        for h in (-1, 1):
            for y, _f in ((-D, 1), (D, 1)):  # turned legs that end in lions' paws
                x = h * W
                with g.at(T((x, y, 0))):
                    g.turned(
                        [
                            (0.62, 0.17),
                            (0.72, 0.24),
                            (0.82, 0.17),
                            (0.95, 0.27),
                            (1.12, 0.29),
                            (1.25, 0.19),
                            (1.34, 0.26),
                            (1.44, 0.26),
                            (1.52, 0.18),
                            (1.70, 0.24),
                            (Z - 0.22, 0.26),
                        ],
                        GOLD_,
                        20,
                    )
                    g.hull(
                        [
                            [V((q * cos(t), dy + e * sin(t), z)) for t in [tau * i / 14 for i in range(14)]]
                            for z, q, e, dy in (
                                (0.10, 0.30, 0.34, -0.10),
                                (0.28, 0.27, 0.30, -0.05),
                                (0.48, 0.19, 0.21, 0.0),
                                (0.66, 0.17, 0.18, 0.0),
                            )
                        ],
                        GOLD_,
                        smooth=True,
                    )
                    for i in range(4):
                        u = (i - 1.5) * 0.145
                        g.ball((u, -0.36 + 0.05 * abs(i - 1.5), 0.13), (0.085, 0.17, 0.12), GOLD_L, 10)
                        g.cord(
                            [V((u, -0.50 + 0.05 * abs(i - 1.5), 0.13)), V((u, -0.57 + 0.05 * abs(i - 1.5), 0.05))],
                            [0.035, 0.008],
                            "#fff4d0",
                            6,
                        )
                    g.turned([(0.0, 0.40), (0.05, 0.42), (0.10, 0.38)], GOLD_D, 20)
            rail((h * W, -D, 1.12), (h * W, D, 1.12), 0.16, 0.22)
            rail((h * W, -D, Z - 0.10), (h * W, D, Z - 0.10), 0.34, 0.30)
            # arm rests: a post, a rail and a lion's head in front
            with g.at(T((h * W, -D + 0.10, Z))):
                g.turned([(0.0, 0.15), (0.16, 0.21), (0.34, 0.12), (0.72, 0.12), (0.90, 0.20), (1.02, 0.15)], GOLD_, 16)
            rail((h * W, -D - 0.05, Z + 1.12), (h * W, D, Z + 1.12), 0.40, 0.24)
            _lion(g, T((h * W, -D - 0.24, Z + 1.16)))
            rail((h * W, D, 0.62), (h * W, D + 0.55, Z + 6.75), 0.36, 0.32)  # back posts, leaning
            with g.at(T((h * W, D + 0.56, Z + 6.85))):
                g.turned([(-0.10, 0.24), (0.04, 0.30), (0.16, 0.16), (0.24, 0.13)], GOLD_L, 16)
                g.ball((0, 0, 0.50), (0.29, 0.29, 0.29), GOLD_, 18)
                g.turned([(0.76, 0.10), (0.98, 0.003)], GOLD_L, 10)
        rail((-W, -D, Z - 0.10), (W, -D, Z - 0.10), 0.34, 0.30)
        rail((-W, D, Z - 0.10), (W, D, Z - 0.10), 0.34, 0.30)
        rail((-W, -D, 1.12), (W, -D, 1.12), 0.16, 0.22)
        for i in range(9):
            x = -W + 0.38 + i * (2 * W - 0.76) / 8
            g.cord([V((x, -D, 1.22)), V((x, -D, 1.55)), V((x, -D, Z - 0.25))], [0.055, 0.10, 0.055], GOLD_L, 8)
    # the back: blue cloth in a gold frame, the winged sun above it
    back = lambda x, z, off=0.0: V((x, D + 0.55 * (z - 0.62) / (Z + 6.13) - off, z))
    z0, z1 = Z + 0.55, Z + 6.25
    g.sheet(
        lambda u, v: back((u - 0.5) * 2 * (W - 0.15), lerp(z0, z1 - 0.1, v), 0.10 + 0.05 * sin(u * pi) * sin(v * pi)),
        12,
        12,
        "#ffffff",
        "cushion",
    )
    g.sheet(lambda u, v: back((0.5 - u) * 2 * (W - 0.15), lerp(z0, z1 - 0.1, v), -0.10), 4, 4, "#ffffff", "goldwork")
    with g.metal():
        for z, w in ((z0, 0.30), (z1, 0.36)):
            rail(back(-W, z), back(W, z), w, 0.30)
        top = [
            back(x, z1 + 0.20 + 0.62 * (1 - (x / W) ** 2) ** 0.8, 0) for x in [-W + 2 * W * i / 24 for i in range(25)]
        ]
        g.loft(
            [
                [p + V((0, -0.13, 0.0)), p + V((0, 0.13, 0)), V((p.x, p.y + 0.13, z1)), V((p.x, p.y - 0.13, z1))]
                for p in top
            ],
            GOLD_,
            smooth=False,
        )
        g.cord(top, 0.10, GOLD_L, 8)
        c = back(0, z1 + 0.30, 0.17)
        with g.at(aim(c, (0, -1, 0.08))):
            g.turned([(-0.05, 0.40), (0.05, 0.40), (0.09, 0.34), (0.06, 0.28), (0.13, 0.20), (0.15, 0.02)], GOLD_L, 28)
        for h in (-1, 1):  # wings in three rows of feathers
            for row, (n, L, col) in enumerate(((9, 0.62, GOLD_L), (8, 0.46, "#2f6fd0"), (7, 0.30, "#c4283a"))):
                for i in range(n):
                    x = 0.46 + i * 0.165
                    p = c + V((h * x, -0.03 * row, 0.16 - 0.016 * i * i * 0.35))
                    q = p + V((h * 0.16, 0, -1.25 * L * (1 - 0.045 * i)))
                    g.cord([p, p.lerp(q, 0.5), q], [0.070, 0.082, 0.030], col, 6, flat=0.5)
            g.cord(
                [c + V((h * x, -0.06, 0.14 - 0.006 * (x * 6) ** 2 * 0.35)) for x in (0.35, 0.7, 1.05, 1.4, 1.70)],
                [0.10, 0.10, 0.085, 0.07, 0.03],
                GOLD_,
                8,
            )
    # seat: a thick cushion with tassels
    g.rbox((0, -0.02, Z - 0.02), (2 * W - 0.20, 2 * D - 0.10, 0.20), "#8a5a20", 0.04)
    g.rbox((0, -0.05, Z + 0.10), (2 * W - 0.36, 2 * D - 0.12, 0.30), "#ffffff", 0.13, 5, "cushion")
    for h in (-1, 1):
        g.cord(
            [
                V((h * (W - 0.2), -D - 0.02, Z + 0.10)),
                V((h * (W - 0.2), -D - 0.10, Z - 0.10)),
                V((h * (W - 0.2), -D - 0.20, Z - 0.45)),
            ],
            [0.05, 0.05, 0.11],
            "#e8a62e",
            8,
        )
    if step:  # the footstool
        F = Z - 0.95 * 1.03
        y0 = -3.15
        root["stool"] = F
        g.rbox((0, y0, F - 0.10), (2.9, 1.75, 0.20), "#ffffff", 0.05, 3, "goldwork")
        g.rbox((0, y0, F - 0.02), (2.6, 1.5, 0.10), "#ffffff", 0.04, 3, "cushion")
        with g.metal():
            for h in (-1, 1):
                for q in (-1, 1):
                    with g.at(T((h * 1.25, y0 + q * 0.68, 0))):
                        g.turned([(0.24, 0.12), (0.40, 0.17), (0.55, 0.10), (0.75, 0.15), (F - 0.18, 0.16)], GOLD_, 14)
                        g.ball((0, -0.06, 0.13), (0.20, 0.25, 0.14), GOLD_, 12)
                        for i in range(3):
                            g.ball(((i - 1) * 0.12, -0.26, 0.09), (0.065, 0.11, 0.08), GOLD_L, 8)
                rail((h * 1.25, y0 - 0.68, 0.62), (h * 1.25, y0 + 0.68, 0.62), 0.12, 0.14)
            rail((-1.25, y0 - 0.68, 0.62), (1.25, y0 - 0.68, 0.62), 0.12, 0.14)
    o = g.finish("Golden throne")
    o.parent = root
    return root


def _lion(g, M):
    """A lion's head, looking to -Y."""
    with g.at(M):
        for i in range(16):
            t = tau * i / 16
            g.cord(
                [
                    V((0.20 * cos(t), 0.04, 0.02 + 0.20 * sin(t))),
                    V((0.33 * cos(t), 0.02, 0.02 + 0.33 * sin(t))),
                    V((0.40 * cos(t + 0.15), 0.12, 0.02 + 0.40 * sin(t + 0.15))),
                ],
                [0.075, 0.075, 0.015],
                (GOLD_, GOLD_D)[i % 2],
                6,
            )
        g.ball((0, -0.04, 0.02), (0.25, 0.24, 0.25), GOLD_, 16)
        g.ball((0, -0.26, -0.07), (0.15, 0.15, 0.115), GOLD_L, 12)
        g.ball((0, -0.40, -0.01), (0.060, 0.04, 0.040), "#5a2e10", 8)
        g.rbox((0, -0.27, -0.185), (0.20, 0.18, 0.06), GOLD_D, 0.02)
        for h in (-1, 1):
            g.ball((h * 0.105, -0.245, 0.085), (0.038, 0.03, 0.038), "#e02a3c", 8)
            g.ball((h * 0.21, 0.02, 0.24), (0.075, 0.05, 0.075), GOLD_L, 8)
            g.cord(
                [V((h * 0.04, -0.28, 0.13)), V((h * 0.11, -0.27, 0.165)), V((h * 0.17, -0.21, 0.13))], 0.025, GOLD_L, 6
            )


def seated(s, a, chair, lean=-3, right=None, left=None):
    """Puts Xerxes or Leonidas on the throne (or on any chair with ["seat"]). Xerxes' robe is laid over his knees; hands on the arm rests, staff or torch upright."""
    robe = a.who == "Xerxes"
    generals.sit(s, a, chair, lean)
    show(a, "cloak", False)
    if robe:
        [setattr(o, k, True) for o in a.lap.children_recursive for k in ("hide_render", "hide_viewport")]
        g = Fig(True)
        n = 40
        L = [
            (0.50, 0.46),
            (0.0, 0.60),
            (-0.60, 0.63),
            (-1.15, 0.65),
            (-1.72, 0.64),
            (-2.18, 0.46),
            (-2.40, 0.05),
            (-2.46, -0.50),
            (-2.54, -1.05),
        ]
        path = spline([(0, y, z) for y, z in L], 4)
        m = len(path) - 1

        def P(u, v):
            i = min(m - 1, int(v * m))
            t = v * m - i
            p = path[i].lerp(path[i + 1], t)
            q = u * 2 - 1
            W = 1.15 + 0.10 * v
            k = max(0, abs(q) - 0.74) / 0.26
            x = q / 0.74 * W if k == 0 else (1 if q > 0 else -1) * (W + 0.14 * sin(k * pi / 2))
            gap = 0.10 * math_gauss(q, 0, 0.13)
            fold = 0.040 * sin(q * 17 + v * 2) * smooth((v - 0.45) / 0.3)
            top = v < 0.55
            return V(
                (
                    x,
                    p.y + (0 if top else gap * 1.0) + fold,
                    p.z - (gap if top else 0) - (0.98 * k**1.15 if top else 0.0) + 0.0,
                )
            ) + V((0, 0.35 * k if not top else 0, 0))

        def rows(v0, v1, r, tile, a0, a1):
            for i in range(n):
                s0 = (i * 4 / n) % 1
                s1 = s0 + 4 / n
                for j in range(r):
                    b0, b1 = lerp(v0, v1, j / r), lerp(v0, v1, (j + 1) / r)
                    q = [(i / n, b1, s0), ((i + 1) / n, b1, s1), ((i + 1) / n, b0, s1), (i / n, b0, s0)]
                    st = g.verts(P(u, v) for u, v, _ in q)
                    g.face(
                        (0, 1, 2, 3),
                        "#ffffff",
                        st,
                        tile,
                        [(s_, lerp(a1, a0, (v - v0) / (v1 - v0))) for _, v, s_ in q],
                        True,
                    )

        rows(0, 0.60, 14, "royal", 0.0, 1.0)
        rows(0.60, 1.0, 9, "royalhem", 0.0, 1.0)
        with g.metal():
            g.cord([P(i / 40, 1.0) for i in range(41)], 0.045, GOLD_L, 7)
        for h in (-1, 1):  # golden shoes on the footstool, under the hem
            with g.at(T((h * 0.56, -2.56, -1.32)) @ R("Z", h * 0.08)):
                g.rbox((0, 0, 0.16), (0.90, 1.24, 0.26), "#ffd27a", 0.12, 4, "goldwork")
                g.rbox((0, 0, 0.03), (0.94, 1.30, 0.08), "#5a1f6e", 0.03)
                g.cord(
                    [V((0, -0.52, 0.20)), V((0, -0.66, 0.27)), V((0, -0.66, 0.38))], [0.12, 0.08, 0.03], "#e0a030", 8
                )
        o = g.finish("lap robe")
        o.parent = a.lap
        o.scale = a.root.scale
        a.extra["lap robe"] = [o]
    for k, _v in list(a.aims.items()):
        a.aims[k] = (-0.05, -0.06, 1)
    arms(s, a, right or (-1.86, -1.16, 0.92), left or (1.76, -1.05, 0.72))
    return a
