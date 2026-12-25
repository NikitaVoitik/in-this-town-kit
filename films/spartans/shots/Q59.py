"""The sun on his face. 'Good.'"""

from films.spartans.stage.common import E_, blur, fr
from films.spartans.stage.last_stand import drifts
from films.spartans.stage.ledge import LX, LZ, ledge

s.mark_f(1, (-61.6, -2.4, 109.2), (LX, -0.2, 109.0), 38)
s.mark_f(s.n, (-62.6, -2.0, 109.2), (LX, -0.2, 109.0), 40)
G = ledge(s, skip=(3,), crew=(6, 7, 8), wall_=False, look=dict(exposure=-0.20))
n = s.actor("Napoleon", (LX, -0.2, LZ), E_ - 0.18)
s.gesture(n, (0, 4, 0, 0), (1, -2, 0, 0))
s.face(n, "closed", fr(s, 11), "smug")
s.spot((LX, -0.2, 109.6), (6, -3, 1.6), (1, 0.80, 0.55), 80, 3)
s.motes(16, (-74, -64, -6, 5, 106, 112), (-0.05, 0.02, 0.02), 0.05, color=(1, 0.6, 0.2), seed=8, power=1.6)
blur(s, 1.8)

drifts(s, [(-78, 4, 6), (-82, -4, 7), (-84, 9, 7), (-76, 10, 4), (-80, 14, 6)])
