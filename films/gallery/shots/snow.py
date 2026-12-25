"""Blizzard."""

from library.nature.snow import flakes, gust

napoleon = s.actor("Napoleon", (0, 14, 0), 0.1)
s.gesture(napoleon, (0, 6, 0, 0), (1, 9, 0, 6))
s.troops("Guard", 60, (0, 24, 0), files=8)
flakes(s, (-16, 16, -6, 40, 0, 16), 1800, kind="blizzard", lens=8)
gust(s, [(x, y, 0.3) for x in (-10, 0, 10) for y in (10, 22)], (1.1, 0.25, 0.02))
s.move(((2, 1, 4.2), (0, 14, 4.2)), ((1.6, 2, 4.2), (0, 14, 4.2)), lens=36)
