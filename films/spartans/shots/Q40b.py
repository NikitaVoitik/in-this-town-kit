"""The three of them, exactly like that: in a row, shoulders up, staring at him."""

from films.spartans.stage.common import N_, blur, fr, kid
from films.spartans.stage.road import narrows
from films.spartans.stage.table import TX, campsite

s.mark_f(1, (TX + 0.4, -133.6, 6.6), (TX, -146, 4.9), 24)
s.mark_f(s.n, (TX + 0.2, -134.6, 6.3), (TX, -146, 4.9), 24.5)
narrows(
    s,
    "day",
    clear=[(-46, 24, -170, -112)],
    near=(-14, -140, 16),
    look=dict(sunway=(-0.50, -0.55, -0.50), exposure=0.05),
)
for i, (who, x, md) in enumerate((("Max", -3.3, "crying"), ("Hero", 0, "scared"), ("Leo", 3.3, "sad"))):
    h = kid(
        s,
        who,
        TX + x,
        -146.2 + (0.8 if i == 1 else 0),
        N_ - 0.05 * (i - 1),
        mood=md,
        right_hand=(-0.7, -1.1, -0.1),
        left_hand=(0.7, -1.1, -0.1),
    )
    s.gesture(
        h,
        (0, -6, 0, 0),
        (fr(s, 6 + 2 * i), -6, 0, 0),
        (fr(s, 13 + 2 * i), 14, 0, (10, 0, -10)[i]),
        (1, 16, 0, (12, 0, -12)[i]),
    )
campsite(s)
s.spot((TX, -146, 6), (3, 9, 2), (1, 0.84, 0.66), 520, 5)
blur(s, 3.2)
