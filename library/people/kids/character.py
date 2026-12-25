"""A kid on the jointed Roblox body: any pose, and a head that can switch between painted faces.

Character(scene, name, skin, faces, dress) models one (see kids.py), Character.from_root(root) takes over a finished one
that was loaded from a pack. Move actor.root, which stands at the soles; poses are in studs and degrees."""

import math

import bmesh
import bpy
from mathutils import Euler, Matrix

from engine.colour import linear_rgb
from engine.modeling import bbox, mat
from engine.project import asset
from library.people import napoleon


def material(name, color, rough=0.62, metal=0, spec=0.32):
    m = mat(name, linear_rgb(color), rough, metal)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = spec
    return m


def mount(scene, name, rig, meshes, scale=1, floor=None):
    """Group a rig and its unparented elbow fillers under a single floor pivot."""
    layer = bpy.context.view_layer
    layer.update()
    if floor is None:
        deps = bpy.context.evaluated_depsgraph_get()
        floor = min(
            (o.matrix_world @ v.co).z for obj in meshes for o in [obj.evaluated_get(deps)] for v in o.data.vertices
        )
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(name, None)
    root.empty_display_size = 0.35
    col.objects.link(root)
    for o in set([rig, *meshes]):
        col.objects.link(o)
        for old in list(o.users_collection):
            if old != col:
                old.objects.unlink(o)
        if not o.parent:
            o.parent = root
            o.matrix_parent_inverse = Matrix.Translation((0, 0, -floor))
    root.scale = (scale,) * 3
    root["sole_z"] = floor
    layer.update()
    return root


