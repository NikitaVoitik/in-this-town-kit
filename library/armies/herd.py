"""Many soldiers, every one with his own way through the shot: a line that breaks, a chase, a wedge. Numpy in, one object out.

    h = Herd(s, "Spartan", X, Y, yaw)          X, Y: arrays (s.n + 1, men), frame f is row f - 1
    h.put(hero=38)                             builds it; men closer to the camera than `hero` studs are the detailed ones,
                                               so set the camera (s.mark, s.move) before

    yaw                            a number, an array like X, or None: everybody looks where he goes
    mode                           None: by his speed (stand, walk, run); a name; or an array (s.n + 1, men) of names
    still, walk, run               which movements those three are
    h.fling(i, f, v, spin, floor)  throws man i from frame f on
    h.hide(i, f)                   he is gone from frame f on
    h.put(flag=lambda i: ...)      who carries a standard

ROWS(files, ranks, at, yaw, dx, dy) gives the places X0, Y0 of a block to start from."""

from math import cos, sin

import bpy
import numpy as np

from engine.anim import fcurves, object_in
from library.armies import cavalry, soldiers

LOOP = soldiers.CYCLE  # frames in one loop of a movement
REACH = dict(
    march=4.2, level=4.2, charge=6.0, run=6.6, torch=4.2, gallop=cavalry.TRAVEL["gallop"]
)  # studs he gets on in one loop


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def ROWS(files, ranks, at=(0, 0), yaw=0.0, dx=2.2, dy=3.2, jitter=0.0, seed=1):
    k = np.tile(np.arange(files), ranks) - (files - 1) / 2
    r = np.repeat(np.arange(ranks), files)
    q = np.random.default_rng(seed)
    a, b = k * dx + q.uniform(-1, 1, len(k)) * jitter, r * dy + q.uniform(-1, 1, len(k)) * jitter
    return at[0] + a * cos(yaw) - b * sin(yaw), at[1] + a * sin(yaw) + b * cos(yaw)


_B = {}


def _bank(s, army, hero, flag, modes):
    k = (s.s.name, army, hero, flag, modes)
    if k not in _B:
        col = bpy.data.collections.new(f"{army} {'hero' if hero else 'field'}{' flag' if flag else ''} {len(_B)}")
        start = {}
        n = 0
        for m in modes:
            start[m] = n
            for j in range(LOOP[m]):
                soldiers.soldier(army, hero, j / LOOP[m], m, flag).finish(f"{col.name} {n:03d}", col)
                n += 1
        _B[k] = col, start
    return _B[k]


