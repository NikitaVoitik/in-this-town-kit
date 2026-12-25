"""Keys, curves and small scene helpers used by every shot."""

import bpy
from mathutils import Euler, Matrix  # noqa: F401  (handed on to the shots)
from mathutils import Vector as V

T = Matrix.Translation


def R(axis, angle):
    return Matrix.Rotation(angle, 4, axis)


def object_in(name, data, collection=None):
    """A new object in the current scene (data None = an empty)."""
    obj = bpy.data.objects.new(name, data)
    (collection if collection is not None else bpy.context.scene.collection).objects.link(obj)
    return obj


def empty(name, pos=(0, 0, 0), yaw=0, parent=None):
    e = object_in(name, None)
    e.parent = parent
    e.location = pos
    e.rotation_euler.z = yaw
    return e


def key(o, f, **values):
    """key(obj, 12, location=(0, 0, 1), hide_render=False): set the values and key them on that frame."""
    for k, v in values.items():
        setattr(o, k, v)
        o.keyframe_insert(k, frame=f)


def fcurves(block):
    """Every animation curve of an object or datablock (Blender 5 keeps them in the action's slot)."""
    ad = block.animation_data
    if not ad or not ad.action:
        return []
    if hasattr(ad.action, "fcurves"):
        return list(ad.action.fcurves)
    from bpy_extras import anim_utils

    bag = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return list(bag.fcurves) if bag else []


def interpolation(block, kind):
    for curve in fcurves(block):
        for p in curve.keyframe_points:
            p.interpolation = kind


def linear(o):
    interpolation(o, "LINEAR")


def constant(o):
    interpolation(o, "CONSTANT")


def retime(owner, frames):
    """Move the whole animation of a datablock by some frames."""
    for curve in fcurves(owner):
        for point in curve.keyframe_points:
            point.co_ui.x += frames
        curve.update()


def aim(ob, direction):
    """Turn a lamp or camera so that it looks along a direction."""
    ob.rotation_mode = "XYZ"
    ob.rotation_euler = V(direction).to_track_quat("-Z", "Y").to_euler()
