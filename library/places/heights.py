"""Height of the ground, z(x, y), for the landscapes in models/sets.blend. Plain maths: works without Blender."""

from math import cos, sin


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def flank(x, y):
    """Rolling grass on both sides. The lanes for the troops and the shelf for the camera stay level."""
    return (
        (5 + 2.7 * sin(x * 0.049 + y * 0.048) + 2 * cos(x * 0.026 - y * 0.076))
        * ease((abs(x) - 58) / 66)
        * ease((y + 66) / 33)
        * ease((180 - y) / 37)
    )


def overlook(x, y):
    """A level terrace, 50 studs up, with a long grassy bank down to the valley."""
    return 50 * ease(min((-y - 40) / 70, (y + 290) / 52, (190 - abs(x)) / 70)) + flank(x, y)


def pass_z(x, y):
    """The valley below the terrace, closed by mountains with one pass between them (y > 180)."""
    if y <= 180:
        return overlook(x, y)
    side = min(1, max(0, (abs(x) - 19) / 57))
    peak = 85 + side * (42 + 31 * cos(x * 0.066) + 18 * sin(x * 0.097) + 10 * cos(y * 0.23 + x * 0.08))
    return max(0, 1 - abs(y - 290) / 110) * peak


def pratzen(x, y):
    """One round hill with a broad foot, for marching up."""
    r = ((x + 9) / 119) ** 2 + ((y - 137) / 135) ** 2
    return 66 * max(0, 1 - r) ** 2


def final_z(x, y):
    """A flat ring, 46 studs around, inside low hills."""
    return ease(((x * x + y * y) ** 0.5 - 46) / 107) * (
        2.25 * sin(y * 0.052 + x * 0.027) + 1.4 * cos(x * 0.087 - y * 0.029) + 3.6
    )


def clay_z(x, y):
    """A flat clay road between two banks."""
    return ease((abs(x) - 19) / 68) * (2.65 + 1.5 * sin(y * 0.086 + x * 0.047) + 1.1 * cos(x * 0.042 - y * 0.033))


def of(set_name):
    """The height function that belongs to a set, by the number in front of its name."""
    return {"06": pratzen, "09": final_z, "10": clay_z}.get(set_name[:2], pass_z)
