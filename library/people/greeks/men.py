"""The foot soldiers Spartan, Immortal, Turtle and Truce (what they can do: formations.py). The last lines enlist them.

Every man is one pose (feet, hips, twist, hands, shield, spear) that is drawn either rich, for close by, or cheap, for a crowd."""

import random
from functools import lru_cache
from math import asin, cos, pi, sin, tau

from mathutils import Matrix
from mathutils import Vector as V

from engine.anim import R, T
from engine.colour import rgb
from engine.mesh import cube
from library.armies import cavalry, soldiers
from library.armies.cavalry import mix
from library.armies.palette import ACCENT, ARMIES, COATS, GOLD, SKINS
from library.people.greeks.form import BLANK, BRONZE, BRONZE_L, Fig, Oval, aim, lerp, smooth, spline
from library.people.greeks.gear import (
    LEATHER_,
    LEATHER_D,
    RED_D,
    aspis,
    black_beard,
    bracer,
    cap,
    chest,
    cuirass,
    dory,
    fist,
    flames,
    greave,
    helmet,
    persian_spear,
    rivet,
    torch,
    wicker,
    xiphos,
)

SKINS4 = ("#f2cfae", "#e2b794", "#f6d8b8", "#cfa07c")  # tints over the painted skin
# frames of one loop at 24 fps
CYCLE = dict(
    wave=24,
    run=14,
    wall=24,
    wall2=24,
    wall3=24,
    turn=12,
    turn2=12,
    turn3=12,
    thrust=18,
    cheer=22,
    wallcheer=22,
    up=16,
    sit=48,
    stop=16,
    torch=20,
    see=18,
)
STRIDE = dict(march=1.58, charge=2.13, run=2.45, torch=1.58)


# ================================================================ poses. Root space: -Y is where he faces, z 0 the ground
def _gait(phase, stride, run):
    """Feet and hips of the other armies: the foot on the ground moves exactly against the carrier."""
    feet = {}
    for h in (-1, 1):
        t = (phase + (0.5 if h == 1 else 0)) % 1 * 2
        u = max(t - 1, 0)
        lift = sin(pi * u) ** 2
        feet[h] = (
            h * 0.532,
            stride * (t - 0.5 - 2 * u * u * (3 - 2 * u)),
            (0.70 if run else 0.29) * lift,
            0.0,
            0.75 * lift * (1 if run else 0.5) * (1 - 1.6 * smooth((u - 0.45) / 0.5)),
        )
    return feet, 2.035 - 0.124 * cos(tau * phase) ** 2 + (0.136 * sin(tau * phase) ** 2 if run else 0)


BASE = dict(
    hips=(0, 0, 2.035),
    lean=0.0,
    twist=0.0,
    feet={-1: (-0.55, 0.05, 0, -0.16, 0), 1: (0.55, -0.05, 0, 0.16, 0)},
    head=(0.0, 0.0, 0.0),
    right=(-1.72, -0.55, 3.05),
    rpole=(-0.5, 0.8, -0.6),
    left=(1.50, -0.62, 2.60),
    lpole=(0.6, 0.6, -0.6),
    spear=(0.0, -0.03, 1.0),
    butt=3.02,
    shield=(1.70, -0.98, 2.40, 0.42, 0.0, 0.0),
    blow=0.02,
    sway=0.0,
    seat=0.0,
    turn=0.0,
)

SEE = dict(
    hips=(0, 0.05, 2.02),
    lean=-0.06,
    twist=-0.25,
    right=(-2.55, -1.95, 5.05),
    rpole=(-0.6, 0.4, -0.8),
    left=(1.55, -0.45, 2.55),
    lpole=(0.6, 0.6, -0.6),
    head=(-0.34, -0.50, 0),
    spear=None,
    shield=None,
)


def _see(phase):
    """He springs up from the bench and points: right arm out to his right and up. Plays once."""
    a, b = stance("sit", 0.5), stance("stand", 0)
    b.update(SEE)
    a["spear"] = a["shield"] = None
    k1, k2 = smooth(phase / 0.42), smooth((phase - 0.22) / 0.45)
    q = {}
    for n in b:
        k = k2 if n in ("right", "rpole", "head", "twist") else k1
        u, v = a.get(n), b[n]
        q[n] = (
            v
            if u is None or v is None or isinstance(v, str)
            else {h: tuple(x + (y - x) * k for x, y in zip(u[h], v[h])) for h in v}
            if isinstance(v, dict)
            else tuple(x + (y - x) * k for x, y in zip(u, v))
            if isinstance(v, tuple)
            else u + (v - u) * k
        )
    if phase > 0.1:
        x, y, z = q["hips"]
        q["hips"] = (x, y, z + 0.28 * sin(pi * min(1, phase / 0.6)))
    return q


