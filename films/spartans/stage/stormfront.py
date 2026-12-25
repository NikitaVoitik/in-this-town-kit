"""The coast twice, as the same picture: in the sun (shot T41) and in the storm (T42). blends/Q32.py lays the storm over the day, from the horizon down."""

from films.spartans.stage.common import E_, nap
from films.spartans.stage.fleet import anchored, fleet, lightning
from films.spartans.stage.road import narrows
from films.spartans.stage.xerxes import court

N = 44
RAIN = 25
FLASH = 31


def shore(s, time):
    X, Y = 47.0, -147.0
    s.mark_f(1, (33.0, -152.4, 8.2), (70, -139, 9.5), 30)
    s.mark_f(N, (34.6, -151.8, 7.8), (70, -139, 10.5), 32)
    day = time == "day"
    narrows(
        s,
        time,
        clear=[(20, 70, -170, -120)],
        near=(X, Y, 20),
        focus=(150, -140),
        look=dict(sunway=(0.72, 0.16, -0.42)) if day else dict(exposure=0.55),
        sea_kw=dict(amp=2.6, scale=1.9),
    )
    r = anchored(s, seed=4)
    court(s, r)
    fleet(s, 1000, skip=lambda x, y: x < 250 and -230 < y < -60, seed=2, gap=(60, 96), calm=1.3)
    n = nap(s, X, Y, E_ - 0.10)
    F = lambda f: (f - 1) / (s.n - 1)
    s.gesture(n, (0, -2, 0, 0), (F(12), -2, 0, 0), (F(26), -12, 0, 0), (1, -13, 0, 0))
    if not day:
        lightning(s, (FLASH,))
        o = s.rain((X - 5, X + 32, Y - 20, Y + 22, 0, 30), 1000, power=0.5, seed=3)
        s.only(o, RAIN, s.n)
    s.spot((X, Y, 6), (-7, -3, 3), (1, 0.84, 0.66), 260, 4)
