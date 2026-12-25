"""Now the mountain. Ten muzzles over the edge, one after the other, and he stands in the middle of it."""

from films.spartans.stage.common import E_
from films.spartans.stage.ledge import LZ, ledge
from library.effects.gunfire import fire
from library.effects.smoke import Smoke

Y = 3.4
s.mark_f(1, (-55.0, Y - 12.5, 110.4), (-69.4, Y + 2.2, 108.0), 29)
s.mark_f(s.n, (-56.5, Y - 11.5, 110.2), (-69.4, Y + 2.2, 108.0), 29)
G = ledge(s, skip=(3,), wall_=False)
S = Smoke(s, lit=(1.0, 0.90, 0.76), dark=(0.52, 0.44, 0.46), power=1.2)
T = [2, 3, 4, 0, 5, 7, 8, 10, 11, 13]
for i, q in enumerate(G):
    if q:
        fire(s, q, T[i], S, 0.72, 9000, seed=i)
S.done()
n = s.actor("Napoleon", (-69.6, Y - 3.0, LZ), E_ - 0.10)
s.gesture(n, (0, 0, 0, 0), (1, -2, 0, 0))
s.face(n, "closed", 1, "smug")
s.spot((-69.6, Y - 3, 109.6), (8, -4, -1), (1, 0.78, 0.52), 420, 4)
s.shake(2, s.n, 0.5)
