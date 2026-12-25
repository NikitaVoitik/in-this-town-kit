"""The locked Napoleon (round 9 look) on the jointed R15 rig, with animation controls. EEVEE, Blender 5.

    nap = napoleon.Napoleon(scene)                     # build him once
    nap.pose(head=(nod, tilt, turn), torso=(lean, twist, lift), right_hand=(x, y, z), right_long=0..1, flap=0..1, face="smug")
    nap.key(frame)                                     # bake that pose on a frame

How he is built: Roblox's BlockyCharacter.fbx (creator-docs, CC BY 4.0) is the jointed body. Our own classic Napoleon
(painted uniform, 3D greatcoat, boots, epaulettes, bicorne) is imported only as a source: its paint is copied onto the 15
body parts and its 3D gear is hung on the bones. The head, face, hair, gold hat edge, elbow block and waistcoat front
are our own shapes. No Roblox catalogue assets.

Controls, all in degrees and studs, he faces -Y, his right is -X, the torso is x -1..1, y -0.5..0.5, z 0..2:
  head        (nod, tilt, turn): turn > 0 looks to his left (+X).
  torso       (lean, twist, lift): the upper body from the waist; lift is the breathing rise.
  right_hand / left_hand: where the fingertips go, in torso space; None = the arm hangs. Solved with two-bone IK,
              right_pole / left_pole say which way the elbow points.
  right_long  0..1: the standard Roblox arm is too short to reach the waistcoat buttons from his side, so the right arm
              has a second, longer shape (the round 9 arm). 0 = standard, 1 = long. Blend it in while the arm moves.
  flap        0..1: the waistcoat's left front lifting over the hand.
  face        the name of one of the drawn faces.
"""

import math
from collections import defaultdict

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

from engine.colour import linear_rgb
from engine.modeling import bbox, lerp, loft, mat, own_mesh, sstep
from engine.project import asset
from library.people import classic, hair

GROUPS = {
    "Torso": ["UpperTorso", "LowerTorso"],
    "Left Arm": ["LeftUpperArm", "LeftLowerArm", "LeftHand"],
    "Right Arm": ["RightUpperArm", "RightLowerArm", "RightHand"],
    "Left Leg": ["LeftUpperLeg", "LeftLowerLeg", "LeftFoot"],
    "Right Leg": ["RightUpperLeg", "RightLowerLeg", "RightFoot"],
}
TOPZ, JE, JW, STUB = (
    1.95,
    1.03,
    0.27,
    0.4,
)  # shoulder top, elbow and wrist joints at rest; how much of each end stub stays
SHOULDER_Z = 1.75  # the arm swings about this height
ELBOW9 = Vector((-1.5, -0.62, 0.85))  # the round 9 hand-in-coat pose: elbow and fingertips, in torso space
HAND9 = Vector((0.10, -0.02, 1.28))
POLE9 = Vector((-0.25, -0.62, -0.83))  # the elbow direction that gives exactly that elbow
ARM_STD = (SHOULDER_Z - JE, JE)  # standard upper-arm length and forearm-plus-hand length
ARM_LONG = ((ELBOW9 - Vector((-1.5, 0, SHOULDER_Z))).length, (HAND9 - ELBOW9).length)
FLAP = dict(
    z0=0.58, z1=1.86, xe=-0.11, xr=0.27, lift=0.25, curve=0.9
)  # the waistcoat's raised left front (round 9 numbers)
BUTTONS = (1.62, 1.36, 1.10, 0.85)


def flap_y(u, z, value=1.0):
    """How far forward the waistcoat front is, u across it (0 = free edge on the button line), at height z."""
    b = sstep(FLAP["z0"], FLAP["z0"] + 0.07, z) * sstep(FLAP["z1"], FLAP["z1"] - 0.08, z)  # flat where it is sewn
    return -0.506 - FLAP["lift"] * value * b * (1 - u) ** FLAP["curve"]