class Character:
    """Same rounded head, shader, skeletal pose maths and two-bone IK as Napoleon."""

    # Reuse the locked implementation without inheriting coat controls or its single-actor importer.
    _head = napoleon.Napoleon._head
    _bone_parent = napoleon.Napoleon._bone_parent
    _apply = napoleon.Napoleon._apply
    _about = staticmethod(napoleon.Napoleon._about)
    solve_arm = staticmethod(napoleon.Napoleon.solve_arm)

    bones = (
        "UpperTorso",
        "Head",
        "RightUpperArm",
        "RightLowerArm",
        "LeftUpperArm",
        "LeftLowerArm",
        "RightUpperLeg",
        "LeftUpperLeg",
    )

    @classmethod
    def from_root(cls, root):
        """Recover the Python pose controls after opening or appending a packed kid collection.

        Use the character's floor empty. Match its children so two copies of a
        character do not have to rely on global material or object names.
        """
        self = cls.__new__(cls)
        self.root, self.name = root, root.name
        self.scene, self.vl = bpy.context.scene, bpy.context.view_layer
        self.stance, self.toe = root.get("stance", 3.5), root.get("toe", 6.0)
        self.arm = next(o for o in root.children if o.type == "ARMATURE")
        self.A = self.arm.matrix_basis.copy()
        self.face_names = root["expressions"].split(" | ")

        def part(o):
            return o.name.split(" · ", 1)[-1].split(".", 1)[0]

        self.elbows = {part(o).split()[0]: o for o in root.children if " elbow" in o.name}
        self.geo = {part(o): o for o in self.arm.children if o.parent_type == "OBJECT" and o.type == "MESH"}
        self.head_gear = [o for o in self.arm.children if o.parent_bone == "Head"]
        self.pieces = [
            (o, o.parent_bone) for o in self.arm.children if o.parent_type == "BONE" and o.parent_bone != "Head"
        ]
        self.head = next(o for o in self.head_gear if part(o) == "Head")
        self.HC = self.head.location.copy()
        self.top = self.HC.z - 0.6
        self.gear = {}
        self.head_mat = self.head.data.materials[0]
        self.face_value = self.head_mat.node_tree.nodes["Expression"]
        self.skin = tuple(
            self.geo["LeftHand"]
            .data.materials[0]
            .node_tree.nodes["Principled BSDF"]
            .inputs["Base Color"]
            .default_value[:3]
        )
        self.state = {"face": self.face_names[round(self.face_value.outputs[0].default_value)]}
        return self

    def __init__(self, scene, name, skin, faces, dress, scale=1.0, stance=3.5, toe=6):
        self.scene, self.vl = scene, bpy.context.view_layer
        self.name, self.skin, self.stance, self.toe = name, linear_rgb(skin), stance, toe
        self.gear, self.pieces = {}, []
        self._import_body()
        self._head({key: str(path) for key, path in faces.items()})
        self.head.name = self.head.data.name = self.head_mat.name = name + " · Head"
        self.face_value.name = "Expression"

        # Layout for the material editor, including the original selector socket.
        def layout(node, depth, seen):
            if node in seen:
                return
            seen.add(node)
            node.location = (-depth * 250, -300 * sum(n.location.x == -depth * 250 for n in seen))
            for link in (l for i in node.inputs for l in i.links):
                layout(link.from_node, depth + 1, seen)

        layout(self.head_mat.node_tree.nodes["Material Output"], 0, set())
        self.face_value.label = "  •  ".join(f"{i} {k}" for i, k in enumerate(self.face_names))
        self.face_value.width = 370
        self.face_value.use_custom_color = True
        self.face_value.color = (0.031, 0.34, 0.27)
        dress(self)
        self.vl.update()
        for o in self.head_gear:
            self._bone_parent(o, "Head")
        for o, bone in self.pieces:
            self._bone_parent(o, bone)
        self.elbows = {}
        for side in ("Left", "Right"):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.05)
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.09, segments=3, profile=0.5, affect="EDGES")
            me = bpy.data.meshes.new(name + " · " + side + " elbow")
            bm.to_mesh(me)
            bm.free()
            for f in me.polygons:
                f.use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(35))
            me.materials.append(self.geo[side + "LowerArm"].data.materials[0])
            o = bpy.data.objects.new(me.name, me)
            scene.collection.objects.link(o)
            o.rotation_mode = "QUATERNION"
            self.elbows[side] = o
        self.root = None
        self.pose()
        self.root = mount(scene, name, self.arm, self.objects(), scale)
        self.face_value.location.y = 340
        self.face_value.location.x = -760
        self.root["stance"], self.root["toe"] = self.stance, self.toe
        self.root["expressions"] = " | ".join(self.face_names)
        self.root["head_material"] = self.head_mat.name

    def _import_body(self):
        # napoleon._body removes every mesh in bpy.data. Scope that operation
        # to just this FBX and strip Blender's duplicate-name suffix on import.
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=str(asset("source/BlockyCharacter.fbx")), use_anim=False)
        imported = set(bpy.data.objects) - before
        self.arm = next(o for o in imported if o.type == "ARMATURE")
        self.arm.name = self.arm.data.name = self.name + " · R15"
        self.arm.animation_data_clear()
        for pb in self.arm.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)
            pb.rotation_mode = "QUATERNION"
        self.geo = {}
        wanted = {part + "_Geo": part for names in napoleon.GROUPS.values() for part in names}
        for o in imported - {self.arm}:
            part = wanted.get(o.name.split(".")[0])
            if not part:
                bpy.data.objects.remove(o, do_unlink=True)
                continue
            self.geo[part] = o
            o.name = o.data.name = self.name + " · " + part
        assert set(self.geo) == set(wanted.values())
        self.vl.update()
        self.A = self.arm.matrix_world.copy()
        self.top = bbox([self.geo["UpperTorso"]])[1].z
        for side in ("Right", "Left"):
            for part, sign in (("UpperArm", -1), ("LowerArm", 1)):
                o = self.geo[side + part]
                m, inv = o.matrix_world, o.matrix_world.inverted()
                for v in o.data.vertices:
                    p = m @ v.co
                    if (p.z - napoleon.JE) * sign > 0:
                        p.z = napoleon.JE + (p.z - napoleon.JE) * napoleon.STUB
                        v.co = inv @ p

    def paint(self, part, m):
        slots = self.geo[part].data.materials
        slots.clear()
        slots.append(m)

    def attach(self, obj, bone="UpperTorso"):
        """Queue a stud-space mesh before the initial pose."""
        if bone == "Head":
            self.head_gear.append(obj)
        else:
            self.pieces.append((obj, bone))
        return obj

    def objects(self):
        return list(self.geo.values()) + self.head_gear + [o for o, _ in self.pieces] + list(self.elbows.values())

    def _arm(self, side, Mt, hand, pole, long):
        # Napoleon writes matrix_world on unparented elbow objects. Convert
        # that local result back to this rig's space after placement.
        result = napoleon.Napoleon._arm(self, side, Mt, hand, pole, long)
        if self.root:
            o = self.elbows[side]
            o.matrix_basis = o.matrix_world.copy()
        return result

    def pose(
        self,
        head=(0, 0, 0),
        torso=(0, 0, 0),
        right_hand=None,
        right_pole=(0, 1, -0.3),
        left_hand=None,
        left_pole=(0, 1, -0.3),
        face=None,
    ):
        """Set a complete static pose. IK targets are in unscaled torso space."""
        R = math.radians
        for b in self.bones:
            self.arm.pose.bones[b].matrix_basis = Matrix.Identity(4)
        self.vl.update()
        lean, twist, lift = torso
        Mt = Matrix.Translation((0, 0, lift)) @ self._about((0, 0, 0.4), Euler((R(lean), 0, R(twist))).to_quaternion())
        self._apply("UpperTorso", Mt)
        self._apply(
            "Head", Mt @ self._about((0, 0, self.top), Euler(tuple(map(R, head))).to_quaternion()) @ Mt.inverted()
        )
        ra = self._arm("Right", Mt, right_hand, right_pole, 0.0)
        la = self._arm("Left", Mt, left_hand, left_pole, 0.0)
        for side, sign in (("Right", -1), ("Left", 1)):
            self._apply(
                side + "UpperLeg",
                self._about(
                    (sign * 0.5, 0, 0.1), Euler((0, -sign * R(self.stance), sign * R(self.toe))).to_quaternion()
                ),
            )
        self.state = dict(Mt=Mt, right=ra, left=la, head=head, torso=torso)
        self.face(face or self.face_names[0])
        return self.state

    def face(self, name):
        self.face_value.outputs[0].default_value = float(self.face_names.index(name))
        self.state["face"] = name
        self.vl.update()

    def torso_matrix(self):
        return (
            self.arm.matrix_world
            @ self.arm.pose.bones["UpperTorso"].matrix
            @ self.arm.data.bones["UpperTorso"].matrix_local.inverted()
            @ self.A.inverted()
        )