def stance(mode, phase=0.0):
    """Where every part of him is: hips, feet, hands, spear, shield. mode: a key of CYCLE, or march, charge, stand."""
    if mode == "see":
        return _see(phase)
    p = dict(BASE)
    t = tau * phase
    w, sw = cos(t), sin(t)
    if mode in ("march", "torch"):
        f, z = _gait(phase, 1.58, False)
        p.update(
            hips=(0, 0, z),
            lean=0.045,
            twist=0.05 * w,
            feet=f,
            head=(0.0, 0.0, 0.0),
            right=(-1.42, -0.86 + 0.03 * w, z + 0.92),
            rpole=(-0.7, 0.5, -0.8),
            spear=(0.03, 0.46, 0.90),
            butt=2.3,
            left=(1.50, -0.66, z + 0.55),
            shield=(1.72, -1.02, z + 0.36 + 0.03 * sin(2 * t), 0.42, 0.02, 0.03 * w),
            blow=0.10 + 0.03 * sw,
            sway=sw * 0.06,
        )
    elif mode == "run":
        f, z = _gait(phase, STRIDE["run"], True)
        p.update(
            hips=(0, 0.05, z),
            lean=0.24,
            twist=-0.10 * w,
            feet=f,
            head=(-0.10, 0, 0),
            right=(-1.62, 0.02 - 0.55 * w, z + 0.42 + 0.12 * abs(w)),
            rpole=(-0.5, 0.9, 0.1),
            spear=(0.03, -1.0, 0.10 + 0.05 * sw),
            butt=4.1,
            left=(1.56, -0.12 + 0.16 * w, z + 0.60),
            lpole=(0.0, 0.5, -1.0),
            shield=(2.13, 0.92 + 0.10 * w, z + 0.82, 2.30 + 0.06 * w, -0.10, 0.06 * w),
            blow=0.62 + 0.06 * sw,
            sway=0.10 * sw,
        )
    elif mode == "charge":
        f, z = _gait(phase, 2.13, True)
        p.update(
            hips=(0, 0, z),
            lean=0.20,
            twist=-0.42 + 0.06 * w,
            feet=f,
            head=(0.02, 0, 0),
            right=(-1.38, 0.30 + 0.10 * sw, z + 2.62),
            rpole=(-1, 0.5, 0.3),
            spear=(0.05, -1, -0.10),
            butt=3.4,
            left=(0.62, -1.12, z + 0.80),
            lpole=(1, 0.2, -0.4),
            shield=(0.72, -1.50, z + 0.58, 0.20, 0.05, 0.03 * w),
            blow=0.45 + 0.05 * sw,
            sway=0.08 * sw,
        )
    elif mode in ("wall", "wall2", "wall3", "thrust", "up", "wallcheer"):
        b = 0.5 - 0.5 * w
        p.update(
            hips=(0.0, 0.05 - 0.05 * b, 1.80 - 0.02 * b),
            lean=0.05 + 0.02 * b,
            twist=-0.74,
            feet={1: (0.42, -0.74, 0, 0.05, 0), -1: (-0.46, 0.84, 0, -0.85, 0)},
            head=(0.05, 0.0, 0.0),
            right=(-1.10, 1.02 + 0.05 * sw, 4.70),
            rpole=(-1, 0.6, 0.4),
            spear=(0.015, -1, -0.085 + 0.012 * sw),
            butt=2.7,
            left=(0.22, -1.52, 2.70),
            lpole=(1, 0.75, -0.55),
            shield=(0.10, -2.08 - 0.05 * b, 2.42 + 0.02 * sw, 0.19, 0.05, 0.0),
            blow=0.03 + 0.02 * b,
            sway=0.03 * sw,
        )
        if mode == "wall2":
            p.update(right=(-1.10, 0.75, 4.86), spear=(0.02, -1, 0.26 + 0.015 * sw), butt=2.7)
        if mode == "wall3":
            p.update(right=(-1.14, 0.45, 4.55), spear=(0.02, -0.62 + 0.02 * sw, 1.0), butt=3.1)
        if mode == "wallcheer":
            k = 0.5 + 0.5 * sin(t)
            p.update(
                hips=(0.0, 0.0, 1.84 + 0.10 * k),
                lean=-0.03,
                head=(-0.16, 0, 0.03 * sw),
                right=(-1.06, 0.62, 4.72 + 0.62 * k),
                rpole=(-1, 0.6, 0.2),
                spear=(0.02, -0.10 + 0.05 * sw, 1.0),
                butt=3.0,
                shield=(0.10, -2.02 - 0.16 * k, 2.55 + 0.42 * k, 0.19, -0.06, 0.03 * sw),
                left=(0.22, -1.48 - 0.12 * k, 2.82 + 0.40 * k),
                blow=0.06 + 0.05 * k,
            )
        if mode == "thrust":
            k = smooth(phase / 0.24) if phase < 0.24 else 1 - smooth((phase - 0.36) / 0.60)
            p.update(
                hips=(0, 0.14 - 0.40 * k, 1.82 - 0.08 * k),
                lean=0.02 + 0.17 * k,
                twist=-0.90 + 0.42 * k,
                right=(-1.12, 1.34 - 1.85 * k, 4.72 - 0.16 * k),
                spear=(0.02, -1, -0.10 - 0.05 * k),
                shield=(0.12, -2.08 - 0.26 * k, 2.42, 0.19, 0.05, 0.0),
                left=(0.22, -1.52 - 0.26 * k, 2.70),
                blow=0.05 + 0.10 * k,
            )
        if mode == "up":
            j = 0.05 * sin(2 * t) + 0.03 * sin(3 * t)
            p.update(
                hips=(0, 0.05, 1.66 + 0.4 * j),
                lean=-0.02,
                twist=-0.62,
                feet={1: (0.42, -0.72, 0, 0.05, 0), -1: (-0.45, 0.88, 0, -0.8, 0)},
                head=(-0.30, 0, 0),
                left=(0.42, -0.82, 4.94 + j),
                lpole=(1, 0.2, -0.2),
                shield=(0.12, -0.84, 5.42 + j, 0.10, -1.02 + 0.3 * j, 0.0),
                right=(-1.12, 0.62, 3.55),
                rpole=(-1, 0.6, -0.3),
                spear=(0.015, -1, -0.02 + 0.3 * j),
                butt=2.9,
            )
    elif mode == "cheer":
        k = abs(sin(t))
        f = 0.5 + 0.5 * sin(t)
        p.update(
            hips=(0, 0, 1.96 + 0.09 * k),
            twist=0.10 * sw,
            lean=-0.05,
            feet={-1: (-0.62, 0.1, 0, -0.2, 0), 1: (0.62, -0.1, 0, 0.2, 0)},
            head=(-0.20, 0, 0.03 * sw),
            right=(-1.62, -0.30, 5.02 + 0.34 * f),
            rpole=(-1, 0.3, 0),
            spear=(-0.06, -0.16 + 0.08 * sw, 1),
            butt=3.8,
            left=(1.58, -0.42, 4.90 + 0.30 * f),
            lpole=(1, 0.3, 0),
            shield=(1.52, -0.98, 5.10 + 0.32 * f, 0.16, -0.12, 0.05 * sw),
            blow=0.08 + 0.05 * k,
            sway=0.05 * sw,
        )
    elif mode == "sit":
        k = smooth(min(phase, 1 - phase) * 3.2 - 0.15)
        bite = 0.05 * sin(t * 5) * (0.3 < phase < 0.7)
        p.update(
            hips=(0, 0, 1.267),
            lean=0.10 + 0.07 * (1 - k),
            feet={-1: (-0.56, -1.0, 0, -0.1, 0), 1: (0.56, -1.0, 0, 0.1, 0)},
            head=(0.16 - 0.14 * k + bite, 0.10 * sw * (1 - k), 0),
            right=(lerp(-0.95, -0.42, k), lerp(-1.42, -1.20, k), lerp(2.50, 3.42, k)),
            rpole=(-1, 0.3, -0.6),
            left=(1.05, -1.40, 2.46),
            lpole=(1, 0.3, -0.5),
            spear=None,
            shield=None,
            seat=1.0,
            blow=0.0,
        )
    elif mode == "stop":
        k = 0.5 - 0.5 * w
        p.update(
            hips=(0, 0.20 + 0.03 * k, 1.96),
            lean=-0.13 - 0.03 * k,
            feet={-1: (-0.58, 0.70, 0, -0.35, 0), 1: (0.58, -0.45, 0, 0.1, 0)},
            twist=0.08 * sw,
            head=(-0.02, 0.07 * sw, 0),
            right=(-1.72, -0.72, 3.35 + 0.05 * sw),
            spear=(-0.14, 0.10, 1.0),
            butt=3.0,
            left=(1.36, -0.95, 3.05),
            shield=(1.42, -1.30, 2.95, 0.22, -0.05, 0.06 * sw),
            blow=0.05,
        )
    elif mode == "stand":
        p.update(head=(0.0, 0.0, 0.0))
    elif mode in ("turn", "turn2", "turn3"):
        a, b = stance("run", 0.25), stance("wall" + mode[4:], 0)
        k = smooth(phase * 12 / 11)
        kf = smooth(phase * 12 / 9)
        p = blend(a, b, k)
        p["turn"] = pi * (1 - kf)
        for h in (-1, 1):
            x, y, z, q, c = p["feet"][h]
            p["feet"][h] = (x, y, z + 0.34 * sin(pi * min(1, max(0, phase * 1.9 - (0.0 if h == 1 else 0.75)))), q, c)
        x, y, z, yw, pt, rl = p["shield"]
        r = lerp(2.32, 2.08, k)
        an = lerp(1.98, 0.0, k)
        p["shield"] = (r * sin(an) + 0.1 * k, -r * cos(an), z, lerp(2.3, 0.19, k), pt, rl)
        p["blow"] = lerp(0.62, 0.05, k) + 0.35 * sin(pi * k)
    elif mode == "write":
        return stance("sit", phase)
    else:
        raise ValueError(mode)
    return p


def blend(a, b, t):
    if isinstance(a, dict):
        return {k: blend(a[k], b[k], t) for k in a}
    if isinstance(a, tuple):
        return tuple(blend(x, y, t) for x, y in zip(a, b))
    return b if a is None or b is None else lerp(a, b, t)


