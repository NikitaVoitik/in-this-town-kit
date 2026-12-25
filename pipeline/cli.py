"""The `town` command. `town --help` lists what it can do, docs/make-a-film.md shows it in the order you need it."""

import argparse
import os
import shutil
import subprocess
import sys

from engine.project import ROOT, film
from engine.timeline import FPS

STARTER = "starter"


def films():
    return sorted(p.parent.name for p in (ROOT / "films").glob("*/film.toml"))


def pick(the_film, names, extras=False):
    """The shots with these ids; Q05-Q12 means all from one to the other; no names: the whole film."""
    if not names:
        return the_film.cut
    order, out = list(the_film.shots), []
    for name in names:
        a, _, b = name.partition("-")
        for q in (a, b or a):
            if q not in the_film.shots:
                raise SystemExit(f"There is no shot {q!r} in {the_film.name}. There is: {' '.join(order)}")
        out += [the_film.shots[k] for k in order[order.index(a) : order.index(b or a) + 1]]
    return out


# ---------------------------------------------------------------- the commands
def doctor(args):
    """Is everything here that is needed?"""
    from . import assets, blender, elevenlabs, render

    ok = True

    def line(good, what, note=""):
        nonlocal ok
        ok &= good is not False
        print(f"  {'ok ' if good else '-- ' if good is None else 'NO '} {what}{': ' + note if note else ''}")

    try:
        v = blender.version(blender.local())
        line(bool(v and v >= (5, 2)), "Blender", ".".join(map(str, v)) if v else "does not start")
    except SystemExit as e:
        line(False, "Blender", str(e))
    line(bool(shutil.which("ffmpeg")), "ffmpeg", "" if shutil.which("ffmpeg") else "install it (brew install ffmpeg)")
    lost = assets.missing()
    names = {k: f"{len(v)} files missing, run `town assets pull`" for k, v in lost.items()}
    line(not lost, "assets", ", ".join(f"{k} {v}" for k, v in names.items()))
    line(True if elevenlabs.key() else None, "ElevenLabs key", "" if elevenlabs.key() else "none, voices are mumbled")
    for name in render.targets():
        answer = render.target(name).check()
        line("Blender" in answer, f"render on {name}", answer)
    print("ready" if ok else "not ready yet")
    return 0 if ok else 1


def assets_(args):
    from . import assets

    if args.what == "pull":
        assets.pull(args.source)
    elif args.what == "check":
        lost = assets.missing(deep=True)
        print("\n".join(f"{k}: {' '.join(v)}" for k, v in lost.items()) or "assets: everything is here and right")
        return bool(lost)
    else:
        if not args.release:
            raise SystemExit("Give the new version a name: town assets pack --release assets-2")
        assets.pack(ROOT / "dist", args.release)


def model(args):
    """Build people from their code in library/people, after you have changed it. Writes assets/models/<name>.blend."""
    from . import blender

    script = ROOT / "library/people/packs.py"
    done = subprocess.run(
        [*blender.local(), "-b", "--factory-startup", "-P", str(script), "--", args.name],
        capture_output=True,
        text=True,
    )
    made = [x for x in done.stdout.splitlines() if x.startswith("MODEL ")]
    if not made:
        raise SystemExit("\n".join((done.stdout + done.stderr).strip().splitlines()[-15:]))
    print(made[0].removeprefix("MODEL "))


def new(args):
    """Start a film: a copy of the starter film with your name on it."""
    if not args.film.isidentifier():
        raise SystemExit("The name of a film is one word with letters, numbers and _ (it is also a folder of code)")
    folder = ROOT / "films" / args.film
    if folder.exists():
        raise SystemExit(f"films/{args.film} is there already")
    shutil.copytree(ROOT / "films" / STARTER, folder, ignore=shutil.ignore_patterns("out", "voice", "__pycache__"))
    toml = folder / "film.toml"
    toml.write_text(toml.read_text().replace(film(STARTER).settings["title"], args.film))
    print(f"films/{args.film} is ready. Write script.toml, then: town voices {args.film}")


def voices(args):
    record(film(args.film))
    plan(argparse.Namespace(film=args.film, words=False))


def record(f):
    from . import voices

    voices.make(f)
    for name in ("words", "clock", "shots"):  # read again what depends on the voice
        f.__dict__.pop(name, None)


def spoken(name):
    """The film, with its voice track (which is not in git)."""
    f = film(name)
    if not f.has("voice.wav") and (f.folder / "script.toml").exists():
        record(f)
    return f


