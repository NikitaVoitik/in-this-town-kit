# How it is put together

```
script.toml ──voices──> voice.wav + words.json ─┐
                                                ├─ timeline ─> every shot with its frames and words
shots.toml ─────────────────────────────────────┘                       │
shots/S1.py ──build (Blender)──> out/scenes/S1.blend ──render──> out/draft/S1/f_0001.jpg ...
sound.py ───mix──> out/sound.wav ───────────────────────────────────────┤
                                          grading + captions + sound ───┴──> out/myfilm_draft.mp4
```

## Rules

1. **Lower layers do not know the upper ones.** `engine` and `library` never import from `films`. `pipeline` starts Blender but
   does not import `bpy`. Inside: `engine/mesh.py`, `anim.py`, `nodes.py`, `colour.py` are the bottom, `library` builds on them,
   `engine/shot.py` brings it all together for a shot.
2. **Times come from words.** No shot has a fixed start or length. Change a line, and everything after it moves along.
3. **A scene is complete.** The .blend that a shot is built into has every texture packed, so any computer can render it.
4. **Nothing is made twice.** Every build writes down which files it used (`out/scenes/S1.json`), and is done again only if one of
   them, or the shot itself, has changed. Pictures are kept with the key of the scene they were made from.
5. **The same input gives the same scene.** Chance always has a fixed seed.
6. **Big files are not in git.** `assets.lock.json` lists every one with its checksum; they are attached to a release on GitHub.
   `assets/made/` is the exception: what ElevenLabs made with your key stays on your computer.

## Where to change what

| I want | look at |
|---|---|
| other captions | `[captions]` in `film.toml`, `pipeline/captions.py` |
| other colours of the picture | `grade` in `film.toml`, `pipeline/grade.py`; for sky and light `engine/moods.py` |
| something every shot should be able to do | a method in the fitting file of `engine/` |
| a new army | `library/armies/soldiers.py`, `enlist()`; example at the end of `library/people/greeks/men.py` |
| two scenes that melt into each other | `made_from = ["A", "B"]` in `shots.toml`, and `films/myfilm/blends/ID.py`: it gets both folders of pictures and writes the mixed ones (`pipeline/make.py`) |
| another place for the big files | `TOWN_ASSETS=/path` in the environment |

## A new version of the assets

After you have changed something in `assets/`: `town assets pack --release assets-2` writes the packs into `dist/` and updates
`assets.lock.json`. Commit the lock file and run the `gh release create ...` line that it prints. Older versions of the code keep
using their own release.

## Checks

```sh
uvx ruff check && uvx ruff format --check
town still gallery --at 0.6     # every part of the library once, on one page
```

After a change in `engine/` or `library/` look at the gallery page: it shows at once whether something else broke.
