"""The sound of part 3, shot by shot. See pipeline/sound.py for what hit, bed, flow and swish do."""

at, end, word = m.at, m.end, m.word
hit, bed, flow, swish = m.hit, m.bed, m.flow, m.swish

# frames of the scenes that make a noise
ROPE = 4
FALLS = ((4, 0, -0.3), (13, -2, 0.3), (25, -6, -0.1))
CHARGE = 11
GLINT = 13
LEAP = 8
LAND = 28
THROWS = ((5, -0.4), (13, 0.4))
BALL = 26
# ------------------------------------------------------------- 1 to 4: the opening, the wall, the cannons that do nothing

bed(at("Q01"), at("Q01", 22), "run_army", -17, 0.02)
bed(at("Q01", 23), at("Q01", 45), "run_army", -18, 0.05, skip=1)
bed(at("Q01", 46), at("Q01", 54), "run_army", -16, 0.05, skip=2)
bed(at("Q01"), at("Q01", 50), "cheer", -24, 0.02)
for i, f in enumerate((5, 28, 51)):  # three commanders strike the ground
    hit(max(0, at("Q01", f) - 0.42), "whoosh", -7 + i, -0.2, 0.75, 0.6, skip=0.0 if i else 0.2)
    hit(at("Q01", f), ("cannon_near", "cannon_near_b", "cannon_near")[i], -4 + i, -0.15, 0.86 - 0.04 * i)
    hit(at("Q01", f), "quake", -7 + i)
    hit(at("Q01", f + 2), "fling", -11, 0.2, 1.05 - 0.06 * i)
    hit(at("Q01", f + 3), "tear", -12 + i, 0.2, 1.1)
hit(at("Q01", 63), "sabre", -13, -0.2)
hit(max(0, at("Q01b") - 0.35), "whoosh", -4, -0.1, 0.6, 0.8)
hit(at("Q01b", 5), "cannon_near", 0, 0, 0.72)
hit(at("Q01b", 5), "salvo", -5)
hit(at("Q01b", 5), "quake", -2)
hit(at("Q01b", 12), "boot", -10, -0.1, 0.8)
for f, x in ((17, -0.3), (19, 0.3), (21, -0.6), (22, 0.6), (24, -0.8), (25, 0.8)):
    hit(at("Q01b", f), "gun_fall", -9, x, 1.05)
hit(at("Q01b", 27), "step", -4, 0, 0.9)
hit(at("Q01b", 20), "whoosh", -17, -0.3, 1.2, 0.4)
swish(at("Q02"), -19)
swish(at("Q03"), -20)
hit(at("Q04", 22), "vanish", -7)
hit(at("Q04", 23), "gold", -14, 0.2, 0.9)
hit(at("Q04", 42), "shield_clash", -14, 0.1, 0.8)
flow(
    [(at("Q05") - 1.0, -46), (at("Q05") - 0.1, -17), (at("Q05", 4), -12), (at("Q05", 9), -14), (at("Q05", 20), -40)],
    "run_army",
)
hit(at("Q05") - 0.45, "whoosh", -15, -0.2, 0.7, 0.8, skip=0.1)
flow([(at("Q04") + 1.2, -50), (at("Q05"), -26), (at("Q05") + 1.0, -44)], "cannon_distant", dull=500)
hit(at("Q05", 7), "cannon_near", -4)
hit(at("Q05", 7), "salvo", -8)
hit(at("Q05", 8), "cannon_near_b", -8, 0.4)
hit(at("Q05", 10), "fling", -12, -0.2)
hit(at("Q05", 17), "cannon_near_b", -7, -0.2)
hit(at("Q05", 18), "quake", -10)
hit(at("Q05", 20), "fling", -14, 0.4, 1.1)
hit(at("Q05", 22), "whoosh", -15, -0.2, 1.1, 0.5)
hit(word("Q06b", "equals") + 0.10, "kneel", -7)
bed(at("Q05"), end("Q06b"), "wind", -31, 0.2)
bed(at("Q06"), end("Q06"), "gallop", -24, 0.1, dull=1600)
hit(at("Q06", 4), "whinny_b", -22, 0.3)
hit(at("Q06", 10), "turn", -18)
for i in range(6):
    hit(at("Q06a", 6 + 6 * i), "shield_clash_b", -19 + i % 2, -0.3 + 0.12 * i, 1.25, 0.4)
