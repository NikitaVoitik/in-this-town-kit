"""Between two cliffs: four shields fill the whole gap, one of them is the king's. Then from the side: Leonidas' shield hits Xerxes, the golden hat flies, the torch falls, and he stumbles back into his own army."""

from math import cos, pi, sin

import bpy
import numpy as np
from engine.anim import key, linear
from films.spartans.stage.common import fr
from films.spartans.stage.dark import DARK
from films.spartans.stage.gap import Gap, block, clear_box, cliffs, persians, spot
from films.spartans.stage.ground import ground
from films.spartans.stage.hat import appear, bare, golden_hat, on_head, throw
from films.spartans.stage.road import narrows
from library.armies.herd import smooth
from library.people.greeks.formations import act
from library.people.greeks.kings import arms, fire, leonidas, upright, xerxes
from mathutils import Vector as V

G = Gap()
P = G.P
A = 14
C = 25
HIT = 32
LB = 1.05
side = lambda a, b, z: tuple(P(a, 0, z) + G.l * b)
s.mark_f(1, tuple(P(-9.5, 0.3, 6.2)), tuple(P(10, 0, 6.2)), 27)
s.mark_f(C - 1, tuple(P(-6.6, 0.2, 5.8)), tuple(P(10, 0, 5.8)), 27)
s.mark_f(C, side(7.4, 14.2, 7.6), side(3.0, 0, 5.0), 29)
s.mark_f(HIT, side(6.4, 13.2, 7.2), side(2.2, 0, 5.3), 29)
s.mark_f(s.n, side(3.6, 13.4, 7.0), side(-0.3, 0, 5.4), 29)
narrows(
    s,
    "night",
    fine=[(G.x - 30, G.x + 46, G.y - 30, G.y + 30, 0.5)],
    near=(G.x, G.y, 24),
    clear=clear_box(G),
    look=dict(
        DARK, sun=("#9fbcff", 0.9), rim=("#b8d0ff", 1.1), fill=("#7c98f4", 0.35), world=("#24388a", 0.28), exposure=0.60
    ),
)
cliffs(s, G)
for o in [
    o
    for o in bpy.data.objects
    if o.name.startswith("Cliff of the gap") and (o.location - G.o).dot(G.l) > 0 and (o.location - G.o).dot(G.d) < 30
]:
    s.only(o, 1, C - 1)
k = np.arange(1, s.n + 2)
f = k[:, None]
lead = np.where(k < C, 1.2 * smooth((k - A + 3) / 5), np.interp(k, [C, HIT, s.n], [0, 2.0, 7.0]))
h = block(s, G, ranks=9, hero=None, mode="stand", lead=lead, skip=(2,))
t0 = A + h.row * 0.8 + (h.file % 2)
h.mode[:] = np.where(
    f >= C,
    np.where(h.row < 2, "charge", "charge"),
    np.where(f < t0, "wall3", np.where(h.row == 0, "wall", np.where(h.row == 1, "wall2", "wall3"))),
)
h.size[C - 1 :, (h.file >= 2) & (h.row < 5)] = 0
h.size[C - 1 :, h.row == 0] = 0
h.put(hero=60, flag=None)
a = leonidas(s, tuple(P(8, LB)), G.face, "fierce")
L = np.where(k < C, 7.7 - 1.2 * smooth((k - A + 3) / 5), np.interp(k, [C, HIT - 1, HIT + 2, s.n], [9.6, 5.2, 4.6, 2.6]))
arms(s, a, left=(0.9, -1.0, 1.0), f=1)
arms(s, a, left=(0.9, -1.0, 1.0), f=A - 2)
arms(s, a, left=(0.8, -1.5, 1.3), f=A + 2)
arms(s, a, left=(1.2, -1.0, 1.1), f=C)
arms(s, a, left=(0.9, -1.0, 1.2), f=HIT - 4)
arms(s, a, left=(0.1, -2.3, 1.7), f=HIT)
arms(s, a, left=(0.2, -2.1, 1.6), f=s.n)
upright(s, a, "shield", (C, (0.10, -1, 0)), (HIT, (0, -1, 0.10)), (s.n, (0, -1, 0.10)))
upright(s, a, "spear", (C - 1, (-0.03, -0.02, 1)), (C, (-0.05, 0.75, 1)), (s.n, (-0.05, 0.75, 1)))
s.gesture(
    a,
    (0, 0, 0, 0),
    (fr(s, C), 6, 0, 0),
    (fr(s, HIT - 3), 4, 0, 24),
    (fr(s, HIT), 20, 0, -8),
    (1, 16, 0, -4),
    bone="UpperTorso",
)
for q in k:
    x, y, w = G.at(L[q - 1], LB)
    key(
        a.mark,
        int(q),
        location=(x, y, ground(x, y) + (0.40 * abs(sin((q - C) * 0.62)) if q >= C else 0)),
        rotation_euler=(0, 0, w + pi),
    )
