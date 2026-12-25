"""He strikes a torch on the rim of his shield. It flares up, and behind him torch after torch goes up, further and further back: the whole gap is full of Spartans. They stood there in the dark all the time. Then the king's face."""

from films.spartans.stage.common import fr
from films.spartans.stage.dark import DARK, reveal, torch_for
from films.spartans.stage.gap import Gap, block, clear_box, cliffs, persians, spot
from films.spartans.stage.road import narrows
from library.people.greeks.formations import act
from library.people.greeks.kings import arms, leonidas, xerxes

C = 45
HIT = 7
G = Gap()
P = G.P
s.mark_f(1, tuple(P(-5.0, 2.7, 7.2)), tuple(P(7.4, 0.0, 6.0)), 37)
s.mark_f(HIT + 1, tuple(P(-4.8, 2.7, 7.3)), tuple(P(7.6, 0.0, 6.0)), 36)
s.mark_f(C - 1, tuple(P(-7.0, 2.6, 9.6)), tuple(P(10.5, 0.0, 6.2)), 27)
s.mark_f(C, tuple(P(6.0, -1.0, 6.8)), tuple(P(-1.6, -1.5, 6.9)), 40)
s.mark_f(s.n, tuple(P(5.6, -1.1, 6.8)), tuple(P(-1.6, -1.5, 7.0)), 41)
narrows(
    s, "night", fine=[(G.x - 26, G.x + 46, G.y - 30, G.y + 26, 0.5)], near=(G.x, G.y, 20), clear=clear_box(G), look=DARK
)
cliffs(s, G, 1.0, 5.6)
x = xerxes(s, tuple(P(-1.6, -1.5)), G.go, "neutral", staff=False, torch=True)
arms(s, x, right=(-1.2, -1.6, 2.3), f=1)
act(s, x, (1, "neutral"), (C + 3, "shocked"))
a = leonidas(s, tuple(P(8.6, 0.2)), G.face, "sly", spear=False)
t, fl = torch_for(s, a, lit=HIT)
s.gesture(a, (0, 0, 0, -3), (fr(s, HIT - 2), 8, 0, 14), (fr(s, HIT + 7), -4, 0, 0), (1, 0, 0, 3))
arms(s, a, right=(-1.70, -0.85, 0.55), f=1)
arms(s, a, right=(-1.0, -1.7, 1.2), f=HIT - 3)
arms(s, a, right=(-1.5, -1.6, 1.7), f=HIT)
arms(s, a, right=(-1.85, -0.75, 2.75), f=HIT + 7)
arms(s, a, right=(-1.85, -0.75, 2.8), f=s.n)
R = 13
h = block(s, G, first=13.5, ranks=R, mode="stand", hero=None)
T0 = HIT + 4 + 2.3 * h.row
for i in range(len(h.row)):
    h.size[: max(0, int(T0[i]) - 1), i] = 0
h.put(hero=60, flag=None)
reveal(s, G, h, T0, every=2)
persians(s, G, head=-10, ranks=14, files=6, mode="stop", torch=0.3, lights=5)
spot(
    s, "On him", tuple(P(0.2, -2.6, 9.0)), tuple(P(8.6, 0.2, 4.0)), ((1, 5600), (HIT, 5600), (HIT + 4, 6800)), size=0.74
)
spot(s, "On the king", tuple(P(4.6, 1.2, 8.2)), tuple(P(-1.6, -1.5, 6.6)), ((1, 200), (C - 1, 200), (C, 2600)))
s.shake(HIT + 1, HIT + 5, 0.12)