for i in range(6):
    hit(at("Q06a", 4 + 4 * i), "boot", -15 + i % 2, -0.3 + 0.12 * i, 0.8 + 0.05 * (i % 3))
hit(at("Q06a", 8), "shields_drop", -12, 0.2, 1.1)
bed(at("Q06a"), end("Q06a"), "blizzard", -24, 0.2)
hit(at("Q06a", 30), "cage_roll", -19, -0.2, 0.9, 0.8)
bed(at("Q07"), end("Q11"), "sea", -17, 0.4)
bed(at("Q07"), end("Q11"), "wind", -28, 0.4)
swish(at("Q07"), -16, 0.7)
hit(at("Q08", 4), "fog", -17, 0, 1, 1.4)
hit(at("Q08", 44), "shields_up", -6)
hit(at("Q08", 50), "step", -9)
hit(at("Q09", 2), "cut_hit", -16)
hit(at("Q09", 12), "sabre", -15, 0.2, 0.8)
hit(at("Q10", 4), "boot", -14, 0.1)
hit(at("Q10", 10), "whoosh", -19, -0.2, 1.2, 0.5)
hit(at("Q11", 44), "war_cry", -5)
for i in range(8):
    hit(at("Q12", 16 + 3 * i), ("cannon_near", "cannon_near_b")[i % 2], -4 - 0.7 * i, 0.3 - 0.14 * i, 0.94 + 0.02 * i)
hit(at("Q12", 16), "salvo", -8)
hit(at("Q12", 17), "quake", -12)
for i, (f, x) in enumerate(
    (
        (3, 0.4),
        (6, -0.2),
        (8, 0.5),
        (10, 0.1),
        (13, -0.4),
        (15, 0.3),
        (17, -0.5),
        (19, 0),
        (21, 0.4),
        (24, -0.3),
        (27, 0.2),
        (30, -0.5),
    )
):
    hit(at("Q13", f), "bronze_hit", -6 - 0.3 * (i % 3), x, 0.86 + 0.05 * (i % 5), 0.7)
hit(at("Q13"), "cannon_distant", -8)
hit(at("Q13", 12), "cannon_distant_b", -9, 0.2)
bed(at("Q13", 30), end("Q16"), "wind", -22, 0.6)
hit(at("Q14", 3), "fog_b", -18, 0, 0.9, 1.2)
hit(at("Q14", 26), "shield_clash_b", -20, -0.2, 1.2, 0.5)
hit(at("Q15", 3), "cannon_distant", -20, 0.4, 1.3, 0.4)
bed(at("Q15", 1), at("Q15", 15), "cage_roll", -20, 0.05, dull=900)
hit(at("Q15", 15), "boot", -10, 0.05, 0.8)
hit(at("Q16", 10), "sabre", -23, 0.3, 1.2)
# ------------------------------------------------------------- 5: Caesar
swish(at("Q17"), -17)
bed(at("Q17"), end("Q18"), "legion", -11, 0.2)
for i in range(3):
    hit(at("Q17", 1 + 3 * i), "boot", -17 + i, 0.3, 1.2)
bed(at("Q17", 18), end("Q17"), "run_army", -16, 0.2)
hit(at("Q18", 28), "sabre", -9, 0.1)
hit(at("Q18", 38), "war_cry", -10, 0, 0.9)
bed(at("Q18", 40), end("Q18") + 0.2, "cheer", -13, 0.3)
bed(at("Q19"), end("Q19") + 0.1, "run_army", -13, 0.2)
hit(at("Q19"), "fog", -19, 0, 1, 1.2)
hit(at("Q20", 1), "shield_clash", -3)
hit(at("Q20", 2), "step", -6)
bed(at("Q20", 3), end("Q20") + 0.05, "spears", -8, 0.05)
for f, p in ((12, -0.4), (24, 0.3), (38, -0.1), (52, 0.4), (62, -0.3)):
    hit(at("Q20", f), "shield_clash_b", -13, p, 0.9 + f * 0.003, 0.5)
bed(at("Q21"), end("Q21"), "spears", -16, 0.05, skip=1)
for i, f in enumerate((4, 15, 33)):
    hit(at("Q21", f), "shove", -1 - 0.5 * (2 - i), (-0.1, 0.1, 0)[i], 1 - 0.03 * i)
    hit(at("Q21", f + 3), "step", -7, 0, 0.94 - 0.03 * i)
