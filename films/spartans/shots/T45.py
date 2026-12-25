"""Second pass of Q49: he stands in the painting everybody knows; the gold frame comes over our heads and closes round it."""

import bpy
from engine.anim import empty, key, linear
from films.spartans.stage.painting import ZC, W, backdrop, frame, lamp, only_shadows_of, the_rider
from films.spartans.stage.picture import LENS, camera, frame_size
from mathutils import Matrix
from mathutils import Vector as V

for o in list(s.s.objects):
    if o != s.cam:
        bpy.data.objects.remove(o)
s.cache.clear()
s.z = lambda x, y: 0
for f in range(1, s.n + 1):
    d, x, z = camera(f)
    s.mark_f(f, (x, -d, ZC + z), (x, 0, ZC + z), LENS)
the_rider(s)
inside = [o for o in s.s.objects if o.type == "MESH"]
backdrop(s)
old = set(s.s.objects)
frame(s)
fr_ = empty("Frame", (0, 0, ZC))
for o in set(s.s.objects) - old:
    if o != fr_ and o.parent is None:
        o.parent = fr_
        o.matrix_parent_inverse = Matrix.Translation((0, 0, -ZC))
for f in range(1, s.n + 2):
    k = frame_size(f)
    key(fr_, f, scale=(k, k, k))
linear(fr_)
w = s.s.world.node_tree.nodes["Background"]
for l in list(w.inputs[0].links):
    s.s.world.node_tree.links.remove(l)
w.inputs[0].default_value = (0.32, 0.36, 0.36, 1)
w.inputs[1].default_value = 0.55
C_ = W(480, 500, 2.0)
only_shadows_of(lamp("Painter's light", "SUN", "#ffe2b8", 3.0, C_ + V((-9, -12, 11)), C_), inside)
lamp("Soft fill", "SUN", "#9fc0c4", 0.7, C_ + V((10, -12, 2)), C_, shadow=False)
lamp("Rim", "SUN", "#ffd9a0", 1.6, C_ + V((9, 8, 9)), C_, shadow=False)
lamp("Picture light", "AREA", "#ffd9a0", 2600, (0, -9, ZC + 15), (0, 0, ZC + 1), 6)
v = s.s.view_settings
v.view_transform = "Standard"
v.look = "None"
v.exposure = 0
v.gamma = 1
