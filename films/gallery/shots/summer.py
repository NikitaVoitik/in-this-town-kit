"""Ripe fields and a road, a column of soldiers on it."""

from library.nature.fields import ROAD, land

land(s, "wheat")
road = ROAD["wheat"]
for i in range(36):
    x, y, yaw = road(100 + 5 * (i // 3), -4 + 4 * (i % 3))
    s.one("French", (x, y, s.z(x, y)), yaw, "march", (i % 5) / 5, hero=i < 9)
x, y, _ = road(76)
s.move(((x + 7, y, s.z(x, y) + 9), (4, 60, 8)), ((x + 6, y + 2, s.z(x, y) + 9), (4, 60, 8)), lens=30)