bed(at("Q22", 4), end("Q22") + 0.1, "run_army", -7, 0.15)
hit(at("Q22", 2), "shields_up", -14, 0, 1.2, 0.9)
bed(at("Q23"), end("Q23"), "run_army", -11, 0.1, skip=1)
bed(at("Q23", 5), end("Q23"), "cheer", -9, 0.2)
bed(at("Q24"), at("Q24", 18), "run_army", -9, 0.03, skip=2)
hit(at("Q24", 17), "turn", -5)
hit(at("Q24", 28), "shields_up", -3, 0, 1.25, 0.5)
hit(at("Q24", 28), "step", -2)
hit(at("Q24", 28), "quake", -12)
bed(at("Q25"), end("Q26"), "wind", -26, 0.4)
hit(at("Q25", 16), "turn", -14)
hit(at("Q26", 9), "war_cry", -7)
bed(at("Q26", 12), end("Q26") + 0.1, "run_army", -9, 0.2)
bed(at("Q27"), at("Q27", 8), "run_army", -7, 0.02, skip=1)
hit(at("Q27", 8), "shield_clash", 0)
hit(at("Q27", 8), "shove", 0, 0, 0.85)
hit(at("Q27", 9), "quake", -7)
hit(at("Q27", 12), "tear", -4)
hit(at("Q27", 22), "fling", -10, 0.3)
bed(at("Q27", 8), end("Q27c"), "spears", -10, 0.05, skip=0.5)
bed(at("Q27b"), end("Q27c"), "run_army", -12, 0.1)
bed(at("Q27b"), end("Q27c"), "flee", -15, 0.2)
for i in range(6):
    hit(at("Q27b", 20 + 7 * i), "sand_step", -13 - i % 2, 0.5, 0.7 + 0.05 * (i % 3))
hit(at("Q27c", 2), "shove", -3, 0, 0.9)
hit(at("Q27c", 14), "shove", -3, 0.1, 0.86)
hit(at("Q27c", 27), "shields_up", -5, 0, 1.1, 0.8)
hit(at("Q27c", 31), "shield_clash_b", -9, -0.2, 0.95, 0.5)
hit(at("Q27c", 34), "shove", -7, 0, 1.1)
hit(at("Q27c", 37), "sand_step", -7, 0.1, 0.8)
hit(at("Q27c", 38), "shield_clash", -5)
hit(at("Q27c", 39), "pebbles", -9, 0.2)
hit(at("Q27c", 40), "whoosh", -7, 0.2, 0.7, 0.8)
hit(at("Q27c", 49), "bubble", -4, 0.2, 0.6)
hit(at("Q27c", 49), "step", -9, 0.2, 0.6)
hit(at("Q28", 4), "sand_step", -9, 0.1, 0.6)
bed(at("Q28"), end("Q28"), "sea", -14, 0.3)
hit(at("Q28", 10), "bubble", -18, 0.1, 0.7)
# ------------------------------------------------------------- 6: Xerxes
flow([(at("Q30"), -30), (at("Q30") + 0.4, -7), (end("Q31"), -7), (at("Q32", 12), -13), (at("Q32", 30), -40)], "galley")
hit(at("Q30", 2), "gold", -18, -0.2, 0.8)
hit(at("Q31", 2), "fog", -15, 0, 1, 1.4)
Z = at("Q35a")
flow(
    [(at("Q31") + 0.3, -48), (at("Q32"), -24), (at("Q32", 24), -14), (at("Q34"), -12), (Z, -13), (Z + 0.9, -44)], "wind"
)
flow(
    [(at("Q32", 1), -46), (at("Q32", 16), -22), (at("Q32", 31), -12), (at("Q34"), -9), (Z - 0.1, -9), (Z + 0.8, -46)],
    "storm",
)
flow(
    [(at("Q32", 14), -46), (at("Q32", 28), -18), (at("Q34"), -15), (Z - 0.1, -15), (Z + 0.7, -46)],
    "blizzard",
    dull=2800,
)
flow([(at("Q32"), -22), (at("Q32", 30), -15), (Z - 0.1, -13), (Z + 0.6, -44)], "sea")
hit(at("Q32", 6), "thunder", -19, 0.5, 0.62, 1.6, fade=0.25)
hit(at("Q32", 16), "thunder", -13, -0.4, 0.72, 1.3, fade=0.12)
hit(at("Q32", 31), "thunder", -4, -0.3)
hit(at("Q34", 5), "ship_break", -1, -0.1)
hit(at("Q34", 6), "quake", -7)
hit(at("Q34", 9), "tear", -9, 0.1, 0.7)
hit(at("Q34", 13), "ship_break", -8, 0.3, 0.72)
hit(at("Q34", 17), "thunder", -6, 0.3, 1.1)
hit(at("Q34", 20), "bubble", -9, -0.1, 0.55)
hit(at("Q34b", 1), "ship_break", -7, 0.4, 0.85)
hit(at("Q34b", 4), "thunder", -8, 0.1, 1.2)
hit(at("Q34b", 8), "ship_break", -9, -0.4, 1.15)
hit(at("Q34b", 12), "bubble", -8, 0.2, 0.5)
hit(at("Q34b", 15), "thunder", -7, -0.1, 0.95)
hit(at("Q34b", 17), "ship_break", -12, 0.2, 0.65)
bed(at("Q35a"), end("Q38") + 0.1, "night", -13, 0.4)
bed(at("Q35a"), end("Q35"), "torch_march", -8, 0.2)
bed(at("Q36"), at("Q36", 8), "torch_march", -11, 0.05, skip=2)
hit(at("Q36", 8), "boot", -13, 0, 0.85)
hit(at("Q37", 6), "sabre", -15, -0.1, 1.3, 0.3)
hit(at("Q37", 7), "ignite", -5, -0.2)
for i in range(6):
    hit(at("Q37", 11 + 4.6 * i), "ignite", -8 - i, (-0.5, 0.5)[i % 2], 1.15 - 0.04 * i, 0.7)