def plan(args):
    """The shots with their times: checks shots.toml too."""
    f = film(args.film)
    try:
        shots = list(f.shots.values())
    except (ValueError, KeyError) as e:
        raise SystemExit(f"films/{f.name}/shots.toml: {e}") from None
    if args.words:
        for w in f.words:
            print(f"{w['start']:8.2f}  {w['at']:14} {w['word']}")
        return
    wide = max(len(s["id"]) for s in shots)
    for s in shots:
        length = s["end"] - s["start"]
        when = "extra scene" if s.get("extra") else f"{s['start'] / FPS:7.2f} s"
        print(f"{s['id']:{wide}} {when:>11} {length:4} frames  {s['words'] or '-'}")
    print(f"{len(f.cut)} shots, {f.cut[-1]['end'] / FPS:.1f} s")


def _where(args):
    from . import render

    return render.target(args.on, args.jobs, args.cpu)


def _open(path):
    if args_open and sys.stdout.isatty() and (sys.platform == "darwin" or shutil.which("xdg-open")):
        subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(path)], check=False)


args_open = False


def still(args):
    """Build shots and show single pictures of them on one page. The way to work on a shot."""
    from . import check, make

    f = spoken(args.film)
    shots = pick(f, args.shots)
    frames = {}
    for s in shots:  # the same moments of shots with different lengths
        first, n = s.get("off", 0) + 1, s["end"] - s["start"]
        frames[s["id"]] = sorted(set(args.frames or [first + round(t * (n - 1)) for t in args.at]))
    folders = make.make(f, shots, "still", _where(args), frames, args.force)
    pages = [folders[s["id"]] / f"f_{k:04d}.jpg" for s in shots for k in frames[s["id"]]]
    name = "_".join(args.shots) if len(args.shots) in (1, 2, 3) else f"{len(shots)}_shots"
    page = check.sheet(pages, f.out / f"still_{name}.jpg", args.width, args.columns)
    print(page)
    _open(page)


def video(args):
    """Render shots and put them together with captions and sound."""
    from . import finish, make, sound

    f, kind = spoken(args.film), args.command
    shots = pick(f, args.shots)
    if any(s.get("extra") for s in shots):
        raise SystemExit("Extra scenes are not in the film, look at them with `town still`")
    for a, b in zip(shots, shots[1:]):
        if a["end"] != b["start"]:
            raise SystemExit(f"{a['id']} and {b['id']} are not next to each other in the film")
    make.make(f, shots, kind, _where(args), force=args.force)
    path = sound.make(f)
    part = "" if len(shots) == len(f.cut) else f"_{shots[0]['id']}" + (f"-{shots[-1]['id']}" if len(shots) > 1 else "")
    out = finish.finish(f, shots, kind, f.out / f"{f.name}_{kind}{part}.mp4", path, not args.clean)
    _open(out)


def cover(args):
    """One frame of the film with a big title on it: [cover] in film.toml, see pipeline/cover.py."""
    from . import cover, make

    f = spoken(args.film)
    if "cover" not in f.settings:
        raise SystemExit(f"films/{f.name}/film.toml has no [cover]: pipeline/cover.py shows what to write")
    shot, frame = f.shots[f.settings["cover"]["shot"]], f.settings["cover"].get("frame", 1)
    folder = make.make(f, [shot], "cover", _where(args), {shot["id"]: [frame]}, args.force)[shot["id"]]
    path = cover.cover(f, folder / f"f_{frame:04d}.jpg", f.out / f"{f.name}_cover.png")
    print(path)
    _open(path)


def check_(args):
    """What is missing or old, which pictures pop, and two pages to look over: every cut, and the whole film."""
    from . import check

    f = film(args.film)
    lost = check.missing(f, args.kind)
    for k, v in lost.items():
        print(f"  {k}: {v}")
    if any("missing" in v for v in lost.values()):
        raise SystemExit(f"render first: town {args.kind} {f.name}")
    for k, v in check.pops(f, args.kind).items():
        print(f"  {k}: a picture that does not fit between its neighbours at frame {', '.join(str(q[0]) for q in v)}")
    print(check.cuts(f, args.kind, f.out / "check_cuts.jpg"))
    print(check.overview(f, args.kind, f.out / "check_film.jpg"))


