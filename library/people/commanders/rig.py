"""The commanders on the jointed body. Move root; poses are in studs, in the person's own space.

When several people are built in one file, Napoleon has to be the first: reading his body clears all other meshes."""

import math

import bpy
from mathutils import Matrix
from mathutils import Vector as V

from engine.colour import linear_rgb
from engine.modeling import bbox
from engine.project import asset
from library.people import napoleon
from library.people.commanders import ancient, british, japan, northern
from library.people.commanders.smith import SIDES, Smith, rot
from library.people.scale import CROWN, z_range

# R15 complexion and default expression. Heights are calibrated to the bare crown.
STYLES = {
    "caesar": ("eeb38c", "proud"),
    "hannibal": ("bc7350", "stern"),
    "wellington": ("f6c6a9", "arrogant"),
    "samurai": ("f1b58b", "fierce"),
    "viking": ("f3b78d", "roar"),
}
MUD_HEAD = (-94, 24, -3)
MUD_OFFSET = (0, -0.224, 0.741)


def roman_jaw(head):
    """Match Napoleon's rounded cube above the cheekbone, taper only at the chin."""
    import bmesh

    mesh = bmesh.new()
    bmesh.ops.create_cube(mesh, size=1.2)
    bmesh.ops.bevel(mesh, geom=mesh.edges[:] + mesh.verts[:], offset=0.3, segments=8, profile=0.5, affect="EDGES")
    uv = mesh.loops.layers.uv.new("uv")
    for face in mesh.faces:
        face.smooth = True
        front = face.normal.y < -0.35
        for loop in face.loops:
            p = loop.vert.co
            loop[uv].uv = ((p.x + 0.6) / 1.2, (p.z + 0.6) / 1.2) if front else (-0.5, -0.5)
    for v in mesh.verts:
        p = v.co
        blend = max(0, -p.z / 0.6)
        p.x *= 1 - 0.115 * blend**2
        p.y *= 1 - 0.05 * blend**2
        if p.z < -0.30:
            p.z = -0.30 - 0.30 * ((-p.z - 0.30) / 0.30) ** 0.80
    mesh.normal_update()
    mesh.to_mesh(head.data)
    mesh.free()


