"""Camera moves of a shot. Frames count from 1, positions are in studs (1 stud = 1 Blender unit, a person is about 5)."""

from math import radians

from mathutils import Euler, noise
from mathutils import Vector as V

from .anim import key, linear


class Camera:
    def mark(self, t, eye, target, lens=40, roll=0):
        """Camera at `eye`, looking at `target`, at time t (0 = first frame, 1 = last)."""
        f = 1 + round((self.n - 1) * t)
        d = V(target) - V(eye)
        q = d.to_track_quat("-Z", "Y") @ Euler((0, 0, radians(roll))).to_quaternion()
        if self.marks:
            q.make_compatible(self.cam.rotation_quaternion)
        key(self.cam, f, location=eye, rotation_quaternion=q)
        key(self.cam.data, f, lens=lens)
        key(self.cam.data.dof, f, focus_distance=max(0.1, d.length - 0.38))
        self.marks.append([f, list(eye), list(target), lens, roll])
        return self

    def mark_f(self, f, *a, **k):
        """The same, with a frame number instead of a time."""
        return self.mark((f - 1) / (self.n - 1), *a, **k)

    def move(self, a, b, lens=40, dof=0):
        """One smooth move from a to b, each (eye, target). dof: f-stop for a blurred background."""
        self.mark(0, *a, **({} if len(a) > 2 else {"lens": lens}))
        self.mark(1, *b, **({} if len(b) > 2 else {"lens": lens}))
        if dof:
            self.cam.data.dof.use_dof = True
            self.cam.data.dof.aperture_fstop = dof
        return self

    def track(self, obj, end, start=None):
        """Slide a thing from start to end over the whole shot."""
        key(obj, 1, location=start if start is not None else obj.location.copy())
        key(obj, self.n, location=end)
        linear(obj)
        return obj

    def shake(self, f0, f1, power=0.2, seed=0):
        """Small handheld jolt on a delta transform, so it adds to the authored camera."""
        for f in range(max(1, f0 - 1), min(self.n, f1 + 1) + 1):
            u = 0 if f < f0 or f > f1 else 1 - (f - f0) / (f1 - f0 + 1)
            d = noise.noise_vector(V((f * 0.9, seed, 3.3))) * power * u
            key(self.cam, f, delta_location=d)
