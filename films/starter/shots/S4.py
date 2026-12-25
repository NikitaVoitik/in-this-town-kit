"""Max grins. The camera rises: nine hundred men are marching up behind him."""

s.sun("afternoon", face="enemy", fill=1.7)
s.air()

max = s.actor("Max", (0, 14, 0), 0.0, mood="smug")
s.pose_at(max, 1, head=(0, 0, 8), right_hand=(-1.45, -0.3, -0.2), left_hand=(1.45, -0.3, -0.2))
s.pose_at(max, s.n, head=(-4, 0, 0), right_hand=(-1.45, -0.3, -0.2), left_hand=(1.45, -0.3, -0.2))

# 900 men in three blocks, 14 side by side. They march towards us (yaw 0).
s.troops("French", 900, (0, 34, 0), files=14, groups=3)
for x in (-9, 9):
    s.standard("French", (x, 27, 0), yaw=0.25, height=15, width=6.4)

s.grass(-20, 20, 2, 27, 4200)
s.spot((0, 14, 4.6), (-3, -7, 1.6), (1, 0.84, 0.68), 420, 4)
s.mark(0, (0.2, 4.5, 4.4), (0, 14, 4.5), 40)
s.mark(0.35, (0.2, 3.5, 4.8), (0, 14, 4.6), 40)
s.mark(1, (0, -16, 19), (0, 40, 5), 32)
