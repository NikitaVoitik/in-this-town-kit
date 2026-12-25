"""Hundreds of school children in one object. `s.pupils(...)` uses this."""

from math import atan2, cos, sin
from random import Random

import bpy
import numpy as np
from mathutils import Matrix

from engine.anim import R, T
from engine.project import asset
from library.armies.crowd import layout
from library.people.scale import KID_SCALE
from library.people.school_wardrobe import EXTRAS, PARTS, SLOTS, STUDENTS

GRAPH = "School • performance"
MODES = ("idle", "cheer", "point", "gasp", "film", "write")
FACES = ("neutral", "excited", "shocked")
TRACK = PARTS + EXTRAS
PERIOD = 48


def attribute(data, key, kind, values):
    layer = data.attributes.new(key, kind, "POINT")
    if kind == "FLOAT4X4":
        arr = np.array(values, dtype="f").transpose(0, 2, 1).copy()
    else:
        arr = np.asarray(values, dtype="f")
    layer.data.foreach_set("value", arr.ravel())


class School:
    def __init__(self, scene):
        self.scene = scene
        if GRAPH not in bpy.data.node_groups:
            with bpy.data.libraries.load(str(asset("models/kids_crowd.blend"))) as (_, dst):
                dst.node_groups = [GRAPH]
        self.graph = bpy.data.node_groups[GRAPH]
        self.carriers = []

    def place(self, rows, name="School"):
        """Rows contain (position, yaw, style 0..23, action, phase, speed, face or None)."""
        xyz, channel, style, phase, tempo, placement = [], [], [], [], [], []
        for pos, yaw, index, mode, offset, rate, face in rows:
            if not 0 <= index < len(STUDENTS):
                raise ValueError(index)
            keys = PARTS + ({"film": ["Phone"], "write": ["Pencil", "Desk"]}.get(mode, []))
            for k in keys:
                xyz.append(tuple(pos))
                channel.append(MODES.index(mode) * len(TRACK) * PERIOD + TRACK.index(k))
                pick = FACES.index(face) if face and k == "Head" else 0
                style.append(
                    (
                        len(SLOTS) * index + SLOTS.index(k)
                        if k in SLOTS
                        else len(SLOTS) * len(STUDENTS) + EXTRAS.index(k)
                    )
                    + pick
                )
                # The hair follows the same transform as the head but never adds a face offset.
                if face and k == "Head":
                    channel[-1] -= TRACK.index("Head") - TRACK.index("Hair")
                phase.append(offset)
                tempo.append(rate * 24 * self.scene.render.fps_base / self.scene.render.fps)
                placement.append(T(pos) @ R("Z", yaw) @ Matrix.Scale(KID_SCALE, 4))
        data = bpy.data.meshes.new(name)
        data.from_pydata(xyz, [], [])
        for key, vals in [("channel", channel), ("style", style), ("phase", phase), ("tempo", tempo)]:
            attribute(data, key, "FLOAT", vals)
        attribute(data, "placement", "FLOAT4X4", placement)
        obj = bpy.data.objects.new(name, data)
        self.scene.collection.objects.link(obj)
        obj["students"] = len(rows)
        obj["student_scale"] = KID_SCALE
        obj.modifiers.new("School", "NODES").node_group = self.graph
        self.carriers.append(obj)
        return obj

    def deploy(
        self,
        count,
        shape="blocks",
        *,
        origin=(0, 0, 0),
        heading=0,
        files=16,
        groups=1,
        spacing=(6.1, 4.6),
        gap=10,
        radius=None,
        seed=7,
        motion="idle",
        face=None,
        target=None,
        ground=None,
        offset=0,
        jitter=(0.15, 0.42),
        yaw_jitter=0.09,
        tempo=(0.84, 1.16),
        stagger=0.34,
        name="School",
    ):
        """Actions, phases and expressions accept constants or (group,rank,file) callbacks. Angles in radians."""
        rng = Random(seed)
        rows = []
        deck = []
        for x, y, turn, g, r, k in layout(count, shape, files, groups, spacing, gap, radius, 0):
            x += rng.uniform(-jitter[0], jitter[0]) + spacing[0] * stagger * (r % 2 - 0.5)
            y += rng.uniform(-jitter[1], jitter[1])
            X = origin[0] + x * cos(heading) - y * sin(heading)
            Y = origin[1] + x * sin(heading) + y * cos(heading)
            Z = origin[2] + (ground(X, Y) if ground else 0)
            yaw = atan2(target[0] - X, Y - target[1]) if target is not None else heading + turn
            if not deck:
                deck = list(range(len(STUDENTS)))
                rng.shuffle(deck)
            nearby = [STUDENTS[row[2]] for row in rows if (row[0][0] - X) ** 2 + (row[0][1] - Y) ** 2 < 8.2**2]

            def score(k):
                return sum(
                    4 * (STUDENTS[k][0] == other[0]) + 2 * (STUDENTS[k][2] == other[2]) + (STUDENTS[k][1] == other[1])
                    for other in nearby
                )

            index = min(reversed(deck), key=score)
            deck.remove(index)

            def pick(v):
                return v(g, r, k) if callable(v) else v

            rows.append(
                (
                    (X, Y, Z),
                    yaw + rng.uniform(-yaw_jitter, yaw_jitter),
                    index,
                    pick(motion),
                    rng.randrange(PERIOD) + pick(offset),
                    rng.uniform(*tempo),
                    pick(face),
                )
            )
        return self.place(rows, name)
