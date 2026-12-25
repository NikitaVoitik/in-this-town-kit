"""white_flag(s, (x, y, z)) -> a white flag, its foot at the origin. It waves by itself; with wave=False you key it yourself."""

from math import sin

from engine.anim import key
from engine.mesh import Mesh


def white_flag(s, at, height=7.9, k=0, wave=True):
    g = Mesh()
    q = [(-0.05 + 3.4 * i / 8, 0.30 * sin(i * 0.9 + k), 0) for i in range(9)]
    a, b = height - 2.7, height - 0.3
    for i in range(8):
        p, n = q[i], q[i + 1]
        dz, dn = 0.1 * sin(i + k), 0.1 * sin(i + 1 + k)
        F = [(p[0], p[1], a + dz), (n[0], n[1], a + dn), (n[0], n[1], b + dn), (p[0], p[1], b + dz)]
        g.panel(F, "#fbf7ee")
        g.panel(F[::-1], "#efe9da")
    g.tube((0, 0, 0), (0, 0, height), 0.12, "#7a5a3a", 8)
    w = g.finish("White flag")
    w.location = at
    if wave:
        for f in range(1, s.n + 1, 3):
            key(w, f, rotation_euler=(0, 0.10 * sin(f * 0.32 + k), 0.12 * sin(f * 0.21 + k)))
    return w
