"""Install a second switch beside the original expression. Also works on appended collections."""

import bpy

from engine.project import asset

SHAPES = ("closed", "slight", "open", "wide", "o", "fv", "mbp", "smug", "cold")
MOODS = {"napoleon": ("neutral", "smug"), "wellington": ("neutral", "arrogant", "smirk")}


def material(actor):
    if isinstance(actor, str):
        actor = bpy.data.collections[actor]
    if hasattr(actor, "head_mat"):
        return actor.head_mat
    if isinstance(actor, bpy.types.Material):
        return actor
    mats = {o.active_material for o in actor.all_objects if o.active_material and o.active_material.get("mouth_actor")}
    if len(mats) != 1:
        raise ValueError(f"Expected one talking head in {actor.name}, found {len(mats)}")
    return mats.pop()


def install(actor, name):
    """Call on a freshly constructed Napoleon or Wellington, or pass the original head material."""
    m = material(actor)
    if m.get("mouth_actor"):
        return m
    nt = m.node_tree

    def node(t, x, y):
        n = nt.nodes.new("ShaderNode" + t)
        n.location = (x, y)
        return n

    def link(value, socket):
        if isinstance(value, bpy.types.NodeSocket):
            nt.links.new(value, socket)
        else:
            socket.default_value = value

    def op(kind, a, b, x, y, vec=False):
        n = node("VectorMath" if vec else "Math", x, y)
        n.operation = kind
        link(a, n.inputs[0])
        link(b, n.inputs[1])
        return n.outputs[0]

    face = next(n for n in nt.nodes if n.label == "face")
    bsdf = nt.nodes["Principled BSDF"]
    skin = bsdf.inputs["Base Color"].links[0].from_node
    original = skin.outputs[2]
    face.location = (-2200, 400)
    # Arrange the original expression branch above the mouth patch.
    for j, n in enumerate(n for n in nt.nodes if n.type == "TEX_IMAGE"):
        n.location = (-1790 + 550 * j, 1050)
    for j, n in enumerate(n for n in nt.nodes if n.type == "MATH"):
        n.location = (-1780 + 550 * j, 450)
    for j, n in enumerate(n for n in nt.nodes if n.type == "MIX" and n != skin):
        n.location = (-1410 + 550 * (j // 2), 1070 - 410 * (j % 2))
    skin.location = (-200, 920)
    bsdf.location = (540, 600)
    nt.nodes["Material Output"].location = (870, 600)
    mouth = node("Value", -2200, -60)
    mouth.name = "Mouth"
    mouth.label = "Mouth  0–8"
    mouth.use_custom_color = True
    mouth.color = (0.16, 0.41, 0.38)
    control = mouth.outputs[0]
    control.default_value = 0
    # Keep the source UV layer unmodified. Each expression occupies two rows of four cells.
    idx = op("SUBTRACT", control, 1, -1980, -70)
    col = op("MODULO", idx, 4, -1770, -70)
    row = op("FLOOR", op("DIVIDE", idx, 4, -1770, -290), 0, -1560, -290)
    mood = op("MULTIPLY", face.outputs[0], 2, -1780, 154)
    offset = node("CombineXYZ", -1120, -90)
    link(col, offset.inputs[0])
    link(op("ADD", row, mood, -1350, -270), offset.inputs[1])
    uv = node("TexCoord", -2200, -530).outputs["UV"]
    # Map the original mouth box to [0,1] and test all four edges before substitution.
    local = op("MULTIPLY", op("SUBTRACT", uv, (0.25, 56 / 1024, 0), -1960, -590, True), (2, 4, 0), -1740, -590, True)
    bound = op("SUBTRACT", local, (0.5, 0.5, 0), -1510, -750, True)
    ab = node("VectorMath", -1310, -750)
    ab.operation = "ABSOLUTE"
    link(bound, ab.inputs[0])
    sep = node("SeparateXYZ", -1100, -750)
    link(ab.outputs[0], sep.inputs[0])
    dist = op("MAXIMUM", sep.outputs[0], sep.outputs[1], -900, -750)
    inside = op("LESS_THAN", dist, 0.498, -700, -750)
    enabled = op("GREATER_THAN", control, 0.5, -700, -970)
    gate = op("MULTIPLY", inside, enabled, -480, -750)
    mapped = op("ADD", local, offset.outputs[0], -900, -145, True)
    sample = op("MULTIPLY", mapped, (0.25, 0.5 / len(MOODS[name]), 1), -680, -145, True)
    tex = node("TexImage", -455, -130)
    tex.image = bpy.data.images.load(str(asset(f"textures/lips/{name}_mouths.png")), check_existing=True)
    if not tex.image.packed_file:
        tex.image.pack()
    tex.extension = "CLIP"
    link(sample, tex.inputs["Vector"])
    patch = node("Mix", -104, -110)
    patch.data_type = "RGBA"
    link(tex.outputs["Alpha"], patch.inputs[0])
    link(skin.inputs[6].default_value[:], patch.inputs[6])
    link(tex.outputs["Color"], patch.inputs[7])
    switch = node("Mix", 236, 600)
    switch.data_type = "RGBA"
    link(gate, switch.inputs[0])
    link(original, switch.inputs[6])
    link(patch.outputs[2], switch.inputs[7])
    link(switch.outputs[2], bsdf.inputs["Base Color"])
    m["mouth_actor"] = name
    m["mouths"] = " | ".join(f"{i} {s}" for i, s in enumerate(SHAPES))
    return m


def key(socket, value, frame):
    socket.default_value = float(value)
    if frame is not None:
        socket.keyframe_insert("default_value", frame=frame)


def stepped(m, socket):
    from bpy_extras.anim_utils import action_get_channelbag_for_slot

    anim = m.node_tree.animation_data
    bag = action_get_channelbag_for_slot(anim.action, anim.action_slot)
    fc = bag.fcurves.find(socket.path_from_id("default_value"))
    for pt in fc.keyframe_points:
        pt.interpolation = "CONSTANT"
    return fc


def talk(actor, shape="closed", frame=None, mood=None):
    """Omit mood to keep the acting keys independent of speech."""
    m = material(actor)
    nodes = m.node_tree.nodes
    socket = nodes["Mouth"].outputs[0]
    key(socket, SHAPES.index(shape), frame)
    if frame is not None:
        stepped(m, socket)
    if mood is not None:
        face = next(n for n in nodes if n.label == "face").outputs[0]
        key(face, MOODS[m["mouth_actor"]].index(mood), frame)
        if frame is not None:
            stepped(m, face)