hit(at("Q37", 12), "torches_on", -9)
hit(at("Q37", 36), "shields_up", -8, 0, 1.1, 0.8)
hit(at("Q37", 44), "cut_hit", -13)
hit(at("Q38a", 14), "shields_up", -4, 0, 1.05)
hit(at("Q38a", 15), "step", -4)
hit(at("Q38a", 25), "whoosh", -12, 0, 1.2, 0.5)
hit(at("Q38a", 32), "shield_clash", 0)
hit(at("Q38a", 32), "shove", -2, 0, 0.95)
hit(at("Q38a", 33), "fling", -7, 0.2, 0.9)
hit(at("Q38a", 40), "ignite", -14, 0.3, 1.4, 0.4)
hit(at("Q38a", 44), "gold", -14, 0.3, 0.9, 0.6)
bed(at("Q38a", 30), end("Q38"), "spears", -15, 0.1)
bed(at("Q38a"), end("Q38"), "flee", -19, 0.2)
hit(at("Q38", 1), "war_cry", -10)
hit(at("Q38", 7), "shield_clash", -2)
hit(at("Q38", 7), "shove", -2, 0, 0.9)
hit(at("Q38", 9), "tear", -6)
hit(at("Q38", 24), "tear", -9, 0.2, 1.1)
bed(at("Q38", 10), end("Q38") + 0.1, "run_army", -10, 0.2)
for i in range(11):
    hit(at("Q38", 10 + 4 * i), "ignite", -17 - i * 0.4, -0.4 + 0.08 * i, 1.6, 0.18)
# ------------------------------------------------------------- 7 to 9: the plan, the retreat
bed(at("Q39"), end("Q47"), "dawn", -19, 0.5)
bed(at("Q39"), end("Q43b"), "wind", -25, 0.5)
hit(at("Q40", 2), "cut_hit", -22)
hit(at("Q40b", 2), "shiver", -19)
swish(at("Q43b"), -22)
for p, f in (("Q41", 3), ("Q41", 29), ("Q41", 59), ("Q42", 24)):
    hit(at(p, f), "block", -3)
    hit(at(p, f), "step", -17, 0, 1.3, 0.4)
bed(at("Q43"), end("Q43"), "wind", -20, 0.4)
hit(at("Q44", 14), "turn", -2)
hit(at("Q44", 24), "whinny_b", -20, 0.2)
bed(at("Q44", 22), end("Q45") + 0.1, "run_army", -8, 0.3)
hit(at("Q45", 6), "turn", -11, -0.2)
for i in range(5):
    hit(at("Q45", 14 + 3 * i), ("step", "sand_step", "fling")[i % 3], -9 - i % 2, -0.35 + 0.14 * i, 0.85 + 0.04 * i)
