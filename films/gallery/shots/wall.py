"""The closed wall of the Spartans."""

from library.people.greeks.formations import wall

s.sun("afternoon", face="enemy", fill=1.7)
s.air()
wall(s, (0, 14, 0), files=20, ranks=10, mode="thrust")
s.grass(-24, 24, -4, 12, 4200)
s.move(((5, -9, 4.2), (0, 16, 3.6)), ((4, -7, 4.2), (0, 16, 3.6)), lens=32)
