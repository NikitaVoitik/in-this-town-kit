"""The cover picture: one frame of the film with a big title on it.

    [cover]                                    in film.toml
    shot = "T50"                               which shot; `frame` (default 1) picks the picture
    title = ["NAPOLEON", "VS *300 SPARTANS*"]  one entry for each row, *yellow*
    tag = "PART 3"                             a small red label under it, if you want one

Instagram cuts covers to 3:4 in the profile, so the title starts below the part that is cut off."""

import re

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from engine.project import FONT

from .grade import grade, pick

WHITE, YELLOW, INK, RED = (255, 255, 255), (255, 214, 51), (12, 10, 22), (200, 24, 32)


def font(size):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_axes([900])
    return f


def cover(film, picture, out):
    settings = film.settings["cover"]
    im = grade(Image.open(picture).convert("RGB"), pick(film, film.shots[settings["shot"]]))
    k = im.width / 1080  # all sizes below are for a picture 1080 wide
    y = 275 * k
    for row in settings["title"]:
        im, y = write_row(im, row, y, k)
    if "tag" in settings:
        f, d = font(round(58 * k)), ImageDraw.Draw(im)
        x, w = 72 * k, f.getlength(settings["tag"])
        d.rounded_rectangle((x, y, x + w + 56 * k, y + 92 * k), 26 * k, RED, INK, round(8 * k))
        d.text((x + 28 * k + w / 2, y + 46 * k), settings["tag"], WHITE, f, "mm")
    im.save(out)
    return out


def write_row(im, row, y, k):
    """One row as wide as the picture allows. Returns the picture and where the next row starts."""
    parts = [(p, YELLOW if i % 2 else WHITE) for i, p in enumerate(re.split(r"\*", row)) if p]
    text, edge = "".join(p for p, _ in parts), round(15 * k)
    size = next(s for s in range(round(400 * k), 8, -1) if font(s).getlength(text) <= 930 * k)
    f = font(size)
    x, middle = (im.width - f.getlength(text)) / 2, y + size * 0.5
    shadow = Image.new("L", im.size, 0)
    ImageDraw.Draw(shadow).text((x, middle + 12 * k), text, 190, f, "lm", stroke_width=edge, stroke_fill=190)
    im.paste((0, 0, 0), mask=shadow.filter(ImageFilter.GaussianBlur(14 * k)))
    d = ImageDraw.Draw(im)
    d.text((x, middle), text, INK, f, "lm", stroke_width=edge, stroke_fill=INK)
    for part, color in parts:
        d.text((x, middle), part, color, f, "lm")
        x += f.getlength(part)
    return im, y + size * 0.92 + 32 * k
