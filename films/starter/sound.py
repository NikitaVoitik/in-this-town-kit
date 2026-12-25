"""The sound of the starter film. `town sounds` lists the sounds; pipeline/sound.py explains hit, bed, flow and song."""

m.bed(0, m.length, "wind", -26)
m.hit(m.at("S2", 8) - 0.4, "cut_swish", -8)
m.hit(m.at("S2", 8), "cannon_near", -5, pitch=0.8)
m.hit(m.at("S2", 8), "quake", -8)
m.bed(m.at("S4"), m.end("S4"), "march", -12, fade=0.4)
m.hit(m.at("S4", 12), "charge_roar", -12)
