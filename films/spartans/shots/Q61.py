"""The burning match is a hand's breadth from the touchhole."""

from films.spartans.stage.common import blur, fr, linstock
from films.spartans.stage.ledge import LZ, ledge

G0 = 4
gx, gy = -69.3, 6.7
s.mark_f(1, (-62.8, -0.6, 111.8), (gx - 1.6, gy + 2.4, 108.8), 36)
s.mark_f(s.n, (-63.4, 0.2, 111.5), (gx - 1.6, gy + 2.4, 108.9), 38)
G = ledge(s, skip=(3, 5), crew=(7, 8, 9), wall_=False)
h = s.actor(
    "Hero", (gx - 2.6, gy + 3.4, LZ), 0.30, mood="neutral", right_hand=(-1.2, -1.45, 1.75), left_hand=(1.4, -0.3, -0.2)
)
s.gesture(h, (0, 10, 0, -10), (fr(s, 7), 0, 0, 18), (1, -2, 0, 22))
s.mood(h, (1, "neutral"), (6, "excited"))
m = linstock()
s.hold(m, h, "Right", rot=(-70, 0, 0))
s.motes(14, (gx - 4, gx - 1, gy, gy + 3, 107.5, 111), (0.02, 0, 0.08), 0.06, color=(1, 0.4, 0.06), power=4, seed=3)
s.spot((gx - 2, gy + 3, 110), (6, -4, 2), (1, 0.80, 0.55), 220, 3)
blur(s, 2.8)
