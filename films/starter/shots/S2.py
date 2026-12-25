"""Bang: Napoleon lands next to him in a cloud of dust."""

HIT = 8  # the frame in which he lands

s.sun("afternoon", face="enemy", fill=1.7)
s.air()

max = s.actor("Max", (2.1, 14, 0), 0.05, mood="neutral")
rest = {"right_hand": (-1.45, -0.3, -0.2), "left_hand": (1.45, -0.3, -0.2)}
up = {"right_hand": (-2.2, -0.9, 3.4), "left_hand": (2.2, -0.9, 3.4)}  # both arms in the air
s.pose_at(max, 1, head=(-6, 0, 0), **rest)
s.pose_at(max, HIT, head=(-6, 0, 30), **rest)
s.pose_at(max, HIT + 5, head=(-12, 0, 40), **up)
s.pose_at(max, s.n, head=(-6, 0, 40), **up)
s.mood(max, (1, "neutral"), (HIT + 2, "happy"))

napoleon = s.actor("Napoleon", (-2.0, 14, 0), 0.1)
s.only(napoleon.mark, HIT)  # nobody sees him before
s.blast((-2.0, 14, 0), HIT, 0.8)
s.dust(lambda f: [(-2.0 + x, 13, 0.3) for x in range(-4, 5, 2)] if f in (HIT, HIT + 2) else [], 1.8, density=0.5)

s.grass(-20, 20, 2, 27, 4200)
s.spot((0, 14, 4.6), (-3, -7, 1.6), (1, 0.84, 0.68), 420, 4)
s.mark(0, (0.3, -7.0, 4.6), (0.3, 14, 4.2), 38)
s.mark(1, (0.2, -5.0, 4.4), (0.2, 14, 4.2), 38)
s.shake(HIT, HIT + 9, 0.6)