bed(at("Q46"), end("Q46"), "cheer", -9, 0.1)
hit(at("Q46", 3), "war_cry", -10)
bed(at("Q44", 22), end("Q44"), "gallop", -14, 0.15)
bed(at("Q46"), end("Q47"), "gallop", -22, 0.1, dull=1500)
bed(at("Q47"), at("Q47", 30), "cheer", -19, 0.1, dull=1500)
bed(at("Q47", 26), end("Q47") + 0.1, "blizzard", -19, 0.6)
# ------------------------------------------------------------- 10: the mountain
flow(
    [
        (at("Q48") - 0.1, -40),
        (at("Q48") + 0.1, -15),
        (at("Q49", 20), -14),
        (at("Q49", 33), -36),
        (end("Q49") - 0.12, -36),
        (at("Q50"), -15),
        (end("Q52"), -15),
        (end("Q52") + 0.2, -40),
    ],
    "blizzard",
)
bed(at("Q48"), end("Q48"), "haul", -3, 0.1)
bed(at("Q50"), at("Q50", ROPE), "haul", -4, 0.05, skip=2)
hit(at("Q49", 2), "whinny", -6, 0.1)
hit(at("Q49", 11), "thunder", -9, -0.2)
for f, g_, p_ in ((20, -15, -0.4), (23, -14, 0.4), (26, -15, -0.3), (29, -15, 0.3)):
    hit(at("Q49", f), "cut_swish", g_, p_, 0.55)
hit(at("Q49", 30), "whoosh", -13, 0, 0.62, 1.0)
hit(at("Q49", 39), "block", -7)
hit(at("Q49", 39), "gold", -11, 0.1, 0.8)
hit(at("Q50", ROPE), "rope_snap", 1)
hit(at("Q50", 9), "gun_fall", 2, -0.2)
hit(at("Q50", 12), "fling", -7, 0.2, 0.9)
hit(at("Q50", 21), "quake", -9)
for f, g, x in FALLS:
    hit(at("Q50b", f), "gun_fall", g, x, 0.9 + 0.04 * (f % 4))
    hit(at("Q50b", f), "fling", -9 + g, -x, 0.8)
hit(at("Q51", 3), "shiver", -20, 0.2)
# Marengo: guns far away, his line runs, then the horses
hit(at("Q52b", 2), "fog", -12, 0, 0.9, 1.4)
hit(at("Q52b", 10), "cannon_near_b", -9, -0.3)
hit(at("Q52b", 17), "cannon_distant", -6, 0.3)
hit(at("Q52b", 24), "cannon_near", -10, 0.4)
hit(at("Q52b", 29), "cannon_distant_b", -7, -0.4)
bed(at("Q52b", 2), end("Q53"), "run_army", -13, 0.3)
bed(at("Q52b"), end("Q54"), "burner", -22, 0.3)
for i, f in enumerate((4, 13, 22, 32, 41, 50)):
    hit(at("Q53", f), ("shell_dirt", "cannon_distant")[i % 2], -8 - i % 3, (-0.4, 0.3, -0.1, 0.5, -0.3, 0.2)[i])
