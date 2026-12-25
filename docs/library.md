# What is in the library

Everything on these pages is built by `films/gallery`, one short script each: look there for how to use a thing.
`town still gallery riders` makes one picture again.

## People

![people, kings, soldiers and cannons](pictures/people.jpg)

| who | how | faces |
|---|---|---|
| `Hero`, `Max`, `Leo`, `Zoe`, `Kai`, `Finn`, `Ivy` | `s.actor("Max", (0, 14, 0), mood="happy")`; any pose with `s.pose_at` | four each, `library/people/kids/palette.py` |
| `Napoleon` | `s.actor`; hand in his waistcoat, lips follow his lines | neutral, smug; angry, shout and weary with `s.faces` |
| `Wellington` | `s.actor`; lips follow his lines | neutral, arrogant, smirk |
| `Caesar`, `Hannibal`, `Samurai`, `Viking` | `s.actor`; move head and arms with `s.gesture` | two each |
| Kutuzov, Alexander | `from library.people.generals import kutuzov` | five or six each, `library/people/faces.py` |
| Leonidas, Xerxes, a golden throne | `from library.people.greeks.kings import leonidas` | four or five each |

Hundreds of school children: `s.pupils(200, (0, 6, 0), 20, "cheer")`. They can idle, cheer, film, gasp, point and write.

## Armies

| name | what they can do |
|---|---|
| `Roman`, `French`, `Math`, `Physics`, `Chemistry`, `Biology` | march, charge, stand |
| `History` | the same, and write an exam |
| `Guard` | Napoleon's Old Guard: also level and aim |
| `Cuirassier` | riders: walk, gallop, stand |
| `Spartan`, `Immortal`, `Turtle`, `Truce` | see `library/people/greeks/formations.py` |

- A block that marches: `s.troops("French", 900, (0, 34, 0), files=14, groups=3)`
- One man: `s.one("French", (2, 10, 0), yaw=0.2)`
- Everybody his own way: `Herd` in `library/armies/herd.py`
- Cannons, crews, muskets, horses, elephants: `library/armies/guns.py`, `gunners.py`, `volley.py`, `cavalry.py`, and `s.elephant`

A thousand men cost nearly nothing. What costs time is men close to the camera, smoke and many lamps.

## Weather, fire and effects

![crowds, school, fire, snow, fields, mud](pictures/effects.jpg)

| | |
|---|---|
| dust, mist, rain, flying embers, papers in the wind | `s.dust`, `s.fog`, `s.rain`, `s.motes`, `s.gale` |
| something hits the ground | `s.blast` (with little smoke), `s.burst` |
| somebody has lost and dissolves | `s.vanish` |
| fire, smoke, people who fall from the sky | `library/effects/fire.py`, `smoke.py`, `comets.py` |
| snow | `library/nature/snow.py` |
| a summer landscape with a road | `library/nature/fields.py` |
| grass, mud, trees | `s.grass`, `s.mudfield`, `library/nature/trees.py` |

Ready effects from `fx.blend`: `s.fx("Sparks", (0, 10, 0))`. There is Charge trail, Dawn, Golden departure, Impact, Mud splash, Muzzle,
Roof fire, Salvo, Sparks, Waterloo clay.

## Light

`look` in `shots.toml`, or `s.use_look("gold")` in the script: sky, sun, haze and colours in one word.

| | |
|---|---|
| day | gold, austerlitz, borodino, sea_noon, sea_gold |
| evening and night | borodino_eve, sea_sunset, night, sea_night |
| battle and storm | powder, storm, mud, embers |
| winter | blizzard, whiteout, frost, snowdusk, snowcamp, bleak, wintergold |

They are tables of numbers in `engine/moods.py`; add your own there. A shot can change single numbers with `look_options`.

## Places

![the places](pictures/places.jpg)

`set` in `shots.toml`, for one shot or for the whole film. From left to right:

| | | |
|---|---|---|
| `01 Founders Square` | `02 School approach` | `03 Exam hall` |
| `04 Classroom • day` | `04 Classroom • nightfall` | `05 Spectators and the mountain pass` |
| `06 Pratzen Heights` | `07 History examination` | `08 Moscow • red walls` |
| `09 The encirclement` | `10 Waterloo • drying` | `10 Waterloo • soaked` |
| `10 Waterloo • sunset` | `11 Homework` | |

`05` is the best one to start with: a wide green field with mountains behind it, flat between y = -40 and y = 180. `s.z(x, y)` is the height of
the ground. The narrow road by the sea is not a finished file, it is code: `films/spartans/stage/road.py`.

## Things

![small things, riders, an elephant, a wall of shields](pictures/things.jpg)

`s.paper`, `s.plane`, `s.teaset`, `s.gladius`, `s.standard` (a flag of any army), `white_flag`. From `props.blend` with `s.prop("18 Phone", ...)`:
02 Fallen helm, 03 Imperial litter, 07 Pass crossing, 11 Caisson, 11 Gun crew, 11 Grande batterie, 11 Ballistics, 12 Alarm,
12 History exam, 12 Pencil, 12 Stack, 18 A paper, 18 Phone, and the elephants 07 Jade, 07 Saffron, 07 Citadel (`s.elephant("Jade", path)`).

## Sounds

`town sounds` lists them. Seventy come with the download; the other 68 are sentences in `library/sounds.toml` that ElevenLabs turns into
sounds with your own key: `town sounds myfilm --fill` ([why](../CREDITS.md)).
