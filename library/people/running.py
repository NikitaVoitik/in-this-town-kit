"""run(s, actor, path, step=...)   a commander or general runs: path(f) -> (x, y). He stands still while the path does."""

from math import atan2, cos, pi, radians, sin, tau

import bpy
from mathutils import Vector as V

from engine.anim import key, linear


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- the generals run
def run(
    s,
    a,
    path,
    step=1.9,
    fwd=52,
    back=30,
    knee=78,
    bounce=0.28,
    waddle=5,
    lean=9,
    twist=9,
    pump=46,
    elbow=-72,
    arms=("Left", "Right"),
    head=None,
    ground=lambda x, y: 0.0,
    top=None,
    turn=None,
    extra=None,
    phase=0.0,
    chest=None,
    crouch=None,
    tip=None,
):
    """step: studs per step. head(f) -> (nod, tilt, turn) in degrees, on top of the swing. turn(f): heading by hand. extra(f) -> studs added to his height. chest(f) -> (nod, tilt, turn) added to the torso. crouch(f) 0..1 bends his knees. tip(f) -> (x, y) radians, the whole man leans.
    How far the legs swing follows his speed (top = full speed), so he comes to a stop by himself."""
    bpy.context.view_layer.update()
    B = a.arm.data.bones
    M = a.arm.matrix_world
    z_ = lambda n: (M @ B[n].head_local).z
    l1, l2 = z_("LeftUpperLeg") - z_("LeftLowerLeg"), z_("LeftLowerLeg") - a.mark.matrix_world.translation.z
    P = [V(path(f)) for f in range(1, s.n + 2)]
    sp = [(q - p).length for p, q in zip(P, P[1:])]
    top = top or max(sp)
    F = lambda f: (f - 1) / (s.n - 1)
    d = 0.0
    yaw = None
    beats = {
        b: []
        for b in (
            "LeftUpperLeg",
            "RightUpperLeg",
            "LeftLowerLeg",
            "RightLowerLeg",
            "LeftUpperArm",
            "RightUpperArm",
            "LeftLowerArm",
            "RightLowerArm",
            "UpperTorso",
            "Head",
        )
    }
    wave = []
    for f in range(1, s.n + 1):
        p = P[f - 1]
        v = sum(sp[max(0, f - 3) : f + 1]) / len(sp[max(0, f - 3) : f + 1])
        k = smooth(v / top * 1.15)
        phi = tau * (d / (2 * step) + phase)
        low = 0.0
        wave.append((phi, k))
        cr = crouch(f) if crouch else 0.0
        for side, q in (("Left", phi), ("Right", phi + pi)):
            c, sw = cos(q), max(0.0, -sin(q))
            th = k * (-(fwd + back) / 2 * c - (fwd - back) / 2)
            kn = k * (8 + knee * sw) + 108 * cr
            th -= 56 * cr
            t1 = radians(th)
            low = max(low, l1 * cos(t1) + l2 * cos(t1 + radians(kn)))
            beats[side + "UpperLeg"].append((F(f), th, 0, 0))
            beats[side + "LowerLeg"].append((F(f), kn, 0, 0))
            if side in arms:
                beats[side + "UpperArm"].append((F(f), k * pump * c * 1.0 + k * 6, 0, 0))
                beats[side + "LowerArm"].append((F(f), k * (elbow + 12 * c), 0, 0))
        cx = chest(f) if chest else (0, 0, 0)
        beats["UpperTorso"].append((F(f), k * (lean + 3 * cos(2 * phi)) + cx[0], cx[1], k * twist * cos(phi) + cx[2]))
        h = head(f) if head else (0, 0, 0)
        beats["Head"].append((F(f), h[0] - k * 3 * cos(2 * phi + 0.7), h[1], h[2] - k * twist * 0.6 * cos(phi)))
        e = P[f] - p
        y = (
            turn(f)
            if turn
            else (atan2(e.x, -e.y) if e.length > 1e-3 else (yaw if yaw is not None else a.mark.rotation_euler.z))
        )
        if yaw is not None and not turn:
            while y - yaw > pi:
                y -= tau
            while y - yaw < -pi:
                y += tau
            y = yaw + (y - yaw) * 0.5
        yaw = y
        z = ground(p.x, p.y) - (l1 + l2 - low) + k * bounce * cos(phi) ** 2 + (extra(f) if extra else 0)
        key(
            a.mark,
            f,
            location=(p.x, p.y, z),
            rotation_euler=((tip(f)[0] if tip else 0), radians(k * waddle) * cos(phi) + (tip(f)[1] if tip else 0), y),
        )
        d += sp[f - 1]
    linear(a.mark)
    for b, q in beats.items():
        if q:
            s.gesture(a, *q, bone=b)
    return wave  # (phase, how much he runs) of every frame, for jiggle and swing
