"""Cannons that fire.

battery(s, [(x, y, z, frame or [frames]), ...], yaw=0)   -> the cannon objects. They look to -Y for yaw 0; recoil, flame, light, smoke.
bank(s, x0, x1, y0, y1, h)                               an earth bank to put them on"""

import random
from math import cos, pi, sin

import bpy
from mathutils import Matrix
from mathutils import Vector as V

from engine.anim import key, object_in
from engine.mesh import Mesh


def battery(
    s,
    places,
    yaw=0,
    hero=True,
    smoke=True,
    size=3.0,
    dense=0.9,
    tint=(0.80, 0.62, 0.52),
    life=30,
    back=2.0,
    light=5200,
    flame=1.0,
):
    src = s.append("army", "Field gun • hero" if hero else "Field gun • crowd")
    R = Matrix.Rotation(yaw, 3, "Z")
    puffs = {}
    out = []
    r = random.Random(3)
    fw = R @ V((0, -1, 0))
    for x, y, z, fire in places:
        fs = [fire] if isinstance(fire, (int, float)) else list(fire)
        o = s.instance(src, (x, y, z), yaw)
        out.append(o)
        p = V((x, y, z))
        key(o, 1, location=p)
        for f in fs:
            key(o, max(1, f), location=p)
            key(o, f + 2, location=p - fw * back)
            key(o, f + 12, location=p)
        if fs:
            mouth = p + fw * 4.7 + V((0, 0, 3.7))
        for f in fs:
            fl = bpy.data.lights.new("Muzzle light", "POINT")
            fl.color = (1, 0.55, 0.2)
            fl.shadow_soft_size = 1.5
            lo = object_in("Muzzle light", fl)
            lo.location = mouth + fw * 2.5
            for ff, e in ((max(1, f - 1), 0), (f, light), (f + 2, light * 0.35), (f + 6, 0)):
                key(fl, ff, energy=e)
            for z_, (w0, kk) in ((0, (1.5, 1.0)), (1, (0.9, 0.6))):
                g = Mesh()
                q = random.Random(int(x * 10 + y * 3) + z_ + f)
                for i in range(16):
                    a_ = i * 2 * pi / 16 + q.uniform(-0.15, 0.15)
                    L = q.uniform(2.6, 5.0) * kk
                    d = V((sin(a_) * L, -q.uniform(1.5, 6.0) * kk, cos(a_) * L))
                    side = V((cos(a_), 0, -sin(a_))) * w0 * 0.45
                    g.solid(
                        [tuple(side), tuple(-side), (0, -1.4, 0), tuple(d)],
                        [(0, 1, 3), (1, 2, 3), (2, 0, 3)],
                        [(0, 0, 0)] * 3,
                        "#ffffff",
                    )
                fo = g.finish(
                    "Flame", mat=s.glow_mat(f"Flame {z_}", ((1, 0.33, 0.05), (1, 0.82, 0.45))[z_], (2.4, 7)[z_])
                )
                fo.location = mouth + fw * (z_ * 1.2)
                fo.rotation_euler.z = yaw
                fo.visible_shadow = False
                key(fo, 1, hide_render=f > 1)
                key(fo, f, hide_render=False, scale=(0.7 * flame,) * 3)
                key(fo, f + 1, scale=(1.35 * flame,) * 3)
                key(fo, f + 3, scale=(flame,) * 3)
                key(fo, f + 4, hide_render=True)
            for k in range(4):
                c = mouth + fw * (1.5 + 2.2 * k) + V((r.uniform(-1, 1), 0, 0))
                puffs.setdefault(f + 1 + 2 * k, []).append(tuple(c))
    if smoke and puffs:
        s.dust(
            lambda f: puffs.get(f, []),
            size,
            density=dense,
            rise=0.08,
            drift=(fw.x * 0.8, fw.y * 0.8),
            color=tint,
            life=life,
            grow=1.8,
        )
    return out


def bank(s, x0, x1, y0, y1, h, color="#6b5a3a", gabions=True, gaps=()):
    """An earth bank so that guns fire over the heads in front of it."""
    b = Mesh()
    b.solid(
        [
            (x0, y0 - 2, 0),
            (x1, y0 - 2, 0),
            (x1, y1, 0),
            (x0, y1, 0),
            (x0, y0, h),
            (x1, y0, h),
            (x1, y1 - 2, h),
            (x0, y1 - 2, h),
        ],
        [(0, 1, 5, 4), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)],
        [(0, 0, 0)] * 8,
        color,
    )
    b.finish("Earth bank")
    n = int((x1 - x0) / 3)
    for i in range(n if gabions else 0):
        x = x0 + 1.5 + 3 * i
        if any(abs(x - g) < 1.7 for g in gaps):
            continue
        g = Mesh()
        g.tube((0, 0, -0.2), (0, 0, 2.0), 0.95, "#8a6a42", 12)
        o = g.finish("Gabion")
        o.location = (x, y0 - 0.4, h - 0.9)
