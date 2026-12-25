---
name: add-to-library
description: Build a new person, army, thing, place or effect. Use when a film needs something that docs/library.md does not have, or the user asks for a new character or model.
---

# Add to the library

`docs/models.md` has the steps for each kind: a kid, a commander, an army, a thing, a place. Read its section first.

## 1. Look for the nearest one

Search `library/` and `films/spartans/stage/`. Most new things are an old one in other clothes: a commander starts from `leonidas()` in
`library/people/greeks/kings.py`, an army from the Austrians in `films/spartans/stage/marengo.py`.

## 2. Decide where it lives

- One film needs it: `films/NAME/stage/`.
- Several films could use it: `library/`.
- It is a skill of every shot, like a new camera movement: a method in `engine/`. This is rare.

## 3. Build it from code

- One stud is one unit, people look to -Y and stand on z = 0. Napoleon is 5.2 studs tall, a kid 6.4. Measure against them.
- Give it a silhouette you recognise in black at 100 pixels, then colours, then details. A phone screen shows no more.
- Two versions if there will be many: a detailed one near the camera and a simple one for the crowd.
- Own shapes only. Models, hats and faces from the Roblox catalogue belong to their makers. Anything else from outside needs a licence that
  allows passing it on, and a line in `CREDITS.md`.

## 4. Prove it

1. Add a shot to `films/gallery` that shows it next to Napoleon.
2. `uv run town still gallery SHOT --at 0 0.5 1 --width 480`. Look at it from the front and from the side, standing and moving.
3. If you touched something that others use: `uv run town still gallery --at 0.6`, and look at the whole page.
4. Add it to the table in `docs/library.md`.

Done when the pictures pass the list in `film-review` and the example in the gallery is the shortest way to use it.

Files in `assets/` are not in git. If you changed one, tell the user that others only get it with a new version of the assets
(`docs/how-it-works.md`).
