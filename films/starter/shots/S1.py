"""Max alone in the field, he looks down at his empty hands.

A shot is a small script. It gets `s`, the Shot, with everything a scene can do (engine/shot.py lists the parts).
Places are (x, y, z) in studs: x to the right, y away from us, z up. A kid is about 6 studs tall.
s.n is the length in frames, 24 a second. It comes from the voice, so do not count on a number."""

s.sun("afternoon", face="enemy", fill=1.7)  # "enemy": the light helps people who look at the camera
s.air()

# yaw 0 looks at us, positive turns to his left. mood is one of his painted faces.
max = s.actor("Max", (0, 14, 0), 0.05, mood="crying")
for frame, head, hands in ((1, (2, 0, 14), -0.9), (s.n // 2, (14, 0, 0), -1.5), (s.n, (16, 0, -4), -1.5)):
    s.pose_at(max, frame, head=head, right_hand=(-0.8, hands, 1.5), left_hand=(0.8, hands, 1.5))

s.grass(-20, 20, 2, 27, 4200)
s.spot((0, 14, 4.6), (-3, -7, 1.6), (1, 0.84, 0.68), 420, 4)

# The camera: (where it stands), (what it looks at), lens in mm. 0 = first frame, 1 = last one.
s.mark(0, (0.8, -3.5, 5.2), (0, 14, 3.6), 42)
s.mark(1, (0.5, -1.0, 4.9), (0, 14, 3.5), 42)
