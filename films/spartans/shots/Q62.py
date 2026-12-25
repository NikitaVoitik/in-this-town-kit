"""The line everybody knows. The row of cannons behind him, the sun from the sea on one side of his face. He never takes his eyes off the road below."""

from films.spartans.stage.common import blur, fr
from films.spartans.stage.ledge import LZ, ledge

X, Y = -70.2, -0.2
s.mark_f(1, (-65.8, -9.2, 109.5), (X + 0.1, Y, 108.6), 38)
s.mark_f(s.n, (-66.6, -7.2, 109.5), (X + 0.1, Y, 109.2), 50)
G = ledge(s, skip=(3, 2), crew=(6, 7, 8, 9), wall_=False)
n = s.actor("Napoleon", (X, Y, LZ), 0.78)
s.gesture(
    n,
    (0, 12, 0, 16),
    (fr(s, 10), 12, 0, 16),
    (fr(s, 26), 2, 0, -14),
    (fr(s, 60), 1, 0, -18),
    (fr(s, 78), 8, 0, 8),
    (1, 12, 0, 14),
)
s.face(n, "closed", fr(s, s.n - 4), "smug")
s.spot((X, Y, 109.6), (5, -5, 1.6), (1, 0.78, 0.52), 240, 3)
s.motes(26, (-75, -64, -8, 6, 106, 113), (-0.04, 0.02, 0.02), 0.05, color=(1, 0.6, 0.2), seed=8, power=1.6)
blur(s, 1.8)
