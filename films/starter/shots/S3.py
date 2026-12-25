"""Napoleon, close. He asks. His lips move by themselves: in script.toml the line belongs to "Napoleon"."""

s.sun("afternoon", face="enemy", fill=1.7)
s.air()

napoleon = s.actor("Napoleon", (0, 14, 0), 0.06)
s.gesture(napoleon, (0, 0, 0, 0), (0.3, -4, 0, 18), (0.7, -4, 0, 20), (1, 0, 0, 0))  # (moment, nod, tilt, turn)
s.motes(22, (-5, 5, 9, 19, 1, 8), (0.05, 0, 0.03), 0.05, color=(1, 0.45, 0.12), power=1.5)
s.spot((0, 14, 4.6), (-3, -6, 1.0), (1, 0.84, 0.68), 330, 3)
s.move(((0.7, 5.0, 4.0), (0.05, 14, 4.6)), ((0.4, 6.0, 4.1), (0.05, 14, 4.65)), lens=46, dof=1.8)