hit(at("Q53", 4), "cannon_distant", -6, 0.4)
bed(at("Q53"), end("Q53"), "flee", -14, 0.2)
bed(at("Q53", 44), end("Q54") + 0.1, "gallop", -6, 0.4)
hit(at("Q54", 2), "war_cry", -6)
hit(at("Q54", CHARGE), "shield_clash", -3)
hit(at("Q54", CHARGE), "tear", -2)
hit(at("Q54", CHARGE + 1), "quake", -6)
hit(at("Q54", 19), "fling", -6, 0.3)
hit(at("Q54", 24), "fling", -8, -0.3, 0.9)
hit(at("Q54", 3), "whinny", -8, 0.2)
bed(at("Q54b"), end("Q54b") + 0.2, "haul", -3, 0.05)
hit(at("Q54b", 10), "turn", -5)
hit(at("Q54b", 14), "step", -5)
hit(at("Q54b", 18), "step", -6)
bed(at("Q54b"), end("Q54b") + 0.3, "blizzard", -22, 0.1)
hit(at("Q54b", 10), "war_cry", -10, 0, 0.95)
# ------------------------------------------------------------- 11 and 12: seven o'clock
bed(at("Q55"), end("Q55"), "dawn", -12, 0.4)
hit(at("Q55", 6), "fog", -14, 0, 0.9, 1.8)
bed(at("Q56"), at("Q57", 8), "feast", -10, 0.2)
bed(at("Q57", 8), end("Q57"), "wind", -22, 0.3)
hit(at("Q57", 6), "gold", -17, -0.4, 1.6, 0.6)
hit(at("Q57", GLINT), "gold", -12, -0.4, 1.8, 0.8)
hit(at("Q57", 9), "cups", -8)
hit(at("Q57", 10), "boot", -10)
hit(at("Q59b", 2), "cups", -3)
hit(at("Q59b", 3), "shields_up", -8)
for i in range(4):
    hit(at("Q59b", 5 + 5 * i), "step", -6 - i, (-0.2, 0.2, -0.1, 0.1)[i], 1 + 0.02 * i)
bed(at("Q59b", 4), end("Q59b") + 0.2, "legion", -9, 0.1)
bed(at("Q58"), end("Q59"), "wind", -22, 0.2)
hit(at("Q58", 6), "pebbles", -14, 0.1)
bed(at("Q60"), at("Q60", 17), "legion", -7, 0.05, skip=1)
hit(at("Q60", 6), "step", -9)
hit(at("Q60", 12), "step", -8)
hit(at("Q60", 17), "shields_up", -1)
hit(at("Q60", 30), "shields_up", -6, 0.4, 0.9)
hit(at("Q60", 43), "step", -6)
bed(at("Q63"), end("Q64"), "wind", -25, 0.3)
hit(at("Q64", 15), "guard_rise", -3)
for i in range(8):
    hit(at("Q64", 15 + 4 * i), "boot", -17 + i * 0.4, -0.4 + 0.08 * i, 1.0)
hit(at("Q64", 47), "turn", -8)
bed(at("Q65"), end("Q65"), "match", -9, 0.03)
bed(at("Q65"), end("Q65"), "wind", -22, 0.03)
# ------------------------------------------------------------- 13: the battle
hit(at("Q66", 7), "volley", 1)
hit(at("Q66", 7), "musket_volley", -4)
hit(at("Q66", 9), "tear", -3)
hit(at("Q66", 10), "shield_clash", -8, 0.2)
hit(at("Q66", 26), "volley", -3, 0.1, 1.06)
hit(at("Q66", 29), "tear", -6, 0.2, 1.1)
bed(at("Q66", 12), end("Q67"), "spears", -17, 0.2)
hit(at("Q67", 3), "shields_up", -2, 0, 1.15)
hit(at("Q67", 10), "volley", -5, 0.1, 0.95)
hit(at("Q67", 12), "step", -7)
hit(at("Q67", 32), "volley", -6, -0.1, 1.03)
hit(at("Q67", 34), "tear", -9, 0.1, 1.1)
for i, f in enumerate((2, 3, 4, 5, 7, 8, 10, 11, 13)):
    hit(at("Q68", f), ("cannon_near", "cannon_near_b")[i % 2], -3 - 0.35 * i, -0.4 + 0.09 * i, 0.92 + 0.02 * i)
hit(at("Q68", 1), "salvo", -4)
hit(at("Q68", 2), "quake", -6)
for i, f in enumerate((3, 6, 9, 12, 15, 18, 22, 26, 33, 37)):
    hit(at("Q69", f), "bronze_hit", -6, -0.4, 0.8 + 0.05 * (i % 4), 0.6)
    hit(at("Q69", f), "cannon_distant" if i % 2 else "cannon_distant_b", -9, -0.45 + 0.09 * i)
