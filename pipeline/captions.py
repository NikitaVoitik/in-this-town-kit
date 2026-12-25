"""Captions, word by word: two short rows, the spoken word lights up. Settings are in [captions] of film.toml."""

from functools import cached_property, lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from engine.project import FONT, FPS
from engine.timeline import plain

# a row does not end on one of these if it can be helped
WEAK = set(
    "the a an to of his he she it and or in on at as was were is what for by from that then so its my your just one".split()
)
WHITE, INK = (255, 255, 255), (12, 10, 22)


def rgb(color):
    return tuple(int(color.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))


def split(words, breaks):
    """Phrases of a shot: as film.toml says, otherwise clauses at punctuation, then even chunks."""
    text = " ".join(w["word"] for w in words)
    if text in breaks:
        out, i = [], 0
        for part in breaks[text]:
            out.append(words[i : i + len(part.split())])
            i += len(part.split())
        return out
    clauses, now = [], []
    for w in words:
        now.append(w)
        if w["word"][-1] in ".,?!:…":
            clauses.append(now)
            now = []
    if now:
        clauses.append(now)
    return [chunk for clause in clauses for chunk in _even(clause)]


def _even(clause):
    """The cheapest way to cut a clause into rows of about 10 to 17 letters, five words at most."""
    n = len(clause)
    best = [(0, None)] + [(1e9, None)] * n
    for j in range(1, n + 1):
        for i in range(max(0, j - 5), j):
            letters = sum(len(w["word"]) + 1 for w in clause[i:j]) - 1
            cost = best[i][0] + 6 + max(0, letters - 17) ** 2 * 3 + max(0, 10 - letters) ** 2 * 0.35
            if j < n:
                cost += 9 if clause[j - 1]["word"].lower() in WEAK else 0
                cost += 40 * max(0, 0.12 - (clause[j]["start"] - clause[j - 1]["end"]))  # not in the middle of a breath
            if cost < best[j][0]:
                best[j] = (cost, i)
    cuts, k = [], n
    while k:
        cuts.append((best[k][1], k))
        k = best[k][1]
    return [clause[i:j] for i, j in reversed(cuts)]


@lru_cache(8)
def _font(px):
    f = ImageFont.truetype(str(FONT), px)
    f.set_variation_by_axes([900])
    return f


class Captions:
    def __init__(self, film):
        self.cut = film.cut
        c = film.settings.get("captions", {})
        self.on = c.get("on", True)
        self.hot = rgb(c.get("color", "#ffd633"))
        self.speakers = {k: rgb(v) for k, v in c.get("speakers", {}).items()}
        self.height = c.get("height", 0.745)
        self.swap = c.get("swap", {})
        self.breaks = {}
        for line in c.get("breaks", []):
            parts = [p.strip() for p in line.split("|")]
            self.breaks[" ".join(parts)] = parts

    @cached_property
    def lines(self):
        """(from, to, words, height on the picture) of every phrase."""
        out = []
        for shot in self.cut:
            words = [{**w, "word": self.swap.get(f"{w['at']}:{plain(w['word'])}", w["word"])} for w in shot["cues"]]
            phrases = split(words, self.breaks)
            until = shot["start"] / FPS + shot["caption_until"] / FPS if "caption_until" in shot else 1e9
            for i, p in enumerate(phrases):
                last = p[-1]["end"]
                stop = (
                    phrases[i + 1][0]["start"] - 0.05
                    if i + 1 < len(phrases)
                    else min(last + 0.4, max(shot["end"] / FPS, last))
                )
                out.append((p[0]["start"] - 0.05, min(stop, until), p, shot.get("caption_y", self.height)))
        return [
            (a, min(b, nxt[0]), p, y) for (a, b, p, y), nxt in zip(out, [*out[1:], (1e9,)])
        ]  # the next one always wins

    def draw(self, im, t):
        hit = next((q for q in self.lines if q[0] <= t < q[1]), None)
        if not hit or not self.on:
            return im
        width, height = im.size
        k = width / 720
        start, _, words, middle = hit
        pop = 1 + 0.10 * max(0, 1 - (t - start) / 0.10)
        font = _font(round(56 * k * pop))
        space, n = 15 * k, len(words)
        sizes = [font.getlength(w["word"].upper()) for w in words]
        span = lambda i, j: sum(sizes[i:j]) + space * (j - i - 1)
        cuts = [0, n]
        if span(0, n) > 600 * k and n > 1:  # two even rows, never one word under a long row
            cuts = [0, min(range(1, n), key=lambda i: max(span(0, i), span(i, n))), n]
        spoken = max((i for i, w in enumerate(words) if w["start"] - 0.03 <= t), default=0)
        row_height = 64 * k * pop
        y = height * middle - row_height * (len(cuts) - 2) / 2
        items = []
        for a, b in zip(cuts, cuts[1:]):
            x = (width - span(a, b)) / 2
            for i in range(a, b):
                items.append((x, y, i, words[i]["word"].upper()))
                x += sizes[i] + space
            y += row_height
        stroke = round(6.5 * k)
        shade = Image.new("L", im.size, 0)
        pen = ImageDraw.Draw(shade)
        for x, y, _, word in items:
            pen.text((x, y + 5 * k), word, font=font, anchor="lm", fill=150, stroke_width=stroke, stroke_fill=150)
        im.paste((0, 0, 0), mask=shade.filter(ImageFilter.GaussianBlur(6 * k)))
        pen = ImageDraw.Draw(im)
        hot = self.speakers.get(words[0].get("speaker"), self.hot)
        for x, y, i, word in items:
            pen.text(
                (x, y),
                word,
                font=font,
                anchor="lm",
                fill=hot if i == spoken else WHITE,
                stroke_width=stroke,
                stroke_fill=INK,
            )
        return im
