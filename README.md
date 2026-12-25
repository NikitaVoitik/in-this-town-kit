# In This Town kit

Make "In this town..." videos, the Roblox-style story shorts for TikTok, YouTube Shorts and Reels, with
[Blender](https://www.blender.org) and Python. You write a script and a few small shot files; one command turns them into a finished
vertical video with voices, moving lips, word-by-word captions, sound effects and music.

![Clips from a finished film: Spartans, cannons, Caesar, ships in a storm, Napoleon](docs/pictures/preview.webp)

- **Blocky people who act:** seven kids, Napoleon, Wellington, Caesar, Hannibal, Leonidas, Xerxes and others. Faces, gestures, lips that follow the voice.
- **Armies of thousands:** Spartans, Romans, Napoleon's Guard, school subjects in uniform; cannons, horses, elephants, ships.
- **Places and weather:** a town square, a school, an exam hall, a mountain pass, Moscow, Waterloo; rain, snow, mud, fire.
- **All of it is code,** so a film can be changed at any time: change a line in the script, and every shot after it moves along.

It is the kit behind a real three-minute film, which is in here as an example.

## Start

You need [Blender](https://www.blender.org/download/) 5.2 or newer, [ffmpeg](https://ffmpeg.org) and
[uv](https://docs.astral.sh/uv/) (on a Mac: `brew install ffmpeg uv`).

```sh
git clone https://github.com/NikitaVoitik/in-this-town-kit
cd in-this-town-kit
uv sync                        # Python packages
uv run town assets pull        # models, textures, sounds (about 140 MB)
uv run town doctor             # is everything here?
uv run town draft starter      # -> films/starter/out/starter_draft.mp4
```

That is a ten second film with four shots:

![four pictures of the starter film](docs/pictures/starter.jpg)

Everybody hums in it, because voices need a key from [ElevenLabs](https://elevenlabs.io) (or your own recordings). The rest works
without any account. To make your own film: [docs/make-a-film.md](docs/make-a-film.md).

## With an AI agent

Open the folder in Claude Code, Codex or a similar tool and tell it your story: *"Make a film: in this town, teachers are chosen in a boxing
match."* The skills in [.agents/skills](.agents/skills) show it how: `new-film` (the whole way), `film-script`, `film-review` and
`add-to-library`.

## What is where

| folder | what is in it |
|---|---|
| `engine/` | what every shot can do: camera, light, people, troops, smoke, lips, the film look. Knows nothing about any film. |
| `library/` | what you can put into a shot: people, armies, horses, cannons, fire, snow, fields, and the code that models the people |
| `pipeline/` | from script to video: voices, timing, building, rendering, captions, sound, checks. The `town` command. |
| `films/` | one folder per film. `starter` to copy from, `spartans` as a big example (90 shots, 3 minutes), `gallery` shows the library. |
| `assets/` | the big files. Not in git: `town assets pull` gets the version that belongs to your copy of the code. |
| `docs/` | how to make a film, a shot, a new person; how to render on another computer |

![people, kings, soldiers and cannons](docs/pictures/people.jpg)

## The commands

Write `uv run` in front of them.

| | |
|---|---|
| `town new myfilm` | start a film |
| `town voices myfilm` | record the script, find the time of every word |
| `town plan myfilm` | list the shots with their times |
| `town still myfilm S3` | a few pictures of a shot on one page: the way to work on it |
| `town draft myfilm` | a quick video. `town draft myfilm S2-S4` makes only a part. |
| `town final myfilm` | the finished video, 1080 x 1920 |
| `town cover myfilm` | the cover picture: one frame of the film with a big title |
| `town check myfilm` | missing pictures, pictures that pop, all cuts on one page |
| `town mix myfilm` | only the sound, in a few seconds |
| `town sounds` | list the sounds, or make a new one |
| `town model kids` | build people again after you have changed how they look |

Only what has changed is made again: change one shot, and `town draft` builds and renders that one shot.
Rendering happens on your computer, or on any other one you point it at: [docs/rendering.md](docs/rendering.md).

## Read on

[Make a film](docs/make-a-film.md) · [Write a shot](docs/write-a-shot.md) · [What is in the library](docs/library.md) ·
[New people, things and places](docs/models.md) · [Rendering](docs/rendering.md) · [How it is put together](docs/how-it-works.md) ·
[Where things come from](CREDITS.md)

## Licence

- **Code:** [MIT](LICENSE).
- **Models, textures and sounds** from the download: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with a link to this
  repository. The bodies are built on Roblox's own free template, so name Roblox too; [CREDITS.md](CREDITS.md) has the details.
- **The film `spartans`** (script, voices, its pictures) is here to learn from. Please make your own film instead of uploading this one.

In a video a line in the description is enough, for example: *Made with github.com/NikitaVoitik/in-this-town-kit*.

This project is not connected with Roblox.
