"""School children, and exam papers in the wind."""

for i, action in enumerate(("cheer", "gasp", "film")):
    s.pupils(24, (-14 + 14 * i, 6, 0), 4, action)
s.gale(40, (-20, -6, 0, 24, 3, 11), (0.35, -0.05, 0.03))
s.move(((0, -24, 10), (0, 14, 5)), ((0, -22, 9.6), (0, 14, 5)), lens=30)
