"""From above: the fight in the gap. Four abreast the small red block shoves, the front of the king's guard flies, and the torches go out from the front to the back."""

from math import pi, sin

import numpy as np
from engine.anim import key, linear
from films.spartans.stage.gap import Gap, block, clear_box, cliffs, persians, spot
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from library.people.greeks.kings import leonidas

G = Gap()
P = G.P
s.mark_f(1, tuple(P(33, -1.5, 47)), tuple(P(-7, 0, 0)), 29)
s.mark_f(s.n, tuple(P(25, -1.5, 50)), tuple(P(-24, 0, 0)), 28)
narrows(
    s,
    "night",
    focus=(80, 60),
    fine=[(G.x - 60, G.x + 40, G.y - 30, G.y + 30, 0.6)],
    near=(G.x - 20, G.y, 24),
    clear=clear_box(G, 60),
    look=dict(exposure=0.74),
)
cliffs(s, G)
k = np.arange(1, s.n + 2)
f = k[:, None]
lead = np.interp(k, [1, 6, 9, 30, s.n], [0, 0, 4, 13, 34.0])
b = block(s, G, lead=lead, hero=None, ranks=12, skip=(2,))
b.mode[:] = np.where(
    (b.row == 0) & ((f + b.file * 9) % 26 < 18), "thrust", np.where(lead[:, None] > 4, "charge", b.mode)
)
b.put(hero=30, flag=None)
a = leonidas(s, tuple(P(8, 1.05)), G.face, "fierce")
for q in k:
    x_, y_, w_ = G.at(8.6 - 1.0 - lead[q - 1], 1.05)
    key(
        a.mark,
        int(q),
        location=(x_, y_, ground(x_, y_) + 0.3 * abs(sin(q * 0.55))),
        rotation_euler=(0, 0, w_ + pi + 0.10 * sin(q * 0.5)),
    )
linear(a.mark)
S = lambda q: 8 - np.interp(q, k, lead)


def move(A, B, r):
    t0 = 14 + (0 - A) * 0.42 + r.uniform(0, 5, len(A))
    t = np.maximum(0, f - t0)
    return -0.62 * np.where(t < 6, t * t / 12, t - 3) * r.uniform(0.8, 1.1, len(A))


def modes(A, mv, r):
    v = np.abs(np.gradient(mv, axis=0))
    return np.where(v > 0.12, "charge", "stop").astype(object)


def out(A, r):
    return np.maximum(6, 10 + (4 - A) * 0.52 + r.uniform(-2, 3, len(A))).astype(int)


def hits(H, A, B, X, Y, r):
    for h in H.values():
        for j, i in enumerate(h.I):
            t = next((q for q in range(6, s.n + 1) if A[i] + 0 > S(q) - 2.6), None)
            if t is None or A[i] < -26:
                continue
            t += int(r.integers(0, 3))
            u = G.d * -r.uniform(0.25, 0.55)
            w = G.l * r.uniform(-0.20, 0.20)
            h.X[t - 1, j], h.Y[t - 1, j] = X[0, i], Y[0, i]
            h.yaw[t - 1, j] = G.go
            h.fling(
                j,
                t,
                (u.x + w.x, u.y + w.y, r.uniform(0.45, 0.85)),
                (r.uniform(0.09, 0.16), r.uniform(-0.06, 0.06)),
                0.05,
                floor=0.1,
            )


persians(
    s,
    G,
    head=5.0,
    ranks=52,
    files=6,
    w=2.8,
    move=move,
    mode=modes,
    torch=0.34,
    out=out,
    lights=12,
    extra=hits,
    bright=1500,
)
s.dust(
    lambda q: [tuple(P(S(q) - 3 + 0, b_, 0.5)) for b_ in (-4, 0, 4)] if q > 6 and q % 5 == 1 else [],
    2.2,
    density=0.4,
    color=(0.62, 0.60, 0.72),
)
spot(
    s,
    "Moon on the gap",
    tuple(P(30, 14, 70)),
    tuple(P(-6, 0, 0)),
    ((1, 60000), (s.n, 60000)),
    color=(0.62, 0.74, 1),
    size=0.9,
)
s.shake(7, 14, 0.3)