class Frame:
    """Joints of a pose: B torso, legs, arms, shield and spear matrices, all in root space."""

    def __init__(s, p, sole=0.0):
        s.p = p
        s.B = T(p["hips"]) @ R("X", p["lean"]) @ R("Z", p["twist"])
        s.right = (s.B.to_3x3() @ V((1, 0, 0))).normalized()
        s.back = s.right.cross(V((0, 0, 1))) * -1
        s.back.normalize()
        s.leg, s.arm = {}, {}
        for h in (-1, 1):
            x, y, z, yaw, pitch = p["feet"][h]
            F = T((x, y, z)) @ R("Z", yaw)
            hip = s.B @ V((h * 0.52, 0, 0.05))
            ankle = V((x, y, z + 0.31))
            fwd = F.to_3x3() @ V((0, -1, 0))
            pole = fwd + V((h * 0.12, 0, 0.1))
            knee, _ = cavalry.bend(hip, ankle, 0.97, 0.90, pole)
            if p["seat"]:
                knee = V((x, y + 0.02, 1.287))
            ref = (F.to_3x3() @ V((1, 0, 0)) + s.right).normalized()
            s.leg[h] = (hip, knee, ankle, F @ R("X", pitch), ref)
            S = s.B @ V((h * 1.526, 0, 1.75))
            H = V(p["right" if h < 0 else "left"])
            E, H2 = cavalry.bend(S, H, 0.76, 0.90, p["rpole" if h < 0 else "lpole"])
            s.arm[h] = (S, E, H2)
        q = p["shield"]
        s.shield = T(q[:3]) @ R("Z", q[3]) @ R("X", q[4]) @ R("Y", q[5]) if q else None
        s.spear = (
            aim(s.arm[-1][2] + (s.arm[-1][2] - s.arm[-1][1]).normalized() * 0.20, p["spear"], (1, 0, 0))
            if p["spear"]
            else None
        )
        n, a, o = p["head"]
        s.head = T(s.B @ V((0, 0, 2.02))) @ R("Z", a) @ R("X", n + 0.4 * p["lean"]) @ R("Y", o) @ T((0, 0, 0.58))


def _skirt(fr, c, L, hero, tile=None, n=None, off=0.0, uv=None, tone=None, rows=5):
    """A short skirt that lies on the thighs."""
    n = n or (40 if hero else 12)
    inv = fr.B.inverted()
    dirs = {h: ((inv @ fr.leg[h][1]) - (inv @ fr.leg[h][0])).normalized() for h in (-1, 1)}

    def at(u, s, extra=0.0):
        a = tau * u
        o = _WAIST.at((u * 2 - 1) * _WAIST.length)
        x, y = o
        m = V((x * 0.35, y, 0)) if abs(y) > 0.42 else V((x, y, 0))
        n0 = m.normalized()
        w = smooth((x + 0.42) / 0.84)
        f = 0
        for h, k in ((-1, 1 - w), (1, w)):
            f += k * asin(max(-0.1, min(1, dirs[h].dot(n0))))
        mid = smooth((0.42 - abs(x)) / 0.42) * (abs(y) > 0.4)
        f = max(f, 0.05 + 0.10 * abs(sin(a * 2 + 0.6)) * 0.3) * (1 - 0.35 * mid) + 0.05
        r = V((x, y, 0)).dot(n0)
        base = V((x, y, 0.10)) - n0 * r
        nn = n0 * cos(f) + V((0, 0, 1)) * sin(f)
        dd = n0 * sin(f) - V((0, 0, 1)) * cos(f)
        return base + nn * (r + off + extra) + dd * (s + 0.52 * sin(f) * 0.9)

    return at


_WAIST = Oval(1.05, 0.565, 6.0)


# ================================================================ the Spartan
def spartan(
    hero=False,
    phase=0.0,
    mode="stand",
    standard=False,
    slope=0,
    face=None,
    helm=None,
    spear=True,
    shield=True,
    cloak=True,
):
    """helm: on (default), back (pushed up), off. face 0 to 3 shows when the helmet is not down."""
    p = stance(mode, phase)
    fr = Frame(p)
    g = Fig(hero)
    skin = SKINS4[(face or 0) % 4]
    helm = helm or ("back" if mode in ("sit", "write") else "on")
    if hero:
        soldiers.read_body()
    with g.at(R("Z", p["turn"])):
        _legs(g, fr, hero, skin)
        _skirts(g, fr, hero)
        with g.at(fr.B):
            g.stamp(cuirass(hero))
            g.rbox((0, -0.02, 2.13), (0.66, 0.62, 0.30), skin, 0.10, tile="skin")
            _baldric(g, hero)
        _arms(g, fr, hero, skin, mode)
        with g.at(fr.head):
            _head(g, hero, helm, face or 0)
        if cloak:
            _cloak(g, fr, hero, phase)
        if p["shield"] and shield:
            g.stamp(aspis(hero), fr.shield)
        if p["spear"] and spear:
            g.stamp(dory(hero, round(p["butt"], 1)), fr.spear)
        if mode in ("sit", "write"):
            _meal(g, fr, hero)
    if slope:
        k = p["hips"][2]
        g.v = [(x, y, z + slope * y * min(1, max(0, (k - z) / 0.79))) for x, y, z in g.v]
    return g


@lru_cache(None)
def _foot(hero):
    g = Fig(hero)
    if not hero:
        g.box((0, -0.07, 0.05), (0.98, 1.16, 0.10), LEATHER_D)
        g.box((0, -0.05, 0.20), (0.90, 1.04, 0.24), "#e2bd9a", tile="skin")
        return g
    g.rbox((0, -0.07, 0.055), (1.0, 1.20, 0.11), LEATHER_D, 0.045)
    g.rbox((0, 0.02, 0.21), (0.86, 0.92, 0.26), "#e8c4a2", 0.10, 3, "skin")
    for i in range(5):
        x = -0.335 + i * 0.168
        g.rbox((x, -0.50 + 0.022 * abs(i - 2), 0.165), (0.160, 0.24, 0.17), "#e8c4a2", 0.06, 3, "skin")
    for y, _r in ((-0.30, 0.0), (0.0, 0.0), (0.26, 0.0)):
        g.loft(
            [
                [V((x * k, y + d, z)) for d, z in ((-0.06, 0), (0.06, 0))]
                + [V((x * k, y + d, z + 0.05)) for d, z in ((0.06, 0), (-0.06, 0))]
                for x, z, k in (
                    (-0.455, 0.08, 1),
                    (-0.45, 0.27, 1),
                    (-0.36, 0.345, 1),
                    (0.36, 0.345, 1),
                    (0.45, 0.27, 1),
                    (0.455, 0.08, 1),
                )
            ],
            LEATHER_,
        )
    g.cord([V((0, -0.36, 0.33)), V((0, -0.1, 0.365)), V((0, 0.26, 0.37))], 0.045, LEATHER_, 6)
    return g


def _legs(g, fr, hero, skin, metal=BRONZE):
    for h, side in ((-1, "Right"), (1, "Left")):
        hip, knee, ankle, F, ref = fr.leg[h]
        g.limb(side + "UpperLeg", knee, hip, 0.97, 0.97, skin, ref, 0.12, "skin")
        g.limb(side + "LowerLeg", ankle, knee, 0.95, 0.95, skin, ref, 0.10, "skin")
        L = (knee - ankle).length
        g.stamp(
            greave(hero),
            aim(ankle + (knee - ankle).normalized() * 0.02, knee - ankle, ref) @ Matrix.Diagonal((1, 1, L / 0.93, 1)),
        )
        g.stamp(_foot(hero), F)


@lru_cache(None)
def _strip(hero, L, w, stud):
    g = Fig(hero)
    g.rbox((0, 0, -L / 2), (w, 0.05, L), "#ffffff" if stud else "#d9b6a0", 0.018, 2, "leather")
    with g.metal():
        g.rbox((0, -0.012, -L + 0.05), (w * 0.98, 0.075, 0.13), BRONZE_L, 0.02, 2)
        if hero and stud:
            for z in (-0.16, -0.34):
                g.stamp(rivet(0.036), aim((0, -0.026, z), (0, -1, 0)))
    return g


