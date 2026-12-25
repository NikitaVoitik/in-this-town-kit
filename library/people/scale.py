"""One place for the size of every character. 1 Blender unit = 1 stud.

Napoleon has the default Roblox size. Soldiers, cannons and elephants stay as they are built.
The kids are made smaller, so that the hero kid is as tall as Wellington.
Height is measured from the sole to the top of the bare head: no hair, hats, helmets or horns.
To change a size, change RATIO_TO_NAPOLEON, never the model."""

import bmesh
import bpy

NAPOLEON_CROWN = 5.232  # studs, exactly as napoleon.py builds him (default Roblox size)

RATIO_TO_NAPOLEON = {
    "napoleon": 1.00,
    "soldier": 1.00,  # army library as built; unchanged
    "samurai": 1.10,
    "caesar": 1.18,
    "hannibal": 1.18,
    "wellington": 1.22,
    "viking": 1.25,
    "kid": 1.22,  # every kid, named and crowd: hero crown = Wellington crown
}

CROWN = {name: round(NAPOLEON_CROWN * r, 3) for name, r in RATIO_TO_NAPOLEON.items()}

OLD_KID_CROWN = 6.904  # the cast as first built, uniform scale 1.305094
KID_SCALE = 1.305094 * CROWN["kid"] / OLD_KID_CROWN  # ~1.2066: new uniform root scale for every kid


def z_range(objects):
    """Evaluated vertical limits in world studs, including modifiers and skinning."""
    graph = bpy.context.evaluated_depsgraph_get()
    lo, hi = float("inf"), -float("inf")
    for obj in objects:
        evaluated = obj.evaluated_get(graph)
        transform = evaluated.matrix_world
        zs = [(transform @ v.co).z for v in evaluated.data.vertices]
        if zs:
            lo, hi = min(lo, min(zs)), max(hi, max(zs))
    return lo, hi


def army_height(obj, elephant=False):
    """Measure a packed, joined army mesh using the bare head or main body island."""
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    try:
        # The head is a rounded 1.2 stud cube. The elephant's shoulder is
        # the upper surface of its first component, below the blanket.
        for v in mesh.verts:
            if v.tag:
                continue
            block = []
            todo = [v]
            while todo:
                vertex = todo.pop()
                if vertex.tag:
                    continue
                vertex.tag = True
                block.append(vertex.co)
                todo.extend(edge.other_vert(vertex) for edge in vertex.link_edges)
            lo = [min(p[i] for p in block) for i in range(3)]
            hi = [max(p[i] for p in block) for i in range(3)]
            if elephant or all(abs(a - b - 1.2) < 0.001 for a, b in zip(hi, lo)):
                if elephant:
                    assert hi[0] - lo[0] > 7 and hi[1] - lo[1] > 10
                else:
                    assert 4 < lo[2] < 4.1
                floor = min(v.co.z for v in mesh.verts)
                top = max(v.co.z for v in mesh.verts)
                return floor, hi[2] - floor, top - floor
        raise ValueError(f"No bare head in {obj.name}")
    finally:
        mesh.free()


def crown_height(root, *, head=None):
    """Measure a level standing rig or an unmodified, standing army mesh.

    Parent the armature and loose parts to a placement empty. Pass
    head=actor.head for nonstandard object names.
    """
    if root.type == "MESH":
        return army_height(root)[1] * root.scale.z

    bpy.context.view_layer.update()
    body = [ob for ob in root.children_recursive if ob.type == "MESH"]
    if head is None:
        candidates = [
            ob
            for ob in body
            if ob.data.name.partition(".")[0] == "nap_head"
            or ob.name.split(".")[-1] == "Head"
            or ob.name.endswith(" · Head")
        ]
        if len(candidates) != 1:
            raise ValueError(f"Pass head=actor.head for {root.name}")
        head = candidates[0]
    return z_range([head])[1] - z_range(body)[0]


def apply_size(root, name, *, head=None):
    """Set one uniform scale before placement, returning the absolute multiplier.

    For waist pivots, place the soles after fitting the root. The locked
    Napoleon and the original army meshes keep their authored unit scale.
    Cast builders use KID_SCALE so outfits share one root multiplier.
    """
    if min(root.scale) <= 0 or max(root.scale) - min(root.scale) > 1e-5:
        raise ValueError("Start with a positive uniform placement scale")
    if name in ("napoleon", "soldier", "kid"):
        factor = KID_SCALE if name == "kid" else 1.0
        root.scale = (factor,) * 3
        return factor
    height = crown_height(root, head=head)
    if not 0 < height < float("inf"):
        raise ValueError(f"Invalid crown measurement for {root.name}: {height}")
    factor = root.scale.z * CROWN[name] / height
    root.scale = (factor,) * 3
    return factor
