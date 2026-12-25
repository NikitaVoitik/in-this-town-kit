# Write a shot

A shot is a Python file of 10 to 60 lines. It gets `s`, the shot, and puts things into the scene. This is a complete one:

```python
s.sun("afternoon", face="enemy", fill=1.7)

napoleon = s.actor("Napoleon", (0, 14, 0), 0.06)
s.gesture(napoleon, (0, 0, 0, 0), (0.3, -4, 0, 18), (1, 0, 0, 0))

s.troops("French", 200, (0, 34, 0), files=20)
s.move(((0.7, 5, 4), (0, 14, 4.6)), ((0.4, 6, 4.1), (0, 14, 4.65)), lens=46, dof=1.8)
```

`films/starter/shots` has four of them with comments. Start with a copy of one.

## Measures

- **Places** are `(x, y, z)` in studs: x to the right, y away from the camera, z up. Napoleon is 5.2 studs tall, a kid 6.4.
- **Turning** (`yaw`) is in radians. 0 looks at us, `pi` away from us, `pi / 2` to the right.
- **Time** is either a frame (`f`, from 1 to `s.n`, 24 a second) or a moment (`t`, 0 = start, 1 = end). Do not count on a
  certain `s.n`: it changes with the voice. For a thing that happens on a word, ask `s.spec["cues"]`, the words of this shot.

## What a shot can do

| | file | the most useful |
|---|---|---|
| camera | `engine/camera.py` | `mark` (where it is at a moment), `move` (from a to b), `shake` |
| light | `engine/light.py`, `engine/moods.py` | `sun`, `spot` (a soft lamp on a face), `use_look` (sky, haze and colours) |
| people | `engine/actors.py` | `actor`, `gesture` (head, arms), `pose_at` (kids: hands to a place), `mood` (faces), `stride`, `sit`, `hold` |
| soldiers | `engine/troops.py` | `troops` (a block), `one`, `advance`, `fling`, `collapse`, `pupils` |
| air | `engine/effects.py` | `dust`, `fog`, `rain`, `motes`, `blast`, `vanish` |
| things | `engine/things.py` | `prop`, `standard` (a flag), `paper`, `elephant` |
| ground | `engine/ground.py` | `grass`, `clear`, `patch`, `mudfield`, `ridge` |

More comes from the library: `from library.armies.herd import Herd` for a crowd in which everybody runs his own way,
`from library.effects.fire import fire`, `from library.armies.guns import battery`, and so on.
[docs/library.md](library.md) shows all of it. A `Herd` draws the men near the camera in detail and the others
simple, so set the camera before `herd.put()`.

**Lips** move by themselves: `s.actor("Napoleon", ...)` speaks every word that belongs to `who = "Napoleon"` in `script.toml`.

## The way to work

1. `town still myfilm S3` shows start, middle and end. `--at 0 0.2 0.4` or `--frames 1 12 13` shows other moments, `--open` opens the page.
2. First the camera and where people stand, then movement, then light and dust.
3. Look for: feet in the ground, heads cut off, things that touch a face, empty space around an army, everybody in one line.
4. `town draft myfilm S3` when it is time to see it move. A still never shows a jump.

If the script has a mistake you get the last lines of the message; all of it is in `films/myfilm/out/logs`.
To look around in the scene, open `films/myfilm/out/scenes/S3.blend` in Blender. Changes you make there are lost
with the next build, so write down the numbers and put them into the script.

## Bigger places

When several shots share a place or a formation, put it into a module of the film and import it:
`films/spartans/stage/` is one mountain road with a wall, a camp and a sea, used by sixty shots.
