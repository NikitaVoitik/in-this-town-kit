"""One man of every army."""

ARMIES = (
    "Roman",
    "French",
    "Guard",
    "Math",
    "Physics",
    "Chemistry",
    "Biology",
    "History",
    "Spartan",
    "Immortal",
    "Immortal gold",
    "Turtle",
    "Truce",
)

s.sun("afternoon", face="enemy", fill=1.7)
s.air()
for i, army in enumerate(ARMIES):
    row, k = divmod(i, 4)
    s.one(army, (-7.8 + 5.2 * k, 6 + 7 * row, 3.2 * row), 0.1)
s.move(((0, -26, 13), (0, 14, 7.6)), ((0, -24, 13), (0, 14, 7.6)), lens=30)
