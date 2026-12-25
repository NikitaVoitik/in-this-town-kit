"""A phone in a hand that fills the picture: a finger taps an answer, it turns green."""

from math import sin

import bpy
from mathutils import Vector as V

from engine.anim import R, T, aim, empty, fcurves, key, object_in
from engine.mesh import Mesh
from engine.nodes import Net
from library.props.screen import apply_screen


def handset(s, picture, power=1.0):
    o = s.prop("18 Phone")
    m = bpy.data.materials["SCREEN"]
    m.name = "Mote screen"
    apply_screen(m, s.picture(picture))
    m.node_tree.nodes["Display light"].inputs[1].default_value = power
    return o


def area(name, at, to, color, power, size):
    l = bpy.data.lights.new(name, "AREA")
    l.shape = "DISK"
    l.size, l.color, l.energy = size, color, power
    o = object_in(name, l)
    o.location = at
    aim(o, V(to) - V(at))
    return o


def phone(
    s,
    C,
    f0,
    f1,
    tap,
    done,
    names=("geo_ask.png", "geo_press.png", "geo_right.png"),
    sleeve="#1fb5a8",
    skin=(0.96, 0.80, 0.665),
    cam=((0, 4.32), (0, 4.02)),
):
    """The camera looks from -Y to +Y at C from frame f0 to f1; the finger lands at tap, the answer turns green at done."""
    C = V(C)
    root = empty("Hand and phone", C)
    ph = handset(s, names[0])
    ph.parent = root
    nt = bpy.data.materials["Mote screen"].node_tree
    N = Net(nt)
    em = nt.nodes["Display light"]
    old = nt.nodes["Study app"].outputs[0]
    for name, at in ((names[1], tap), (names[2], done)):
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(str(s.picture(name)))
        tx.extension = "EXTEND"
        v = N.n("Value")
        o = v.outputs[0]
        for f, x in ((1, 0.0), (at, 1.0)):
            o.default_value = x
            o.keyframe_insert("default_value", frame=f)
        old = N.mix(o, old, tx.outputs[0])
    for fc in fcurves(nt):
        for p in fc.keyframe_points:
            p.interpolation = "CONSTANT"
    hs = N.n("HueSaturation")
    hs.inputs["Saturation"].default_value = 1.35
    gm = N.n("Gamma")
    gm.inputs[1].default_value = 1.18
    nt.links.new(old, hs.inputs["Color"])
    nt.links.new(hs.outputs[0], gm.inputs[0])
    nt.links.new(gm.outputs[0], em.inputs[0])

    def part(g, name):
        o = g.finish(name)
        o.parent = root
        return o

    g = Mesh()
    g.box((-0.72, 0.52, -0.86), (1.10, 0.72, 1.15), skin, 0.14, 4)
    part(g, "Hand")
    g = Mesh()
    with g.at(T((-0.86, 0.62, -1.42)) @ R("Y", 0.30)):
        g.box((0, 0, -0.1), (1.34, 0.98, 0.26), "#ffffff", 0.05)
        g.box((0, 0, -1.3), (1.28, 0.94, 2.2), sleeve, 0.08)
    part(g, "Sleeve")
    g = Mesh()
    g.box((0, 0, 0.50), (0.36, 0.34, 1.12), skin, 0.15, 5)
    th = part(g, "Thumb")
    th.rotation_mode = "XYZ"
    for q in th.data.polygons:
        q.use_smooth = True
    B_ = V((-0.86, -0.16, -0.78))
    for f, tilt, fwd, up in (
        (1, -0.10, 0.10, 0),
        (tap - 9, -0.10, 0.10, 0),
        (tap - 5, 0.14, 0.26, 0.02),
        (tap - 2, 0.40, 0.22, 0.04),
        (tap, 0.44, 0.06, 0.04),
        (done - 1, 0.44, 0.06, 0.04),
        (done + 4, 0.10, 0.28, 0),
        (done + 10, -0.12, 0.12, 0),
    ):
        key(th, f, location=B_ + V((0, 0, up)), rotation_euler=(fwd, tilt, 0))
    for f in range(f0, f1 + 2):
        key(
            root,
            f,
            location=C + V((0.012 * sin(f * 0.07), 0, 0.016 * sin(f * 0.09))),
            rotation_euler=(0.012 * sin(f * 0.05), 0.010 * sin(f * 0.06 + 1), 0.03 * sin(f * 0.045 + 0.4)),
        )
    for f, k in ((1, 1), (tap - 1, 1), (tap, 0.985), (done, 0.985), (done + 3, 1.035), (done + 8, 1.012)):
        key(ph, f, scale=(k,) * 3)
    area("Hand light", C + V((-3, -4, 2)), C + V((-0.8, 0, -0.8)), (1, 0.92, 0.80), 60, 2)
    s.mark_f(f0, C + V((0.02, -4.32, 0.04)), C + V((0, 0, 0.01)), 50)
    s.mark_f(f1, C + V((0.02, -4.02, 0.04)), C + V((0, 0, 0.01)), 50)
    return root
