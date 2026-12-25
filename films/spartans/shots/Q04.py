"""The rule, seen on somebody else: the Biology army closes in on a boy's Viking, he breaks into gold sparks, and only his helmet comes down."""

import math
from math import cos, pi, sin

import bpy
from engine.anim import key, linear, object_in

s.sun(face="enemy", fill=1.8)
s.air()
s.field()
X, Y, B, K = 0.6, 27, 15, 32
a = s.actor("Viking", (X, Y, 0), 0)
s.gesture(a, (0, 0, 0, -26), (0.24, 4, 0, -4), (1, 6, 0, 0))
print("PARTS", [o.name for o in a.col.all_objects])
try:
    w, h = s.cap(a, "Spangenhelm")
    a.col.objects.unlink(w)
    s.s.collection.objects.link(w)
    key(w, 1, hide_render=False)
    key(w, K, hide_render=True)
    key(h, 1, hide_render=True)
    key(h, K, hide_render=False)
    p0 = h.matrix_world.translation.copy()
    r0 = h.matrix_world.to_euler()
    h.scale = h.matrix_world.to_scale()
    gz = 1.0
    for f in range(K, s.n + 1):
        t = f - K
        q = min(1, max(0, t - 5) / 20)
        y = p0.y - (p0.y - 19.2) * (1 - (1 - q) ** 1.7)
        fall = p0.z - 0.055 * t * t
        z = (
            fall
            if fall > gz
            else gz
            + abs(sin(min(t - math.sqrt((p0.z - gz) / 0.055), 14) * 0.45))
            * 1.4
            * max(0, 1 - (t - math.sqrt((p0.z - gz) / 0.055)) / 14)
        )
        key(
            h,
            f,
            location=(p0.x - 1.1 * q, y, z),
            rotation_euler=(
                r0.x
                + (1 - (1 - min(1, max(0, t - 3) / 14)) ** 1.5) * 6.283
                + 0.14 * sin((t - 16) * 0.75) * (t > 16) * math.exp(-(t - 16) / 7),
                r0.y,
                r0.z + 0.018 * t,
            ),
        )
    linear(h)
except Exception as e:
    print("CAP", repr(e))
s.vanish(a, B)
glow = bpy.data.lights.new("Gold glow", "POINT")
glow.color = (1, 0.6, 0.15)
glow.use_shadow = False
glow.shadow_soft_size = 2
g = object_in("Gold glow", glow)
g.location = (X, Y - 3, 4)
for f, e in ((1, 0), (17, 0), (26, 3600), (40, 1200), (56, 0)):
    key(glow, f, energy=e)
for i in range(15):
    t = -2.4 + i * 4.8 / 14
    o = s.one("Biology", (0, 0, 0), -t)
    for f in range(1, 20):
        u = min(1, f / 16)
        u = u * u * (3 - 2 * u)
        d = 1 - 0.42 * u
        key(o, f, location=(X + sin(t) * 13.5 * d, Y + cos(t) * 12 * d, 0.35 * abs(sin(f * 0.6 + i)) * (f < 16)))
s.troops(
    "Biology",
    220,
    (0, Y + 13, 0),
    22,
    0,
    "stand",
    flags=lambda g, r_, k: r_ % 3 == 0 and k % 6 == 2,
    hero=lambda g, r_, k: r_ < 2,
)
k_ = s.actor(
    "Kai", (-2.7, 18.4, 0), pi - 0.45, mood="scared", right_hand=(-1.4, -0.1, -0.3), left_hand=(1.4, -0.6, 0.2)
)
s.gesture(k_, (0, 0, 0, 0), (0.45, 0, 0, -6), (0.7, 6, 0, -24), (1, 24, 0, -34))
s.motes(60, (-3, 4.2, Y - 4, Y + 2, 0.5, 9), (0.02, -0.03, 0.05), 0.09, f0=18, color=(1, 0.55, 0.12), seed=5, power=2.6)
s.grass(-18, 18, 6, 44, 4200)
s.mark_f(1, (1.2, 5.6, 4.9), (0.1, Y, 4.6), 36)
s.mark_f(34, (1.1, 6.4, 4.4), (0, Y, 4.2), 37)
s.mark_f(s.n, (1.0, 6.6, 3.6), (-0.7, 20, 2.5), 36)
s.shake(22, 30, 0.15)
