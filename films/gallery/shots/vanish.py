"""A commander who has lost goes up in embers. A shell strikes behind him."""

s.sun("afternoon", face="enemy", fill=1.7)
s.air()
caesar = s.actor("Caesar", (0, 14, 0), 0.05)
s.vanish(caesar, 14)
s.motes(60, (-4, 4, 11, 17, 0, 9), (0, 0, 0.09), 0.07)
s.burst((8, 26, 0), 12, 1)
s.collapse(s.troops("Math", 60, (-8, 30, 0), files=8), 14)
s.grass(-20, 20, 2, 27, 4200)
s.shake(12, 20, 0.4)
s.move(((0.6, -4, 5), (0, 14, 4.4)), ((0.4, -3, 5), (0, 14, 4.4)), lens=34)
