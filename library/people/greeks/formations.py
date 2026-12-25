"""Spartans and Persians in formation. Single ones and marching blocks work like every other army: s.troops("Spartan", ...).

wall(s, pos, files=20, ranks=15, mode="wall")          the closed phalanx, first rank at pos, 44 studs wide with 20 files.
                                                       mode: wall, thrust, up (spears up), cheer. hero: how many ranks are the detailed ones
immortals(s, count, pos, files=4, torches=0.18)        a column of the Persian guard at night, a part of them with torches;
                                                       lights: how many torches near the front really give light

The armies and their movements (library/people/greeks/men.py):
    "Spartan"     also "Spartan 1" to "Spartan 3" (other faces under a pushed back helmet) and "Spartan 2 bare" (no helmet).
                  march, run, charge, stand, cheer: spacing (4.4, 4.6) or wider. Made for the closed wall, spacing (2.2, 3.2):
                  wall, wall2 (aimed over the first rank), wall3 (spear up), thrust, up, wallcheer. turn: from running away to the wall.
                  sit: eats at a table, seat 1.27 high
    "Immortal"    blue, "Immortal gold" yellow; + " torch": a torch instead of the spear. march, stand, stop, charge
    "Turtle"      Caesar's legionary, shield overhead; "Turtle front", "Turtle left" ... also close that side. march, stand, spacing (2.2, 2.85)
    "Truce"       a French officer with a white flag. march, stand, wave

Good to know: the men of a turtle look odd alone, their elbows are up. Torches are made for dusk and night."""

import random
from math import cos, sin

import bpy
from mathutils import Vector as V

from engine.anim import fcurves, key, object_in
from library.armies import soldiers as crowd
from library.people import generals

act = generals.act


# ---------------------------------------------------------------- crowds with places of our own
def _troop(s, army, motion, pts, hero=False, move=None, once=None, frames=None):
    """pts: (x, y, z, yaw, phase in frames, dye). move: [(frame, [positions])], straight between them. once: the motion plays one time from this frame and holds."""
    if not pts:
        return []
    period = crowd.CYCLE[motion]
    graph = s.crowd.bank(army, motion, hero, False, 0)
    if once is not None:
        name = graph.name + " once"
        g2 = bpy.data.node_groups.get(name)
        if not g2:
            g2 = graph.copy()
            g2.name = name
            for n in g2.nodes:
                if n.type == "MATH" and n.operation == "FLOORED_MODULO":
                    n.operation = "MINIMUM"
                    n.inputs[1].default_value = period - 1
        graph = g2
        pts = [(*p[:4], -once, p[5]) for p in pts]
    me = bpy.data.meshes.new(f"{army} {motion}")
    me.from_pydata([p[:3] for p in pts], [], [])
    for j, n in enumerate(("heading", "phase", "dye"), 3):
        me.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", [float(p[j]) for p in pts])
    o = object_in(me.name, me)
    o["army"] = army
    o["soldiers"] = len(pts)
    o.modifiers.new("Ranks", "NODES").node_group = graph
    if move:
        o.shape_key_add(name="Basis")
        kb = []
        for f, q in move:
            k = o.shape_key_add(name=f"at {f}")
            k.data.foreach_set("co", [c for p in q for c in p])
            kb.append((f, k))
        for i, (f, k) in enumerate(kb):
            for g, v in (
                (kb[i - 1][0] if i else f - 1, 0.0 if i else 1.0),
                (f, 1.0),
                (kb[i + 1][0] if i + 1 < len(kb) else f + 1, 0.0 if i + 1 < len(kb) else 1.0),
            ):
                k.value = v
                k.keyframe_insert("value", frame=g)
        for fc in fcurves(me.shape_keys):
            for p in fc.keyframe_points:
                p.interpolation = "LINEAR"
    if frames:
        s.only(o, frames[0], frames[1])
    return [o]


def _place(pos, yaw, x, y):
    """x to his left when he looks along yaw, y behind him"""
    return pos[0] + x * cos(yaw) - y * sin(yaw), pos[1] + x * sin(yaw) + y * cos(yaw)


