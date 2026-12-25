"""Everybody who can be put on the set with `s.actor(name, ...)`.

To add a person: put a rig in a collection named after them into one of the packs in assets/models
(see docs/models.md) and add a line here."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Person:
    pack: str  # which file of assets/models holds them (engine/shot.py: PACKS)
    kid: bool = False  # has the kids' rig: any pose, any of the painted faces
    size: str | None = None  # scaled to this height when loaded (library/people/scale.py)
    lips: bool = False  # the mouth follows the words of the voice track
    loose_elbows: bool = False  # the elbow caps are separate and have to follow the forearms


_kid = Person("kids", kid=True, size="kid")
_commander = Person("commanders", loose_elbows=True)

PEOPLE = {
    **dict.fromkeys(("Hero", "Max", "Leo", "Zoe", "Kai", "Finn", "Ivy"), _kid),
    "Napoleon": Person("napoleon", size="napoleon", lips=True),
    "Wellington": Person("wellington", lips=True, loose_elbows=True),
    **dict.fromkeys(("Caesar", "Hannibal", "Samurai", "Viking"), _commander),
    "seated": _commander,  # Hannibal sitting, for the back of an elephant
}