def _skirts(g, fr, hero, cloth=None, tile="cloak"):
    at = _skirt(fr, None, 0, hero)
    n = 48 if hero else 12
    with g.at(fr.B):
        L = 1.06
        g.sheet(
            lambda u, v: at(u, L * v, -0.055 + (0.030 * sin(u * tau * 14) * v if hero else 0)),
            n,
            5 if hero else 2,
            lambda u, v: mix("#8f8a92", "#ffffff", 0.5 + 0.5 * sin(u * tau * 14)) if hero else "#d8c8c8",
            tile,
            lambda u, v: ((u * 3) % 1.0001, 0.98 - 0.9 * v),
            flip=True,
        )
        for row, (k, off, Ls, wd) in enumerate(
            ((22, 0.02, 0.78, 0.262), (22, 0.075, 0.42, 0.262)) if hero else ((12, 0.03, 0.74, 0.46),)
        ):
            for i in range(k):
                u = (i + 0.5 + 0.5 * (row % 2)) / k
                a, b = at(u, 0.0, off), at(u, Ls, off)
                e = 0.006
                tx = at(u + e, 0.2, off) - at(u - e, 0.2, off)
                g.stamp(_strip(hero, Ls, wd, row == 0 or not hero), aim(a, a - b, tx))


def _baldric(g, hero):
    front = [
        chest(x, z, 0.005)
        for x, z in ((-0.62, 1.93), (-0.40, 1.70), (-0.05, 1.32), (0.36, 0.90), (0.72, 0.56), (0.93, 0.40))
    ]
    back = [V((x, 0.70 if hero else 0.66, z)) for x, z in ((0.93, 0.40), (0.40, 0.92), (-0.10, 1.42), (-0.58, 1.95))]
    pts = [V((-0.66, 0.0, 2.185))] + front + [V((1.10, 0.0, 0.30))] + back + [V((-0.66, 0.0, 2.185))]
    if hero:
        pts = spline(pts, 4)
    strap_free(g, pts, 0.105, 0.05, LEATHER_, LEATHER_D if hero else None)
    if hero:
        with g.metal():
            for i in range(3, 24, 3):
                a, _b = pts[i], pts[i + 1]
                g.stamp(rivet(0.036), aim(a + V((0, -0.05, 0.0)), (0, -1, 0.1)))
            p = chest(-0.22, 1.50, 0.05)
            g.rbox(p, (0.24, 0.05, 0.24), "#ffd15c", 0.02)
            g.rbox(p + V((0, -0.02, 0)), (0.13, 0.05, 0.13), LEATHER_D, 0.015)
    g.stamp(xiphos(hero), T((1.20, 0.02, 0.20)) @ R("X", 0.55) @ R("Z", pi / 2))


def strap_free(g, pts, w, t, c, edge=None):
    """A band round the body: normal points away from the body's middle."""
    rings = []
    for k, p in enumerate(pts):
        d = (V(pts[min(len(pts) - 1, k + 1)]) - V(pts[max(0, k - 1)])).normalized()
        q = V((p.x * 0.55, p.y, 0.0 if p.z < 1.9 else 3 * (p.z - 1.9)))
        n = (q - d * q.dot(d)).normalized()
        x = d.cross(n)
        rings.append((V(p), x, n))
    g.loft([[p - x * w, p + x * w, p + x * w + n * t, p - x * w + n * t][::-1] for p, x, n in rings], c, caps=False)
    if edge:
        for h in (-1, 1):
            g.cord([p + x * h * w + n * t for p, x, n in rings], 0.020, edge, 5)


def _arms(g, fr, hero, skin, mode, metal=BRONZE, sleeve=True):
    for h, side in ((-1, "Right"), (1, "Left")):
        S, E, H = fr.arm[h]
        ref = fr.right
        d = (H - E).normalized()
        up = (S - E).normalized()
        g.limb(side + "UpperArm", E, S + up * 0.19, 0.93, 0.94, skin, ref, 0.09, "skin")
        g.limb(side + "LowerArm", H, E, 0.92, 0.92, skin, ref, 0.10, "skin")
        if hero:
            g.rbox(E, (0.90, 0.90, 0.90), skin, 0.20, 3, "skin")
        L = (H - E).length
        g.stamp(bracer(hero), aim(H, E - H, ref) @ Matrix.Diagonal((1, 1, L / 0.88, 1)))
        M = aim(S + up * 0.21, up, ref)
        with g.at(M):  # shoulder: red sleeve edge, bronze cap, leather strips
            g.rbox((0, 0, -0.16), (1.0, 1.01, 0.34), "#e8dcdc", 0.12, 3, "cloak")
            k = 5 if hero else 3
            for j in range(k):
                t = (j - (k - 1) / 2) * (0.90 / k)
                g.stamp(
                    _strip(hero, 0.46, 0.80 / k, True),
                    T((h * 0.525, t, -0.12)) @ R("Y", -h * 0.10) @ R("Z", h * pi / 2),
                )
            if hero:
                for x in (-0.33, -0.11, 0.11, 0.33):
                    for f in (-1, 1):
                        g.stamp(
                            _strip(hero, 0.42, 0.155, True),
                            T((x, f * 0.525, -0.14)) @ R("X", f * 0.10) @ R("Z", 0 if f < 0 else pi),
                        )
        axis = (
            fr.p["spear"]
            if h == -1 and fr.p["spear"]
            else ((fr.shield.to_3x3() @ V((0, 0, 1))) if fr.shield else V((h * 0.2, 0.2, 1)))
        )
        fist(g, H + d * 0.20, axis, d, skin)


def _head(g, hero, helm, face):
    if helm == "on":
        g.rbox((0, 0.02, 0.0), (1.10, 1.06, 1.16), "#1d0f0d", 0.22, 4)
        z = 0.085
        w = 0.60
        g.panel(
            [(-w, -0.665, z - w), (w, -0.665, z - w), (w, -0.665, z + w * 0.62), (-w, -0.665, z + w * 0.62)],
            "#ffffff",
            "eyes",
            ((0, 0), (1, 0), (1, 0.81), (0, 0.81)),
        )
        g.stamp(helmet(hero))
        return
    g.solid(
        *cube((1.2, 1.2, 1.2), 0.30 if hero else 0.26, 8 if hero else 1),
        "#ffffff",
        front=f"face{face % 4}",
        bounds=(1.2, 1.2, 1.2),
        smooth=hero,
    )
    st = len(g.f) - len(cube((1.2, 1.2, 1.2), 0.30 if hero else 0.26, 8 if hero else 1)[1])
    sk = ("#d6a074", "#c58a5c", "#dca97e", "#b87c50")[face % 4]
    # sides and back take the plain skin colour of the painted face
    c0 = len(g.col) - sum(len(q) for q in g.f[st:])
    k = c0
    for q in g.f[st:]:
        n = len(q)
        if g.uv[k] == BLANK:
            g.col[k : k + n] = [(*rgb(sk), 1.0)] * n
        k += n
    hair = ("#241512", "#3a2116", "#1a1113", "#4a2a18")[face % 4]
    if hero:
        r = random.Random(face)
        for i in range(15):  # long plaited hair of the Spartans, combed back
            a = lerp(-1.75, 1.75, i / 14)
            x, y = 0.60 * max(-1, min(1, sin(a) * 1.25)), 0.60 * max(-0.2, min(1, cos(a) * 1.25))
            g.cord(
                [
                    V((x * 0.55, y * 0.4 - 0.1, 0.62)),
                    V((x * 0.98, y * 0.98, 0.45)),
                    V((x * 1.08, y * 1.08 + 0.03, 0.0)),
                    V((x * 1.02, y * 1.08 + 0.05, -0.45)),
                    V((x * 0.96, y * 1.05 + 0.10, -0.82 + 0.10 * r.random())),
                ],
                [0.12, 0.15, 0.14, 0.12, 0.04],
                mix(hair, "#7a4a2c", 0.25 * r.random()),
                7,
            )
        g.rbox((0, 0.06, 0.50), (1.24, 1.16, 0.34), hair, 0.16, 4)
        g.rbox((0, 0.36, 0.05), (1.26, 0.56, 1.0), hair, 0.16, 3)
        g.rbox((0, -0.44, -0.68), (0.98, 0.30, 0.36), hair, 0.09, 3)
        for row in (1, 0):  # beard along the jaw, the upper lip shaved as Spartan law wanted
            for i in range(13):
                q = (i - 6) / 6
                x = 0.60 * q
                k = abs(q)
                top = -0.515 + 0.46 * max(0, k - 0.42) ** 1.2 * 1.6 - 0.10 * row
                y = -0.60 + 0.12 * max(0, k - 0.8) / 0.2
                g.cord(
                    [
                        V((x, y + 0.04, top)),
                        V((x * 1.01, y - 0.085 + 0.03 * row, top - 0.10)),
                        V((x * 0.96, y - 0.10 + 0.04 * row, -0.70 - 0.06 * row)),
                        V((x * 0.70, y - 0.06 + 0.05 * row, -0.86 - 0.12 * (1 - k) - 0.03 * (i % 2) - 0.04 * row)),
                    ],
                    [0.065, 0.088, 0.080, 0.015],
                    mix(hair, "#6a4028", 0.35 * ((i * 2 + row) % 3) / 2),
                    7,
                )
        for h in (-1, 1):
            for j in range(3):
                g.cord(
                    [
                        V((h * (0.50 + 0.05 * j), -0.56 + 0.10 * j, 0.56)),
                        V((h * (0.585 + 0.035 * j), -0.555 + 0.10 * j, 0.36)),
                        V((h * (0.60 + 0.03 * j), -0.545 + 0.10 * j, 0.02)),
                        V((h * (0.60 + 0.02 * j), -0.545 + 0.08 * j, -0.30)),
                    ],
                    [0.07, 0.085, 0.075, 0.03],
                    mix(hair, "#7a4a2c", 0.15 * j),
                    7,
                )
    else:
        g.box((0, 0.10, 0.42), (1.28, 1.16, 0.46), hair)
        g.box((0, 0.42, -0.1), (1.26, 0.48, 1.0), hair)
        g.box((0, -0.55, -0.60), (0.80, 0.26, 0.26), hair)
    if helm == "back":
        g.stamp(helmet(hero), T((0, 0.30, 0.34)) @ R("X", -0.92))


