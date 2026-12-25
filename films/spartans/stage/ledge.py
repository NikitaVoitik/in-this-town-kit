"""On the ledge above the wall, at sunrise: ledge(s, time="seven", skip=(3,)) -> the cannons (None where one is left out)."""

import bpy

from films.spartans.stage import road
from films.spartans.stage.common import gunners, wall
from films.spartans.stage.road import narrows

LX, LZ = -71.0, 105.0


def ledge(
    s,
    time="seven",
    skip=(),
    drop=26,
    crew=True,
    wall_=True,
    parts=("land", "sea", "plants", "rocks"),
    look=None,
    near=(-72, 8, 22),
    fine=True,
    mode="wall",
    yaw=0,
):
    narrows(s, time, parts=parts, fine=[(-92, -60, -26, 46, 0.45)] if fine else [], near=near, look=look)
    L = road.battery(s, drop=drop)
    G = []
    for i, q in enumerate(L):
        o = q[0]
        if i in skip:
            bpy.data.objects.remove(o)
            G.append(None)
        else:
            G.append(q)
    if crew:
        gunners(
            s,
            [(q[1], q[2], q[3], LZ) for i, q in enumerate(L) if i not in skip and (crew is True or i in crew)],
            crew=(0, 3),
        )
    if wall_:
        wall(s, mode=mode, yaw=yaw, hero=0)
    return G
