"""Mouths that follow the voice: which mouth shape on which frame (lipsync), and the drawings (mouths)."""

from .lipsync import bake, plan
from .mouths import MOODS, SHAPES, install, key, material, stepped, talk

__all__ = ["MOODS", "SHAPES", "bake", "install", "key", "material", "plan", "stepped", "talk"]
