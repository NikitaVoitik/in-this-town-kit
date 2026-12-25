# New people, things and places

One stud is one unit in Blender. People look to -Y and stand on z = 0. Napoleon is 5.2 studs tall, everybody else is measured
against him in `library/people/scale.py`.

There are three kinds of models here:

| | made by | to change it |
|---|---|---|
| soldiers, horses, Greeks, Persians, generals, most small things | code that runs in every shot | change the code, nothing else |
| the kids, Napoleon, Wellington, the commanders | code that writes a file in `assets/models` | change the code, then `town model kids` (or `napoleon`, `wellington`, `commanders`) |
| the places (`sets.blend`), `props.blend`, `fx.blend`, `army.blend`, `kids_crowd.blend` | finished Blender files | open the file in Blender, change it, save it |

After changing a file in `assets/`, make a new version of the assets so that others get it too: [how it works](how-it-works.md#a-new-version-of-the-assets).

## A thing

The quickest way is code in the shot: `engine/mesh.py` has boxes, balls, tubes and panels with a colour each.

```python
from engine.mesh import Mesh

g = Mesh()
g.box((0, 0, 1), (2, 1, 2), "#8a5228", 0.05)  # middle, size, colour, rounding
g.ball((0, 0, 2.6), (0.6, 0.6, 0.6), "#ffc93c")
box = g.finish("Box")
box.location = (3, 12, 0)
```

For a model you made or bought: open `assets/models/props.blend`, append it, put it into a collection of its own with a good name, save.
`s.prop("My lamp", (3, 12, 0))` puts it on the set. Write into `CREDITS.md` where it comes from.

## A kid

1. `library/people/kids/palette.py`: a line in `LOOK` (skin, eyes, brows) and one in `FACES` (names of the faces, the first is the default).
2. `assets/textures/faces/Tom_happy.png` and so on: one picture of 1024 x 1024 for every face, on a transparent background.
   The existing ones show where eyes and mouth have to be.
3. `library/people/kids/hairstyles.py`: hair colours in `DYES` and a method `tom` with the haircut, made of `self.lock(...)`.
4. `library/people/kids/wardrobe.py`: colours in `COLORS` and a method `tom` with the clothes.
5. `library/people/__init__.py`: the name in the list of the kids.
6. `town model kids`, then `s.actor("Tom", ...)`.

## A commander or a king

`library/people/greeks/kings.py` is the best example: `leonidas()` takes the rig of Wellington, takes his clothes off, paints the body and hangs
new pieces on the bones. No file has to be written. The faces are two pictures, `NAME_faces.png` with all expressions side by side and
`NAME_mouths.png` with eight mouth shapes for each expression; `library/people/faces.py` says in which order. With them the lips
follow the voice by themselves.

## An army

`enlist("Zulu", build)` in `library/armies/soldiers.py`. `build(army, hero, phase, mode, standard, slope)` returns the mesh of one man at one moment
(`phase` 0 to 1) of a movement (`mode`). `hero` asks for the detailed version. The shortest way is a French soldier in other clothes:
`films/spartans/stage/marengo.py` makes the white Austrians in a few lines. Import your module in `library/armies/roster.py`, and
`s.troops`, `s.one` and `Herd` know the new name.

## A place

- **A finished file:** make a new scene in `assets/models/sets.blend`, called for example `12 Harbour`, with a world and a sun, and use
  `set = "12 Harbour"`. If the ground is not flat, add its height function to `library/places/heights.py`; otherwise people sink in.
- **Code:** a module that empties a loaded set and builds the land from a height function. `films/spartans/stage/road.py` is a big example,
  `library/nature/fields.py` a smaller one. Better for places that many shots see from different sides.

## A face, a picture

Pictures that only one film needs go into `films/myfilm/pictures/`, or into `assets/films/myfilm/pictures/` when they are too big for git.
`s.picture("name.png")` looks there first and then in the faces of the library.