def _graph(col, n):
    g = bpy.data.node_groups.new("Herd • " + col.name, "GeometryNodeTree")
    g.interface.new_socket(name="In", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket(name="Out", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new
    L = g.links.new
    a, o = N("NodeGroupInput"), N("NodeGroupOutput")
    pos, idx = N("GeometryNodeInputPosition"), N("GeometryNodeInputIndex")

    def sample(k):
        q = N("GeometryNodeSampleIndex")
        q.data_type = "FLOAT_VECTOR"
        q.domain = "POINT"
        m = N("ShaderNodeMath")
        m.operation = "ADD"
        m.inputs[1].default_value = k * n
        L(idx.outputs[0], m.inputs[0])
        L(a.outputs[0], q.inputs["Geometry"])
        L(pos.outputs[0], q.inputs["Value"])
        L(m.outputs[0], q.inputs["Index"])
        return q.outputs[0]

    b = N("GeometryNodeCollectionInfo")
    b.inputs["Collection"].default_value = col
    b.inputs["Separate Children"].default_value = True
    b.inputs["Reset Children"].default_value = True
    i = N("GeometryNodeInstanceOnPoints")
    i.inputs["Pick Instance"].default_value = True
    L(a.outputs[0], i.inputs["Points"])
    L(b.outputs[0], i.inputs["Instance"])
    c = N("ShaderNodeMath")
    c.operation = "LESS_THAN"
    c.inputs[1].default_value = n
    L(idx.outputs[0], c.inputs[0])
    L(c.outputs[0], i.inputs["Selection"])
    L(sample(1), i.inputs["Rotation"])
    e = N("ShaderNodeSeparateXYZ")
    L(sample(2), e.inputs[0])
    f = N("ShaderNodeMath")
    f.operation = "FLOOR"
    L(e.outputs[0], f.inputs[0])
    L(f.outputs[0], i.inputs["Instance Index"])
    L(e.outputs[1], i.inputs["Scale"])
    L(i.outputs[0], o.inputs[0])
    return g


class Herd:
    def __init__(h, s, army, X, Y, yaw=None, mode=None, still="stand", walk="march", run="run", phase0=None, seed=1):
        X, Y = np.asarray(X, float), np.asarray(Y, float)
        n = s.n + 1
        if X.ndim == 1:
            X = np.tile(X, (n, 1))
        if Y.ndim == 1:
            Y = np.tile(Y, (n, 1))
        h.s, h.army, h.X, h.Y = s, army, X.copy(), Y.copy()
        m = X.shape[1]
        h.m = m
        q = np.random.default_rng(seed)
        dx, dy = np.gradient(X, axis=0), np.gradient(Y, axis=0)
        v = np.hypot(dx, dy)
        k = np.ones(5) / 5
        v = np.stack([np.convolve(np.pad(v[:, i], 2, mode="edge"), k, "valid") for i in range(m)], 1)
        if yaw is None:
            a = np.arctan2(dx, -dy)
            a = np.where(v > 0.03, a, np.nan)
            for i in range(m):
                c = a[:, i]
                ok = np.where(~np.isnan(c))[0]
                a[:, i] = 0 if not len(ok) else np.interp(np.arange(n), ok, np.unwrap(c[ok]))
            yaw = a
        h.yaw = np.broadcast_to(np.asarray(yaw, float), (n, m)).copy() if np.ndim(yaw) != 1 else np.tile(yaw, (n, 1))
        if run == "run" and not soldiers.runs(army):
            run = "charge"
        if mode is None:
            M = np.where(v < 0.04, still, np.where(v < 0.44, walk, run)).astype(object)
        elif isinstance(mode, str):
            M = np.full((n, m), mode, object)
        else:
            M = np.asarray(mode, object).copy()
        h.mode = M
        h.pitch = np.zeros((n, m))
        h.roll = np.zeros((n, m))
        h.lift = np.zeros((n, m))
        h.size = np.ones((n, m))
        h.loose = np.zeros((n, m), bool)
        h.z = None
        p0 = q.uniform(0, 1, m) if phase0 is None else np.broadcast_to(phase0, (m,))
        h.phase = np.zeros((n, m))
        acc = p0.copy()
        for f in range(n):
            for w in set(M[f]):
                j = M[f] == w
                acc[j] += (v[f, j] / REACH[w]) if w in REACH else 1 / LOOP[w]
            h.phase[f] = acc

    def clock(h, mode, f0):
        """The loop of this pose starts at frame f0 (number or one per man) and stops at its end: for turn, thrust once."""
        f0 = np.broadcast_to(f0, (h.m,))
        F = np.arange(1, h.s.n + 2)[:, None]
        t = np.clip((F - f0) / LOOP[mode], 0, 0.999)
        h.phase = np.where(h.mode == mode, t, h.phase)

    def fling(h, i, f, v, spin=(-0.12, 0), g=0.045, floor=None):
        k = np.arange(h.s.n + 1) - (f - 1)
        on = k > 0
        x0, y0 = h.X[max(0, f - 1), i], h.Y[max(0, f - 1), i]
        land = 0 if floor is None else floor
        z = v[2] * k - g * k * k / 2
        T = next((j for j in range(1, 400) if v[2] * j - g * j * j / 2 < land), 400) if floor is not None else 400
        kk = np.minimum(k, T)
        h.X[on, i], h.Y[on, i] = x0 + v[0] * kk[on], y0 + v[1] * kk[on]
        h.lift[on, i] = np.maximum(z[on], land) if floor is not None else z[on]
        h.pitch[on, i] = spin[0] * kk[on]
        h.roll[on, i] = spin[1] * kk[on]
        h.loose[on, i] = True
        h.mode[on, i] = "run" if soldiers.runs(h.army) else "charge"
        h.phase[on, i] = 0.25
        h.yaw[on, i] = h.yaw[max(0, f - 1), i]

    def hide(h, i, f=1):
        h.size[max(0, f - 1) :, i] = 0

    def put(h, hero=38, flag=None, z=None, dye=0.10):
        s, n, m = h.s, h.s.n, h.m
        eyes = [k[1] for k in s.marks]
        if not eyes:
            raise RuntimeError("Set the camera before herd.put(): it decides who is drawn in detail")
        Z = z or s.z
        G = (
            np.array([[Z(x, y) for x, y in zip(h.X[f], h.Y[f])] for f in range(n + 1)])
            if not getattr(h, "fixed", None) is not None
            else h.fixed
        )
        near = np.min([np.sqrt((h.X - e[0]) ** 2 + (h.Y - e[1]) ** 2 + (G + 3 - e[2]) ** 2).min(0) for e in eyes], 0)
        fl = np.array([bool(flag and flag(i)) for i in range(m)])
        c = 2.8
        made = []
        cx, sx, cy, sy = np.cos(h.pitch), np.sin(h.pitch), np.cos(h.roll), np.sin(h.roll)
        vx, vy, vz = cx * sy * c, -sx * c, cx * cy * c
        wx, wy = vx * np.cos(h.yaw) - vy * np.sin(h.yaw), vx * np.sin(h.yaw) + vy * np.cos(h.yaw)
        up = np.abs(cx * cy)
        hc = c * up + 0.55 * (1 - up)
        PX, PY, PZ = (
            np.where(h.loose, h.X - wx, h.X),
            np.where(h.loose, h.Y - wy, h.Y),
            np.where(h.loose, G + h.lift + hc - vz, G + h.lift - 0.02),
        )
        D = np.random.default_rng(4).uniform(-dye, dye, m)
        for det in (True, False):
            for f_ in (True, False):
                I = np.where(((near < hero) == det) & (fl == f_) & (h.size.max(0) > 0))[0]
                if not len(I):
                    continue
                M = h.mode[:, I]
                modes = tuple(sorted(set(M.ravel())))
                col, start = _bank(s, h.army, det, f_, modes)
                base = np.vectorize(start.get)(M)
                L = np.vectorize(LOOP.get)(M)
                pose = base + np.minimum(((h.phase[:, I] % 1.0) * L).astype(int), L - 1) + 0.01
                k = len(I)
                co = np.zeros((n + 1, 3 * k, 3), np.float32)
                co[:, :k] = np.stack([PX[:, I], PY[:, I], PZ[:, I]], -1)
                co[:, k : 2 * k] = np.stack([h.pitch[:, I], h.roll[:, I], h.yaw[:, I]], -1)
                co[:, 2 * k :] = np.stack([pose, h.size[:, I], np.zeros_like(pose)], -1)
                me = bpy.data.meshes.new(h.army + " herd")
                me.from_pydata(co[0].tolist(), [], [])
                me.attributes.new("dye", "FLOAT", "POINT").data.foreach_set(
                    "value", np.concatenate([D[I], np.zeros(2 * k)])
                )
                o = object_in(f"{h.army} herd • {k}", me)
                o.shape_key_add(name="Basis")
                if np.abs(co - co[0]).max() > 1e-4:
                    for f in range(1, n + 1):
                        q = o.shape_key_add(name=f"{f}")
                        q.data.foreach_set("co", co[f].ravel())
                        q.value = 0
                        for ff, v in ((f, 0), (f + 1, 1), (f + 2, 0)):
                            q.value = v
                            q.keyframe_insert("value", frame=ff)
                    for fc in fcurves(me.shape_keys):
                        for p in fc.keyframe_points:
                            p.interpolation = "LINEAR"
                o.modifiers.new("Ranks", "NODES").node_group = _graph(col, k)
                made.append(o)
        return made
