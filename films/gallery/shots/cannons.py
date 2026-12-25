"""A row of cannons with their crews, and a line of muskets."""

from engine.anim import object_in
from library.armies.gunners import CREW, gunner, local
from library.armies.guns import battery
from library.armies.volley import volley

s.sun("afternoon", face="enemy", fill=1.7)
s.air()
places = [(-14 + 14 * i, 24, 0) for i in range(3)]
battery(s, [(*p, 4 + 12 * i) for i, p in enumerate(places)], dense=0.5)
for x, y, z in places:
    for pose, side, behind, turn in CREW:
        man = object_in("Gunner", gunner("French", pose, True))
        man.location, man.rotation_euler.z = (*local(x, y, 0, side, behind), z), turn
line = [(-20 + 4.4 * i, 46, 0) for i in range(10)]
for x, y, yaw in line:
    s.one("French", (x, y, 0), yaw)
volley(s, line, 22)
s.move(((-10, 4, 8), (1, 25, 3.4)), ((-9, 5, 7.6), (1, 25, 3.4)), lens=30)
