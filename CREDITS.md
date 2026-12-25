# Where things come from

Everything here was made for these films, with these exceptions. Keep this list up to date when you add something.

| what | from | licence | what it asks for |
|---|---|---|---|
| `assets/source/BlockyCharacter.fbx`, and the bodies of the people and detailed soldiers built on it | [Roblox creator-docs](https://github.com/Roblox/creator-docs) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | name Roblox when you pass the models on |
| the reader for the first Napoleon model (`library/people/classic.py`) | after the avatar importer of Town Story Engine, Copyright (c) 2026 Town Story Engine contributors | MIT | keep this line |
| the background in one picture of `spartans` (`alps_back.png`) | Jacques-Louis David, Napoleon Crossing the Alps, 1801 | public domain | nothing |
| Montserrat (`engine/fonts`) | [The Montserrat Project Authors](https://github.com/JulietaUla/Montserrat) | [SIL Open Font License](engine/fonts/OFL.txt) | keep the licence file with the font |
| orchestra samples inside some sounds | [VS Chamber Orchestra 2 CE](https://github.com/sgossner/VSCO-2-CE), Versilian Studios | CC0 | nothing |
| crowd voices inside some sounds | [StarNinjas, Crowd Shouting/Speaking Ambience](https://opengameart.org/content/crowd-shoutingspeaking-ambience) | CC0 | nothing |
| cannon, elephant, gasps, cheers, pencil, mud, paper, fire inside some sounds | Freesound [415293](https://freesound.org/s/415293/), [527845](https://freesound.org/s/527845/), [635110](https://freesound.org/s/635110/), [736924](https://freesound.org/s/736924/), [761665](https://freesound.org/s/761665/), [191339](https://freesound.org/s/191339/), [489975](https://freesound.org/s/489975/), [536935](https://freesound.org/s/536935/) | CC0 | nothing |
| horses inside some sounds | Freesound [149024](https://freesound.org/s/149024/), [165532](https://freesound.org/s/165532/), [269571](https://freesound.org/s/269571/), [564626](https://freesound.org/s/564626/), [583261](https://freesound.org/s/583261/) | CC0 | nothing |

There is nothing from the Roblox catalogue in here (no hats, faces or meshes by other creators), and it should stay that way.

## Made with ElevenLabs

- **Sound effects.** Its [terms](https://elevenlabs.io/sound-effects-terms) allow such sounds in your videos, but not passing them on as
  files. So `library/sounds.toml` has the sentences they were made from, and `town sounds myfilm --fill` makes them with your key.
- **The song of `spartans`.** The [music terms](https://elevenlabs.io/music-terms) have a similar rule. The film works without it; put any
  song you may use into the film's folder as `song.mp3` and set the sections in `sound.py` to its drops.
- **The spoken lines of `spartans`** come with its download, as part of that film. Use your own voices in your own films.

## What is missing on purpose

In the published `spartans` film some lines are clips from old films and recordings, the ones everybody knows from videos. They
belong to others, so here somebody hums them. `script.toml` marks these lines with "a hum".
