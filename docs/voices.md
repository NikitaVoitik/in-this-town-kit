# Voices

Who speaks with which voice in the Napoleon films, and with which settings. All of them come from the
[ElevenLabs voice library](https://elevenlabs.io/voice-library): search for the name, add it to your voices, and the id works with your key.
Voices from the library need a paid plan. Their owners can take them out again, so listen before you build a film on one.

## Who is who

| who | voice | model | how |
|---|---|---|---|
| the narrator, and the kid who tells the story | Adam - Dominant, Firm | v4 | 1.35 higher, like a record that runs too fast, then a little slower again. That makes a kid out of a grown man. |
| Napoleon | Paul K - French Ad & Trailer Voice | v3 | v3 plays the French accent better. Always ask for it in the mood. |
| Wellington | Victor - Eloquent Evil Villain | v4 | as it is |
| Kutuzov | Petr - Mature Russian-accented English | v4 | a little lower and older, freer (stability 0.35) |
| Tsar Alexander | Boris - Young male Slavic accent | v4 | a little faster, freer (stability 0.35) |
| Marshal Ney | Etienne - Crisp French News Anchor | v4 | a little faster |
| a French officer | Etienne again | v4 | lower, so nobody hears that it is Ney |

Copy what you need into the `film.toml` of your film:

```toml
[voices.narrator]
id = "eGSd0uV8dNQnZuEEX9lu"
pitch = 1.35
speed = 0.91

[voices.Napoleon]
id = "ecxPjiGTvAfpGEams6ec"
model = "eleven_v3"
similarity = 0.85

[voices.Wellington]
id = "ttNi9wVM8M97tsxE7PFZ"

[voices.Kutuzov]
id = "YmVg4ttFt2KSPXVlxpRw"
stability = 0.35
pitch = 0.95
speed = 1.16

[voices.Alexander]
id = "u5UJ3o5MZq3cWrXIXi37"
stability = 0.35
speed = 1.06

[voices.Ney]
id = "DnpvLA8hJmDqHD1WmhWl"
stability = 0.35
speed = 1.08

[voices.Officer]
id = "DnpvLA8hJmDqHD1WmhWl"
stability = 0.35
pitch = 0.9
speed = 1.27
```

For a calmer film that explains something, the narrator is better without the pitch: the same id with only `speed = 1.12`.

Leonidas, Caesar, Hannibal and Xerxes have no voice here yet. These have not been in a finished film, but fit:

| for | voice | id |
|---|---|---|
| a French marshal, charming | Jamie - French Accent & Charismatic | `K8nDX2f6wjv6bCh5UeZi` |
| a French marshal, cold | Antonin - Warm, Unsettling, Elegant | `bObiIpcSB2feMOHORpee` |
| a Russian officer or prince | Alexey's English With Russian Accent | `XaEUesE01wKIKaa0xI0h` |
| a strict old teacher | Bill - Wise, Mature, Balanced | `pqHfZKP75CvOlQylNhV4` |

## How a line is played

The mood goes into `say`, in brackets before the words. It is not spoken and not shown in the captions:

```toml
[[line]]
id = "nothing"
who = "Napoleon"
text = "There is nothing we can do."
say = "[grave, defeated but proud, slow, French accent] There is nothing we can do."
```

| who | moods that worked |
|---|---|
| narrator | `[seriously]`, `[dryly]`, `[excited]`, `[sadly]`, `[calmly]`, `[quietly]`. One before every sentence that changes the feeling. |
| the kid in the scene | `[worried]`, `[alarmed]`, `[nervous, impatient]`, `[sad, exhausted, cold]` |
| Napoleon | `[proud, commanding, French accent]`, `[calm, resigned, deadpan, French accent]`, `[cold, contemptuous, commanding, French accent]` |
| Wellington | `[dryly, smug]`, `[muffled, condescending]` |
| Kutuzov | `[old man, tired, sleepy, heavy Russian accent]`, `[old man, sly, slowly, heavy Russian accent]` |
| Alexander | `[furious, proud young emperor, Russian accent]`, `[gloating, loud, triumphant, young emperor, Russian accent]` |
| Ney | `[very dramatic, shouting an oath, French accent]` |

- **Three takes, then choose by ear.** `take = 2` and `take = 3` in a line. The same words come out very differently, most of all with v3.
- **Three dots are a pause:** `"Impossible... is not French."`
- **Numbers and names** go into `say` the way they sound: `text = "1805"`, `say = "Eighteen oh five"`.
- **Check that you hear words.** Without a key every line is a hum. Listen to the draft before you render the whole film.
