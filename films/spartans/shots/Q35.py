"""From above, one plan: the big red block holds the road, a thread of fire goes round behind the mountain. And there, in a gap in the rocks, stands a second, small red block."""

import numpy as np
from films.spartans.stage.common import wall
from films.spartans.stage.gap import D0, Gap, block, cliffs, persians, spot
from films.spartans.stage.road import narrows
from films.spartans.stage.things import campfires
from films.spartans.stage.xerxes import torches

G = Gap()
narrows(s, "night", focus=(80, 0), look=dict(exposure=0.80, sunway=(-0.30, 0.30, -0.80)))
cliffs(s, G, 0.8, 8.4)
s.mark_f(1, (-116, 10, 470), (-117, 40, 0), 29)
s.mark_f(15, (-114, 24, 440), (-114, 54, 0), 29)
K = tuple(G.P(27, 0, 122))
L_ = tuple(G.P(-4, 0, 0))
s.mark_f(44, K, L_, 29)
s.mark_f(s.n, tuple(G.P(26, 0, 116)), L_, 29)
f = np.arange(1, s.n + 2)[:, None]
m = 120
D = (300 + (D0 - 24 - 300) * (f - 1) / (s.n - 6)) - 2.6 * np.arange(m)[None, :]
D = np.minimum(D, D0 - 10 - 2.6 * np.arange(m)[None, :])
torches(s, np.maximum(D, 0), size=0.95, bright=8)
persians(
    s,
    G,
    head=-12,
    ranks=30,
    files=5,
    torch=0.0,
    move=lambda A, B, r: np.minimum(0, -(D0 - 24 - 300) * (1 - (f - 1) / (s.n - 6))) + 0 * A,
    lights=0,
    hero=0,
    mode="march",
)
block(s, G, hero=0, mode="wall")
wall(s, hero=0)
campfires(s, [(-12, 62), (4, 70), (14, 58), (-6, 118), (6, 132), (-22, 126)], light=9, size=2.2)
spot(s, "Watch fire", tuple(G.P(54, 0, 26)), tuple(G.P(20, 0, 2)), ((1, 90000), (s.n, 90000)), size=1.2)
