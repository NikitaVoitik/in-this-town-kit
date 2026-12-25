"""People: put them on the set, let them talk, gesture, sit and walk."""

from math import atan2, degrees, pi, radians, sin
from types import SimpleNamespace

import bpy
from mathutils import Euler, Matrix
from mathutils import Vector as V

from library.people import PEOPLE, scale
from library.people.kids.character import Character

from . import lips
from .anim import R, T, constant, empty, key, object_in
from .project import FPS
from .walk import March


class Actors:
    def actor(self, name, pos, yaw=0, mood=None, parent=None, voice=None, **pose):
        """Put a person of the library on the set. yaw 0 looks to -Y. **pose goes to the kids' rig (see `pose_at`).

        The lips follow the words of `voice` (default: the person's own name) in this shot."""
        person = PEOPLE[name]
        col = self.append(person.pack, name, True)
        root = next(o for o in col.all_objects if o.type == "EMPTY" and not o.parent)
        arm = next(o for o in root.children if o.type == "ARMATURE")
        mark = empty(name + " • mark", pos, yaw, parent)
        root.location.xy = (0, 0)
        if name == "seated":
            root.location = (0, 0.08 * root.scale.x, 0.551 * root.scale.x)
        if person.size:
            scale.apply_size(root, person.size)
        root.parent = mark
        bpy.context.view_layer.update()
        a = SimpleNamespace(name=name, root=root, arm=arm, mark=mark, col=col)
        if person.kid:
            a.rig = Character.from_root(root)
            a.rig.pose(face=mood or a.rig.face_names[0], **pose)
        if person.lips:
            lips.talk(col, "closed", mood=mood or "neutral")
            self.speak(a, voice or name)
        self.cast.append(a)
        if person.loose_elbows:
            self.freeze(a)
        return a

    def speak(self, a, name):
        """Move the lips to the words that `name` says in this shot."""
        words = [w for w in self.spec["cues"] if w.get("speaker") == name]
        if words:
            self.sync[name] = lips.bake(a.col, self.film.voice, words, start=1, end=self.n, offset=self.offset, fps=FPS)

    def speak_with(self, a, closed, half, wide, words=None):
        """Lips for a kid without a mouth system: three of his faces stand for the mouth shut, half open and open.

        Each is (name of the face, picture that takes its place or None). words: only these, otherwise all of the shot."""
        images = {t.image.name.lower(): t for t in a.rig.head_mat.node_tree.nodes if t.type == "TEX_IMAGE" and t.image}
        for face, picture in (closed, half, wide):
            if picture:
                node = next(t for name, t in images.items() if face in name)
                node.image = bpy.data.images.load(str(self.picture(picture)), check_existing=True)
        keys, _ = lips.plan(
            self.film.voice, words or self.spec["cues"], start=1, end=self.n, offset=self.offset, fps=FPS
        )
        looks = {"closed": closed[0], "mbp": closed[0], "slight": half[0], "fv": half[0]}
        beats = []
        for f, shape in keys:
            look = looks.get(shape, wide[0])
            if not beats or beats[-1][1] != look:
                beats.append((f, look))
        self.mood(a, *beats)

    def face(self, a, mouth, at=0, mood=None):
        """Set the mouth and mood by hand at time `at` (0..1)."""
        lips.talk(a.col, mouth, frame=1 + round(at * (self.n - 1)), mood=mood)

    def faces(self, a, first=None, second=None):
        """Swap in acting faces. first is selector 0, second is selector 1."""
        o = next(o for o in a.col.all_objects if o.name.split(".")[1:2] == ["Head"])
        nt = o.active_material.node_tree
        tex = sorted((n for n in nt.nodes if n.type == "TEX_IMAGE"), key=lambda n: n.name)
        for n, f in zip(tex, (first, second)):
            if f:
                p = self.picture(f"{a.name.lower()}_{f}.png")
                n.image = bpy.data.images.load(str(p), check_existing=True)
        a.value = next(n for n in nt.nodes if n.label == "face").outputs[0]
        a.value.default_value = 0
        return a

    def show(self, a, f, i):
        """After faces(): use the first (0) or second (1) face from frame f."""
        a.value.default_value = i
        a.value.keyframe_insert("default_value", frame=f)
        constant(next(o for o in a.col.all_objects if o.name.split(".")[1:2] == ["Head"]).active_material.node_tree)

    def mood(self, a, *beats):
        """Kid expression switches: (frame, name)."""
        v = a.rig.face_value.outputs[0]
        for f, name in beats:
            v.default_value = float(a.rig.face_names.index(name))
            v.keyframe_insert("default_value", frame=f)
        constant(v.id_data)

    def gesture(self, a, *beats, bone="Head"):
        """Relative rotations in actor space. The shoulder and tucked hand stay locked."""
        arm = a.arm
        pb = arm.pose.bones[bone]
        pb.rotation_mode = "QUATERNION"
        basis = pb.rotation_quaternion.copy()
        local = (arm.matrix_basis @ pb.bone.matrix_local).to_quaternion()
        for t, nod, tilt, turn in beats:
            q = Euler(tuple(map(radians, (nod, tilt, turn)))).to_quaternion()
            key(pb, 1 + round(t * (self.n - 1)), rotation_quaternion=local.inverted() @ q @ local @ basis)

    def pose_at(self, a, f, **pose):
        """Kids only: a full IK pose keyed at frame f. Do not mix with freeze()."""
        face = a.rig.state.get("face")
        a.rig.pose(**{"face": face, **pose})
        for b in a.rig.bones:
            pb = a.arm.pose.bones[b]
            pb.rotation_mode = "QUATERNION"
            for p in ("location", "rotation_quaternion"):
                pb.keyframe_insert(p, frame=f)
        for e in a.rig.elbows.values():
            for p in ("location", "rotation_quaternion" if e.rotation_mode == "QUATERNION" else "rotation_euler"):
                e.keyframe_insert(p, frame=f)

    def hold(self, o, a, arm="Right", at=(0, 0, 0), rot=(0, 0, 0)):
        """Put a thing in a hand. rot is in the actor's space with the arm in its rest pose."""
        hand = next(h for h in a.col.all_objects if arm + "Hand" in h.name)
        deps = bpy.context.evaluated_depsgraph_get()
        bpy.context.view_layer.update()
        e = hand.evaluated_get(deps)
        c = sum((e.matrix_world @ v.co for v in e.data.vertices), V()) / len(e.data.vertices)
        o.parent, o.parent_type, o.parent_bone = a.arm, "BONE", arm + "Hand"
        bpy.context.view_layer.update()
        k = a.root.matrix_world.to_scale().x
        turn = Matrix.Rotation(a.mark.matrix_world.to_euler().z, 4, "Z")
        o.matrix_world = (
            Matrix.Translation(c)
            @ turn
            @ Euler(tuple(radians(x) for x in rot)).to_matrix().to_4x4()
            @ Matrix.Scale(k, 4)
            @ Matrix.Translation(at)
        )
        return o

    def freeze(self, a):
        """Hang elbow caps on the forearm bones so arm gestures stay in one piece. Call after posing kids."""
        bpy.context.view_layer.update()
        for o in a.col.all_objects:
            if "Elbow" in o.name and o.type == "MESH" and o.parent_type != "BONE":
                mw = o.matrix_world.copy()
                side = "Right" if (a.mark.matrix_world.inverted() @ mw.translation).x < 0 else "Left"
                o.parent, o.parent_type, o.parent_bone = a.arm, "BONE", side + "LowerArm"
                bpy.context.view_layer.update()
                o.matrix_world = mw
        return a

    def crouch(self, a, *beats, drop=0.62):
        """beats: (frame, 0..1). Knees bend, body sinks, feet stay down."""
        F = lambda f: (f - 1) / (self.n - 1)
        base = a.root.location.copy()
        for side in ("Left", "Right"):
            self.gesture(a, *[(F(f), -58 * u, 0, 0) for f, u in beats], bone=side + "UpperLeg")
            self.gesture(a, *[(F(f), 88 * u, 0, 0) for f, u in beats], bone=side + "LowerLeg")
            self.gesture(a, *[(F(f), -30 * u, 0, 0) for f, u in beats], bone=side + "Foot")
        for f, u in beats:
            key(a.root, f, location=base + V((0, 0.35 * u, -drop * u)))

    def sit(self, a, head, **targets):
        """Kids only: sit on something. targets: right_hand, left_hand, torso, ... of the rig."""
        rig = a.rig
        rig.stance = rig.toe = 0
        rig.pose(head=head, face=rig.state["face"], **targets)
        for h, side in [(-1, "Right"), (1, "Left")]:
            hip = V((h * 0.5, 0, 0.1))
            knee = V((h * 0.5, -1.17, 0.1))
            rig._apply(side + "UpperLeg", T(hip) @ R("X", -pi / 2) @ T(-hip))
            rig._apply(side + "LowerLeg", T(knee) @ R("X", pi / 2) @ T(-knee))
        rig.root.location.z = (0.4 + rig.root["sole_z"]) * scale.KID_SCALE
        rig.vl.update()

    def stride(self, a, steps=4, stride=1.3):
        """Walk forward: `steps` steps of `stride` studs, feet planted on the ground."""
        cycle = March(steps, frames=max(3, (self.n - 1) // steps), stride=stride)
        origin = a.mark.location.copy()
        local = a.mark.rotation_euler.to_matrix()
        for f in range(1, self.n + 1):
            d = cycle.distance(f)
            feet = [cycle.foot(side, f) for side in ("Left", "Right")]
            drop = min((foot.distance - d) ** 2 / 4 for foot in feet)
            key(a.mark, f, location=origin + local @ V((0.042 * sin(pi * cycle.phase(f)), -d, -drop)))
        for side in ("Left", "Right"):
            beats = []
            for f in range(1, self.n + 1):
                foot = cycle.foot(side, f)
                angle = degrees(atan2(foot.distance - cycle.distance(f), 2.1))
                beats.append(((f - 1) / (self.n - 1), -angle - 14 * foot.swing, 0, 0))
            self.gesture(a, *beats, bone=side + "UpperLeg")
            self.gesture(
                a,
                *[((f - 1) / (self.n - 1), 34 * cycle.foot(side, f).swing, 0, 0) for f in range(1, self.n + 1)],
                bone=side + "LowerLeg",
            )

    def run(self, a, steps, stride, f_end=None):
        """stride(), but standing still from frame f_end on."""
        n = self.n
        if f_end:
            self.n = f_end
        self.stride(a, steps, stride)
        self.n = n

    def hop(self, a, f0, f1, height=0.7, period=11):
        """Jump on the spot, one jump every `period` frames."""
        base = a.mark.location.copy()
        for f in range(f0, f1 + 1):
            key(a.mark, f, location=base + V((0, 0, height * abs(sin(pi * (f - f0) / period)))))

    def only(self, root, f0=1, f1=None):
        """Show a thing and everything under it only on frames f0..f1."""
        for o in [root, *root.children_recursive]:
            if f0 > 1:
                key(o, 1, hide_render=True)
            key(o, f0, hide_render=False)
            if f1:
                key(o, f1 + 1, hide_render=True)
        return root

    def cap(self, a, part):
        """Take a hat off its owner: returns a loose copy at the same place, centred on itself."""
        w = next(o for o in a.col.all_objects if part in o.name)
        bpy.context.view_layer.update()
        me = w.data.copy()
        for i, m in enumerate(me.materials):
            me.materials[i] = m.copy()
        mid = sum((V(b) for b in w.bound_box), V()) / 8
        me.transform(Matrix.Translation(-mid))
        o = object_in("Loose " + part, me)
        o.matrix_world = w.matrix_world @ Matrix.Translation(mid)
        bpy.context.view_layer.update()
        return w, o

    def saddle(self, mount, leo="amazed"):
        """Hannibal on an elephant of `elephant()`, and Leo in front of him unless leo is None."""
        body = next(o for o in mount.instance_collection.objects if "• body" in o.name)
        seat = empty("Rocking seat", parent=mount)
        seat.animation_data_create()
        seat.animation_data.action = body.animation_data.action
        general = self.actor("seated", (0, 1.56, 10.99), parent=seat)
        self.gesture(general, (0, 0, 0, -6), (1, 4, 0, 9))
        if leo:
            rider = self.actor("Leo", (0, -2.61, 10.555), mood=leo, parent=seat)
            self.sit(rider, (3, 1, 7), right_hand=(-1.5, -1.25, 1.28), left_hand=(1.5, -1.3, 1.28))
            self.gesture(rider, (0, 2, 0, -12), (0.54, -5, 2, 8), (1, 3, 1, 16))