hit(at("Q69", 4), "tear", -1)
hit(at("Q69", 18), "tear", -3, 0.2, 0.9)
bed(at("Q69", 1), at("Q69", 24), "legion", -9, 0.1)
hit(at("Q69", 24), "step", -3)
hit(at("Q69", 30), "volley", -2, 0.05, 0.98)
hit(at("Q69", 30), "musket_volley", -7)
hit(at("Q69", 33), "tear", -5, -0.1, 1.05)
hit(at("Q69", 43), "volley", -2, -0.05, 1.04)
hit(at("Q69", 46), "tear", -5, 0.1, 0.95)
hit(at("Q69", 52), "shields_drop", -8, 0.2)
hit(at("Q69", 58), "shields_drop", -12, -0.3, 0.9)  # nobody runs: they stand, two volleys, the last shields fall
# ------------------------------------------------------------- 14 to 16
flow([(at("Q70") - 0.3, -40), (at("Q70") + 0.4, -17), (end("Q72b") - 0.1, -19), (end("Q72b"), -40)], "wind")
for q_, f, g_ in (("Q70", 4, -10), ("Q70", 19, -10), ("Q70b", 8, -9), ("Q70b", 23, -8)):
    hit(at(q_, f), "step", g_, 0, 0.5, 0.7)
hit(at("Q70", 9), "shiver", -20, -0.3, 0.8)
hit(at("Q70b", 28), "shields_up", -9, 0.1, 1.05, 0.6)
hit(at("Q71", 2), "shields_drop", -7)
hit(at("Q71", 22), "quake", -16)
hit(at("Q71b", 2), "war_cry", -5, 0, 1.05)
bed(at("Q71b"), at("Q71b", LEAP), "sand_step", -10, 0.02)
hit(at("Q71b", LEAP), "whoosh", -6, 0, 0.8, 0.8)
hit(at("Q71b", LAND), "shield_clash", -1)
hit(at("Q71b", LAND), "quake", -6)
hit(at("Q71c", 34), "shields_drop", -4, 0.4)
hit(at("Q71c", 38), "boot", -6, 0, 0.7)
hit(at("Q71c", 49), "gold", -20, 0.3, 0.6, 0.6)
for f, x in THROWS:
    hit(at("Q71c", f), "shove", -2, x, 0.95)
    hit(at("Q71c", f + 1), "fling", -6, x)
    hit(at("Q71c", f + 1), "shield_clash_b", -6, x, 0.95, 0.6)
hit(at("Q71c", BALL - 1), "cannon_near", -2, -0.4)
hit(at("Q71c", BALL), "bronze_hit", 0, 0, 0.75)
hit(at("Q71c", BALL + 1), "quake", -6)
hit(at("Q72", 4), "boot", -13, 0, 0.9)
hit(at("Q72", 18), "quake", -10)
hit(m.time("iam.") + 0.02, "cannon_distant", -8, 0.2, 0.9)
hit(at("Q72b", 20), "whoosh", -10, 0, 0.6, 1.0)
hit(at("Q72b", 37), "shield_clash", -7, 0, 0.7)
hit(at("Q72b", 37), "quake", -5)
bed(at("Q72b", 38), end("Q72b") + 0.1, "cheer", -17, 0.15)
bed(at("Q73"), end("Q75"), "march", -17, 0.2)
bed(at("Q73"), end("Q76"), "dawn", -16, 0.3)
hit(at("Q74", 51), "phone_tap", -9)
hit(at("Q74", 55), "phone_ding", -7)
hit(at("Q75", 4), "paper_slap", -3, -0.2)
hit(at("Q75", 8), "paper_slap", -4, 0.2, 1.08)
hit(at("Q76", 2), "plate", -8)

# how much further the effects of a shot go down under the voice, in dB
m.duck(
    {
        "Q01": 3.5,
        "Q01b": 5,
        "Q05": 4,
        "Q37": 6,
        "Q17": 1.5,
        "Q12": 4,
        "Q24": 6,
        "Q73": 6,
        "Q28": 5,
        "Q49": 11,
        "Q55": 9,
        "Q18": 2,
        "Q20": 4,
        "Q21": 5,
        "Q22": 2.5,
        "Q23": 3,
        "Q30": 2,
        "Q34": 17,
        "Q32": 7,
        "Q06a": 7,
        "Q06": 2,
        "Q19": 2,
        "Q45": 9,
        "Q46": 2.5,
        "Q48": 3,
        "Q50": 1.5,
        "Q50b": 3,
        "Q52b": 4,
        "Q53": 6,
        "Q54": 9,
        "Q54b": 3,
        "Q27b": 4,
        "Q27c": 1,
        "Q38a": 5,
        "Q35a": 4,
        "Q56": 3,
        "Q57": 3,
        "Q60": 2,
    }
)

