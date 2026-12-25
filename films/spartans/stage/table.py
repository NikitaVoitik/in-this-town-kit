"""Napoleon's field table with the model of the road on it, and the camp behind."""

from math import pi

from films.spartans.stage.common import N_
from films.spartans.stage.ground import ground
from films.spartans.stage.things import camp_chair, field_table

TX, TY = -14.0, -135.0


def table(s, chairs=False):
    t = field_table(s, (TX, TY, ground(TX, TY)), 0.0)
    if chairs:
        camp_chair(s, (TX + 1, TY - 5.6, ground(TX + 1, TY - 5.6)), pi)
    return t


def campsite(s, army=True):
    if army:
        s.troops(
            "French",
            260,
            (-2, -172, 0),
            26,
            N_,
            "stand",
            spacing=(4.2, 4.6),
            ground=ground,
            flags=lambda g, q, k: q % 4 == 1 and k % 7 == 3,
        )
