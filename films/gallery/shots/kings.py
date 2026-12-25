"""Generals and kings: Kutuzov in his chair, Alexander, Leonidas, Xerxes on the throne."""

from library.people.generals import alexander, folding_chair, kutuzov, sit
from library.people.greeks.formations import immortals
from library.people.greeks.kings import leonidas, seated, throne, xerxes

s.sun("afternoon", face="enemy", fill=1.7)
s.air()
chair = folding_chair(s, (-3.4, 8, 0), 0.15)
sit(s, kutuzov(s, (-3.4, 8, 0), 0.15, "one"), chair)
alexander(s, (3.2, 9, 0), -0.1, "smirk", sabre=True)
leonidas(s, (-3.6, 17, 1.6), 0.1, "fierce")
seat = throne(s, (3.6, 19, 3.4), -0.1)
seated(s, xerxes(s, (3.6, 19, 3.4), -0.1, "arrogant"), seat)
immortals(s, 16, (0, 30, 0), files=8, motion="stand", torches=0, lights=0)
s.grass(-20, 20, 2, 27, 4200)
s.move(((0, -16, 11), (0, 14, 5)), ((0, -14.5, 10.5), (0, 14, 5)), lens=34)
