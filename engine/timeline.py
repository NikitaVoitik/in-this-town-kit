"""When does which shot start? shots.toml + words.json -> the list of shots, with frames and words. Plain Python.

words.json is made by `town voices`: every word with its time and the id of its script line ("at").
A shot in shots.toml says when it starts, tied to the voice, so that it moves along when a voice changes:

    at = "town"                 when the line `town` starts
    at = "town."                when it ends (mind the dot)
    at = "leo:with - 0.10"      0.10 seconds before the word "with" in the line `leo`
    at = "leo:with. + 28f"      28 frames after that word has ended
    at = "marengo:I#2"          the second "I" of the line; #-1 is the last one
    at = 0                      seconds from the start of the film

A shot ends where the next one begins, the last one at `end` (same way of writing) or after its last word.
"""

import re
import tomllib

FPS = 24
NAME = re.compile(r"(?P<line>[A-Za-z_]\w*)(?::(?P<word>[\w'’-]+)(?:#(?P<nth>-?\d+))?)?(?P<end>\.(?!\d))?")
STEP = re.compile(r"([+-])\s*(\d+(?:\.\d+)?|\.\d+)(f?)")


def plain(word):
    return word.strip(".,!?:;…\"'")


class Clock:
    """Turns "leo:with - 0.10" into seconds."""

    def __init__(self, words):
        self.lines = {}
        for w in words:
            self.lines.setdefault(w["at"], []).append(w)
        # where a line itself starts and ends (a breath before the first word, room after the last one)
        self.span = {
            k: (q[0].get("line_start", q[0]["start"]), q[-1].get("line_end", q[-1]["end"]))
            for k, q in self.lines.items()
        }

    def __call__(self, text):
        if isinstance(text, (int, float)):
            return float(text)
        text = text.strip()
        m = NAME.match(text)
        if not m:
            raise ValueError(f"cannot read the time {text!r}")
        if m["line"] not in self.lines:
            raise ValueError(f"{text!r}: there is no script line {m['line']!r}")
        side = 1 if m["end"] else 0
        if m["word"]:
            hits = [w for w in self.lines[m["line"]] if plain(w["word"]) == m["word"]]
            nth = int(m["nth"] or 1)
            if not hits or abs(nth) > len(hits):
                raise ValueError(f"{text!r}: the line says {' '.join(w['word'] for w in self.lines[m['line']])!r}")
            t = hits[nth - 1 if nth > 0 else nth][("start", "end")[side]]
        else:
            t = self.span[m["line"]][side]
        rest = text[m.end() :].strip()
        while rest:
            s = STEP.match(rest)
            if not s:
                raise ValueError(f"cannot read {rest!r} in the time {text!r}")
            amount = float(s[2]) / (FPS if s[3] else 1)
            t += amount if s[1] == "+" else -amount
            rest = rest[s.end() :].strip()
        return t


def plan(shots, words, end=None):
    """shots: the [[shot]] tables of shots.toml. Returns them with start, end (frames) and cues (their words)."""
    clock = Clock(words)
    cut = [dict(s) for s in shots if not s.get("extra")]
    extra = [dict(s) for s in shots if s.get("extra")]
    if len({s["id"] for s in shots}) < len(shots):
        raise ValueError("two shots have the same id")
    for s in cut:
        s["start"] = round(clock(s["at"]) * FPS)
    last = (
        round(clock(end) * FPS) if end is not None else round((max((w["end"] for w in words), default=2) + 0.8) * FPS)
    )
    for s, nxt in zip(cut, [*(q["start"] for q in cut[1:]), last]):
        s["end"] = nxt
        if s["end"] - s["start"] < 2:
            raise ValueError(
                f"shot {s['id']} is {s['end'] - s['start']} frames long: look at its `at` and that of the next shot"
            )
        s["cues"] = [
            {k: w[k] for k in ("word", "start", "end", "speaker", "at") if k in w}
            for w in words
            if s["start"] <= round((w["start"] + w["end"]) * FPS / 2) < s["end"]
        ]
    for s in extra:  # scenes that are not in the film by themselves: halves of a blend, a cover, a test
        s["start"], s["end"], s["cues"] = 0, s["length"], []
    for s in (*cut, *extra):
        s["words"] = " ".join(w["word"] for w in s["cues"])
    return cut + extra


def load(film):
    table = tomllib.loads((film.folder / "shots.toml").read_text())
    shots = [{"set": table.get("set"), **s} for s in table["shot"]]
    return plan(shots, film.words, table.get("end"))
