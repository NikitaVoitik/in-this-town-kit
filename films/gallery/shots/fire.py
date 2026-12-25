"""Somebody falls out of the sky, things burn."""

from library.effects.comets import comet, land, ring
from library.effects.fire import fire, firelight, smoke

HIT = 20
s.sun("afternoon", face="enemy", fill=0.8)
viking = s.actor("Viking", (0, 12, 0), mood=None)
comet(s, (0, 12, 0), HIT)
land(s, viking, 0, 12, HIT)
ring(s, 0, 12, HIT)
spots = [(-9, 22, 0, 4, 9), (8, 26, 0, 5, 11), (-3, 34, 0, 6, 12)]
fire(s, spots)
smoke(s, [(x, y, z + h) for x, y, z, _, h in spots], 5)
firelight(s, (-8, 18, 5))
s.move(((3, -9, 5), (0, 14, 5)), ((2.6, -8, 4.8), (0, 14, 5)), lens=30)
