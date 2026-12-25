"""One cannon fires with a Smoke of its own (fire), and the earth that flies up where a ball hits (clods)."""

import random
from math import cos, sin, tau

import bpy
from mathutils import Vector as V
from mathutils import noise

from engine.anim import key, linear, object_in
from engine.mesh import Mesh

# ---------------------------------------------------------------- cannons and gunners


def fire(s, gun, f, smoke=None, size=1.0, light=6000, kick=2.2, seed=1, flame=True, back=14):
    """gun: (obj, x, y, yaw) from gun_lines. A star of fire at the muzzle, the gun jumps back, smoke if a Smoke is given."""
    o, x, y, a = gun
    dx, dy = sin(a), -cos(a)
    z = o.location.z
    h = z + 3.55
    p0 = o.location.copy()
    q = random.Random(seed)
    if kick and 1 <= f <= s.n + 2:
        for ff, k in ((max(1, f - 1), 0), (f + 1, 0.75), (f + 3, 1.0), (f + back, 0.0)):
            key(o, ff, location=p0 - V((dx, dy, 0)) * kick * k + V((0, 0, 0.35 if ff == f + 1 else 0)))
    if flame and -1 <= f <= s.n:
        for z_, (w0, k, col, pw) in enumerate(((1.7, 1.0, (1, 0.17, 0.005), 1.5), (1.0, 0.62, (1, 0.60, 0.10), 3.0))):
            g = Mesh()
            m = 14
            for i in range(m):
                t = i * tau / m + q.uniform(-0.16, 0.16)
                L = q.uniform(1.0, 3.0) * k
                d = V((sin(t) * L, -q.uniform(4.0, 9.0) * k, cos(t) * L))
                e = V((cos(t), 0, -sin(t))) * w0 * 0.42
                g.solid(
                    [tuple(e), tuple(-e), (0, -1.8, 0), tuple(d)],
                    [(0, 1, 3), (1, 2, 3), (2, 0, 3)],
                    [(0, 0, 0)] * 3,
                    "#ffffff",
                )
            m_ = g.finish("Muzzle star", mat=s.glow_mat(f"Muzzle star {z_}", col, pw))
            m_.location = (x + dx * (4.4 + z_ * 1.0), y + dy * (4.4 + z_ * 1.0), h)
            m_.rotation_euler = (0, 0, a)
            m_.visible_shadow = False
            for ff, kk in ((f, 0.75), (f + 1, 1.4), (f + 2, 1.15), (f + 3, 0.9)):
                if ff >= 1:
                    key(m_, ff, scale=(kk * size,) * 3)
            s.only(m_, max(1, f), max(1, f + 2))
        if light:
            l = bpy.data.lights.new("Muzzle light", "POINT")
            l.color = (1, 0.58, 0.25)
            l.shadow_soft_size = 1.5
            lo = object_in("Muzzle light", l)
            lo.location = (x + dx * 6.5, y + dy * 6.5, h + 1.5)
            for ff, e in (
                (1, 0),
                (max(1, f - 1), 0),
                (max(1, f), light),
                (max(2, f + 2), light * 0.4),
                (max(3, f + 5), 0),
            ):
                key(l, ff, energy=e)
    if flame and smoke and f >= 1:
        for j, (d, w) in enumerate(((3.6, 1.5), (5.6, 2.3), (8.2, 1.7))):
            smoke.fire.append((x + dx * d * size, y + dy * d * size, h, w * size, f, 3 + (j == 1)))
    if smoke:
        smoke.shot(x + dx * 4.6, y + dy * 4.6, h, a, f, size, seed)


# ---------------------------------------------------------------- soldiers who act, horses that jump

CLODS = []


def clods(s, p, f0, n=8, v=(0, 0), power=1.0, size=0.2, seed=1, life=22, up=(0.25, 0.8)):
    """Wet earth thrown by a hoof or a shot. v: studs per frame the whole lot flies along the ground."""
    q = random.Random(seed)
    if not CLODS:
        for c in ("#4a2b1a", "#5f3a26", "#38210f"):
            for j in range(2):
                g = Mesh()
                g.ball((0, 0, 0), (1, 1, 1), c, 7)
                o = g.finish("clod")
                d = o.data
                bpy.data.objects.remove(o)
                CLODS.append(d)
                for w in d.vertices:
                    w.co *= 1 + 0.45 * noise.noise(w.co * 1.7 + V((j * 9, 3, 1)))
    for i in range(n):
        a = q.uniform(0, tau)
        k = size * (q.uniform(0.3, 0.8) if i % 3 else q.uniform(0.8, 1.7))
        r = power * q.uniform(0.03, 0.22)
        vz = power * q.uniform(*up)
        o = object_in("Clod", q.choice(CLODS))
        p0 = V(p)
        if f0 > 1:
            key(o, 1, hide_render=True)
        key(o, max(1, f0), hide_render=False)
        for f in range(max(1, f0), min(s.n, f0 + life) + 1):
            t = f - f0
            h = vz * t - 0.045 * t * t
            if h < -0.5:
                key(o, f, hide_render=True)
                break
            key(
                o,
                f,
                location=p0 + V((cos(a) * r * t + v[0] * t, sin(a) * r * t + v[1] * t, h)),
                scale=(k,) * 3,
                rotation_euler=(0.27 * t * (i % 3 - 1), 0.31 * t, a),
            )
        linear(o)
