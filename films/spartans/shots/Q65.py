"""From the air in front of the ledge: muzzle, muzzle, Napoleon, muzzle, muzzle. The matches are lit. He only nods."""

from films.spartans.stage.common import E_, fr, linstock
from films.spartans.stage.ledge import LX, LZ, ledge

Y = -0.2
s.mark_f(1, (-55.0, Y + 1.0, 105.6), (LX, Y + 0.5, 109.6), 26)
s.mark_f(s.n, (-57.0, Y + 0.7, 106.2), (LX, Y + 0.3, 109.4), 26)
G = ledge(s, skip=(2, 3), wall_=False)
n = s.actor("Napoleon", (-69.6, Y, LZ), E_ - 0.06)
s.gesture(
    n,
    (0, -3, 0, 0),
    (fr(s, 7), -4, 0, 0),
    (fr(s, 12), 17, 0, 0),
    (fr(s, 15), 17, 0, 0),
    (fr(s, 20), -2, 0, 0),
    (1, -3, 0, 0),
)
s.face(n, "closed", 1, "neutral")
h = s.actor(
    "Hero", (-73.4, Y - 4.2, LZ), E_ + 0.1, mood="excited", right_hand=(-1.1, -1.5, 1.7), left_hand=(1.4, -0.3, -0.2)
)
s.hold(linstock(), h, "Right", rot=(50, 0, 0))
s.spot((-69.6, Y, 109.6), (8, -4, -1), (1, 0.78, 0.52), 420, 4)
s.motes(40, (-74, -58, -8, 14, 104, 114), (-0.04, 0.02, 0.05), 0.06, color=(1, 0.5, 0.14), seed=8, power=2.2)
