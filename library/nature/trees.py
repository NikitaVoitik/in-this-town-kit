"""Birches, firs and bushes. Each seed grows a different one."""

import random
from math import cos, sin, tau

from mathutils import Vector as V

from engine.mesh import Mesh, mesh_of


# ---------------------------------------------------------------- trees, village
def birch(seed):
    r = random.Random(seed)
    g = Mesh()
    H = r.uniform(12, 15.5)
    bark, black = "#eef0ea", "#2c2a2e"
    lean = V((r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05), 1))
    p = V((0, 0, -0.4))
    w = 0.52
    for i in range(5):
        q = p + lean * H * 0.19 + V((r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), 0))
        g.tube(p, q, w, bark, 7, w * 0.84)
        m = p.lerp(q, r.uniform(0.2, 0.7))
        g.tube(m, m + lean * r.uniform(0.12, 0.3), w * 0.99, black, 7, w * 0.96)
        p = q
        w *= 0.84
    fam = r.choice(
        (("#a8c23a", "#8bb02c", "#6d9426"), ("#c9c33a", "#a9b631", "#839c2a"), ("#e0b636", "#c9a22e", "#9d8f2c"))
    )
    for i in range(13):
        u = i / 12
        a = i * 2.4 + r.uniform(-0.3, 0.3)
        z = H * (0.40 + 0.62 * u)
        k = (1 - abs(u - 0.35) * 1.05) * 3.1
        q = r.uniform(1.3, 2.0) * (1.05 - 0.45 * u)
        g.ball(
            (lean.x * z + cos(a) * k * 0.62, lean.y * z + sin(a) * k * 0.62, z),
            (q, q, q * 0.80),
            fam[(i + (u < 0.4)) % 3 if u < 0.8 else 0],
            6,
        )
    return mesh_of(g, "Birch")


def fir(seed):
    r = random.Random(seed + 90)
    g = Mesh()
    H = r.uniform(15, 20)
    g.tube((0, 0, -0.5), (0, 0, H * 0.25), 0.62, "#5a3a26", 7, 0.5)
    n = 6
    for i in range(n):
        u = i / (n - 1)
        z0 = H * (0.12 + 0.70 * u)
        h = H * (0.30 - 0.06 * u)
        w = (4.5 * (1 - u) ** 0.85 + 0.9) * r.uniform(0.92, 1.08)
        m = 9
        a0 = r.uniform(0, tau)
        ring = [
            (
                cos(a0 + tau * k / (2 * m)) * w * (1.0 if k % 2 == 0 else 0.74),
                sin(a0 + tau * k / (2 * m)) * w * (1.0 if k % 2 == 0 else 0.74),
                z0 - (0.55 if k % 2 == 0 else 0.0),
            )
            for k in range(2 * m)
        ]
        c = ("#1f5a35", "#26683a", "#2f7540")[(i + seed) % 3]
        for k in range(2 * m):
            g.panel([ring[k], ring[(k + 1) % (2 * m)], (0, 0, z0 + h)], c, uv=[(0, 0)] * 3)
            g.panel([ring[(k + 1) % (2 * m)], ring[k], (0, 0, z0 + 0.6)], "#163f28", uv=[(0, 0)] * 3)
    return mesh_of(g, "Fir tree")


def bush(seed):
    r = random.Random(seed + 7)
    g = Mesh()
    for i in range(5):
        a = i * 1.3
        q = r.uniform(0.8, 1.5)
        g.ball(
            (cos(a) * 1.1, sin(a) * 1.1, q * 0.55),
            (q, q, q * 0.85),
            r.choice(("#5f8a2a", "#7a9c33", "#4c7527", "#93a63a")),
            6,
        )
    return mesh_of(g, "Bush")
