"""Napoleon's hair: many thin, soft, slightly wavy ribbons in loose locks that fall from under the hat."""

import math
import random

import bmesh
import bpy
from mathutils import Vector


def _mat(name, col, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.25
    except Exception:
        pass
    return m


def build(scene, HC, out, seed=3, opt=None):
    o = dict(
        fringe_lo=0.08, fringe_hi=0.30, side_lo=-0.50, side_hi=-0.22, brim=0.46, wave=1.0, puff=1.0, hat=(1.0, 1.0, 1.0)
    )
    o.update(opt or {})
    rnd = random.Random(seed)
    mats = [
        _mat("hair_a", (0.034, 0.020, 0.012), 0.66),
        _mat("hair_b", (0.052, 0.032, 0.019), 0.62),
        _mat("hair_c", (0.020, 0.012, 0.008), 0.7),
    ]
    bms = [bmesh.new() for _ in mats]
    brim = HC.z + o["brim"]  # the hat's lower edge on the brow

    def head_r(phi, z):
        """Distance of the head's surface from its axis in direction phi at height z (a rounded cube)."""
        c, s = abs(math.cos(phi)), abs(math.sin(phi))
        d = 0.615 / (c**4 + s**4) ** 0.25
        up = z - (HC.z + 0.30)
        return d * (math.cos(min(1.0, up / 0.34) * 1.25) if up > 0 else 1.0)

    def sstep(a, b, x):
        t = min(1.0, max(0.0, (x - a) / (b - a)))
        return t * t * (3 - 2 * t)

    def flap(x, z):
        """Our own hat's front flap (same section numbers as the hat): how far forward it is at (x, z), and its lower edge.
        The hat may be scaled about the middle of its brim (o["hat"]); the numbers below are for the full-size hat."""
        sx, sy, sz = o["hat"]
        a = min(0.95, abs(x / sx) / 1.9)
        spread, drop, arch = (1 - a * a) ** 0.75, 0.44 * a**2.2, (1 - a**2.4) ** 0.8
        zb = brim - drop * sz
        y0, top = 0.70 * spread + 0.03, 0.1 + 0.03 * spread
        f = min(1.0, max(0.0, (z - zb) / sz / max(0.92 * arch, 0.07)))
        return (y0 + (top - y0) * f) * sy, zb

    def strand(phi0, phic, z_tip, layer, width, shade, flick=0.0, amp=0.02, freq=0.7, n=11, puff=0.05, over=0.0):
        """One flat tapered ribbon. over > 0: it starts that far above the brim, lying on the front of the hat flap."""
        ph, z_start = rnd.uniform(0, 6.28), (brim + over if over else HC.z + 0.52)
        pts = []
        for i in range(n):
            s = i / (n - 1)
            z = z_start - (z_start - z_tip) * s**0.92
            phi = phi0 + (phic - phi0) * s**1.25
            r0 = head_r(phi, z)
            phi += o["wave"] * amp / max(0.3, r0) * math.sin(6.283 * freq * s + ph) * s
            r = (
                r0
                + layer
                + o["puff"] * puff * math.sin(math.pi * min(1.0, s * 1.25))
                + 0.012 * math.sin(6.283 * freq * s + ph + 1.3) * s
            )
            if not over:
                b = sstep(brim - 0.07, brim + 0.01, z)  # inside the hat: stay under the flap
                r = r * (1 - b) + min(r, r0 + 0.02) * b
            r += flick * max(0.0, (s - 0.6) / 0.4) ** 1.6
            x, y = math.sin(phi) * r, -math.cos(phi) * r
            if over:
                x = math.sin(phi) * (0.64 + layer)
                yf, zb = flap(x, z)
                b = sstep(zb - 0.13, zb + 0.01, z)
                e = sstep(0.0, 0.22, s)  # the root comes out of the hat, so the top edge is soft, not a row of ends
                y = y * (1 - b) - (yf + (0.022 + layer * 0.55) * e - 0.035 * (1 - e)) * b
            pts.append((Vector((HC.x + x, HC.y + y, z)), phi))
        bm = bms[shade]
        prev = None
        for i, (c, phi) in enumerate(pts):
            s = i / (n - 1)
            a, b2 = pts[max(0, i - 1)][0], pts[min(n - 1, i + 1)][0]
            t = (b2 - a).normalized()
            nrm = Vector((math.sin(phi), -math.cos(phi), 0.0))
            side = t.cross(nrm).normalized()
            nrm = side.cross(t).normalized()
            w = width * min(1.0, (1 - s) / 0.4 + 0.02) ** 0.8 * (0.7 + 0.3 * min(1.0, s * 4))
            th = w * 0.26
            ring = [
                bm.verts.new(c - side * w),
                bm.verts.new(c + nrm * th),
                bm.verts.new(c + side * w),
                bm.verts.new(c - nrm * th * 0.4),
            ]
            if prev:
                for k in range(4):
                    bm.faces.new((prev[k], prev[(k + 1) % 4], ring[(k + 1) % 4], ring[k]))
            prev = ring
        bm.faces.new(prev)

    def lock(
        root,
        spread,
        tip,
        z_tip,
        count,
        flick=0.0,
        width=(0.05, 0.085),
        layers=(0.03, 0.12),
        amp=0.02,
        puff=0.05,
        over=None,
    ):
        """A loose lock: ribbons that start spread round `root` and gather toward one pointed tip at `tip` (angles)."""
        for _k in range(count):
            strand(
                root + rnd.uniform(-spread, spread),
                tip + rnd.uniform(-0.035, 0.035),
                z_tip + rnd.uniform(-0.02, 0.07),
                rnd.uniform(*layers),
                rnd.uniform(*width),
                rnd.choice((0, 0, 1, 2)),
                flick * rnd.uniform(0.4, 1.0),
                amp * rnd.uniform(0.5, 1.2),
                rnd.uniform(0.5, 0.9),
                puff=puff,
                over=rnd.uniform(*over) if over else 0.0,
            )

    D = math.radians
    OV = (0.12, 0.21)
    # fringe: locks fan out from above the middle of the forehead, long, loose and uneven, the middle ones down over the brows
    for a in (-34, -24, -15, -7, 2, 10, 19, 30):
        tip = a * rnd.uniform(1.25, 1.6) + rnd.uniform(-4, 4)
        zt = rnd.uniform(o["fringe_lo"], o["fringe_hi"]) + (
            0.07 if a > 5 else 0.0
        )  # shorter over his left brow, as in round 1
        lock(D(a * 0.8), D(9), D(tip), HC.z + zt, 6, flick=0.03, width=(0.04, 0.075), puff=0.10, over=OV)
    for a in (-12, 6, 22):  # a few locks cross the others
        lock(
            D(a),
            D(7),
            D(a - rnd.choice((-1, 1)) * rnd.uniform(14, 24)),
            HC.z + rnd.uniform(o["fringe_lo"] + 0.04, o["fringe_hi"] + 0.04),
            4,
            flick=0.03,
            layers=(0.10, 0.15),
            width=(0.035, 0.06),
            puff=0.12,
            over=OV,
        )
    # temples: the fringe's outer locks sweep out and down beside the eyes
    for sx in (-1, 1):
        for a, zt in ((40, 0.10), (47, 0.0), (54, -0.10)):
            lock(
                D(sx * a),
                D(8),
                D(sx * (a + rnd.uniform(16, 24))),
                HC.z + zt + rnd.uniform(-0.04, 0.04),
                6 if sx < 0 else 4,
                flick=0.12,
                width=(0.04, 0.075),
                puff=0.10,
                over=(0.04, 0.14),
            )
    # sides: close to the head, falling past the ears, ends turning a little
    for sx in (-1, 1):
        for a in (66, 78, 91, 105, 120):
            lock(
                D(sx * (a + rnd.uniform(-3, 3))),
                D(10),
                D(sx * (a + rnd.uniform(-8, 5))),
                HC.z + rnd.uniform(o["side_lo"], o["side_hi"]),
                6 if sx < 0 else 5,
                flick=0.05,
                width=(0.04, 0.075),
                layers=(0.03, 0.11),
                puff=0.07 if a < 100 else 0.05,
            )
    # back: down to just above the collar
    for a in (134, 148, 162, 176, 190, 204, 218, 232):
        lock(
            D(a + rnd.uniform(-3, 3)),
            D(10),
            D(a + rnd.uniform(-7, 7)),
            HC.z + rnd.uniform(-0.44, -0.30),
            7,
            flick=0.03,
            width=(0.06, 0.09),
            puff=0.05,
        )

    # the under-layer, so no scalp shows between the strands: hairline high on the forehead, low at the sides and back
    bm = bmesh.new()
    NA, NZ = 56, 12
    rows = []
    for k in range(NZ + 1):
        row = []
        for j in range(NA):
            phi = -math.pi + 2 * math.pi * j / NA
            deg = abs(math.degrees(phi))
            low = HC.z + (0.40 + (-0.42) * sstep(48, 72, deg) + (-0.30) * sstep(118, 140, deg))
            d = 0.615 / (abs(math.cos(phi)) ** 4 + abs(math.sin(phi)) ** 4) ** 0.25 + 0.025
            if k < 3:  # a flat crown with a rounded edge
                r, z = d * (0.0, 0.6, 0.93)[k], HC.z + (0.665, 0.66, 0.64)[k]
            else:
                r, z = d, (HC.z + 0.57) + (low - (HC.z + 0.57)) * ((k - 3) / (NZ - 3))
            row.append(bm.verts.new((HC.x + math.sin(phi) * r, HC.y - math.cos(phi) * r, z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(NA):
            bm.faces.new((a[j], a[(j + 1) % NA], b[(j + 1) % NA], b[j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bms.append(bm)
    mats.append(mats[2])
    for i, (bm, m) in enumerate(zip(bms, mats)):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"own_hair_{i}")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(f"own_hair_{i}", me)
        scene.collection.objects.link(ob)
        me.materials.append(m)
        out.append(ob)
