"""Looking over the work: is everything rendered, does a picture pop, do the cuts fit, are the names in the script right?"""

from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

from .finish import frames
from .scenes import fresh


def missing(film, kind):
    """Shots of the film that have no pictures yet, or old ones."""
    out = {}
    for s in film.cut:
        lost = sum(not p.exists() for p in frames(film, s, kind))
        if lost:
            out[s["id"]] = f"{lost} of {s['end'] - s['start']} pictures are missing"
        elif not all(fresh(film, film.shots[k]) for k in s.get("made_from", [s["id"]])):
            out[s["id"]] = "something it is made from has changed"
    return out


def _pops(job):
    name, paths = job
    small = [np.asarray(Image.open(p).convert("RGB").resize((90, 160), Image.BOX), "f") for p in paths if p.exists()]
    block = lambda a: a.reshape(16, 10, 9, 10, 3).mean((1, 3, 4))
    out = []
    for i in range(1, len(small) - 1):
        before, after, both = (
            block(np.abs(a - b))
            for a, b in ((small[i], small[i - 1]), (small[i], small[i + 1]), (small[i + 1], small[i - 1]))
        )
        jump = (np.minimum(before, after) - 1.6 * both).max()
        if jump > 14:
            out.append((i + 1, round(float(jump))))
    return name, out


def pops(film, kind):
    """Single pictures that do not belong: far from both neighbours, while those two look alike."""
    with Pool() as pool:
        return {k: v for k, v in pool.imap(_pops, [(s["id"], frames(film, s, kind)) for s in film.cut]) if v}


def sheet(paths, out, width=240, columns=6, labels=None):
    """A contact sheet of pictures."""
    height = width * 16 // 9
    page = Image.new("RGB", (columns * (width + 4), -(-len(paths) // columns) * (height + 4)))
    for i, path in enumerate(paths):
        im = Image.open(path).convert("RGB").resize((width, height))
        label = labels[i] if labels else f"{path.parent.name} : {int(path.stem[2:])}"
        ImageDraw.Draw(im).text((5, 4), label, fill="white", stroke_width=2, stroke_fill="black")
        page.paste(im, (i % columns * (width + 4), i // columns * (height + 4)))
    out.parent.mkdir(parents=True, exist_ok=True)
    page.save(out, quality=88)
    return out


def cuts(film, kind, out):
    """Every cut as a pair: the last picture of a shot, and the first one of the next."""
    paths, labels = [], []
    for a, b in zip(film.cut, film.cut[1:]):
        paths += [frames(film, a, kind)[-1], frames(film, b, kind)[0]]
        labels += [f"{a['id']} ends", f"{b['id']} starts"]
    return sheet(paths, out, 150, 12, labels)


def overview(film, kind, out):
    """The whole film on one page: the middle of every shot."""
    paths = [q[len(q) // 2] for q in (frames(film, s, kind) for s in film.cut)]
    return sheet(paths, out, 200, 10, [s["id"] for s in film.cut])
