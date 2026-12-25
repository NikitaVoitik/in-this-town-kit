"""Caesar's army breaks on the narrow road.

R = rout(n, S, ...)    a small crowd simulation: the front turns back, the back still pushes, what does not fit goes over the edge into the sea.
                       S(f): where the front line of the Spartans is at frame f
rout_put(s, R)         puts it into the shot as a Herd; men who fall lie on the road or drop into the sea
litter(s, n, box)      shields, helmets and standards on the ground          wreath()     Caesar's golden wreath, lying"""

import random
from math import cos, pi, sin, tau

import numpy as np
from mathutils import Vector as V

from engine.anim import object_in
from engine.mesh import Mesh, mesh_of
from films.spartans.stage.common import N_
from films.spartans.stage.ground import ground
from library.armies import soldiers
from library.armies.herd import ROWS, Herd, smooth

EDGE = 21.6


def rout(
    n,
    S,
    files=17,
    rows=38,
    y0=-1.0,
    news=0.75,
    late=6,
    seed=4,
    north=0.30,
    south=0.40,
    fall=0.35,
    start=0,
    shove=0.10,
    gap=2.2,
):
    """S(f): the y of the front line of the Spartans at frame f. news: how fast the panic runs south (studs a frame), late: frame it starts. fall: share of the men at the shields who go down."""
    r = np.random.default_rng(seed)
    X, Y = ROWS(files, rows, (0, y0), pi, gap, 2.35, 0.45, seed)
    m = len(X)
    w = np.interp(Y, [-200, -100, -80, 20], [2.4, 1.35, 1.0, 1.0])
    X = X * w
    p = np.stack([X, Y], 1)
    X_, Y_, st, ff = np.zeros((n + 1, m)), np.zeros((n + 1, m)), np.zeros(m, int), np.full(m, 9999)
    mood = np.zeros(m)
    jit = r.uniform(0.8, 1.2, m)
    for f in range(1 - start, n + 2):
        on = st == 0
        front = S(max(1, f))
        panic = (f - late) * news > (y0 - p[:, 1]) + r.uniform(-1, 1, m) * 0.5
        mood += ((panic * 1.0) - mood) * 0.12
        v = north * (1 - mood) - south * mood
        go = np.where(on, v * jit, 0)
        p[:, 1] += go
        p[:, 0] += np.where(
            on, 0.05 * np.sin(f * 0.2 + np.arange(m)) * mood + shove * jit * np.exp(-(((mood - 0.35) / 0.33) ** 2)), 0
        )
        for _ in range(3):
            i = np.where(st == 0)[0]
            q = p[i]
            d = q[:, None] - q[None]
            L = np.hypot(d[..., 0], d[..., 1]) + 1e-6
            k = np.clip(2.15 - L, 0, None) / 2 * 0.55
            np.fill_diagonal(k, 0)
            p[i] += np.clip((d / L[..., None] * k[..., None]).sum(1), -0.55, 0.55)
            lim = -19.3 + 0 * p[:, 1]
            lim = np.where(p[:, 1] < -90, lim + (p[:, 1] + 90) * 0.8, lim)
            p[on, 0] = np.maximum(p[on, 0], lim[on])
            p[on, 1] = np.minimum(p[on, 1], front - 2.6)
        if f >= 1:
            hit = on & (p[:, 1] > front - 3.6) & (r.uniform(0, 1, m) < fall * 0.16) & (f > 1)
            st[hit] = 1
            ff[hit] = f
            e = EDGE + np.interp(p[:, 1], [-120, -100, -80, -60], [26, 10, 3, 1])
            sea = (st == 0) & (p[:, 0] > e)
            st[sea] = 2
            ff[sea] = f
            X_[f - 1], Y_[f - 1] = p[:, 0], p[:, 1]
    print(
        "ROUT",
        m,
        "down",
        int((st == 1).sum()),
        "sea",
        int((st == 2).sum()),
        "by half",
        int(((st == 2) & (ff < n // 2)).sum()),
        flush=True,
    )
    return dict(X=X_, Y=Y_, state=st, at=ff, S=S)


def rout_put(s, R, hero=34, seed=2, splash=True, flags=61, army="Roman"):
    X, Y, st, ff, n = R["X"], R["Y"], R["state"], R["at"], s.n
    r = np.random.default_rng(seed)
    k = np.ones(5) / 5
    m = X.shape[1]
    Xs, Ys = X.copy(), Y.copy()
    for a in (Xs, Ys):
        for i in range(m):
            a[:, i] = np.convolve(np.pad(a[:, i], 2, mode="edge"), k, "valid")
    dx, dy = np.gradient(Xs, axis=0), np.gradient(Ys, axis=0)
    a = np.arctan2(dx * 0.6, -dy)
    v = np.hypot(dx, dy)
    a = np.where(v > 0.05, a, np.nan)
    for i in range(m):
        c = a[:, i]
        ok = np.where(~np.isnan(c))[0]
        a[:, i] = N_ if not len(ok) else np.interp(np.arange(n + 1), ok, np.unwrap(c[ok]))
    for i in range(m):
        a[:, i] = np.convolve(np.pad(a[:, i], 3, mode="edge"), np.ones(7) / 7, "valid")
    h = Herd(s, army, Xs, Ys, a, None, still="charge")
    drops = []
    f = np.arange(1, n + 2)
    for i in range(m):
        if st[i] == 0 or ff[i] > n:
            continue
        t = int(ff[i])
        if st[i] == 1:  # goes down at the shields and stays there
            on = f >= t
            u = np.clip((f - t) / 8, 0, 1)
            sg = -1 if r.random() < 0.7 else 1
            h.X[on, i] = Xs[t - 1, i] + r.uniform(-1, 1) * smooth(u[on])
            h.Y[on, i] = Ys[t - 1, i] - r.uniform(1, 4) * smooth(u[on])
            h.pitch[on, i] = sg * pi / 2 * u[on] ** 1.6
            h.lift[on, i] = 1.6 * np.sin(pi * u[on])
            h.loose[on, i] = True
            h.yaw[on, i] = h.yaw[t - 1, i] + r.uniform(-0.8, 0.8) * u[on]
            h.phase[on, i] = 0.25
            h.mode[on, i] = "charge"
        else:
            vx, vz = r.uniform(0.22, 0.44), r.uniform(0.10, 0.40)
            h.fling(
                i,
                t,
                (vx, r.uniform(-0.10, 0.10), vz),
                (r.uniform(-0.16, -0.07), r.uniform(-0.06, 0.06)),
                0.062,
                floor=-15.0,
            )
            T = next(j for j in range(1, 200) if vz * j - 0.031 * j * j < -14.0)
            h.hide(i, t + T + 1)
            drops.append((t + T, Xs[t - 1, i] + vx * T, Ys[t - 1, i]))
    h.put(
        hero=hero,
        flag=flags if callable(flags) else (lambda i: i % flags == 7),
        z=lambda x, y: ground(min(x, 20.5), y) if y > -100 else ground(x, y),
    )
    if splash:
        s.dust(
            lambda f: [(x, y, -13.4) for t, x, y in drops if t == f][:4],
            1.9,
            density=0.9,
            color=(0.93, 0.98, 1.0),
            rise=0.16,
            life=15,
        )
    s.drops = drops
    return h


def litter(s, n, box, seed=5, helmets=0.5):
    """What an army leaves behind: shields, helmets, a few standards, flat on the ground."""
    r = random.Random(seed)
    g = Mesh()
    soldiers.shield(g, "Roman", True)
    a = mesh_of(g, "Roman shield dropped")
    g = Mesh()
    soldiers.helmet(g, "Roman", True)
    b = mesh_of(g, "Roman helmet dropped")
    for _i in range(n):
        x, y = r.uniform(box[0], box[1]), r.uniform(box[2], box[3])
        hm = r.random() < helmets
        o = object_in("Left behind", b if hm else a)
        o.location = (x, y, ground(x, y) + (0.10 if hm else 0.22))
        o.rotation_euler = (r.uniform(-0.3, 0.3) + (0 if hm else pi / 2), r.uniform(-0.25, 0.25), r.uniform(0, tau))
        o.scale = (0.95,) * 3


def wreath():
    """Caesar's golden wreath, 1.35 in radius, lying flat, origin in its middle."""
    g = Mesh()
    q = random.Random(3)
    for i in range(44):
        a = i * tau / 44 + q.uniform(-0.03, 0.03)
        for lay in (-1, 1):
            c = V((cos(a) * 1.35, sin(a) * 1.35, 0.10 + 0.06 * lay))
            d = V((-sin(a), cos(a), 0))
            n_ = V((cos(a), sin(a), 0)) * lay
            tip = c + d * 0.62 + n_ * 0.34 + V((0, 0, 0.16 + 0.05 * lay))
            sd = (n_ * 0.5 + V((0, 0, 0.5))).normalized() * 0.15
            m_ = c.lerp(tip, 0.45)
            g.solid(
                [tuple(c), tuple(m_ + sd), tuple(tip), tuple(m_ - sd), tuple(m_ + V((0, 0, 0.05)))],
                [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)],
                [(0, 0, 0)] * 5,
                ("#ffd35c", "#f2b63a", "#ffe08a")[(i + lay) % 3],
            )
    for i in range(24):
        a, b = i * tau / 24, (i + 1) * tau / 24
        g.tube((cos(a) * 1.35, sin(a) * 1.35, 0.08), (cos(b) * 1.35, sin(b) * 1.35, 0.08), 0.07, "#d99a28", 8)
    return g.finish("Wreath")
