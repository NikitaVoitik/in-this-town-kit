"""The painted heads: which expressions everybody has, in the order of the pictures, and the colour of the skin.

textures/faces/NAME_faces.png    one square cell per expression, side by side
textures/faces/NAME_mouths.png   two rows of four mouth shapes per expression, below each other (order: engine/lips SHAPES)"""

MOODS = {
    "kutuzov": ("neutral", "shut", "one", "wide", "smirk"),
    "alexander": ("arrogant", "neutral", "angry", "smirk", "shocked", "shut"),
    "leonidas": ("neutral", "fierce", "sly", "shocked", "shut"),
    "xerxes": ("neutral", "arrogant", "shocked", "shut"),
}
SKIN = {
    "kutuzov": "#f2bb9e",
    "alexander": "#ffd8c2",
    "leonidas": "#c07f50",
    "xerxes": "#b9804f",
}
