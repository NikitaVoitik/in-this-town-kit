"""First pass of Q49: the night on our mountain, the men with the guns are still on the slope. He rides up to the edge, the horse goes up on its hind legs, he points over the top. (The picture is turned left to right afterwards: painting.py.)"""

from films.spartans.stage.common import way
from films.spartans.stage.ground import ground
from films.spartans.stage.mountain import mountain
from films.spartans.stage.painting import HOOF, ZC, W, the_rider
from films.spartans.stage.picture import LENS, camera
from films.spartans.stage.things import climb, wind
from mathutils import Matrix
from mathutils import Vector as V

x, y, z, a = climb(0.50)
d = way(a)
w = V((-d.y, d.x, 0))
H0 = V((x, y, ground(x, y))) - d * 1.0
H0.z = ground(H0.x, H0.y) + 0.05
M = Matrix(((-d.x, w.x, 0, 0), (-d.y, w.y, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
M.translation = H0 - M.to_3x3() @ HOOF
for f in range(1, s.n + 1):
    D, X, Z = camera(f)
    s.mark_f(f, tuple(M @ V((X, -D, ZC + Z))), tuple(M @ V((X, 0, ZC + Z))), LENS)
mountain(s)
the_rider(s, M)
wind(s, 1.2, at=tuple(H0 - w * 9 + V((0, 0, 5))))
c = M @ W(560, 420, 1.0)
s.spot(c, tuple(-w * 15 - d * 8 + V((0, 0, 9))), (1, 0.82, 0.60), 5200, 5)
s.spot(c, tuple(w * 9 + d * 6 + V((0, 0, 9))), (0.62, 0.76, 1), 4200, 4)
