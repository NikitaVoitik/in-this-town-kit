"""Napoleon on Marengo with a kid behind him, and his cavalry."""

from library.armies.cavalry import LOOP, TRAVEL, ride, squadron

s.sun("afternoon", face="enemy", fill=1.7)
s.air()
way = TRAVEL["gallop"] / LOOP["gallop"] * (s.n - 1)
horse = ride(s, None, s.actor("Hero", (0, 0, 0), mood="scared"), "gallop", at=(0, 40, 0))
s.track(horse.root, (0, 40 - way, 0))
for line in squadron([(-24 + 8 * (i % 7), 58 + 13 * (i // 7), 0, 0) for i in range(28)], mode="gallop"):
    s.track(line, (0, -way, 0))
s.dust(lambda f: [(x, 60 - way * f / s.n, 0.5) for x in (-14, -5, 5, 14)] if f % 3 == 0 else [], 3)
s.mark(0, (5, 14, 5), (0, 42, 6), 34)
s.mark(1, (5, 14 - way, 5), (0, 42 - way, 6), 34)