# ------------------------------------------------------------- song
D1, D2 = 18.585, 37.15  # the two drops of the song, in seconds
m.song(
    "song.mp3",
    [
        Section(0.0, at("Q01b", 5), -10, D1, at("Q01b", 5), lift=4),
        Section(at("Q01b", 5), at("Q04") + 0.7, -10, D1, lift=7, rise=0.012, fall=0.7),
        Section(
            at("Q04"), at("Q05") + 0.28, -10.5, D1 + at("Q04") - at("Q01b", 5), lift=2, dull=520, rise=0.7, fall=0.4
        ),  # the rule: it goes dull while he says what you can lose, but it never stops
        Section(at("Q05") - 0.42, at("Q06b"), -10, D2, at("Q07"), lift=3.5, rise=0.42, fall=0.012),
        Section(at("Q06b"), at("Q07") - 0.01, -12, D2, at("Q07"), lift=2.5),
        Section(
            at("Q07"), at("Q10") - 0.03, -8, D2, stop_dead=True
        ),  # Monday, Tuesday, and the drop on geography; the white flag stops it
        Section(
            at("Q12"), at("Q14") - 0.02, -10, D2, lift=6, stop_dead=True
        ),  # every cannon he has; silence in the smoke
        Section(at("Q17"), at("Q22") - 0.02, -8.5, D2, at("Q20"), lift=3.5),
        Section(
            at("Q22"), at("Q24", 28) - 0.02, -9, D2 + 7.42, lift=6.5, stop_dead=True
        ),  # Caesar; the shields close and it is quiet
        Section(m.time("nothing") + 1.3, at("Q27") - 0.02, -15, D2, at("Q27"), lift=2, dull=620),
        Section(at("Q27"), at("Q28") - 0.02, -6.5, D2, lift=6, stop_dead=True),  # the speech; the crash
        Section(at("Q30"), at("Q32", 20), -8, D1, rise=0.012, fall=0.8),
        Section(
            at("Q32") - 0.1,
            at("Q34") + 0.1,
            -11,
            D1 + at("Q32") - 0.1 - at("Q30"),
            lift=2,
            dull=480,
            rise=0.7,
            fall=0.25,
        ),
        Section(at("Q34"), at("Q35a") + 0.55, -10, D2, lift=9, rise=0.03, fall=0.8),  # the king of Persia; the storm
        Section(at("Q35a") + 0.1, at("Q36") - 0.02, -13, D1, dull=1100, stop_dead=True, rise=0.5),
        Section(at("Q38a"), at("Q38") - 0.01, -13, D2, at("Q38"), lift=2.5, dull=700),
        Section(at("Q38"), at("Q39") - 0.05, -7, D2, lift=6, stop_dead=True),  # the thread of fire
        Section(at("Q41"), at("Q42", 22) - 0.02, -12, D1, stop_dead=True),  # closed, closed, closed
        Section(at("Q44"), at("Q47") - 0.02, -9, D2, at("Q45"), lift=3.5, stop_dead=True),  # he ran
        Section(at("Q48"), at("Q50", ROPE) - 0.02, -7.5, D2, lift=7, stop_dead=True),  # over the top; the rope stops it
        Section(at("Q52b"), at("Q54") - 0.02, -14, D2, at("Q54"), lift=2.5, dull=620),
        Section(at("Q54"), at("Q56") + 0.15, -8, D2, lift=6.5, stop_dead=True),  # seven o'clock
        Section(at("Q60"), at("Q63") - 0.02, -11, D1, dull=1500, stop_dead=True),
        Section(at("Q63"), at("Q66", 6) - 0.02, -13, D2, at("Q66", 7), dull=1300, stop_dead=True),
        Section(at("Q66", 7), at("Q70") + 0.35, -6, D2, lift=5, rise=0.012, fall=0.6),
        Section(
            at("Q70") - 0.1, at("Q70b", 30), -13, D1, dull=800, rise=0.5, fall=0.6
        ),  # nobody watches the road; the battle
        Section(
            at("Q71b"), at("Q71c", BALL) - 0.03, -7, D2, lift=4, stop_dead=True
        ),  # he leaps; the cannonball ends it
        Section(at("Q73"), at("Q76") - 0.04, -10, D1, stop_dead=True),
        Section(m.time("lamb.") + 0.02, m.length, -7, D2),
    ],
)
