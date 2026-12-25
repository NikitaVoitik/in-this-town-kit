"""The seven kids. A new one needs a line in palette.py (skin, faces), a cut in hairstyles.py, clothes in wardrobe.py,
and the pictures of the faces in assets/textures/faces."""

from engine.project import asset
from library.people.kids.character import Character
from library.people.kids.hairstyles import Cut
from library.people.kids.palette import FACES, LOOK
from library.people.kids.wardrobe import outfit
from library.people.scale import KID_SCALE

NAMES = tuple(LOOK)


def build(scene, name):
    """Model a kid from scratch. (Shots do not do this, they load the finished ones: `s.actor("Max", ...)`.)"""

    def dress(kid):
        Cut(kid, name)
        outfit(kid, name)

    faces = {k: asset(f"textures/faces/{name}_{k}.png") for k in FACES[name]}
    kid = Character(scene, name, LOOK[name][0], faces, dress)
    kid.root.scale = (KID_SCALE,) * 3
    kid.root["eye_height"] = (kid.HC.z - 0.0192 - kid.root["sole_z"]) * KID_SCALE
    kid.vl.update()
    return kid