def _cloak(
    g,
    fr,
    hero,
    phase,
    L=3.15,
    tile="cloak",
    width=1.0,
    trim=RED_D,
    floor=0.12,
    roll=("#9c0e18", "#b81a22"),
    disc="#ffc957",
):
    """Hangs from the shoulders, straight down in the world, lifted by the wind (blow)."""
    B, back, right = fr.B, fr.back, fr.right
    blow, sway = fr.p["blow"], fr.p["sway"]
    nu, nv = (40, 22) if hero else (9, 6)
    up = V((0, 0, 1))
    seat = fr.p["seat"]
    if seat:
        L = 1.9

    def at(u, v, off=0.0):
        s = u * 2 - 1
        a = abs(s)
        f = smooth(v / 0.16)
        lay = [
            V((s * 0.62, -0.14 * (1 if a > 0.5 else 1) + 0.30 * (1 - a), 2.24)),
            V((s * 1.02, 0.42, 2.24)),
            V((s * 1.22, 0.86 - 0.12 * a, 1.86)),
        ]
        if v < 0.16:
            t = v / 0.16 * 2
            i = int(min(1.999, t))
            p = B @ lay[i].lerp(lay[i + 1], t - i)
            return (
                p
                + back * 0.0
                - up * 0.0
                + (B.to_3x3() @ V((0, 0.3, 1))).normalized() * off * -1 * (1 - f)
                + back * (-off) * f
            )
        q = (v - 0.16) / 0.84
        p = B @ lay[2]
        d = L * q
        n = 7
        pos = p.copy()
        for k in range(n):
            w = (k + 0.5) / n * q
            an = (
                0.10
                + blow * 1.32 * (0.45 + 0.55 * w / max(q, 1e-3) * q)
                + blow * 0.38 * sin(tau * phase - w * 4.2 + s * 0.8)
            )
            pos += (back * sin(an) - up * cos(an)) * (d / n)
        spread = (1 + 0.36 * q) * width - 0.0
        pos += right * (s * 1.22 * (spread - 1) + sway * q * q * 3.0)
        fold = 0.045 + 0.175 * q
        wv = sin(s * pi * 3.1 + 0.6 + 0.5 * sin(q * 3)) + 0.45 * sin(s * pi * 6.2 + 1.9)
        nrm = back * cos(blow) + up * sin(blow)
        pos += nrm * (fold * (wv + 0.75) - off + 0.08 * q) - back * 0.22 * a**4 * (1 - q)
        if pos.z < floor:
            pos += back * (floor - pos.z) * 0.5
            pos.z = floor
        return pos

    def tone(u, v):
        s = u * 2 - 1
        q = max(0, v - 0.16)
        wv = sin(s * pi * 3.1 + 0.6 + 0.5 * sin(q / 0.84 * 3)) + 0.45 * sin(s * pi * 6.2 + 1.9)
        return mix("#87747c", "#ffffff", 0.45 + 0.42 * wv * smooth(v * 4) + 0.12)

    uv = lambda u, v: (0.02 + 0.96 * u, 0.98 - 0.96 * v)
    g.sheet(at, nu, nv, tone, tile, uv)
    if hero:
        g.sheet(lambda u, v: at(u, v, 0.055), nu // 2, nv // 2, lambda u, v: "#8a6a70", tile, uv, flip=True)
        g.cord(
            [at(0, i / nv, 0.02) for i in range(nv + 1)]
            + [at(i / nu, 1, 0.02) for i in range(1, nu + 1)]
            + [at(1, 1 - i / nv, 0.02) for i in range(1, nv + 1)],
            0.040,
            trim,
            6,
        )
        with g.at(B):
            for r_, q in ((0.0, 0.13), (0.10, 0.10)):
                g.cord(
                    [
                        V(
                            (
                                0.60 * cos(t),
                                (0.50 if sin(t) > 0 else 0.46) * sin(t) - 0.04,
                                2.17 + r_ + 0.04 * sin(3 * t + r_ * 20) - (0.20 + r_) * max(0, -sin(t)) ** 0.7,
                            )
                        )
                        for t in [tau * i / 26 for i in range(26)]
                    ],
                    [q * (1 + 0.18 * sin(i * 1.9)) * (1 - 0.25 * max(0, -sin(tau * i / 26))) for i in range(26)],
                    mix(*roll, 0.4 if r_ else 0.0),
                    8,
                    closed=True,
                )
            with g.metal():
                for x in (-0.60, 0.60):
                    if disc:
                        g.turned_y(
                            (x, -0.60, 2.10),
                            [
                                (0, 0.175),
                                (0.045, 0.175),
                                (0.06, 0.150),
                                (0.045, 0.135),
                                (0.045, 0.085),
                                (0.085, 0.060),
                                (0.095, 0.004),
                            ],
                            disc,
                            20,
                        )
    else:
        with g.at(B):
            g.cord(
                [V((0.62 * cos(t), 0.52 * sin(t) - 0.04, 2.20)) for t in [tau * i / 8 for i in range(8)]],
                0.14,
                "#a5121d",
                4,
                closed=True,
            )


def _meal(g, fr, hero):
    H = fr.arm[-1][2]
    d = (H - fr.arm[-1][1]).normalized()
    p = H + d * 0.20 + V((0.10, -0.16, 0.50))
    g.rbox(p, (0.72, 0.60, 0.50), "#b97430", 0.20, 4)
    g.rbox(p + V((0.02, -0.06, 0.12)), (0.60, 0.50, 0.36), "#e6b468", 0.15, 4)
    H = fr.arm[1][2]
    d = (H - fr.arm[1][1]).normalized()
    q = H + d * 0.20 + V((0, 0, 0.72))
    with g.metal(), g.at(T(q)):
        g.turned(
            [
                (-0.95, 0.24),
                (-0.88, 0.26),
                (-0.80, 0.08),
                (-0.26, 0.09),
                (-0.10, 0.26),
                (0.18, 0.36),
                (0.22, 0.33),
                (0.02, 0.24),
                (-0.02, 0.02),
            ],
            "#c98a3a",
            16 if hero else 7,
        )


# ================================================================ the Persian guard
def immortal(hero=False, phase=0.0, mode="stand", standard=False, slope=0, robe="a", torch_=False, face=0):
    """robe a: blue with rosettes, b: yellow with towers. torch_: a burning torch in the right hand instead of the spear."""
    m = {"charge": "charge", "run": "run", "wall": "wall", "thrust": "thrust", "torch": "march"}.get(mode, mode)
    p = stance(m, phase)
    hz = p["hips"][2]
    if torch_ and m in ("march", "stand", "stop"):
        p.update(
            right=(-1.42, -1.10, hz + (2.25 if m != "stop" else 2.62)),
            rpole=(-0.8, 0.5, -0.8),
            spear=(-0.06, -0.12, 1.0),
        )
    if standard:
        p.update(spear=(0.0, 0.02, 1.0), right=(-1.60, -0.62, hz + 1.10), rpole=(-0.6, 0.6, -0.6))
    fr = Frame(p)
    g = Fig(hero)
    skin = ("#e6c4a6", "#d4ac8a")[face % 2]
    T_ = f"robe_{robe}"
    if hero:
        soldiers.read_body()
    with g.at(R("Z", p["turn"])):
        _robe(g, fr, hero, robe, phase)
        B = fr.B
        with g.at(B):
            g.rbox((0, 0, 1.02), (2.02, 1.04, 2.0), "#ffffff", 0.11, 3, T_)
            belt = "#8c2b1c"
            g.rbox((0, 0, 0.32), (2.10, 1.12, 0.26), belt, 0.05)
            g.rbox((0, -0.02, 2.06), (0.92, 0.94, 0.20), "#ffd15c" if hero else "#f0b040", 0.07)
            g.rbox((0, 0, 2.10), (0.66, 0.62, 0.30), skin, 0.10, tile="skin")
            if hero:
                for x in (-0.16, 0.16):
                    g.rbox((x, -0.565, 1.10), (0.13, 0.05, 1.75), "#f8f0d8", 0.015)
                    g.rbox((x, -0.585, 1.10), (0.05, 0.04, 1.74), "#b3202c", 0.012)
                with g.metal():
                    g.turned_y(
                        (0, -0.56, 0.32),
                        [(0, 0.20), (0.05, 0.20), (0.08, 0.15), (0.12, 0.05), (0.13, 0.004)],
                        "#ffd15c",
                        18,
                    )
                    g.cord(
                        [
                            V((0.46 * cos(t), -0.10 - 0.50 * abs(sin(t)), 2.12 - 0.16 * abs(sin(t))))
                            for t in [pi + pi * i / 14 for i in range(15)]
                        ],
                        0.055,
                        "#ffd15c",
                        8,
                    )
                g.cord(
                    [V((x, -0.60, z)) for x, z in ((0.10, 0.28), (0.22, 0.02), (0.18, -0.30), (0.26, -0.62))],
                    [0.07, 0.06, 0.06, 0.09],
                    belt,
                    6,
                )
            with g.at(T((-0.28, 0.80, 1.25)) @ R("Y", -0.42)):  # quiver and bow case on the back
                g.rbox((0, 0, 0), (0.62, 0.42, 1.95), "#ffffff", 0.09, 3, "quiver")
                for i in range(7 if hero else 3):
                    x = (i - (3 if hero else 1)) * (0.075 if hero else 0.16)
                    y = 0.07 * (-1) ** i
                    g.tube((x, y, 0.9), (x, y, 1.42), 0.022, "#c89a66", 5)
                    g.box((x, y, 1.36), (0.11, 0.02, 0.24), "#f3efe2" if i % 2 else "#b3202c")
        for h, side in ((-1, "Right"), (1, "Left")):
            S, E, H = fr.arm[h]
            ref = fr.right
            d = (H - E).normalized()
            up = (S - E).normalized()
            g.limb(side + "UpperArm", E, S + up * 0.20, 0.99, 1.0, "#ffffff", ref, 0.09, T_)
            M = aim(H, E - H, ref)
            o = Oval(0.5, 0.5, 4.5)
            n = 20 if hero else 8
            L = (E - H).length
            ring = lambda z, k, dz=0: [
                V((x * k, y * k, z)) for x, y in [o.at((i / n * 2 - 1) * o.length) for i in range(n)]
            ]
            with g.at(M):  # wide sleeve with a woven cuff

                def P(u, v):
                    x, y = o.at((u * 2 - 1) * o.length)
                    k = lerp(1.24, 1.0, v**0.7)
                    return V((x * k, y * k, lerp(0.10, L + 0.30, v)))

                g.sheet(P, n, 4 if hero else 2, "#ffffff", f"cuff_{robe}", lambda u, v: ((u * 2) % 1.0001, v))
                g.sheet(lambda u, v: P(u, v * 0.4) * 0.95 + V((0, 0, 0.012)), n, 1, "#6a3b24", flip=True)
            if hero:
                g.rbox(E, (0.98, 0.98, 0.98), "#ffffff", 0.16, 3, T_)
            g.limb(side + "LowerArm", H, E, 0.86, 0.86, skin, ref, 0.05, "skin")
            with g.at(M), g.metal():
                g.cord(ring(0.05, 0.92), 0.05, "#ffd15c", 7 if hero else 4, closed=True)
            fist(g, H + d * 0.20, p["spear"] if h == -1 else fr.shield.to_3x3() @ V((0, 0, 1)), d, skin)
        with g.at(fr.head):
            cb = cube((1.2, 1.2, 1.2), 0.30 if hero else 0.26, 8 if hero else 1)
            g.solid(
                *cb,
                "#b57b4e" if face % 2 == 0 else "#a56c42",
                front=("gasp" if m == "stop" else "persian") + str(face % 2),
                bounds=(1.2, 1.2, 1.2),
                smooth=hero,
            )
            g.stamp(cap(hero))
            g.stamp(black_beard(hero))
            if hero:
                with g.metal():
                    for h in (-1, 1):
                        g.cord(
                            [
                                V((h * 0.72, -0.30 + 0.09 * cos(t), -0.30 + 0.09 * sin(t)))
                                for t in [tau * i / 12 for i in range(12)]
                            ],
                            0.028,
                            "#ffd15c",
                            6,
                            closed=True,
                        )
        if fr.shield:
            g.stamp(wicker(hero), fr.shield @ T((0, -0.27, -0.05)))
        if standard:
            _royal(g, fr, hero, phase)
        elif torch_:
            g.stamp(torch(hero), fr.spear)
            flames(g, fr.spear @ V((0, 0, 1.36)), 1.0, phase)
        else:
            g.stamp(persian_spear(hero, round(p["butt"], 1)), fr.spear)
    return g


def _robe(g, fr, hero, robe, phase):
    """Long skirt over walking legs, painted hem, soft yellow shoes."""
    B, back, right = fr.B, fr.back, fr.right
    n = 48 if hero else 16
    o = Oval(1.03, 0.545, 5.0)
    top = B @ V((0, 0, 0.36))
    hem = 0.34
    ext = {}  # how far each foot reaches
    for h in (-1, 1):
        hip, knee, ankle, F, ref = fr.leg[h]
        ext[h] = (hip, knee, ankle)

    def cen(h, z):
        hip, knee, ankle = ext[h]
        if z > knee.z:
            t = min(1, max(0, (hip.z - z) / max(1e-3, hip.z - knee.z)))
            return hip.lerp(knee, t)
        return knee.lerp(ankle, min(1, max(0, (knee.z - z) / max(1e-3, knee.z - ankle.z))))

    def P(u, v):
        x, y = o.at((u * 2 - 1) * o.length)
        z = lerp(top.z, hem, v)
        w = smooth((x + 0.5) / 1.0)
        a, b = cen(-1, z), cen(1, z)
        c = V((B.translation.x, B.translation.y, 0))
        fwd = {h: (q - c).dot(back) for h, q in ((-1, a), (1, b))}
        lat = {h: (q - c).dot(right) for h, q in ((-1, a), (1, b))}
        f = fwd[-1] * (1 - w) + fwd[1] * w
        mx, mn = max(fwd.values()), min(fwd.values())
        mid = 1 - abs(w * 2 - 1)
        f = lerp(f, mx if y > 0 else mn, 0.45 * mid)
        Y = y * (1 + 0.16 * v) + f * smooth(v * 3) * (1.0 if f * y > 0 else 0.45)
        X = x * (1 + 0.20 * v) + (lat[-1] * (1 - w) + lat[1] * w - (0.52 * (w * 2 - 1))) * smooth(v * 2) * 0.8
        k = 0.045 * v * sin(u * tau * 11 + 0.8) if hero else 0
        q = c + right * X * (1 + k * 0.6) + back * (Y * (1 + k) + (0.10 * v * sin(tau * phase * 2 + u * 9) * 0.3))
        q.z = z + (0.03 * sin(u * tau * 5) * v if hero else 0)
        return q

    seg = 6

    def part(v0, v1, rows, tile, a0, a1):
        cols = n
        W = [lerp(v0, v1, j / rows) for j in range(rows + 1)]
        for i in range(cols):
            u0, u1 = i / cols, (i + 1) / cols
            s0 = (i * seg / cols) % 1
            s1 = s0 + seg / cols
            for j in range(rows):
                q = [(u0, W[j + 1], s0), (u1, W[j + 1], s1), (u1, W[j], s1), (u0, W[j], s0)]
                st = g.verts(P(a, b) for a, b, _ in q)
                shade = [
                    mix("#8c8792", "#ffffff", 0.55 + 0.45 * sin(a * tau * 11 + 0.8) * min(1, b * 2))
                    if hero
                    else "#ececec"
                    for a, b, _ in q
                ]
                g.face(
                    (0, 1, 2, 3), "#ffffff", st, tile, [(s, lerp(a1, a0, (b - v0) / (v1 - v0))) for _, b, s in q], hero
                )
                g.col[-4:] = [(*rgb(c), 1.0) for c in shade]

    part(0, 0.52, 4 if hero else 1, f"robe_{robe}", 0.02, 0.98)
    part(0.52, 1.0, 5 if hero else 2, f"hem_{robe}", 0.02, 0.98)
    g.sheet(
        lambda u, v: (
            B.translation * 0 + P(u, 1.0) * 1.0 + (V((B.translation.x, B.translation.y, hem + 0.02)) - P(u, 1.0)) * v
        ),
        n,
        1,
        "#2a1a20",
        flip=True,
    )
    for h in (-1, 1):
        hip, knee, ankle, F, ref = fr.leg[h]
        g.limb(None, ankle, knee, 0.80, 0.80, "#5b2c22", ref, 0.05)
        with g.at(F):
            g.rbox((0, -0.04, 0.17), (0.94, 1.10, 0.34), "#e2a52c", 0.12, 4)
            g.rbox((0, -0.06, 0.045), (0.98, 1.18, 0.09), "#7a3a1c", 0.035)
            if hero:
                for i in range(4):
                    g.cord(
                        [
                            V((-0.34, -0.42 + i * 0.16, 0.30)),
                            V((0, -0.42 + i * 0.16, 0.365)),
                            V((0.34, -0.42 + i * 0.16, 0.30)),
                        ],
                        0.028,
                        "#8a2a1c",
                        5,
                    )
                g.cord(
                    [V((0, -0.56, 0.22)), V((0, -0.70, 0.30)), V((0, -0.70, 0.42))], [0.10, 0.07, 0.02], "#e2a52c", 7
                )


def _royal(g, fr, hero, phase):
    """The king's standard: a square of blue cloth with the golden falcon under a gold bar."""
    with g.at(fr.spear):
        n = 10 if hero else 6
        g.sheet(lambda u, v: V((0.09 * cos(tau * u), 0.09 * sin(tau * u), lerp(-3.0, 8.4, v))), n, 1, "#e0a878", "wood")
        W, H = 3.3, 3.3
        with g.metal():
            g.tube((-W / 2 - 0.15, -0.10, 8.1), (W / 2 + 0.15, -0.10, 8.1), 0.07, "#ffcf55", n)
            g.ball((0, 0, 8.62), (0.24, 0.24, 0.24), "#ffcf55", n)
            for h in (-1, 1):
                g.ball((h * (W / 2 + 0.2), -0.10, 8.1), (0.12, 0.12, 0.12), "#ffcf55", 6)
        P = lambda u, v: V(
            (
                (u - 0.5) * W,
                -0.13 - 0.30 * (1 - v) * sin(u * 5 + tau * phase) * 0.8 - 0.10 * sin(v * 4 + tau * phase),
                8.05 - H * (1 - v),
            )
        )
        g.sheet(P, 14 if hero else 6, 12 if hero else 5, "#ffffff", "banner")
        g.sheet(lambda u, v: P(1 - u, v) + V((0, 0.04, 0)), 14 if hero else 6, 12 if hero else 5, "#ffffff", "banner")


# ================================================================ Caesar's turtle and the officer of truce: the bodies of the other armies with new arms
SCUTUM = (2.50, 3.06)


def _borrow(
    army,
    hero,
    phase,
    mode,
    hands,
    extra,
    twist=0.0,
    nod=0.0,
    drop=0.0,
    helm=None,
    poles=((-0.4, 0.6, -0.8), (0.4, 0.6, -0.8)),
):
    """hands: right and left in torso space, or None. extra(g, right, left) draws in torso space."""
    c, e, skin = COATS[army], ACCENT[army], SKINS[ARMIES.index(army)]

    def arms(g, hero_, hips):
        out = []
        for h, side, H, pole in ((-1, "Right", hands[0], poles[0]), (1, "Left", hands[1], poles[1])):
            S = V((h * 1.526, 0, 1.75))
            E, H = cavalry.bend(S, H, 0.72, 0.876, pole)
            d = (H - E).normalized()
            up = (S - E).normalized()
            for a, b, w, over, key, kw in (
                (E, S + up * 0.193, 0.985, 0.09, "UpperArm", {}),
                (H, E, 0.98, 0.12, "LowerArm", dict(front=("cuff", army), back=("cuff", army), sides=("cuff", army))),
            ):
                L = (b - a).length + (2 * over if hero_ else 0)
                with g.at(aim((a + b) / 2, b - a)):
                    if hero_:
                        soldiers.body_part(g, side + key, (0, 0, 0), (w, w, L), c, **kw)
                    else:
                        g.box((0, 0, 0), (w, w, L), c, **kw)
            if hero_:
                g.box(E, (1.0, 1.0, 1.0), c, 0.105, 3)
            with g.at(aim(H + d * 0.20, d)):
                g.box((0, 0, 0), (0.94, 0.94, 0.50), skin, 0.12 if hero_ else 0)
            for z, w, t, k in ((0.03, 0.99, 0.15, e), (0.11, 0.95, 0.05, GOLD)):
                with g.at(aim(S + up * (0.16 + z), up)):
                    g.box((0, 0, 0), (w, 1.04, t), k, 0.03 if hero_ else 0)
            out.append(H + d * 0.2)
        if extra:
            extra(g, *out)

    return soldiers.soldier(
        army, hero, phase, mode, stance=soldiers.Stance(arms, helm, twist=twist, nod=nod, drop=drop)
    )


def _low_helmet(g, a, hero):
    """The legionary's helmet without the crest, with a gilt knob, so the shields can lie on it."""
    n = 24 if hero else 8
    S_, G_ = soldiers.STEEL, "#ffbd3e"
    g.turned([(0.19, 0.769), (0.44, 0.767), (0.705, 0.615), (0.80, 0.27)], S_, n)
    g.turned([(0.22, 0.863), (0.31, 0.863)], G_, n)
    g.box((0, 0.48, -0.008), (1.49, 0.6, 0.46), "#64758d", 0.079 if hero else 0)
    g.turned([(0.74, 0.20), (0.86, 0.16), (0.90, 0.05)], G_, 10 if hero else 5)
    for h in (-1, 1):
        with g.at(T((h * 0.584, -0.34, -0.065)) @ R("Z", h * 0.37)):
            g.box((0, 0, 0), (0.225, 0.52, 0.73), S_, 0.065 if hero else 0)
    if hero:
        g.box((0, -0.80, 0.42), (0.62, 0.10, 0.16), G_, 0.03)


EDGE = dict(
    front=(0.0, 0.40), rear=(0.0, -0.40), left=(-0.46, 0.0), right=(0.46, 0.0)
)  # the men of an edge stand this much closer to the block, their shields stay on the grid (x, y)


def turtle(hero=False, phase=0.0, mode="stand", standard=False, slope=0, place=()):
    """Shield flat overhead. place: any of front, left, right, rear: the men on the edge also close that side with an upright shield."""
    mode = mode if mode in ("march", "stand") else "march"
    W, H = SCUTUM
    t = tau * phase
    DROP = -0.10
    hz = 2.035 + DROP + soldiers.gait(phase, mode)[1]
    tw = -0.90

    def sh(g, M):
        with g.at(M @ Matrix.Diagonal((W / 1.891, 1, H / 2.858, 1))):
            soldiers.shield(g, "Roman", hero)

    yaws = dict(front=0.0, rear=pi, left=pi / 2, right=-pi / 2)
    ox, oy = (-sum(EDGE[q][k] for q in place) for k in (0, 1))

    def extra(g, r, l):
        with g.at(R("Z", -tw) @ T((ox, oy, 0))):
            sh(g, T((0, 0.10, 5.68 - hz + 0.03 * sin(t))) @ R("X", -pi / 2 + 0.085))
            for q in place:
                d = 1.52 if q in ("front", "rear") else 1.20
                sh(
                    g,
                    R("Z", yaws[q])
                    @ T((0, -d, 2.70 - hz + 0.02 * sin(t)))
                    @ R("X", 0.03 if q != "rear" else 0.0)
                    @ Matrix.Diagonal((1.0 if q in ("front", "rear") else 1.25, 1, 1, 1)),
                )

    turn = R("Z", -tw)
    left, pole = (
        (tuple(turn @ V((0.30, -0.95, 3.10 - hz))), tuple(turn @ V((0.5, 0.5, -1))))
        if "front" in place
        else ((1.05, 0.10, 3.05), (0.5, 1, -0.2))
    )
    g = _borrow(
        "Roman",
        hero,
        phase,
        mode,
        ((-1.05, -0.35, 3.05), left),
        extra,
        twist=tw,
        nod=0.04,
        drop=DROP,
        helm=_low_helmet,
        poles=((-1, 0.4, 0), pole),
    )
    g.v = [(x - ox, y - oy, z) for x, y, z in g.v]
    return g


def truce(hero=False, phase=0.0, mode="stand", standard=False, slope=0):
    """French officer with a white flag on a pole, gold epaulettes, sash and sabre. The cloth waves with phase."""
    mode = mode if mode in ("march", "charge", "stand", "wave") else "stand"
    body = "stand" if mode == "wave" else mode
    W, H = 4.3, 3.1
    GOLD = "#ffbd3e"

    def extra(g, r, l):
        n = 10 if hero else 6
        for h in (-1, 1):
            with g.at(T((h * 1.56, 0, 0))):
                g.box((0, 0, 2.10), (0.98, 1.06, 0.10), GOLD, 0.04 if hero else 0)
                for i in range(10 if hero else 0):
                    g.tube(
                        (h * 0.50, -0.45 + i * 0.10, 2.06),
                        (h * 0.56, -0.45 + i * 0.10, 1.70),
                        0.050,
                        ("#ffd467", "#d8962c")[i % 2],
                        6,
                    )
                if not hero:
                    g.box((h * 0.52, 0, 1.90), (0.07, 0.98, 0.34), GOLD)
        g.box((0, 0, 0.44), (2.10, 1.10, 0.36), "#f2f2f6", 0.06 if hero else 0)
        g.box((0, 0, 0.44), (2.11, 1.11, 0.07), "#e3202f")
        g.box((-0.80, 0.50, 0.05), (0.34, 0.14, 0.95), "#f2f2f6", 0.04 if hero else 0)
        g.box((-0.80, 0.52, -0.44), (0.38, 0.16, 0.12), GOLD, 0.03 if hero else 0)
        with g.at(T((1.16, 0.10, 0.30)) @ R("X", 0.55)):
            g.box((0, 0, -0.95), (0.09, 0.24, 2.1), "#26304a", 0.03 if hero else 0)
            g.box((0, 0, -1.95), (0.12, 0.28, 0.24), GOLD, 0.02 if hero else 0)
            g.box((0, 0, 0.12), (0.12, 0.42, 0.10), GOLD, 0.03 if hero else 0)
            g.tube((0, 0, 0.15), (0, 0, 0.62), 0.07, "#191b31", n)
        with g.at(T(r) @ R("X", -0.03 + 0.03 * sin(tau * phase)) @ R("Y", -0.05)):
            g.tube((0, 0, -2.7), (0, 0, 6.0), 0.10, "#8a5a34", n)
            g.ball((0, 0, 6.08), (0.19, 0.19, 0.19), GOLD, 10 if hero else 5)
            q = 18 if hero else 8
            rows = 10 if hero else 4

            def P(u, v):
                a = tau * phase
                return V(
                    (
                        -0.08 - u * W * 0.94,
                        u * (0.42 * sin(7.5 * u - a + v) + 0.18 * sin(12 * u - 2 * a + 1.7 * v)),
                        5.85 - H * v - 0.30 * u * u + 0.07 * u * sin(5 * u - a),
                    )
                )

            sh = lambda u, v: mix("#aeb7d6", "#ffffff", 0.62 + 0.42 * cos(7.5 * u - tau * phase + v))
            st = g.verts(P(i / q, j / rows) for j in range(rows + 1) for i in range(q + 1))
            for j in range(rows):
                for i in range(q):
                    ij = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]
                    g.face([b * (q + 1) + a for a, b in ij], "#ffffff", st, smooth=hero)
                    g.col[-4:] = [(*rgb(sh(a / q, b / rows)), 1.0) for a, b in ij]
            if hero:
                [
                    g.tube(P(0, v) + V((0.02, 0, 0)), P(0, v) + V((0.16, 0, 0)), 0.035, "#d8b070", 6)
                    for v in (0.04, 0.35, 0.65, 0.96)
                ]

    sw = cos(tau * phase) if body == "march" else 0
    return _borrow("French", hero, phase, body, ((-1.62, -0.72, 1.28), (1.58, -0.10 + 0.5 * sw, 0.16)), extra)


# ================================================================ registration
def make(army, hero=False, phase=0.0, mode="stand", standard=False, slope=0):
    k = army.split()
    if k[0] == "Spartan":
        kw = dict(face=int(k[1]) if len(k) > 1 and k[1].isdigit() else 0)
        if "bare" in k:
            kw.update(helm="off")
        return spartan(hero, phase, mode, standard, slope, **kw)
    if k[0] == "Immortal":
        return immortal(
            hero,
            phase,
            mode,
            standard,
            slope,
            robe="b" if "gold" in k else "a",
            torch_="torch" in k,
            face=1 if "gold" in k else 0,
        )
    if k[0] == "Turtle":
        return turtle(hero, phase, mode, standard, slope, place=tuple(k[1:]))
    if k[0] == "Truce":
        return truce(hero, phase, mode, standard, slope)


for _name in ("Spartan", "Immortal", "Turtle", "Truce"):
    soldiers.enlist(_name, make, CYCLE, STRIDE, running=("run",))
