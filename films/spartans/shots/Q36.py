"""Black night on the path. The king's light falls on one single man who stands in his way. Behind him there is only darkness."""

from films.spartans.stage.common import fr
from films.spartans.stage.dark import DARK, torch_for
from films.spartans.stage.gap import Gap, clear_box, cliffs, spot
from films.spartans.stage.road import narrows
from library.people.greeks.kings import arms, leonidas, xerxes

G = Gap()
P = G.P
s.mark_f(1, tuple(P(-7.4, 3.1, 7.4)), tuple(P(6, -0.4, 5.8)), 32)
s.mark_f(s.n, tuple(P(-5.4, 2.7, 7.2)), tuple(P(6.4, -0.1, 6.1)), 37)
narrows(
    s, "night", fine=[(G.x - 26, G.x + 46, G.y - 30, G.y + 26, 0.5)], near=(G.x, G.y, 20), clear=clear_box(G), look=DARK
)
cliffs(s, G, 1.0, 5.6)
x = xerxes(s, tuple(P(-1.6, -1.5)), G.go, "neutral", staff=False, torch=True)
arms(s, x, right=(-1.5, -0.9, 1.0), f=1)
arms(s, x, right=(-1.2, -1.6, 2.3), f=10)
a = leonidas(s, tuple(P(8.6, 0.2)), G.face, "sly", spear=False)
t, _ = torch_for(s, a, lit=None)
arms(s, a, right=(-1.70, -0.85, 0.55), f=1)
s.gesture(a, (0, 14, 0, 0), (fr(s, 6), 10, 0, 0), (fr(s, 13), -2, 0, 0), (1, 0, 0, -3))
spot(
    s,
    "Torch finds him",
    tuple(P(0.2, -2.6, 8.6)),
    tuple(P(8.6, 0.2, 4.0)),
    ((1, 40), (4, 300), (10, 5200), (s.n, 5600)),
    size=0.74,
)