def _ground(s, x, y, pos):
    z = s.z(x, y) if callable(getattr(s, "z", None)) else 0.0
    return z if abs(z - pos[2]) < 6 else pos[2]


def _grid(s, pos, yaw, files, ranks, gap, r, jit=0.04):
    out = []
    for j in range(ranks):
        row = []
        for i in range(files):
            x, y = _place(
                pos, yaw, (i - (files - 1) / 2) * gap[0] + r.uniform(-jit, jit), j * gap[1] + r.uniform(-jit, jit) * 2
            )
            row.append((x, y, _ground(s, x, y, pos)))
        out.append(row)
    return out


def wall(s, pos=(0, 0, 0), files=20, ranks=15, yaw=0, mode="wall", hero=2, gap=(2.2, 3.2), frames=None, seed=1):
    r = random.Random(seed)
    out = []
    G = _grid(s, pos, yaw, files, ranks, gap, r)
    groups = {}
    for j, row in enumerate(G):
        m = (
            {"cheer": "wallcheer"}.get(mode, mode)
            if j == 0 or mode not in ("wall", "thrust")
            else ("wall2", "wall3")[min(1, j - 1)]
        )
        per = crowd.CYCLE[m]
        for i, p in enumerate(row):
            groups.setdefault((m, j < hero), []).append(
                (
                    *p,
                    yaw,
                    (r.randrange(per) if m == "thrust" else r.choice((0, 1, 2, 3, 4)) + 3 * (i % 3)),
                    r.uniform(-0.10, 0.08),
                )
            )
    for (m, h), pts in groups.items():
        out += _troop(s, "Spartan", m, pts, h, frames=frames)
    return out


def immortals(
    s,
    count,
    pos,
    files=4,
    yaw=0,
    motion="march",
    torches=0.18,
    spacing=(4.4, 4.8),
    hero=2,
    lights=6,
    king=False,
    seed=2,
):
    r = random.Random(seed)
    ranks = -(-count // files)
    G = _grid(s, pos, yaw, files, ranks, spacing, r, 0.20)
    per = crowd.CYCLE[motion]
    n = s.n
    go = V((*_place((0, 0), yaw, 0, -1), 0)) * 2 * crowd.gait(0, motion)[0] * (n - 1) / per
    groups = {}
    out = []
    lit = []
    to = lambda p: (p[0] + go.x, p[1] + go.y, _ground(s, p[0] + go.x, p[1] + go.y, pos))
    for q, p in enumerate([p for row in G for p in row][:count]):
        t = r.random() < torches or q == 1
        a = "Immortal" + (" gold" if r.random() < 0.45 else "") + (" torch" if t else "")
        groups.setdefault((a, q // files < hero), []).append(
            (*p, yaw, r.choice((0, 0, 1, 1, 2, 19)) if per > 1 else 0, r.uniform(-0.09, 0.09))
        )
        lit += [p] if t else []
    for (a, h), pts in groups.items():
        out += _troop(
            s, a, motion, pts, h, move=[(1, [p[:3] for p in pts]), (n, [to(p) for p in pts])] if go.length > 0 else None
        )
    for _i, p in enumerate(lit[:lights]):
        d = bpy.data.lights.new("Torch light", "POINT")
        d.color = (1.0, 0.50, 0.16)
        d.shadow_soft_size = 0.4
        o = object_in("Torch light", d)
        x, y = _place((0, 0), yaw, -1.45, -1.35)
        e = V((x, y, 6.6))
        for f, k in ((1, V(p)), (n, V(to(p)))):
            key(o, f, location=k + e)
        for fc in fcurves(o):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
        for f in range(1, n + 3, 3):
            key(d, f, energy=520 * r.uniform(0.78, 1.18))
    if king:
        x, y = _place(pos, yaw, 0, spacing[1] * 0.5)
        out += s.troops("Immortal", 1, (x, y, pos[2]), 1, yaw, motion, flags=lambda *_: True, hero=True)
    return out
