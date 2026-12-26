---
name: new-film
description: Make an "In this town..." story video from an idea to the finished file. Use when the user wants a new film, a new part of a series, or gives you a story to turn into a video.
---

# New film

Take a story to a finished vertical video. The user decides twice: on the script and on the draft.

`docs/make-a-film.md` explains the files, `docs/write-a-shot.md` the shot scripts, `docs/library.md` lists every person, army, place, look
and effect. Read all three before step 3.

## Guardrails

- **Voices cost money.** With an ElevenLabs key in `.env`, every new or changed line is paid for. Say how many characters the script has
  before the first `town voices`, and settle the text first.
- **Finals are slow.** Run `town final` once, after the user has approved the draft.
- Clips from films, songs and the Roblox catalogue stay out, even if the user has the file. Offer a line spoken by one of the voices.

## Steps

1. **Check the machine:** `uv run town doctor`. Pass on what it says is missing and stop until it prints `ready`.
2. **Script:** `uv run town new NAME`, then use the `film-script` skill. Stop here until the user says yes to the script.
3. **Voices:** copy who speaks from `docs/voices.md` into `film.toml`, then `uv run town voices NAME` and
   `uv run town plan NAME`. Without a key everybody hums and the timing still works, so go on.
4. **Shot list:** write `shots.toml` for the whole film before any shot script. A new picture every 1 to 3 seconds, each with a `what` that
   somebody could draw from. Every person, army and place in it exists in `docs/library.md`; for one that does not, use `add-to-library`.
5. **Shots:** write one script, run `uv run town still NAME SHOT`, open the page it prints, fix, go on to the next. Start from the nearest
   thing in `films/gallery/shots` or `films/starter/shots`. A shot is done when its three pictures show what its `what` says.
6. **Sound:** effects in `sound.py`, tied to shots and frames. `uv run town mix NAME` names the sounds that are still silent.
7. **Draft:** `uv run town draft NAME`, then the `film-review` skill until every shot passes. Show the user the video and stop.
8. **Final:** `uv run town final NAME` and `uv run town cover NAME`.

After a change, run the same command again: only what has changed is made again.

## Handoff

The path of the video and the cover, its length, what is a hum or a silent sound instead of the real thing, and a reminder to check it with
a private upload if it has music.
