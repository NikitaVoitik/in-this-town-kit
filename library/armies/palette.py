"""The colours of the uniforms, and where each cloth is in assets/textures/regiments.png."""

ARMIES = ("Roman", "French", "Math", "Physics", "Chemistry", "Biology", "History")
COATS = dict(zip(ARMIES, ("#d52b35", "#1956c9", "#ffcd18", "#8841e6", "#0cb873", "#ff761d", "#8a492b")))
DARK = dict(zip(ARMIES, ("#77182a", "#102762", "#2d2950", "#362363", "#044942", "#762921", "#402336")))
ACCENT = dict(zip(ARMIES, ("#ffcb58", "#eb283a", "#ffe862", "#61faff", "#adff60", "#fcf799", "#f1b85a")))
PANTS = dict(zip(ARMIES, ("#8b302b", "#fff7dc", "#463255", "#463279", "#15443b", "#673234", "#e5c494")))
GOLD, CREAM, INK, BOOT = "#ffbd3e", "#fff4ce", "#191b31", "#22233b"
SKINS = ["#f5cda9", "#ca885c", "#ffd3ab", "#975637", "#e4a272", "#ffbc82", "#d48b5b"]
# Single 4096 atlas. UV space has a 4 px gutter round every tile.
COLUMNS = ("front", "back", "flag", "head", "badge", "cuff", "cap", "special")


def tile(col, army):
    return COLUMNS.index(col), ARMIES.index(army)
