"""Colours. Everywhere in this repo a colour is "#e9a43c" or three numbers 0..1."""


def rgb(c):
    """The three numbers as they are in the picture file. For vertex colours and textures."""
    return tuple(b / 255 for b in bytes.fromhex(c.lstrip("#"))) if isinstance(c, str) else tuple(c)


def linear_rgb(c):
    """The same colour as light, which is what Blender's materials and lamps want. Numbers count as light already."""
    if not isinstance(c, str):
        return tuple(c)
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in rgb(c))
