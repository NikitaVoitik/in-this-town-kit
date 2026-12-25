"""The Spartans at breakfast: feast(s, time, ...) builds the road in the morning with the table, the men who eat and the king's place."""

import random

from films.spartans.stage.road import narrows
from films.spartans.stage.things import breakfast

B0 = (-8.0, 134.0)


def feast(s, time="seven", eaters=True, look=None, near=(-8, 128, 14), n=9, skip=(), yaw=0.0, stop=None, fires=True):
    narrows(
        s,
        time,
        parts=("land", "sea", "plants", "rocks", "camp"),
        focus=(60, 120),
        clear=[(-34, 20, 108, 160)],
        near=near,
        look=look,
    )
    b = breakfast(s, B0, yaw, n=n)
    r = random.Random(7)
    b.men = []
    for i, (x, y, z, a) in enumerate(b.seats):
        if not eaters or i in skip:
            b.men.append(None)
            continue
        o = s.one(
            ("Spartan 1 bare", "Spartan 2 bare", "Spartan 3 bare", "Spartan 1", "Spartan 2")[i % 5],
            (x, y, z),
            a,
            "sit",
            r.uniform(0, 1),
            hero=True,
        )
        b.men.append(o)
    return b