class Napoleon:
    def __init__(self, scene, hat=(0.87, 0.93, 0.87), faces=None, stance=3.5, toe=6.0):
        self.scene, self.vl = scene, bpy.context.view_layer
        self.hat, self.stance, self.toe = hat, stance, toe
        self._body()
        self._paint_and_gear()
        self._head(faces or {f: str(asset(f"textures/faces/face_{f}.png")) for f in ("neutral", "smug")})
        self._hat_and_hair()
        self._arms()
        self._waistcoat()
        self._attach()
        self.state = {}
        self.pose()

    # ------------------------------------------------------------------ building
    def _body(self):
        bpy.ops.import_scene.fbx(filepath=str(asset("source/BlockyCharacter.fbx")))
        self.arm = arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        arm.animation_data_clear()
        for pb in arm.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)
            pb.rotation_mode = "QUATERNION"
        self.geo = {}
        for o in list(bpy.data.objects):
            if o.type == "MESH":
                if o.name.endswith("_Geo"):
                    self.geo[o.name[:-4]] = o
                else:
                    bpy.data.objects.remove(o)  # cages and attachment markers
        bpy.data.objects.remove(self.geo.pop("Head"))  # our own head goes on the Head bone
        self.vl.update()
        self.A = arm.matrix_world.copy()

    def _paint_and_gear(self):
        """Copy our classic Napoleon's paint onto the R15 parts (box-face UV fit) and take its 3D gear."""
        geo, vl = self.geo, self.vl
        root, parts, gear, skin = classic.load()
        root.rotation_euler = (0, 0, math.pi)  # the R15 rig faces -Y
        vl.update()
        tmin, tmax = bbox([parts["Torso"]])
        rmin, rmax = bbox([geo[n] for n in GROUPS["Torso"]])
        s = (rmax.z - rmin.z) / (tmax.z - tmin.z)
        root.scale = (s, s, s)
        vl.update()
        tmin, tmax = bbox([parts["Torso"]])
        root.location = root.location + ((rmin + rmax) / 2 - (tmin + tmax) / 2)
        vl.update()

        def face_maps(src):
            """For each of the six box faces of a classic part: the affine map from world position to atlas UV."""
            me, mw, n3 = src.data, src.matrix_world, src.matrix_world.to_3x3()
            uvl = me.uv_layers.active.data
            rows = defaultdict(list)
            for poly in me.polygons:
                n = (n3 @ poly.normal).normalized()
                ax = max(range(3), key=lambda i: abs(n[i]))
                if abs(n[ax]) < 0.95:
                    continue
                for li in poly.loop_indices:
                    rows[(ax, n[ax] > 0)].append((mw @ me.vertices[me.loops[li].vertex_index].co, uvl[li].uv.copy()))
            maps = {}
            for key, rr in rows.items():
                i, j = [k for k in range(3) if k != key[0]]
                X, *_ = np.linalg.lstsq(
                    np.array([[p[i], p[j], 1.0] for p, _ in rr]), np.array([[uv.x, uv.y] for _, uv in rr]), rcond=None
                )
                maps[key] = (i, j, X)
            return maps

        self.body_mat = parts["Torso"].data.materials[0]
        self.fit = {}
        for cname, names in GROUPS.items():
            src = parts[cname]
            cmin, cmax = bbox([src])
            gmin, gmax = bbox([geo[n] for n in names])
            maps = face_maps(src)
            self.fit[cname] = (maps, cmin, cmax, gmin, gmax)
            for n in names:
                ob = geo[n]
                me, mw, n3 = ob.data, ob.matrix_world, ob.matrix_world.to_3x3()
                uvl = (me.uv_layers.active or me.uv_layers.new(name="uv")).data
                for poly in me.polygons:
                    nn = (n3 @ poly.normal).normalized()
                    ax = max(range(3), key=lambda i: abs(nn[i]))
                    i, j, X = maps[(ax, nn[ax] > 0)]
                    for li in poly.loop_indices:
                        p = mw @ me.vertices[me.loops[li].vertex_index].co
                        q = [cmin[k] + (p[k] - gmin[k]) / (gmax[k] - gmin[k]) * (cmax[k] - cmin[k]) for k in range(3)]
                        uvl[li].uv = tuple(np.array([q[i], q[j], 1.0]) @ X)
                    poly.material_index = 0
                me.materials.clear()
                me.materials.append(self.body_mat)
        for o in gear.values():
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
        self.gear = gear
        self.skin = linear_rgb(skin)
        for o in (root, *parts.values()):
            bpy.data.objects.remove(o)
        vl.update()
        self.top = rmax.z  # the top of the torso, 2.0

    def uv_at(self, cname, p, key):
        """The atlas UV our classic paint has at world point p on box face `key` (axis, positive side) of a body part."""
        maps, cmin, cmax, gmin, gmax = self.fit[cname]
        i, j, X = maps[key]
        q = [cmin[k] + (p[k] - gmin[k]) / (gmax[k] - gmin[k]) * (cmax[k] - cmin[k]) for k in range(3)]
        return tuple(np.array([q[i], q[j], 1.0]) @ X)

    def _head(self, faces):
        """A rounded cube with the drawn faces on its front. `face_value` picks which one shows."""
        self.HC = HC = Vector((0.0, 0.0, self.top + 0.6))
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.2)
        bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=0.3, segments=8, profile=0.5, affect="EDGES")
        for v in bm.verts:  # round the lower half in plan, so the high collar clears the jaw
            r = math.hypot(v.co.x, v.co.y)
            w = min(1.0, max(0.0, (-0.05 - v.co.z) / 0.3))
            if r > 0.585 and w > 0:
                k = 1 + w * (0.585 / r - 1)
                v.co.x, v.co.y = v.co.x * k, v.co.y * k
        for f in bm.faces:
            f.smooth = True
        uv = bm.loops.layers.uv.new("uv")
        for f in bm.faces:
            front = f.normal.y < -0.35
            for l in f.loops:
                l[uv].uv = ((l.vert.co.x + 0.6) / 1.2, (l.vert.co.z + 0.6) / 1.2) if front else (-0.5, -0.5)
        me = bpy.data.meshes.new("nap_head")
        bm.to_mesh(me)
        bm.free()
        self.head = bpy.data.objects.new("nap_head", me)
        self.scene.collection.objects.link(self.head)
        self.head.location = HC
        m = bpy.data.materials.new("nap_head")
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        bsdf.inputs["Roughness"].default_value = 0.62
        self.face_names = list(faces)
        self.face_value = nt.nodes.new("ShaderNodeValue")  # the index of the face that shows; keyed per frame
        self.face_value.label = "face"
        col = alpha = None
        for i, name in enumerate(self.face_names):
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(faces[name])
            tex.extension = "CLIP"
            if col is None:
                col, alpha = tex.outputs["Color"], tex.outputs["Alpha"]
                continue
            pick = nt.nodes.new("ShaderNodeMath")
            pick.operation = "COMPARE"
            pick.inputs[1].default_value, pick.inputs[2].default_value = float(i), 0.25
            nt.links.new(self.face_value.outputs[0], pick.inputs[0])
            mc, ma = nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeMix")
            mc.data_type = "RGBA"
            for mx, a, b, ia, ib in ((mc, col, tex.outputs["Color"], 6, 7), (ma, alpha, tex.outputs["Alpha"], 2, 3)):
                nt.links.new(pick.outputs[0], mx.inputs[0])
                nt.links.new(a, mx.inputs[ia])
                nt.links.new(b, mx.inputs[ib])
            col, alpha = mc.outputs[2], ma.outputs[0]
        on_skin = nt.nodes.new("ShaderNodeMix")
        on_skin.data_type = "RGBA"
        on_skin.inputs[6].default_value = (*self.skin, 1)
        nt.links.new(alpha, on_skin.inputs[0])
        nt.links.new(col, on_skin.inputs[7])
        nt.links.new(on_skin.outputs[2], bsdf.inputs["Base Color"])
        me.materials.append(m)
        self.head_mat = m
        self.head_gear = [self.head]
        if "Head" in self.gear:
            self.head_gear.append(self.gear["Head"])

    def _hat_and_hair(self):
        """Our own strand hair (hair.py), a gold edge on the bicorne, and the hat scaled down about the middle of its brim."""
        scene, HC = self.scene, self.HC
        hair.build(scene, HC, self.head_gear, seed=3, opt=dict(hat=self.hat))
        HATC = Vector((0, 0, self.top + 0.5))  # the classic head centre the hat was built round
        gold_c, gold_m = (
            mat("hat_gold", (0.92, 0.58, 0.12), 0.45, 0.4),
            mat("hat_gold_piping", (0.95, 0.62, 0.14), 0.3, 0.8),
        )
        HW, HF, HB, HTOP, YF, YB = 1.9, 0.92, 1.1, 0.1, 0.70, 0.74

        def hat_at(t):  # the same section curve as the hat itself
            a = abs(t)
            spread, zb, arch = (1 - a * a) ** 0.75, 0.56 - 0.44 * a**2.2, (1 - a**2.4) ** 0.8
            top = 0.1 + (HTOP - 0.07) * spread
            return ((HW * t, YF * spread + 0.03, zb), (HW * t, top, zb + max(HF * arch, 0.07))), (
                (HW * t, -(YB * spread + 0.03), zb),
                (HW * t, -top, zb + max(HB * arch, 0.08)),
            )

        def W3(p):  # kit head-local (front +y) -> this scene (front -y)
            return Vector((-p[0], -p[1], p[2])) + HATC

        def band(B, T, sign, th, lift, frac0):
            B, T = Vector(B), Vector(T)
            d = T - B
            n = Vector((0, d.z, -d.y)).normalized() * sign
            if n.y * sign < 0:
                n = -n
            b = B + d * frac0
            return [
                W3(q)
                for q in (
                    b + n * lift,
                    b - n * th,
                    T - n * th + d.normalized() * 0.012,
                    T + n * lift + d.normalized() * 0.012,
                )
            ], W3(T + d.normalized() * 0.02)

        ts = [math.sin(math.pi / 2 * (i / 28 * 2 - 1)) for i in range(29)]
        for which, sign in ((0, 1), (1, -1)):
            rr = [band(*hat_at(t)[which], sign, 0.09 + 0.024, 0.024, 0.905) for t in ts[2:-2]]
            self.head_gear.append(loft(scene, "hat_gold_band", [r[0] for r in rr], gold_c, sharp=50))
            path = [r[1] for r in rr]
            rings = []
            for i, p in enumerate(path):
                tn = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
                u = tn.cross(Vector((0, 1, 0))).normalized()
                w = tn.cross(u).normalized()
                rings.append(
                    [p + (u * math.cos(k * math.pi / 3) + w * math.sin(k * math.pi / 3)) * 0.036 for k in range(6)]
                )
            self.head_gear.append(loft(scene, "hat_gold_piping", rings, gold_m))
        self.vl.update()
        M = (
            Matrix.Translation((0, 0, HC.z + 0.46))
            @ Matrix.Diagonal((*self.hat, 1.0))
            @ Matrix.Translation((0, 0, -(HC.z + 0.46)))
        )
        for o in self.head_gear:
            if o is self.gear.get("Head") or o.name.startswith("hat_gold"):
                o.matrix_world = M @ o.matrix_world
        self.vl.update()

    def _arms(self):
        """Grey sleeve ends at the elbows, epaulettes that end at the arm, the right arm's long shape, the elbow block."""
        geo, gear = self.geo, self.gear
        self.sleeve = {
            "Right": self.uv_at("Right Arm", Vector((-2.0, 0.0, 1.38)), (0, False)),
            "Left": self.uv_at("Left Arm", Vector((2.0, 0.0, 1.38)), (0, True)),
        }
        for side in ("Right", "Left"):
            for part, up in ((side + "LowerArm", 1), (side + "UpperArm", -1)):
                me = geo[part].data
                n3 = geo[part].matrix_world.to_3x3()
                uvl = me.uv_layers.active.data
                for poly in me.polygons:
                    if (
                        n3 @ poly.normal
                    ).normalized().z * up > 0.3:  # the end face and its bevels: sleeve colour, not skin
                        for li in poly.loop_indices:
                            uvl[li].uv = self.sleeve[side]
        g = gear["Torso"]  # epaulettes end at the arm, not past it
        mw, inv = g.matrix_world.copy(), g.matrix_world.inverted()
        for v in g.data.vertices:
            p = mw @ v.co
            if abs(p.x) > 1:
                p.x = (1 if p.x > 0 else -1) * (1 + (abs(p.x) - 1) * 0.92)
                v.co = inv @ p
        e, w = (
            SHOULDER_Z - ARM_LONG[0],
            SHOULDER_Z - ARM_LONG[0] - ARM_LONG[1] + JW,
        )  # the long arm's elbow and wrist heights at rest

        def long_z(z, part):
            if part == "upper":
                return TOPZ + (z - TOPZ) * (TOPZ - e) / (TOPZ - JE) if z >= JE else e + (z - JE) * STUB
            if part == "lower":
                return (
                    e + (z - JE) * STUB if z > JE else (w + (z - JW) * (e - w) / (JE - JW) if z >= JW else w + (z - JW))
                )
            return w + (z - JW)

        def std_z(z, part):  # the standard arm, with the same short stubs at the elbow
            if part == "upper":
                return z if z >= JE else JE + (z - JE) * STUB
            if part == "lower":
                return JE + (z - JE) * STUB if z > JE else z
            return z

        self.long_keys = []
        for ob, part in (
            (geo["RightUpperArm"], "upper"),
            (geo["RightLowerArm"], "lower"),
            (geo["RightHand"], "hand"),
            (gear["Right Arm"], "hand"),
        ):
            mw, inv = ob.matrix_world.copy(), ob.matrix_world.inverted()
            world = [mw @ v.co for v in ob.data.vertices]
            for v, p in zip(ob.data.vertices, world):
                v.co = inv @ Vector((p.x, p.y, std_z(p.z, part)))
            ob.shape_key_add(name="Basis")
            k = ob.shape_key_add(name="long")
            for d, p in zip(k.data, world):
                d.co = inv @ Vector((p.x, p.y, long_z(p.z, part)))
            self.long_keys.append(k)
        for ob, part in ((geo["LeftUpperArm"], "upper"), (geo["LeftLowerArm"], "lower")):
            mw, inv = ob.matrix_world.copy(), ob.matrix_world.inverted()
            for v in ob.data.vertices:
                p = mw @ v.co
                v.co = inv @ Vector((p.x, p.y, std_z(p.z, part)))
        self.elbows = {}
        for side in ("Right", "Left"):  # one bevelled block in the sleeve colour at each elbow
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.05)
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.09, segments=3, profile=0.5, affect="EDGES")
            ob = own_mesh(
                self.scene,
                "elbow_" + side,
                [v.co.copy() for v in bm.verts],
                [[v.index for v in f.verts] for f in bm.faces],
                self.body_mat,
                uv=self.sleeve[side],
                smooth=True,
                sharp=35,
            )
            bm.free()
            ob.rotation_mode = "QUATERNION"
            self.elbows[side] = ob

    def _waistcoat(self):
        """The waistcoat's left front as its own cream panel: flat at rest, lifting over the hand (shape key `lift`)."""
        white = self.uv_at("Torso", Vector((0.13, -0.5, 1.22)), (1, False))
        F, NX, NZ = FLAP, 10, 20
        zs = [F["z0"] + (F["z1"] - F["z0"]) * k / NZ for k in range(NZ + 1)]

        def grid(value):
            pts = [
                Vector((F["xe"] + (F["xr"] - F["xe"]) * i / NX, flap_y(i / NX, z, value), z))
                for z in zs
                for i in range(NX + 1)
            ]
            return pts + [Vector((F["xe"] + 0.02, -0.49, z)) for z in zs]  # the thickness of the free edge

        ff = [
            (k * (NX + 1) + i, k * (NX + 1) + i + 1, (k + 1) * (NX + 1) + i + 1, (k + 1) * (NX + 1) + i)
            for k in range(NZ)
            for i in range(NX)
        ]
        n0 = (NX + 1) * (NZ + 1)
        ff += [(k * (NX + 1), (k + 1) * (NX + 1), n0 + k + 1, n0 + k) for k in range(NZ)]
        self.flap = own_mesh(self.scene, "waistcoat_front", grid(0.0), ff, self.body_mat, uv=white, sharp=60)
        self.flap.shape_key_add(name="Basis")
        self.flap_key = self.flap.shape_key_add(name="lift")
        for d, p in zip(self.flap_key.data, grid(1.0)):
            d.co = p
        btn = mat("button", (0.85, 0.45, 0.03), 0.45)
        self.buttons = []
        for z in BUTTONS:
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=0.062)
            b = own_mesh(
                self.scene,
                "button",
                [v.co.copy() for v in bm.verts],
                [[v.index for v in f.verts] for f in bm.faces],
                btn,
            )
            bm.free()
            b.scale = (1, 0.45, 1)
            self.buttons.append((b, z))

    def _button_y(self, z, value):
        return flap_y((0.0 - FLAP["xe"]) / (FLAP["xr"] - FLAP["xe"]), z, value) - 0.004

    def _bone_parent(self, ob, bone):
        """Hang an object on a bone, keeping it where it is."""
        pb = self.arm.pose.bones[bone]
        mw = ob.matrix_world.copy()
        ob.parent, ob.parent_type, ob.parent_bone = self.arm, "BONE", bone
        ob.matrix_parent_inverse = (self.A @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))).inverted()
        ob.matrix_basis = mw

    def _attach(self):
        self.vl.update()
        for ob in self.head_gear:
            self._bone_parent(ob, "Head")
        for pname, bone in (
            ("Torso", "UpperTorso"),
            ("Right Arm", "RightLowerArm"),
            ("Left Arm", "LeftLowerArm"),
            ("Right Leg", "RightUpperLeg"),
            ("Left Leg", "LeftUpperLeg"),
        ):
            if pname in self.gear:
                self._bone_parent(self.gear[pname], bone)
        self._bone_parent(self.flap, "UpperTorso")
        for b, z in self.buttons:
            b.location = (0.0, self._button_y(z, 0.0), z)
            self.vl.update()
            self._bone_parent(b, "UpperTorso")
        self.vl.update()
        self.bones = [
            "UpperTorso",
            "Head",
            "RightUpperArm",
            "RightLowerArm",
            "LeftUpperArm",
            "LeftLowerArm",
            "RightUpperLeg",
            "LeftUpperLeg",
        ]

    # ------------------------------------------------------------------ posing
    def _apply(self, bone, M):
        """Move a bone (and what hangs on it) by a world-space transform."""
        pb = self.arm.pose.bones[bone]
        pb.matrix = self.A.inverted() @ M @ self.A @ pb.matrix
        self.vl.update()

    @staticmethod
    def _about(pivot, q):
        return Matrix.Translation(pivot) @ q.to_matrix().to_4x4() @ Matrix.Translation(-Vector(pivot))

    @staticmethod
    def solve_arm(S, T, LU, LF, pole):
        """Two-bone IK: the elbow for a shoulder S, a fingertip target T and the two lengths. Returns (elbow, reachable tip)."""
        d = Vector(T) - S
        L = min(max(d.length, abs(LU - LF) + 1e-3), (LU + LF) * 0.9999)
        dirv = d.normalized() if d.length > 1e-6 else Vector((0, 0, -1))
        a = (LU * LU - LF * LF + L * L) / (2 * L)
        h = math.sqrt(max(0.0, LU * LU - a * a))
        perp = Vector(pole) - dirv * Vector(pole).dot(dirv)
        perp = perp.normalized() if perp.length > 1e-6 else Vector((0, 1, 0))
        return S + dirv * a + perp * h, S + dirv * L

    def _arm(self, side, Mt, hand, pole, long):
        sx = -1 if side == "Right" else 1
        S = Vector((sx * 1.5, 0.0, SHOULDER_Z))
        LU, LF = lerp(ARM_STD[0], ARM_LONG[0], long), lerp(ARM_STD[1], ARM_LONG[1], long)
        T = Vector(hand) if hand is not None else S + Vector((0, 0, -(LU + LF)))
        E, tip = self.solve_arm(S, T, LU, LF, pole)
        du, df = (E - S).normalized(), (tip - E).normalized()
        q1 = Vector((0, 0, -1)).rotation_difference(du)
        # The forearm's twist. Natural: carried round with the arm from where it hangs (front face still toward the front).
        # Square: one face up, as in the round 9 pose. A square block looks the same every quarter turn, so the square
        # twist nearest the natural one is used, more of it the more level the forearm is. No diamond in between.
        nat = Vector((0, 0, -1)).rotation_difference(df) @ Vector((0, -1, 0))
        fb = df.cross(Vector((0, 0, 1)))
        bf = nat
        if fb.length > 1e-4:
            fb.normalize()
            near = max((fb, df.cross(fb), -fb, -df.cross(fb)), key=lambda c: c.dot(nat))
            bf = nat.lerp(near, sstep(0.25, 0.75, 1 - abs(df.z)))
        bf = (bf - df * bf.dot(df)).normalized()
        MF = Matrix((bf.cross(df), -bf, -df)).transposed()  # columns: where the arm's x, y, z axes go
        self._apply(side + "UpperArm", Mt @ self._about(S, q1) @ Mt.inverted())
        self._apply(side + "LowerArm", Mt @ self._about(E, MF.to_quaternion() @ q1.inverted()) @ Mt.inverted())
        bend = math.degrees(du.angle(df)) if du.length and df.length else 0.0
        k = lerp(0.9, 1.0, sstep(8.0, 45.0, bend))  # straight arm: the block hides inside the sleeve
        self.elbows[side].matrix_world = (
            Mt @ Matrix.Translation(E + df * 0.02) @ MF.to_4x4() @ Matrix.Diagonal((k, k, k, 1.0))
        )
        return dict(S=S, E=E, tip=tip, df=df, bf=bf, MF=MF, bend=bend, LU=LU, LF=LF)

    def pose(
        self,
        head=(4.0, -2.0, 8.0),
        torso=(0.0, 0.0, 0.0),
        right_hand=None,
        right_pole=(0, 1, -0.3),
        right_long=0.0,
        left_hand=None,
        left_pole=(0, 1, -0.3),
        flap=0.0,
        face="smug",
    ):
        """Set the whole pose from the controls (see the top of this file). Call key(frame) afterwards to bake it."""
        R = math.radians
        for b in self.bones:
            self.arm.pose.bones[b].matrix_basis = Matrix.Identity(4)
        self.vl.update()
        lean, twist, lift = torso
        Mt = Matrix.Translation((0, 0, lift)) @ self._about((0, 0, 0.4), Euler((R(lean), 0, R(twist))).to_quaternion())
        self._apply("UpperTorso", Mt)
        self._apply(
            "Head",
            Mt
            @ self._about((0, 0, self.top), Euler((R(head[0]), R(head[1]), R(head[2]))).to_quaternion())
            @ Mt.inverted(),
        )
        for k in self.long_keys:
            k.value = right_long
        ra = self._arm("Right", Mt, right_hand, right_pole, right_long)
        la = self._arm("Left", Mt, left_hand, left_pole, 0.0)
        self._apply(
            "RightUpperLeg", self._about((-0.5, 0, 0.1), Euler((0, R(self.stance), -R(self.toe))).to_quaternion())
        )
        self._apply(
            "LeftUpperLeg", self._about((0.5, 0, 0.1), Euler((0, -R(self.stance), R(self.toe))).to_quaternion())
        )
        self.flap_key.value = flap
        for b, z in self.buttons:
            b.location.y = self._button_y(z, flap)
        self.face_value.outputs[0].default_value = float(self.face_names.index(face))
        self.vl.update()
        self.state = dict(Mt=Mt, right=ra, left=la, flap=flap, face=face, head=head, torso=torso, right_long=right_long)
        return self.state

    def key(self, frame):
        """Bake the current pose on a frame."""
        for b in self.bones:
            pb = self.arm.pose.bones[b]
            for path in ("location", "rotation_quaternion", "scale"):
                pb.keyframe_insert(path, frame=frame)
        for k in self.long_keys + [self.flap_key]:
            k.keyframe_insert("value", frame=frame)
        for ob in self.elbows.values():
            for path in ("location", "rotation_quaternion", "scale"):
                ob.keyframe_insert(path, frame=frame)
        for b, _ in self.buttons:
            b.keyframe_insert("location", frame=frame)
        self.face_value.outputs[0].keyframe_insert("default_value", frame=frame)

    def torso_matrix(self):
        """Torso space -> world on the current frame (read back from the rig, so it also works on an animated frame)."""
        pb = self.arm.pose.bones["UpperTorso"]
        return self.A @ pb.matrix @ pb.bone.matrix_local.inverted() @ self.A.inverted()

    def objects(self):
        """Every mesh that is part of him (for framing and clipping checks)."""
        return (
            list(self.geo.values())
            + list(self.gear.values())
            + self.head_gear
            + list(self.elbows.values())
            + [self.flap]
            + [b for b, _ in self.buttons]
        )
