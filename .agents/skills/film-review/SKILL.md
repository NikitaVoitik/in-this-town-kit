---
name: film-review
description: Find and fix what looks or sounds wrong in a film. Use after building shots, before showing a draft, or when the user says that something in a video looks off.
---

# Film review

Every shot gets a verdict from pictures you have opened. A build without errors says nothing about how it looks.

## 1. Look

- **Shots:** `uv run town still NAME SHOT --at 0 0.25 0.5 0.75 1 --width 480`
- **Film:** `uv run town draft NAME`, then `uv run town check NAME`. It prints pictures that pop and makes `check_cuts.jpg` (the last and first
  picture of every cut) and `check_film.jpg`.
- **Movement:** a still never shows a jump. Look at least at three pictures a second of every shot in which somebody moves:

```sh
ffmpeg -ss START -t LENGTH -i films/NAME/out/NAME_draft.mp4 -vf "fps=3,scale=240:-1,tile=6x3" -frames:v 1 look.jpg
```

## 2. Judge

Write one line for each shot: `S3 PASS` or `S3 FAIL: Max stands in the ground, from frame 12`. Look for:

- **Bodies:** feet in the ground or above it, people inside each other or inside a wall, everybody moving in step who should not.
- **Picture:** a head cut off, a face behind a hat, a weapon or the captions, the person who speaks not to be found at first sight,
  empty ground where an army should be.
- **Cuts:** two people have changed sides, a different time of day, somebody has vanished or is suddenly far away.
- **Story:** the picture shows something else than the line says at that moment.
- **Sound:** a word cut off, an effect before or after what makes it, music that ends in the middle.

## 3. Fix

Fix the shot script, build that shot again and look again. When several shots share the mistake, fix the place or the function they share.
Change only what failed.

Done when every shot has a PASS from pictures made after its last change. If a shot fails three times, stop, show the user the picture and say
what you have tried.

## Report

The failures you found and fixed, one line each, then what you are not sure about. A mistake you saw and left is in the report too.
