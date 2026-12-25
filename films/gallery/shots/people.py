"""Everybody with a rig of his own: the seven kids, and the commanders."""

s.sun("afternoon", face="enemy", fill=1.7)
s.air()

KIDS = (
    ("Hero", "neutral"),
    ("Max", "happy"),
    ("Leo", "amazed"),
    ("Zoe", "happy"),
    ("Kai", "focused"),
    ("Finn", "excited"),
    ("Ivy", "determined"),
)
for i, (name, mood) in enumerate(KIDS):
    kid = s.actor(
        name, (-6.9 + 4.6 * i if i < 4 else -4.6 + 4.6 * (i - 4), 6 if i < 4 else 12, 0 if i < 4 else 2.6), mood=mood
    )
    if i % 2:
        s.pose_at(kid, 1, right_hand=(-1.45, -0.3, -0.2), left_hand=(2.1, -0.9, 3.0))
for i, name in enumerate(("Napoleon", "Wellington", "Caesar", "Hannibal", "Samurai", "Viking")):
    s.actor(name, (-6 + 6 * (i % 3), 22 + 8 * (i // 3), 5.6 + 4.6 * (i // 3)))
s.move(((0, -24, 12), (0, 14, 7.6)), ((0, -22, 12), (0, 14, 7.6)), lens=30)
