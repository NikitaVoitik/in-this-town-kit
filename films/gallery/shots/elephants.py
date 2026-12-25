"""Hannibal on an elephant, at a run, and two more behind."""

s.sun("afternoon", face="enemy", fill=1.7)
s.air()
s.stampede()
for kind, x, y in (("Jade", 0, 34), ("Saffron", -13, 56), ("Citadel", 12, 60)):
    elephant = s.elephant(kind, lambda f, x=x, y=y: (x, y - 0.5 * f))
    if kind == "Jade":
        s.saddle(elephant)
s.dust(lambda f: [(x, 36 - 0.5 * f, 0.6) for x in (-3, 3)] if f % 3 == 0 else [], 2.4)
s.move(((7, -8, 5), (0, 24, 7)), ((6, -10, 5), (0, 14, 8)), lens=30)