class Commander(napoleon.Napoleon):
    def __init__(self, scene, name, scale=None):

        self.name = name
        self.scene, self.vl = scene, bpy.context.view_layer
        self.stance, self.toe = 3.5, 6.0
        self.skin_code, self.expression = STYLES[name]
        self.height = CROWN[name]
        self.skin = linear_rgb(self.skin_code)
        self._import_body()
        self.gear = {}
        self.top = bbox([self.geo["UpperTorso"]])[1].z
        faces = ["neutral", self.expression] + (["smirk"] if name == "wellington" else [])
        self._head({f: str(asset(f"textures/faces/{name}_{f}.png")) for f in faces})
        if name == "caesar":
            roman_jaw(self.head)
        self.head.name = "Head"
        self.head_mat.name = name + ".Expressions"
        self.elbows = {}
        self.long_keys = []
        self.bones = ["UpperTorso", "Head"] + [
            s + b for _, s in SIDES for b in ("UpperArm", "LowerArm", "UpperLeg", "LowerLeg", "Foot")
        ]
        shop = Smith(scene)
        shop.palette("skin", self.skin_code, 0.62)
        paints = {
            "caesar": ("red", "skin", "skin", "skin", "skin"),
            "hannibal": ("deep", "teal", "teal", "deep", "boot"),
            "wellington": ("red", "red", "red", "cream", "boot"),
            "samurai": ("night", "night", "black", "night", "black"),
            "viking": ("sea", "sea", "hide", "night", "dark"),
        }[name]
        for k, ob in self.geo.items():
            color = next(
                (
                    paints[i]
                    for i, joint in enumerate(("Torso", "UpperArm", "LowerArm", "UpperLeg", "LowerLeg"))
                    if k.endswith(joint)
                ),
                None,
            )
            if k.endswith("Foot"):
                color = "hide" if name == "caesar" else paints[4]
            if k.endswith("Hand"):
                color = "skin" if name in ("caesar", "hannibal", "wellington") else "dark"
            ob.data.materials.clear()
            ob.data.materials.append(shop.m(color))
            for p in ob.data.polygons:
                p.material_index = 0
        shop.place("UpperTorso", "Collar")
        shop.badge(
            dict(caesar="red", hannibal="teal", samurai="night", wellington="navy", viking="sea")[name],
            (0, 0, 2.053),
            0.485,
            0.17,
            axis=(0, 0, 1),
        )
        for _sign, side in SIDES:
            shop.place(side + "Elbow", "Elbow")
            shop.box(paints[1 if name != "caesar" else 2], (0, 0, 0), (1.045,) * 3, 0.085)
        {
            "caesar": ancient.caesar,
            "hannibal": ancient.hannibal,
            "samurai": japan.samurai,
            "viking": northern.viking,
            "wellington": british.wellington,
        }[name](shop)
        self.layers = {}
        parts = [("Head", self.head), *shop.finish()]
        self.vl.update()
        for bone, o in parts:
            self.layers.setdefault(o.name.split(".")[0], []).append(o)
            o.name = name + "." + o.name
            if bone.endswith("Elbow"):
                self.elbows[bone[:-5]] = o
                o.rotation_mode = "QUATERNION"
            else:
                self._bone_parent(o, bone)
                if o != self.head:
                    self.gear[o.name] = o
                if bone in ("RightUpperArm", "RightLowerArm", "RightHand"):
                    self._arm_shape(o, bone)
        for side in ("Left", "Right"):
            for segment in ("UpperArm", "LowerArm", "Hand"):
                self._arm_shape(self.geo[side + segment], side + segment, True)
        self.hair_tuck = None
        if name == "wellington":
            # Compress the nape locks against the collar as the neck bends back.
            ob = self.layers["Hair"][0]
            ob.shape_key_add(name="Basis")
            self.hair_tuck = ob.shape_key_add(name="Tuck into collar")
            fit = Matrix.Translation(MUD_OFFSET) @ self._about((0, 0, self.top), rot(*MUD_HEAD).to_quaternion())
            undo = fit.inverted()
            for v in self.hair_tuck.data:
                q = fit @ v.co
                if q.z < 2.103 and q.y < 0.747:
                    t = max(0, min(1, (0.747 - q.y) / 0.151))
                    q.z += t * (2.103 - q.z) * 0.987
                    v.co = undo @ q
        self.root = bpy.data.objects.new(name.title(), None)
        self.root.empty_display_type = "CIRCLE"
        self.root.empty_display_size = 1.1
        self.scene.collection.objects.link(self.root)
        for o in (self.arm, *self.elbows.values()):
            o.parent = self.root
        self.arm.name = name + ".R15"
        self.arm.hide_render = True
        self.arm.hide_set(True)
        self.state = {}
        self.pose(head=(0, 0, 0))
        z0, _ = self.extent()
        crown = z_range([self.head])[1] - z0
        self.factor = scale if scale is not None else self.height / crown
        self.root["crown_studs"] = self.factor * crown
        self.root.scale = (self.factor,) * 3
        self.root.location.z = -z0 * self.factor
        self.stand_z = self.root.location.z
        self.pose()

    def _import_body(self):
        # The locked importer owns the whole file. In a populated shot isolate the
        # exact same FBX by membership so existing actors survive the cleanup pass.
        if not any(o.type in {"MESH", "ARMATURE"} for o in bpy.data.objects):
            self._body()
        else:
            before = set(bpy.data.objects)
            bpy.ops.import_scene.fbx(filepath=str(asset("source/BlockyCharacter.fbx")))
            imported = set(bpy.data.objects) - before
            self.arm = next(o for o in imported if o.type == "ARMATURE")
            self.arm.animation_data_clear()
            for pb in self.arm.pose.bones:
                pb.matrix_basis = Matrix.Identity(4)
                pb.rotation_mode = "QUATERNION"
            self.geo = {}
            for ob in imported:
                if ob.type == "MESH":
                    k = ob.name.split(".")[0]
                    if k.endswith("_Geo") and k != "Head_Geo":
                        self.geo[k[:-4]] = ob
                    else:
                        bpy.data.objects.remove(ob)
            self.vl.update()
            self.A = self.arm.matrix_world.copy()
        for k, o in self.geo.items():
            o.name = self.name + "." + k
        assert len(self.geo) == 14

    def _arm_shape(self, ob, bone, body=False):
        # Keep the same elbow stubs and optional long reach as Napoleon.
        upper = bone.endswith("UpperArm")
        mw = ob.matrix_world.copy()
        inv = mw.inverted()
        if body and not bone.endswith("Hand"):
            for v in ob.data.vertices:
                p = mw @ v.co
                if (p.z < napoleon.JE) == upper:
                    p.z = napoleon.JE + (p.z - napoleon.JE) * napoleon.STUB
                v.co = inv @ p
        if bone.startswith("Left"):
            return
        ob.shape_key_add(name="Basis")
        key = ob.shape_key_add(name="long")
        e = napoleon.SHOULDER_Z - napoleon.ARM_LONG[0]
        w = e - napoleon.ARM_LONG[1] + napoleon.JW
        for d in key.data:
            p = mw @ d.co
            if upper:
                p.z = (
                    napoleon.TOPZ + (p.z - napoleon.TOPZ) * (napoleon.TOPZ - e) / (napoleon.TOPZ - napoleon.JE)
                    if p.z > napoleon.JE
                    else e + p.z - napoleon.JE
                )
            else:
                p.z = (
                    e + p.z - napoleon.JE
                    if p.z > napoleon.JE
                    else w + p.z - napoleon.JW
                    if p.z < napoleon.JW
                    else w + (p.z - napoleon.JW) * (e - w) / (napoleon.JE - napoleon.JW)
                )
            d.co = inv @ p
        self.long_keys.append(key)

    def objects(self):
        return list(self.geo.values()) + [self.head] + list(self.gear.values()) + list(self.elbows.values())

    def extent(self):
        return z_range(self.objects())

    def pose(
        self,
        head=None,
        torso=(0, 0, 0),
        right_hand=None,
        right_pole=(0, 1, -0.3),
        right_long=0,
        left_hand=None,
        left_pole=(0, 1, -0.3),
        face=None,
        seated=False,
        prone=False,
    ):
        """Use Napoleon's controls. Seated and prone are full-body presets.
        The prone preset changes the root pitch and elevation, preserving x/y and yaw.
        """
        for b in self.bones:
            self.arm.pose.bones[b].matrix_basis = Matrix.Identity(4)
        if hasattr(self, "stand_z") and self.state.get("prone"):
            self.root.rotation_euler.x = 0
            self.root.location.z += self.stand_z - 0.830 * self.factor
        if prone:
            assert self.name == "wellington"
            self.root.rotation_euler.x = math.radians(88.15)
            self.root.location.z += 0.830 * self.factor - self.stand_z
            head = head or MUD_HEAD
            torso = (-5, 0, 0)
            face = face or "smirk"
            right_hand = right_hand or (-1.335, -0.626, 2.973)
            left_hand = left_hand or (1.36, -0.624, 2.947)
            right_pole, left_pole = (-0.4, -0.49, 0.34), (0.4, -0.49, 0.34)
        elif seated:
            assert self.name == "hannibal"
            right_hand = right_hand or (-1.5, -1.48, 0.905)
            left_hand = left_hand or (1.5, -1.48, 0.905)
            right_pole, left_pole = (0, 0, -1), (0, 0, -1)
        for ob in self.layers.get("Sabre", []):
            ob.matrix_basis = (
                Matrix.Translation((1.05, 0.062, 0)) @ rot(0, 0, 61).to_4x4() @ Matrix.Translation((-1, 0, 0))
                if prone
                else Matrix.Identity(4)
            )
        if head is None:
            head = {"caesar": (-6, 0, 0), "wellington": (-5, 2, 0), "hannibal": (3, -2, 0)}.get(self.name, (0, 0, 0))
        self.vl.update()
        lean, twist, lift = torso
        M = Matrix.Translation((0, 0, lift)) @ self._about((0, 0, 0.4), rot(lean, 0, twist).to_quaternion())
        self._apply("UpperTorso", M)
        offset = Matrix.Translation(MUD_OFFSET) if prone else Matrix.Identity(4)
        self._apply("Head", M @ offset @ self._about((0, 0, self.top), rot(*head).to_quaternion()) @ M.inverted())
        for k in self.long_keys:
            k.value = right_long
        if self.hair_tuck:
            self.hair_tuck.value = float(prone)
        state = {}
        for sign, side in SIDES:
            hand, pole, length = (right_hand, right_pole, right_long) if sign < 0 else (left_hand, left_pole, 0.0)
            state[side.lower()] = self._arm(side, M, hand, pole, length)
            elbow = self.elbows[side]
            elbow.matrix_basis = elbow.matrix_world.copy()
            if prone:
                # The normal IK solver squares the cuff to a standing character.
                # Roll it onto the earth, keeping the fingertips at the target.
                arm = state[side.lower()]
                df = arm["df"]
                up = (rot(88.15) @ M.to_3x3()).transposed() @ V((0, 0, 1))
                x = up.cross(df).normalized()
                flat = Matrix((x, x.cross(df), -df)).transposed()
                delta = (flat @ arm["MF"].inverted()).to_quaternion()
                self._apply(side + "LowerArm", M @ self._about(arm["E"], delta) @ M.inverted())
                elbow.matrix_basis = M @ Matrix.Translation(arm["E"]) @ flat.to_4x4()
                arm.update(MF=flat, bf=-(flat.col[1]))
            if seated:
                elbow.scale.x *= 1.032
            hip = (sign * 0.5, 0, 0.035)
            if seated:
                R = rot(-75, -sign * 8, sign * 18)
                thigh = self._about(hip, R.to_quaternion())
                self._apply(side + "UpperLeg", thigh)
                knee = thigh @ V((sign * 0.5, 0, -0.81))
                shin = R @ rot(66)
                self._apply(side + "LowerLeg", self._about(knee, (shin @ R.inverted()).to_quaternion()))
            else:
                R = rot(0, -sign * self.stance, sign * (2 if prone else self.toe))
                leg = self._about(hip, R.to_quaternion())
                self._apply(side + "UpperLeg", leg)
                if not prone:
                    ankle = leg @ V((sign * 0.5, 0, -1.755))
                    self._apply(
                        side + "Foot",
                        self._about(ankle, (rot(0, 0, sign * self.toe) @ R.inverted()).to_quaternion()),
                    )
        face = face or self.expression
        self.face_value.outputs[0].default_value = self.face_names.index(face)
        self.vl.update()
        self.state = dict(state, Mt=M, head=head, torso=torso, face=face, prone=prone, seated=seated)
        return self.state

    def key(self, frame):
        for b in self.bones:
            for path in ("location", "rotation_quaternion", "scale"):
                self.arm.pose.bones[b].keyframe_insert(path, frame=frame)
        for k in self.long_keys:
            k.keyframe_insert("value", frame=frame)
        if self.hair_tuck:
            self.hair_tuck.keyframe_insert("value", frame=frame)
        for elbow in self.elbows.values():
            for path in ("location", "rotation_quaternion", "scale"):
                elbow.keyframe_insert(path, frame=frame)
        self.face_value.outputs[0].keyframe_insert("default_value", frame=frame)
        for ob in self.layers.get("Sabre", []):
            for path in ("location", "rotation_euler"):
                ob.keyframe_insert(path, frame=frame)
        for path in ("location", "rotation_euler", "scale"):
            self.root.keyframe_insert(path, frame=frame)


class Caesar(Commander):
    def __init__(self, scene, **kw):
        super().__init__(scene, "caesar", **kw)


class Hannibal(Commander):
    def __init__(self, scene, **kw):
        super().__init__(scene, "hannibal", **kw)

    def seat_at(self, point, **pose):
        """Put the center of the saddle under his thighs at point in the root parent's space."""
        state = self.pose(seated=True, **pose)
        anchor = V((0, -0.08, -0.551))
        self.root.location = V(point) - self.root.matrix_basis.to_3x3() @ anchor
        self.vl.update()
        return state


class Wellington(Commander):
    def __init__(self, scene, **kw):
        super().__init__(scene, "wellington", **kw)


class Samurai(Commander):
    def __init__(self, scene, **kw):
        super().__init__(scene, "samurai", **kw)


class Viking(Commander):
    def __init__(self, scene, **kw):
        super().__init__(scene, "viking", **kw)