def sounds(args):
    """List the sounds, or make new ones with ElevenLabs."""
    from . import elevenlabs, sound

    if args.make or args.fill:
        if not args.film:
            raise SystemExit('For which film? town sounds FILM --make "a heavy door falls shut" --name door')
        if not elevenlabs.key():
            raise SystemExit("This needs an ElevenLabs key in .env")
    if args.fill:
        sound.fill(film(args.film))
        return
    if args.make:
        folder = film(args.film).folder / "sounds"
        folder.mkdir(exist_ok=True)
        (folder / f"{args.name}.mp3").write_bytes(elevenlabs.effect(args.make, args.seconds))
        print(folder / f"{args.name}.mp3")
        return
    names = sound.available(film(args.film or STARTER))
    names += [f"{n} (not made yet)" for n in sound.RECIPES if n not in names]
    print("\n".join(n for n in sorted(names) if args.search in n))


def mix(args):
    from . import sound

    sound.make(spoken(args.film))


# ---------------------------------------------------------------- reading the command line
def parser():
    p = argparse.ArgumentParser(
        prog="town", description="Vertical 3D videos with Blender, from script to finished video."
    )
    sub = p.add_subparsers(dest="command", required=True, metavar="COMMAND")

    def add(name, run, help, with_film=True):
        q = sub.add_parser(name, help=help, description=run.__doc__ or help)
        q.set_defaults(run=run)
        if with_film:
            q.add_argument("film", choices=films(), metavar="FILM", help=f"one of: {', '.join(films())}")
        return q

    def rendering(q):
        q.add_argument("--on", metavar="NAME", help="render on another computer of targets.toml")
        q.add_argument("--jobs", type=int, help="shots at the same time")
        q.add_argument("--cpu", action="store_true", help="no graphics card: small pictures, slowly")
        q.add_argument("--force", action="store_true", help="build the scenes again even if nothing has changed")
        q.add_argument("--open", action="store_true", help="show the result")

    add("doctor", doctor, "is everything installed?", False)
    q = add("assets", assets_, "get the models, textures and sounds", False)
    q.add_argument(
        "what", choices=["pull", "check", "pack"], help="get what is missing; compare all; make a new version"
    )
    q.add_argument("--from", dest="source", metavar="FOLDER", help="pull: a folder with the .tar files, no download")
    q.add_argument("--release", help="pack: name of the new version, for example assets-2")
    q = add("new", new, "start a film", False)
    q.add_argument("film", metavar="NAME")
    add("voices", voices, "script.toml -> voice.wav and the time of every word")
    q = add("plan", plan, "list the shots with their times")
    q.add_argument("--words", action="store_true", help="list the words instead")
    q = add("still", still, "single pictures of shots, on one page")
    q.add_argument("shots", nargs="*", metavar="SHOT", help="ids, or Q05-Q12; nothing = all")
    q.add_argument("--at", type=float, nargs="+", default=[0, 0.5, 1], help="moments of the shot, 0 = start, 1 = end")
    q.add_argument("--frames", type=int, nargs="+", help="frame numbers instead")
    q.add_argument("--width", type=int, default=360)
    q.add_argument("--columns", type=int, default=6)
    rendering(q)
    for kind, text in (("draft", "a quick video, 720 x 1280"), ("final", "the finished video, 1080 x 1920")):
        q = add(kind, video, text)
        q.add_argument("shots", nargs="*", metavar="SHOT", help="only this part of the film")
        q.add_argument("--clean", action="store_true", help="no captions")
        rendering(q)
    rendering(add("cover", cover, "the cover picture, with a title"))
    q = add("check", check_, "look for mistakes in a rendered film")
    q.add_argument("kind", nargs="?", choices=["draft", "final"], default="draft")
    add("mix", mix, "only the sound -> out/sound.wav")
    q = add("model", model, "build people again after you have changed their code", False)
    q.add_argument("name", choices=["napoleon", "wellington", "commanders", "kids"])
    q = add("sounds", sounds, "list the sounds, or make one", False)
    q.add_argument("film", nargs="?", choices=films(), metavar="FILM")
    q.add_argument("--search", default="")
    q.add_argument("--make", metavar="TEXT", help="describe a new sound")
    q.add_argument("--fill", action="store_true", help="make those of library/sounds.toml that the film uses")
    q.add_argument("--name", default="new")
    q.add_argument("--seconds", type=float, default=2.0)
    return p


def main():
    global args_open
    args = parser().parse_args()
    args_open = getattr(args, "open", False)
    if getattr(args, "film", None) in films():
        os.environ["TOWN_FILM"] = args.film
    try:
        sys.exit(args.run(args) or 0)
    except KeyboardInterrupt:
        sys.exit("stopped")


if __name__ == "__main__":
    main()
