"""Xerxes' tall golden hat as a thing of its own, so that it can fall off.

bare(a) takes it off his head, golden_hat() makes the loose one, on_head(s, a, f) is its place on his head at frame f, throw(s, hat, f0, ...) lets it fly."""

from mathutils import Vector as V

from engine.anim import T, fcurves, key, linear
from library.people.greeks import kings
from library.people.greeks.form import Fig
from library.people.greeks.kings import show

HEAD = T((0, 0, 2.60))


def bare(a):
    show(a, "crown", False)
    g = Fig(True)
    g.stamp(kings._curled_hair(), HEAD)
    kings.hang(a, g, "Head", "bare hair")


def golden_hat():
    g = Fig(True)
    g.stamp(kings.crown())
    return g.finish("Golden hat")


def on_head(s, a, f):
    s.s.frame_set(int(f))
    return kings.bone_space(a, "Head") @ HEAD


def throw(s, o, f0, M, v, spin, g=0.045, floor=None, until=None):
    """Free flight of o from the matrix M at frame f0. v studs a frame, spin (x, y, z) radians a frame. On the floor it lies still."""
    p, q, k = M.decompose()
    e = q.to_euler()
    o.scale = k
    done = False
    L = p.copy()
    r = V(e)
    for f in range(f0, (until or s.n) + 2):
        t = f - f0
        w = p + V(v) * t - V((0, 0, g * t * t / 2))
        if floor is not None and w.z < floor and t > 2:
            done = True
        if not done:
            L = w
            r = V(e) + V(spin) * t
        else:
            L.z = floor
        key(o, f, location=L, rotation_euler=tuple(r))
    linear(o)
    return o


def appear(s, root, f0=1, f1=None):
    """s.only for a figure: parts of it that were switched off (a crown, a staff, the block hands under the fists) stay off."""
    off = [o for o in root.children_recursive if o.hide_render]
    s.only(root, f0, f1)
    for o in off:
        for c in list(fcurves(o)):
            if c.data_path == "hide_render":
                for p in c.keyframe_points:
                    p.co.y = 1.0
                    p.handle_left.y = p.handle_right.y = 1.0
        o.hide_render = True
