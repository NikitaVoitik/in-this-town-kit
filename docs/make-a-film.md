# Make a film

The order that works: first the words, then the voices, then rough shots, then everything else. The length of every shot comes
from the voice, so there is no point in polishing pictures before the script is right.

(Write `uv run town ...`, or run `source .venv/bin/activate` once and then only `town ...`.)

## 1. Start

```sh
town new myfilm
```

makes `films/myfilm`, a copy of the starter film:

| file | what it is |
|---|---|
| `film.toml` | title, colours, who speaks with which voice, caption colours |
| `script.toml` | what is said, line by line |
| `shots.toml` | the list of shots: when each one starts, where it plays, what happens |
| `shots/S1.py` ... | one small script per shot: who stands where, what moves, where the camera is |
| `sound.py` | effects and music |
| `words.json` | made by `town voices`: the time of every word |

## 2. The script

One `[[line]]` for every sentence or two. `gap` is the silence after it. Then

```sh
town voices myfilm
```

Without a key you get hums of the right length, which is enough to build the whole film. For real voices put your
[ElevenLabs](https://elevenlabs.io) key in a file `.env` in the main folder (it never goes into git):

```
ELEVENLABS_API_KEY=...
```

and the ids of the voices you like into `film.toml`: [voices.md](voices.md) has the ones of the Napoleon films.
A line is only spoken again when its text or its voice changes, so running `town voices` often costs nothing. `take = 2` in a line gives you another try with the same words. To use your own
recording, put it into `films/myfilm/voice/` and write `audio = "me.wav"` in the line.

Clips from films and songs you do not own can get a video blocked. Check it with a private YouTube upload before you publish.

## 3. The shots

In `shots.toml` every shot says when it starts, tied to a word:

```toml
[[shot]]
id = "S3"
at = "how - 0.15"          # 0.15 seconds before the line `how`
what = "Napoleon, close. He asks."
```

`"all:them"` is a word in a line, `"all."` the end of a line; `engine/timeline.py` has all the ways. `town plan myfilm` shows what
comes out, and tells you when something does not fit. A shot of one to three seconds is normal; change the picture whenever the
sentence brings something new.

Then write `shots/S3.py` ([docs/write-a-shot.md](write-a-shot.md)) and look at it:

```sh
town still myfilm S3
```

## 4. The first version

```sh
town draft myfilm
```

Watch it with sound before you improve anything. Then change shots one by one; `town draft` only makes the changed ones again.
`town check myfilm` puts the last and the first picture of every cut next to each other: people should not jump from one side
to the other, and the light should stay the same.

## 5. Sound

`sound.py` puts effects on the timeline, tied to shots and frames, and a song under it that gets quieter when somebody talks.
`town mix myfilm` makes only the sound, in a few seconds.

- `town sounds` lists what there is. Some are marked "not made yet": they are only a sentence until ElevenLabs has made them with your
  key. `town sounds myfilm --fill` makes the ones your film uses. Until then they are silent, and `town mix` tells you which.
- `town sounds myfilm --make "a heavy door falls shut" --name door` makes a new one, `films/myfilm/sounds/door.mp3`. Your own recordings
  go into the same folder.

## 6. The end

```sh
town final myfilm
town cover myfilm
```

The cover is one frame with a title on it; `[cover]` in `film.toml` says which frame and what it reads.

Captions come from the words by themselves. If a line breaks in a bad place, write it into `breaks` in `film.toml`:
`breaks = ["If he loses | even one exam, | he's gone forever!"]`. `caption_y = 0.4` in a shot moves its captions away from
something the viewer should see.
