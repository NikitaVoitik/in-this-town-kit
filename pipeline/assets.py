"""The big files: models, textures, sounds, the voices of finished films. They are not in git.

assets.lock.json (in git) says which files belong to this version of the code, with their checksums. The files
are packed into a few .tar files and attached to a release of this repository; `town assets pull` gets what is missing."""

import hashlib
import json
import shutil
import subprocess
import tarfile
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

from engine.project import ASSETS, ROOT

LOCK = ROOT / "assets.lock.json"


def checksum(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while part := f.read(1 << 20):
            h.update(part)
    return h.hexdigest()


def lock():
    if not LOCK.exists():
        raise SystemExit("assets.lock.json is missing: this copy of the repository is not complete")
    return json.loads(LOCK.read_text())


def missing(deep=False):
    """{pack: [files that are not here, or not the right ones]}. deep: compare the contents, not only the size."""
    out = {}
    for name, pack in lock()["packs"].items():
        for file, info in pack["files"].items():
            path = ASSETS / file
            if not path.exists() or path.stat().st_size != info["size"] or (deep and checksum(path) != info["sha256"]):
                out.setdefault(name, []).append(file)
    return out


def _download(url, target):
    try:
        with urllib.request.urlopen(url) as r, target.open("wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)
    except urllib.error.URLError as e:
        raise SystemExit(f"Cannot download {url} ({e})") from None


def _releases():
    """Where the releases of this repository are: https://github.com/OWNER/NAME/releases/download"""
    done = subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT, capture_output=True, text=True)
    name = done.stdout.strip().removesuffix(".git").replace(":", "/").split("github.com/")
    if done.returncode or len(name) < 2:
        raise SystemExit(
            "This folder does not come from GitHub (git remote origin), so there is no place for a release"
        )
    return f"https://github.com/{name[1]}/releases/download"


def pull(source=None, only=None):
    """Get the packs with missing files, from the release or from a folder with the .tar files."""
    data, todo = lock(), missing()
    todo = {k: v for k, v in todo.items() if not only or k in only}
    if not todo:
        print("assets: everything is here")
        return
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, files in todo.items():
        pack = data["packs"][name]
        print(f"assets: {name}, {pack['size'] / 1e6:.0f} MB ({len(files)} files missing)", flush=True)
        with tempfile.TemporaryDirectory(dir=ASSETS) as tmp:
            tar = Path(source) / pack["file"] if source else Path(tmp) / pack["file"]
            if not source:
                _download(f"{data['url']}/{pack['file']}", tar)
            if checksum(tar) != pack["sha256"]:
                raise SystemExit(f"{tar.name} is damaged or belongs to another version")
            with tarfile.open(tar) as t:
                t.extractall(ASSETS, filter="data")
    left = missing()
    if left and not only:
        raise SystemExit(f"still missing: {left}")


def pack(out, release):
    """For the owner: write the .tar files and assets.lock.json from what is in assets/ now.

    models, textures and sounds are one pack; every film in assets/films is a pack of its own. assets/made stays here:
    ElevenLabs does not allow passing its sounds on."""
    data = {"url": f"{_releases()}/{release}", "packs": {}}
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    groups = {}
    for path in sorted(p for p in ASSETS.rglob("*") if p.is_file() and not p.name.startswith(".")):
        name = path.relative_to(ASSETS).as_posix()
        if name.startswith("made/"):
            continue
        groups.setdefault(
            f"film-{path.relative_to(ASSETS).parts[1]}" if name.startswith("films/") else "library", []
        ).append(name)
    for group, names in groups.items():
        tar = out / f"{group}-{release}.tar"
        with tarfile.open(tar, "w") as t:
            for name in names:
                info = t.gettarinfo(ASSETS / name, name)
                info.uid = info.gid = info.mtime = 0
                info.uname = info.gname = ""
                with (ASSETS / name).open("rb") as f:
                    t.addfile(info, f)
        files = {n: {"size": (ASSETS / n).stat().st_size, "sha256": checksum(ASSETS / n)} for n in names}
        data["packs"][group] = {"file": tar.name, "size": tar.stat().st_size, "sha256": checksum(tar), "files": files}
        print(f"{tar}: {len(names)} files, {tar.stat().st_size / 1e6:.0f} MB")
    LOCK.write_text(json.dumps(data, indent=1) + "\n")
    print(
        f"Now commit assets.lock.json and run:  gh release create {release} {' '.join(str(p) for p in sorted(out.glob(f'*-{release}.tar')))}"
    )
