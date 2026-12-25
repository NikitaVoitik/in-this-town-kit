"""Along the long table: bowls, cups, bread, one plate with steam over it. Nobody sits there. Behind it Napoleon's army walks through the open road."""

import numpy as np
from films.spartans.stage.breakfast import feast
from films.spartans.stage.common import E_, blur
from library.armies.herd import ROWS, Herd

s.mark_f(1, (13.0, 128.2, 6.4), (-6.0, 138.5, 3.4), 26)
s.mark_f(s.n, (7.6, 128.6, 5.7), (-8.5, 137.0, 3.2), 27)
b = feast(s, eaters=False, near=(-2, 134, 18), look=dict(sunway=(-0.70, 0.40, -0.44)))
X, Y = ROWS(15, 4, (-24, 144.5), 0, 4.0, 3.9, 0.1)
f = np.arange(1, s.n + 2)[:, None]
H = Herd(s, "French", X + 0.21 * f, np.tile(Y, (s.n + 1, 1)), E_, "march", phase0=(np.arange(60) // 15 % 2) * 0.5)
H.put(hero=60, flag=lambda i: i in (19, 26))
s.spot(tuple(b.chop), (4, -6, 5), (1, 0.84, 0.60), 260, 3)
blur(s, 3.2)
