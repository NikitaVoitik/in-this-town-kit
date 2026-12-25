"""The three hundred cheer.

crest(s, files, ranks)   they stand on the road at the top of the slope, with their king; nobody is on the rocks (build the road with drop=11)
whiter(k)                snow k studs further down the mountain, for shots that look at it from the plain"""

import bpy
import numpy as np

from films.spartans.stage.ground import ground
from library.armies.herd import ROWS, Herd
from library.people.greeks.kings import arms, leonidas


def whiter(k=20.0):
    """Snow k studs further down, for shots that look at the mountain from the plain. After narrows()."""
    n = 0
    for q in bpy.data.materials["Narrows land"].node_tree.nodes:
        v = [i for i in q.inputs if i.type == "VALUE" and not i.is_linked]
        for i in v:
            for a, b in ((118.0, 118.0 - k), (136.0, 136.0 - k), (0.20, 0.04), (0.38, 0.22)):
                if abs(i.default_value - a) < 1e-4 and any(
                    abs(
                        j.default_value
                        - (136.0 if a == 118.0 else 118.0 if a == 136.0 else 0.38 if a == 0.20 else 0.20)
                    )
                    < 1e-4
                    or getattr(j, "done", 0)
                    for j in v
                    if j is not i
                ):
                    q["swap"] = 1
        if q.get("swap"):
            for i in v:
                for a, b in ((118.0, 118.0 - k), (136.0, 136.0 - k), (0.20, 0.04), (0.38, 0.22)):
                    if abs(i.default_value - a) < 1e-4:
                        i.default_value = b
                        n += 1
                        break
    print("WHITER", n, flush=True)


def crest(s, files=14, ranks=13, at=(0.0, -25.5), hero=60, yaw=0.0, king=(-1.5, -31.5)):
    """The cheering three hundred on the road, at the top of the slope (narrows(drop=11)): nobody on the rocks. Their king in front of them."""
    r = np.random.default_rng(6)
    X, Y = ROWS(files, ranks, at, 0, 3.1, 3.9, 0.5, 5)
    K_ = np.hypot(X - king[0], Y - king[1]) > 5.0
    X, Y = X[K_], Y[K_]
    g = Herd(s, "Spartan", X, Y, yaw + r.normal(0, 0.22, len(X)), "cheer", phase0=r.uniform(0, 1, len(X)))
    g.put(hero=hero, flag=lambda i: i in (17, 52, 90))
    a = leonidas(s, (*king, ground(*king)), yaw + 0.1, "fierce", wind=0.35)
    for i in range(0, 9):
        arms(s, a, right=(-1.7, -0.5, 2.8 + 0.45 * (i % 2)), f=1 + 7 * i)
    return a