linear(a.mark)
for sd, ph in (("Left", 0), ("Right", pi)):
    s.gesture(
        a,
        (0, 0, 0, 0),
        (fr(s, C - 1), 0, 0, 0),
        *[(fr(s, q), -30 * cos((q - C) * 0.62 + ph) - 14, 0, 0) for q in range(C, s.n + 1, 2)],
        bone=sd + "UpperLeg",
    )
    s.gesture(
        a,
        (0, 0, 0, 0),
        (fr(s, C - 1), 0, 0, 0),
        *[(fr(s, q), 22 + 24 * max(0, sin((q - C) * 0.62 + ph)), 0, 0) for q in range(C, s.n + 1, 2)],
        bone=sd + "LowerLeg",
    )
# the king
x = xerxes(s, tuple(P(2.3, 0.7)), G.go, "neutral", staff=False, torch=True)
bare(x)
act(s, x, (1, "arrogant"), (C + 3, "shocked"))
arms(s, x, right=(-1.5, -1.3, 2.0), left=(1.74, -0.08, 0.06), f=C)
arms(s, x, right=(-1.6, -1.4, 2.3), left=(1.5, -1.2, 1.6), f=HIT - 1)
arms(s, x, right=(-2.5, -0.6, 2.4), left=(2.4, -0.5, 1.2), f=HIT + 4)
arms(s, x, right=(-2.5, -0.2, 2.2), left=(2.4, -0.3, 0.9), f=s.n)
XA = np.interp(k, [C, HIT, HIT + 6, s.n], [2.3, 2.2, -0.4, -1.4])
LE = np.interp(k, [HIT - 1, HIT + 4, HIT + 9, s.n], [0, 0.46, 0.30, 0.40])
for q in k:
    u, v, w = G.at(XA[q - 1], 0.7)
    key(
        x.mark,
        int(q),
        location=(u, v, ground(u, v) + 0.5 * max(0, sin((q - HIT) / 6 * pi)) * (HIT <= q <= HIT + 6)),
        rotation_euler=(float(LE[q - 1]) * -1, 0, w + 0.50),
    )
linear(x.mark)
s.gesture(
    x, (0, 0, 0, 0), (fr(s, HIT), -4, 0, 0), (fr(s, HIT + 3), -22, 0, 10), (fr(s, HIT + 9), 10, 0, 16), (1, 10, 0, 10)
)
appear(s, x.mark, C)
hat = golden_hat()
for q in range(C, HIT + 1):
    p_, r_, k_ = on_head(s, x, q).decompose()
    hat.scale = k_
    key(hat, q, location=p_, rotation_euler=tuple(r_.to_euler()))
throw(
    s,
    hat,
    HIT,
    on_head(s, x, HIT),
    G.d * -0.26 + G.l * 0.04 + V((0, 0, 0.52)),
    (0.16, 0.20, 0.05),
    0.046,
    P(-2, 3, 0.8).z,
)
s.only(hat, C)
t_ = x.things["torch"][0]
s.s.frame_set(HIT)
M = t_.matrix_world.copy()
fall = t_.copy()
s.s.collection.objects.link(fall)
fall.parent = None
fall.animation_data_clear()
fall.hide_render = False
throw(s, fall, HIT, M, G.d * -0.03 + G.l * 0.52 + V((0, 0, 0.30)), (0.24, 0.10, 0.02), 0.09, P(1, 3, 0.4).z)
fire(s, (0, 0, 1.45), 1.25, fall)
s.only(fall, HIT + 1)
s.only(t_, C, HIT)
s.s.frame_set(1)


def late(H, A_, B_, *_):
    for g_ in H.values():
        g_.size[: C - 1] = 0
        g_.size[:, (B_[g_.I] > 1.0) & (A_[g_.I] > -9.5)] = 0


persians(s, G, extra=late, head=-6.2, ranks=40, files=6, w=2.7, mode="stop", torch=0.26, lights=9, narrow=False)
spot(s, "On the shields", tuple(P(-8, -3.6, 11)), tuple(P(9, 0, 4.2)), ((1, 17000), (C - 1, 17000), (C, 0)), size=1.3)
spot(s, "On the kings", side(6, 15, 17), side(2, 0, 4.5), ((1, 0), (C - 1, 0), (C, 15000)), size=1.1)
spot(
    s,
    "Moon behind",
    side(-4, -10, 26),
    side(2, 0, 4),
    ((1, 0), (C - 1, 0), (C, 16000)),
    color=(0.62, 0.74, 1),
    size=1.0,
)
s.dust(
    lambda f: (
        [tuple(P(7.0, b, 0.4)) for b in (-4, -1.5, 1.5, 4)]
        if f in (A + 2, A + 4)
        else [tuple(P(2.8, 0.8, z)) for z in (0.4, 4.4)]
        if f == HIT
        else []
    ),
    1.8,
    density=0.5,
)
s.shake(A, A + 7, 0.28)
s.shake(HIT, HIT + 6, 0.34)
