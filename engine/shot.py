"""Shot: one scene of a film, as a small script sees it.

A shot script (films/<film>/shots/<ID>.py) is run with `s`, the Shot, ready to use:

    nap = s.actor("Napoleon", (0, 0, 0))
    s.troops("French", 200, (0, 20, 0), files=20)
    s.mark(0, (3, -12, 6), (0, 0, 4), lens=40)          # camera at the start: eye, target
    s.mark(1, (2, -9, 5), (0, 0, 5), lens=40)           # ... and at the end

s.n      length in frames
s.spec   everything shots.json knows about this shot (set, words with their times, ...)
s.s      the Blender scene, s.cam the camera
s.z      height of the ground: s.z(x, y)
"""

import json

import bpy
from mathutils import Vector as V
from mathutils import noise

from library.armies import roster  # noqa: F401  every army makes itself known here
from library.armies.crowd import Crowd
from library.places import heights

from . import look
from .actors import Actors
from .anim import empty, fcurves, object_in
from .camera import Camera
from .effects import Effects
from .ground import Ground
from .light import Light
from .project import FPS, asset
from .things import Things
from .troops import Troops

# where a named collection comes from: the pack -> the file in assets/models
PACKS = {
    "kids": "cast",
    "commanders": "commanders",
    "napoleon": "napoleon",
    "wellington": "wellington",
    "props": "props",
    "army": "army",
    "fx": "fx",
}


class Shot(Camera, Light, Actors, Troops, Effects, Things, Ground):
    def __init__(self, film, shot_id):
        noise.seed_set(1)  # Blender starts with another seed every time; the camera shake should not
        self.film, self.id = film, shot_id
        self.spec = spec = film.shots[shot_id]
        self.n = spec["end"] - spec["start"]
        self.offset = spec["start"] / FPS
        self.cache, self.single, self.sync = {}, {}, {}
        self.cast, self.marks = [], []
        self.look = (spec["look"], spec.get("look_options", {})) if "look" in spec else None
        self.school = None
        self.afterwards = []
        self._open(spec["set"])
        if "off" in spec:
            # the start is cut off: the scene keeps its own frame numbers, only off+1 .. off+length is rendered
            off, length = spec["off"], self.n
            self.n = spec["scene"]
            self.offset -= off / FPS
            self.s.frame_start, self.s.frame_end = off + 1, off + length
        self.crowd = Crowd(self.s)
        self.z = heights.of(spec["set"])
        if spec["set"].startswith("05"):
            self.field()

    def _open(self, name):
        """Load the set and give it our camera and render settings."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        blank = bpy.context.scene
        with bpy.data.libraries.load(str(asset("models/sets.blend"))) as (_, dst):
            dst.scenes = [name]
        s = self.s = dst.scenes[0]
        bpy.context.window.scene = s
        bpy.data.scenes.remove(blank)
        s.frame_start, s.frame_end, s.frame_step = 1, self.n, 1
        s.frame_set(1)
        r = s.render
        r.fps, r.fps_base = FPS, 1
        r.engine = "BLENDER_EEVEE"
        r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, 100
        r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.quality = "JPEG", "RGB", 95
        r.use_compositing = r.use_sequencer = r.film_transparent = False
        r.filepath = "//frames/f_####"
        s.eevee.taa_render_samples = 16
        s.eevee.shadow_ray_count, s.eevee.shadow_step_count = 2, 6
        for c in bpy.data.collections:
            if "removable brush" in c.name:
                c.hide_render = True
        self.cam = object_in(self.id, bpy.data.cameras.new(self.id))
        self.cam.rotation_mode = "QUATERNION"
        self.cam.data.clip_start, self.cam.data.clip_end = 0.06, 3200
        s.camera = self.cam

    # ---- things from the library
    def append(self, pack, name, live=False):
        """A collection of a pack. live: an own copy that can be posed; otherwise one shared copy for `instance`."""
        if (pack, name) not in self.cache or live:
            with bpy.data.libraries.load(str(asset(f"models/{PACKS[pack]}.blend"))) as (src, dst):
                if name not in src.collections:
                    raise KeyError(f"No {name!r} in {PACKS[pack]}.blend. There is: {', '.join(src.collections)}")
                dst.collections = [name]
            col = dst.collections[0]
            col.hide_render = col.hide_viewport = False
            if live:
                self.s.collection.children.link(col)
                return col
            self.cache[pack, name] = col
        return self.cache[pack, name]

    def instance(self, col, pos=(0, 0, 0), yaw=0, parent=None):
        obj = empty(col.name, pos, yaw, parent)
        obj.instance_type = "COLLECTION"
        obj.instance_collection = col
        return obj

    def picture(self, name):
        """The path of a face or another picture: of this film, or of the library."""
        try:
            return self.film.file(f"pictures/{name}")
        except FileNotFoundError:
            return asset(f"textures/faces/{name}")

    def use_look(self, mood, **options):
        """The light and air of this shot (engine/moods.py), unless shots.toml already names one."""
        if "look" not in self.spec:
            self.look = (mood, options)

    def after_look(self, change):
        """Call change() once the look is on the scene, to move its sky or its lights."""
        self.afterwards.append(change)

    # ---- the end
    def finish(self):
        """Put the look over the scene and pack everything into one .blend that any computer can render."""
        if not self.marks:
            raise RuntimeError(f"{self.id} has no camera: call s.mark() or s.move()")
        self._cuts()
        if self.look:
            mood, options = self.look
            look.cine(self.s, mood, segs=self.segments, **{"blur": 0.25, **options})
        for change in self.afterwards:
            change()
        s = self.s
        s.frame_set(1)
        s["shot"], s["words"], s["what"] = self.id, self.spec["words"], self.spec.get("what", "")
        s["camera_keys"] = json.dumps(self.marks)
        bpy.context.preferences.filepaths.save_version = 0
        folder = self.film.out / "scenes"
        folder.mkdir(exist_ok=True, parents=True)
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(folder / f"{self.id}.blend"), compress=True)

    def _cuts(self):
        """Two camera marks on neighbouring frames are a cut: no movement between them, and the light is set for each side."""
        marks = self.marks
        cuts = [b[0] for a, b in zip(marks, marks[1:]) if b[0] - a[0] == 1]
        edges = [1, *cuts, None]
        self.segments = []
        for a, b in zip(edges, edges[1:]):
            m = next(q for q in marks if q[0] >= a)
            self.segments.append((a, b and b - 1, V(m[2]) - V(m[1])))
        if self.look:
            for block in (self.cam, self.cam.data):
                for curve in fcurves(block):
                    for p in curve.keyframe_points:
                        if round(p.co.x) + 1 in cuts:
                            p.interpolation = "CONSTANT"
