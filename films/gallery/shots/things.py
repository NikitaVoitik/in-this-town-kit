"""Small things: exams, a folded plane, tea, a sword, flags."""

from library.armies.white_flag import white_flag

s.sun("afternoon", face="enemy", fill=1.7)
s.air()
for i, (title, grade) in enumerate((("MATH", "A"), ("HISTORY", None))):
    sheet = s.paper(title, grade=grade, folds=not grade)
    sheet.location, sheet.rotation_euler = (-1.4 + 2.8 * i, 6, 1.7), (1.2, 0, 0)
plane = s.plane(0.7)
plane.location, plane.rotation_euler = (-2.6, 5, 4.2), (0.3, 0.2, 0.6)
for thing, x in zip(s.teaset(), (-2.2, 0, 0)):
    thing.location = (x, 3.4, 0.7 if x else 0.1)
sword = s.gladius()
sword.location, sword.rotation_euler = (2.6, 5, 2.4), (0, 0.3, 0)
for i, army in enumerate(("French", "Roman", "Math", "Physics")):
    s.standard(army, (-7.5 + 5 * i, 16, 0), height=13, width=4.4)
white_flag(s, (0, 11, 0))
s.move(((0, -8, 5), (0, 8, 4.0)), ((0, -7, 4.8), (0, 8, 4.0)), lens=34)
