"""Timing of a walk: where each foot is on every frame, so that a planted foot never slides."""

from dataclasses import dataclass
from math import pi, sin


def smooth(a, b, x):
    """0 before a, 1 after b, a soft S in between."""
    x = min(1, max(0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


@dataclass(frozen=True)
class Foot:
    distance: float
    swing: float = 0


@dataclass(frozen=True)
class March:
    count: int = 5
    frames: int = 12
    stride: float = 1.33

    def __post_init__(self):
        if self.count < 1 or self.frames < 3 or self.stride <= 0:
            raise ValueError("A walk needs at least one step, a stride above 0 and three frames per step")

    @property
    def travel(self):
        # The closing step draws the moving foot alongside its partner.
        return (self.count - 0.5) * self.stride + 0.115

    def phase(self, f):
        return max(0, min(self.count, (f - 1) / self.frames))

    def distance(self, f):
        phase = self.phase(f)
        if phase <= self.count - 1:
            return self.stride * phase
        t = phase - (self.count - 1)
        return self.travel - (0.5 * self.stride * (1 - t) ** 2 + 0.115 * (1 - smooth(0, 1, t)))

    def foot(self, side, f):
        # Leave one entire frame of double support between swings.
        index = 0 if side == "Left" else 1
        at = (index - 0.5) * self.stride
        for i in range(index, self.count, 2):
            end = (i + 1.5) * self.stride if i < self.count - 1 else self.travel + 0.115
            u = (f - 1 - i * self.frames - 1) / (self.frames - 1)
            if u <= 0:
                break
            if u < 1:
                strength = 0.67 if i == self.count - 1 else 1
                return Foot(at + (end - at) * smooth(0, 1, u), sin(pi * u) ** 2 * strength)
            at = end
        return Foot(at)
