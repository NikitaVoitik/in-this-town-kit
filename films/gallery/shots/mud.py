"""Rain, mud and mist."""

s.mudfield()
s.actor("Wellington", (0, 14, 0), 0.1, mood="arrogant")
s.troops("French", 80, (0, 26, 0), files=10)
s.rain((-14, 14, -4, 26, 0, 16))
s.fog([(x, 22, 2) for x in (-12, 0, 12)], 7, 0.35)
s.move(((2, -4, 4.4), (0, 14, 4.2)), ((1.6, -3, 4.4), (0, 14, 4.2)), lens=34)
