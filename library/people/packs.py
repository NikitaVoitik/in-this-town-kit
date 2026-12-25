"""Build the people of assets/models from code: `town model kids`, `town model commanders` ...

You only need this when you change how somebody is modelled. Runs in Blender and overwrites the file in assets/models."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from engine import lips  # noqa: E402
from engine.anim import empty  # noqa: E402
from engine.project import ASSETS  # noqa: E402
from library.people import napoleon as nap  # noqa: E402
from library.people.commanders.rig import Commander  # noqa: E402
from library.people.kids import kids as school  # noqa: E402
from library.people.scale import z_range  # noqa: E402


def into_collection(scene, name, make):
    """Everything that make() puts in the scene goes into a collection of its own."""
    before = set(scene.objects)
    made = make()
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    for o in set(scene.objects) - before:
        for old in list(o.users_collection):
            old.objects.unlink(o)
        col.objects.link(o)
    return made, col


def napoleon(scene):
    """With the hand in his waistcoat, smiling, and lips that move."""

    def make():
        n = nap.Napoleon(scene)
        n.pose(head=(1, -1.5, 4), right_hand=nap.HAND9, right_pole=nap.POLE9, right_long=1, flap=1, face="smug")
        root = empty("Napoleon")
        for o in (n.arm, *n.elbows.values()):
            o.parent = root
        root.location.z = -z_range(n.objects())[0]
        n.arm.hide_set(True)
        return n

    n, _ = into_collection(scene, "Napoleon", make)
    lips.install(n.head_mat, "napoleon")


def wellington(scene):
    n, _ = into_collection(scene, "Wellington", lambda: Commander(scene, "wellington"))
    lips.install(n.head_mat, "wellington")


def commanders(scene):
    for name in ("caesar", "hannibal", "samurai", "viking"):
        into_collection(scene, name.title(), lambda name=name: Commander(scene, name))

    def seated():
        a = Commander(scene, "hannibal")
        a.pose(seated=True)
        a.root.location.z -= a.extent()[0]
        return a

    into_collection(scene, "seated", seated)


def kids(scene):
    for name in school.NAMES:
        school.build(scene, name).arm.hide_set(True)


PACKS = {"napoleon": napoleon, "wellington": wellington, "commanders": commanders, "kids": kids}
FILES = {"kids": "cast"}


def main(name, target=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PACKS[name](bpy.context.scene)
    for col in list(bpy.data.collections):
        if not col.all_objects:
            bpy.data.collections.remove(col)
    for a in [a for a in bpy.data.actions if a.users == a.use_fake_user]:  # came along with the body, nobody uses them
        bpy.data.actions.remove(a)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    for i in bpy.data.images:  # they are inside the file: no paths of this computer
        i.filepath = "//" + i.name
        for q in i.packed_files:
            q.filepath = i.filepath
    target = target or ASSETS / "models" / f"{FILES.get(name, name)}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, relative_remap=False)
    print("MODEL", target)


if __name__ == "__main__":
    main(*sys.argv[sys.argv.index("--") + 1 :])
