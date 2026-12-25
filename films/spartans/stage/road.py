"""The narrow road between mountain and sea: the place of this film.

narrows(s, time="day", parts=("land", "sea", "plants", "rocks"), ...)
        empties the loaded set and builds the place. Call it first; s.z is the height of the ground afterwards.
        time      day, evening, storm, night, five or seven: light, sky, haze, colour of the water. The sun stands still in the world, whatever the camera does.
        parts     leave out what the camera cannot see
        focus     (x, y) where the sea has its finest waves; left out: under the first camera mark if that is over water, else at the road
        clear     [(x0, x1, y0, y1), ...] no bush, tree or stone in these boxes. The road, the path, the ledge and Napoleon's rise are always clear
        fine      [(x0, x1, y0, y1, cell), ...] extra detail on the ground near a low camera
        look      changes to the mood: the keys of engine/moods.py, and sunway=(x, y, z), the direction of the light
        drop      how much lower the plain in the south lies than the road at the wall
sea(s, ...)       the water alone              land, rocks, plants      the parts alone
battery(s, n=10)  the guns on the ledge, all looking down at one place
standards(s)      the two banners of the exam, always at the same place behind the wall

Good to know: fine patches are for ground one can walk on, cliffs come from the big sheets. Two men 2.2 studs apart overlap (they are 4 wide),
so close to the camera use 4 or more. The table and the other things are in things.py, the ships in fleet.py."""

import math
import random
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau

import bmesh
import bpy
import numpy as np
from mathutils import Vector as V

from engine.anim import T, linear, object_in
from engine.colour import linear_rgb
from engine.mesh import Mesh, many, material, mesh_of
from engine.moods import MOODS
from engine.nodes import Net
from engine.project import asset
from films.spartans.stage import ground as G
from films.spartans.stage import things
from films.spartans.stage.common import geo_banner
from films.spartans.stage.ground import (
    CAMP,
    LEDGE,
    PATH,
    RISE,
    ROUTE,
    SEA,
    SNOWLINE,
    cells,
    coast,
    crag,
    fbm,
    gn,
    ground,
    height,
    step,
)
from library.armies import vehicles
from library.nature.snow import _snow_group

# ================================================================ light and weather
DAY = dict(
    way=(-0.36, 0.72, -0.70),
    sun=("#ffe2b2", 6.4),
    rim=("#ffe2b8", 1.4),
    rimshadow=False,
    fill=("#a9c6ff", 0.85),
    world=("#7fabf2", 0.55),
    sky=("#e6f0ee", "#b9def0", "#4d9fe8", "#1a59c4"),
    cloud=("#ffffff", "#a9c2e2"),
    cover=0.40,
    seed=8.0,
    glow=("#ffeec4", 0.5),
    air=("#b7d3e8", "#f2ead6"),
    far=2100,
    thick=0.56,
    low=170,
    near=260,
    air_power=0.84,
    ground=((1, 1, 1), "#4a3524", 0.0),
    exposure=0.0,
)
TIMES = {
    "day": DAY,
    "evening": dict(
        way=(-0.24, 0.93, -0.25),
        sun=("#ffcc9c", 6.9),
        rim=("#ffc08c", 2.2),
        rimshadow=False,
        fill=("#a0a8ff", 1.5),
        world=("#7a78d0", 0.62),
        sky=("#ffb858", "#f58a52", "#7f64ac", "#2a3a86"),
        cloud=("#ffb070", "#6e4a78"),
        cover=0.55,
        seed=9.0,
        glow=("#ffa650", 1.8),
        air=("#b99aa0", "#f6c496"),
        far=1000,
        thick=0.58,
        low=150,
        near=90,
        air_power=0.66,
        ground=((1, 1, 1), "#4a3524", 0.0),
        exposure=0.22,
    ),
    "storm": dict(
        way=(-0.50, 0.45, -0.72),
        sun=("#b4dcd2", 2.7),
        rim=("#c8ece2", 3.0),
        rimshadow=False,
        fill=("#86b8b2", 1.15),
        world=("#4a7880", 0.72),
        sky=("#6f8f7e", "#3f6460", "#1c3a40", "#0b1a22"),
        cloud=("#587a72", "#0a171c"),
        cover=0.86,
        seed=3.0,
        glow=("#c6f0dc", 0.25),
        air=("#3f5f60", "#6f9488"),
        far=520,
        thick=0.80,
        low=140,
        near=50,
        air_power=0.60,
        ground=((1, 1, 1), "#4a3524", 0.0),
        exposure=0.48,
    ),
    "night": dict(
        way=(-0.62, 0.42, -0.50),
        sun=("#9fbcff", 2.6),
        rim=("#b8d0ff", 2.0),
        rimshadow=False,
        fill=("#7c98f4", 0.95),
        world=("#3350b4", 0.58),
        sky=("#36539e", "#233f86", "#132258", "#070e30"),
        cloud=("#5a78c0", "#0f1a48"),
        cover=0.40,
        seed=4.0,
        glow=("#a8c4ff", 0.5),
        air=("#20376c", "#4666b0"),
        far=800,
        thick=0.62,
        low=160,
        near=70,
        air_power=0.60,
        ground=((1, 1, 1), "#241a1c", 0.0),
        exposure=0.52,
    ),
    "five": dict(
        way=(-1.0, 0.10, -0.03),
        sunway=(-0.70, 0.35, -0.60),
        sunk=True,
        sun=("#a9bfe4", 2.1),
        rim=("#ffb7b0", 1.9),
        rimshadow=False,
        fill=("#8ea6dc", 0.85),
        world=("#5f7ab8", 0.60),
        sky=("#ff9d98", "#c99cb8", "#6d86bc", "#2c4684"),
        cloud=("#e8a0a8", "#4a5a8c"),
        cover=0.46,
        seed=6.0,
        glow=("#ff9a94", 0.9),
        air=("#8496bc", "#e0a8b4"),
        far=700,
        thick=0.66,
        low=150,
        near=70,
        air_power=0.62,
        ground=((1, 1, 1), "#4a3524", 0.0),
        exposure=0.22,
    ),
    "seven": dict(
        way=(-1.0, 0.22, -0.20),
        sun=("#ffc47c", 8.4),
        rim=("#ffc890", 2.0),
        rimshadow=False,
        fill=("#a4b0ff", 1.05),
        world=("#7c92e4", 0.54),
        sky=("#ffd488", "#ffb878", "#8fa8dc", "#3a68bc"),
        cloud=("#ffdca4", "#a58cae"),
        cover=0.44,
        seed=6.0,
        glow=("#ffd078", 1.5),
        air=("#e0b896", "#ffd698"),
        far=1100,
        thick=0.62,
        low=170,
        near=90,
        air_power=0.74,
        ground=((1, 1, 1), "#4a3524", 0.0),
        exposure=0.18,
    ),
}
WATER = {
    "day": dict(deep="#0b5a86", mid="#1187a4", shallow="#46d6c4", glass="#3cc0b4", white="#f6fcff"),
    "evening": dict(deep="#1c3a6a", mid="#3c5a88", shallow="#8fa6a0", glass="#c08a70", white="#ffe6d0"),
    "storm": dict(deep="#08262b", mid="#124246", shallow="#2c6e66", glass="#2f7a6c", white="#d4ebe4"),
    "night": dict(deep="#071a44", mid="#0e3068", shallow="#2a62a0", glass="#2a5c98", white="#c8dcff"),
    "five": dict(deep="#24406c", mid="#4a6a94", shallow="#8fb0bc", glass="#a08ca8", white="#f0ecf4"),
    "seven": dict(deep="#1c5480", mid="#3c86a0", shallow="#8ed4bc", glass="#e0b080", white="#fff4e2"),
}


# still: the sun of this place does not follow the camera, only the soft edge light and the fill do
MOODS.update({"narrows_" + time: {**mood, "still": True} for time, mood in TIMES.items()})


def clean(s):
    """Only the sky and the camera stay."""
    for o in list(s.s.objects):
        if not o.name.startswith("Sky |") and o != s.cam:
            bpy.data.objects.remove(o)
    for c in list(bpy.data.collections):
        if not c.all_objects:
            bpy.data.collections.remove(c)
    bpy.data.orphans_purge(do_recursive=True)
    s.cache.clear()


def light_up(s, time="day", more=None):
    """Sky, sun and haze for one of the six times. An entry of this shot in looks.json wins."""
    sky = [o for o in s.s.objects if o.name.startswith("Sky |")]
    if not sky:
        with bpy.data.libraries.load(str(asset("models/sets.blend"))) as (src, dst):
            dst.objects = [next(n for n in src.objects if n.startswith("Sky | day"))]
        sky = [dst.objects[0]]
        s.s.collection.objects.link(sky[0])
    sky[0].scale = (3.4,) * 3
    sky[0].location = (0, 0, 0)
    s.cam.data.clip_end = 9000
    s.cam.data.clip_start = 0.08
    s.time = time
    s.use_look("narrows_" + time, blur=0.2, **(more or {}))
    c = TIMES[time]
    w = s.s.world.node_tree
    N = Net(w)
    bg = w.nodes["Background"]
    x = N.n("SeparateXYZ")
    w.links.new(N.n("TexCoord").outputs["Generated"], x.inputs[0])
    z = x.outputs[2]  # what the water mirrors where it does not see the scene
    col = N.mix(N.step(z, 0.0, 0.5), linear_rgb(c["sky"][1]), linear_rgb(c["sky"][3]))
    col = N.mix(N.step(z, -0.3, 0.0), linear_rgb(c["world"][0]), col)
    w.links.new(col, bg.inputs[0])


# ================================================================ the rock and the ground
def socket(nt, name):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = name
    return a


def stone_mat(loose=False):
    """Everything the land is made of: limestone where it is steep, painted ground where it is flat, snow high up."""
    name = "Narrows stones" if loose else "Narrows land"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N = Net(nt)
    b = nt.nodes["Principled BSDF"]
    geo = N.n("NewGeometry")
    p = geo.outputs["Position"]
    q = N.n("SeparateXYZ")
    nt.links.new(p, q.inputs[0])
    nz = N.n("SeparateXYZ")
    nt.links.new(geo.outputs["Normal"], nz.inputs[0])
    up = nz.outputs[2]
    z = q.outputs[2]
    tone = socket(nt, "Tone").outputs["Color"]
    cav = socket(nt, "cav").outputs["Fac"]
    cold = socket(nt, "snow").outputs["Fac"]
    big, mid, fine = N.noise(p, 0.030, 4, 0.55, 0.3), N.noise(p, 0.22, 5, 0.6, 0.2), N.noise(p, 1.5, 5, 0.62)
    # layers: the height, bent a little by noise
    bent = N.m("ADD", z, N.m("ADD", N.m("MULTIPLY", big, 26.0), N.m("MULTIPLY", mid, 5.0)))
    lay = N.n("CombineXYZ")
    N.put(lay.inputs[2], bent)
    l1, l2 = N.noise(lay.outputs[0], 0.11, 4, 0.62), N.noise(lay.outputs[0], 0.62, 3, 0.6)
    rock = N.mix(N.step(l1, 0.36, 0.62), linear_rgb("#b09d7c"), linear_rgb("#dccba6"))
    rock = N.mix(N.m("MULTIPLY", N.step(l1, 0.56, 0.66), 0.55), rock, linear_rgb("#c89458"))
    rock = N.mix(N.m("MULTIPLY", N.step(l2, 0.56, 0.68), 0.42), rock, linear_rgb("#837464"))
    drip = N.noise(N.v("MULTIPLY", p, (0.42, 0.42, 0.035)), 1.0, 4, 0.6)
    rock = N.mix(N.m("MULTIPLY", N.step(drip, 0.52, 0.70), 0.50), rock, linear_rgb("#74727a"))
    rock = N.mix(N.m("MULTIPLY", N.step(big, 0.52, 0.66), 0.35), rock, linear_rgb("#a09a94"))
    v = N.n("TexVoronoi")
    v.feature = "DISTANCE_TO_EDGE"
    v.inputs["Scale"].default_value = 1.0
    w = N.n("TexNoise")
    nt.links.new(p, w.inputs["Vector"])
    w.inputs["Scale"].default_value = 0.35
    w.inputs["Detail"].default_value = 3
    nt.links.new(
        N.v("ADD", N.v("MULTIPLY", p, (0.20, 0.20, 0.36)), N.v("SCALE", w.outputs[1], scale=0.55)), v.inputs["Vector"]
    )
    far = N.n("CameraData").outputs["View Distance"]
    crack = N.m("MULTIPLY", N.step(v.outputs["Distance"], 0.045, 0.0), N.step(mid, 0.42, 0.56))
    crack = N.m("MULTIPLY", crack, N.step(far, 420.0, 140.0))
    rock = N.mix(N.m("MULTIPLY", crack, 0.62), rock, linear_rgb("#4d3c31"))
    rock = N.mix(N.m("MULTIPLY", cav, 0.80), rock, linear_rgb("#54433a"))
    rock = N.mix(1.0, rock, N.mix(N.step(fine, 0.3, 0.7), (0.80, 0.79, 0.79), (1.14, 1.12, 1.07)), "MULTIPLY")
    wet = N.step(N.m("ADD", z, N.m("MULTIPLY", mid, 3.0)), SEA + 4.6, SEA + 1.6)
    rock = N.mix(N.m("MULTIPLY", wet, 0.72), rock, linear_rgb("#4c4436"))
    # flat ground: painted by hand per vertex, gravel and dust from noise
    g1, g2 = N.noise(p, 0.8, 6, 0.64), N.noise(p, 0.10, 4, 0.55)
    soil = N.mix(1.0, tone, N.mix(N.step(g1, 0.32, 0.68), (0.62, 0.59, 0.56), (1.28, 1.24, 1.16)), "MULTIPLY")
    soil = N.mix(1.0, soil, N.mix(N.step(g2, 0.35, 0.65), (0.88, 0.90, 0.92), (1.10, 1.06, 0.98)), "MULTIPLY")
    pv = N.n("TexVoronoi")
    pv.inputs["Scale"].default_value = 1.35
    nt.links.new(p, pv.inputs["Vector"])
    peb = N.m("MULTIPLY", N.step(pv.outputs["Distance"], 0.26, 0.16), N.step(far, 130.0, 45.0))
    peb = N.m("MULTIPLY", peb, N.step(mid, 0.46, 0.58))
    soil = N.mix(N.m("MULTIPLY", peb, 0.5), soil, linear_rgb("#d8c8a8"))
    st = N.step(N.m("ADD", up, N.m("MULTIPLY", N.m("SUBTRACT", mid, 0.5), 0.34)), 0.86, 0.70)
    st = N.m("MAXIMUM", st, 0.88) if loose else st
    col = N.mix(st, soil, rock)
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.93
    b.inputs["Specular IOR Level"].default_value = 0.18
    hgt = N.m(
        "ADD",
        N.m("ADD", N.m("MULTIPLY", fine, 0.55), N.m("MULTIPLY", N.m("MULTIPLY", l2, st), 0.9)),
        N.m("SUBTRACT", N.m("MULTIPLY", peb, 0.25), N.m("MULTIPLY", N.m("MULTIPLY", crack, st), 0.9)),
    )
    bp = N.n("Bump")
    bp.inputs["Distance"].default_value = 0.55
    N.put(bp.inputs["Strength"], N.m("DIVIDE", 0.75, N.m("ADD", 1.0, N.m("DIVIDE", far, 160.0))))
    N.put(bp.inputs["Height"], hgt)
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    # snow lies where it can: high up and not on the steep
    sn = nt.nodes.new("ShaderNodeGroup")
    sn.node_tree = _snow_group()
    lies = N.step(N.m("ADD", up, N.m("MULTIPLY", N.m("SUBTRACT", mid, 0.5), 0.50)), 0.40, 0.60)
    k = N.m("MULTIPLY", lies, cold)
    k = N.m("MAXIMUM", k, N.step(N.m("SUBTRACT", N.m("MULTIPLY", cold, N.m("ADD", up, 0.6)), mid), 0.72, 0.86))
    # the top third is white in every shot, also on the steep faces: the same mountain by day and by night
    if not loose:
        cap = N.step(N.m("ADD", z, N.m("MULTIPLY", N.m("SUBTRACT", big, 0.5), 60.0)), 118.0, 136.0)
        k = N.m(
            "MAXIMUM",
            k,
            N.m("MULTIPLY", cap, N.step(N.m("ADD", up, N.m("MULTIPLY", N.m("SUBTRACT", mid, 0.5), 0.9)), 0.20, 0.38)),
        )
    nt.links.new(N.mix(cav, (1, 1, 1), (0.60, 0.67, 0.80)), sn.inputs["Tint"])
    mx = N.n("MixShader")
    N.put(mx.inputs[0], k)
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(sn.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def soak():
    """Rain: ground and stones turn dark and shine a little."""
    for n in ("Narrows land", "Narrows stones"):
        m = bpy.data.materials.get(n)
        if m and not m.get("wet"):
            m["wet"] = 1
            nt = m.node_tree
            b = nt.nodes["Principled BSDF"]
            N = Net(nt)
            up = N.n("SeparateXYZ")
            nt.links.new(N.n("NewGeometry").outputs["Normal"], up.inputs[0])
            wet = N.mix(N.step(up.outputs[2], 0.80, 0.95), (0.50, 0.53, 0.56), (0.23, 0.265, 0.31))
            nt.links.new(
                N.mix(1.0, b.inputs["Base Color"].links[0].from_socket, wet, "MULTIPLY"), b.inputs["Base Color"]
            )
            b.inputs["Roughness"].default_value = 0.45
            b.inputs["Specular IOR Level"].default_value = 0.5


C = lambda h: np.array(linear_rgb(h))
DUST, EARTH, STRAW, SCRUB, GRASS, SAND, TRACK = (
    C("#ccb084"),
    C("#9c7048"),
    C("#b2954f"),
    C("#626d30"),
    C("#788a34"),
    C("#e0c794"),
    C("#ecd8ac"),
)


def paint(x, y, z, near=False):
    """Colour of the flat ground: trodden dust on the road, straw and scrub off it, a pale path."""
    a, b, c, d = (
        fbm(x * 0.016, y * 0.016, 0, 4, 60),
        fbm(x * 0.06, y * 0.06, 0, 3, 61),
        fbm(x * 0.35, y * 0.35, 0, 2, 62),
        fbm(x * 0.005, y * 0.005, 0, 3, 63),
    )
    mix = lambda p, q, t: p + (q - p) * np.clip(t, 0, 1)[..., None]
    sh = coast(x, y)
    ay = np.abs(y)
    col = mix(
        np.broadcast_to(STRAW, x.shape + (3,)), np.broadcast_to(EARTH, x.shape + (3,)), step(0.02, 0.34, a + 0.5 * b)
    )
    col = mix(col, SCRUB, step(0.02, 0.30, -a + 0.6 * b + 0.4 * d) * 0.85)
    col = mix(col, GRASS, step(0.10, 0.40, b - a) * 0.6)
    col = mix(col, SCRUB, step(4, 60, z) * 0.55)  # greener on the hills
    way = np.abs(x + 2 + 3.0 * np.sin(y * 0.021))
    wide = 17 + 26 * step(84, 190, ay)
    road = step(wide + 9, wide - 7, way + 7 * b + 3 * c) * step(-1.5, -6, sh) * step(420, 170, ay)
    col = mix(col, DUST, road * (0.92 - 0.35 * step(100, 300, ay)))
    rut = np.exp(-(((np.abs(np.abs(x + 1 + 1.6 * np.sin(y * 0.045)) - 3.1) + 0.5 * b) / 0.8) ** 2)) * step(220, 90, ay)
    col = mix(col, EARTH, 0.30 * rut)
    col = mix(col, EARTH, 0.30 * step(0.10, 0.36, c + 0.5 * b) * road)
    ds = np.hypot(x - RISE[0], y - RISE[1])
    col = mix(col, GRASS, 0.75 * step(22, 12, ds + 5 * b))
    col = mix(col, SAND, step(-26 * step(150, 330, ay) - 1, -5 * step(150, 330, ay), sh + 5 * b) * step(120, 230, ay))
    high = step(45, 100, z) * (np.hypot(x + 120, y) < 170)
    col = mix(col, C("#a38e6c") * (1 + 0.5 * b)[..., None], high * 0.9)
    dp = G.line_dist(x, y, PATH)[0]
    dm = step(17, 7, dp + 4 * b)
    col = mix(
        col, SCRUB * 0.55, 0.85 * dm * step(108, 84, np.abs(x + 60) * 0 + np.where(y > 100, 0, 90 - (x + 100) * 0.5))
    )
    col = mix(col, TRACK, step(5.4, 3.6, dp + 1.2 * c))
    return col * (1 + 0.22 * b + 0.16 * c)[..., None]


def _grid(box=None):
    """Rows along the road, in every row the points lie closer where it is steep or where people look."""
    y = [0.0]
    while y[-1] < 3600:
        a = y[-1]
        y.append(a + (1.25 if a < 150 else 1.9 if a < 215 else min(120, 1.9 + 0.022 * (a - 215))))
    ys = np.array([-q for q in y[:0:-1]] + y)
    xs = [-300.0]
    while xs[-1] < 60:
        xs.append(xs[-1] + 0.9)
    l, r = [xs[0]], [xs[-1]]
    while l[-1] > -3600:
        l.append(l[-1] - min(110, 1.0 + 0.055 * (-300 - l[-1])))
    while r[-1] < 2100:
        r.append(r[-1] + min(90, 1.0 + 0.055 * (r[-1] - 60)))
    xs = np.array(l[:0:-1] + xs + r[1:])
    X, Y = np.meshgrid(xs, ys)
    Z = height(X, Y, False)
    cell = np.where(
        xs < -300,
        2.4 + 0.055 * (-300 - xs),
        np.where(xs < -104, 2.4, np.where(xs < 36, 1.05, 1.05 + 0.055 * (xs - 36))),
    )
    cell = np.maximum(cell[None], 1.05 * np.clip((np.abs(Y) - 200) * 0.02, 1, 40))
    dx = np.diff(xs)
    W = np.sqrt(1 + np.minimum(4.0, np.abs(np.diff(Z, axis=1) / dx)) ** 2) * dx / (0.5 * (cell[:, 1:] + cell[:, :-1]))
    W *= np.where(_under(0.5 * (X[:, 1:] + X[:, :-1]), Y[:, 1:], 9.0), 0.12, 1)
    W *= np.where(
        0.5 * (X[:, 1:] + X[:, :-1]) > np.interp(ys, G._yy, G._XE)[:, None] + 34 + 0.1 * np.abs(ys)[:, None], 0.02, 1
    )
    k = np.ones(9) / 9
    W = np.apply_along_axis(lambda q: np.convolve(np.pad(q, 4, mode="edge"), k, "valid"), 0, W)
    cum = np.concatenate([np.zeros((len(ys), 1)), np.cumsum(W, 1)], 1)
    n = int(np.percentile(cum[:, -1], 90))
    u = np.linspace(0, 1, n)
    PX = np.stack([np.interp(u * c[-1], c, xs) for c in cum])
    PY = np.broadcast_to(ys[:, None], PX.shape).copy()
    return PX, PY


def _sheet(PX, PY, rough=1.0):
    """Heights, the broken face of the rock (blocks, layers, cracks pushed in and out along the slope), and what to paint."""
    PZ = height(PX, PY)
    P = np.stack([PX, PY, PZ], -1)
    a, b = np.gradient(P, axis=1), np.gradient(P, axis=0)
    n = np.cross(a, b)
    n /= np.maximum(1e-9, np.linalg.norm(n, axis=-1))[..., None]
    st = (
        step(0.86, 0.66, n[..., 2])
        * (0.3 * step(1000, 600, np.hypot(PX + 60, PY)) + 0.7 * step(470, 250, np.hypot(PX + 60, PY)))
        * rough
    )
    cav = np.zeros(PX.shape)
    snow = step(SNOWLINE - 16, SNOWLINE + 14, PZ + 34 * fbm(PX * 0.022, PY * 0.022, 0, 4, 75))
    way = G.line_dist(PX, PY, ROUTE)[0] if (np.abs(PY) < 200).any() and (PX < -60).any() else np.full(PX.shape, 99.0)
    snow = np.maximum(
        snow,
        step(15, 7, way + 12 * fbm(PX * 0.05, PY * 0.05, 0, 3, 76) + 6 * fbm(PX * 0.2, PY * 0.2, 0, 2, 77))
        * step(122, 164, PZ + 24 * fbm(PX * 0.05, PY * 0.05, 0, 3, 78)),
    )
    st = st * (1 - 0.94 * step(9.5, 5.0, way) * step(110, 130, PZ)) * (1 - 0.55 * snow * step(0.45, 0.70, n[..., 2]))
    I = np.where(st > 0.01)
    if len(I[0]):
        x, y, z = (P[..., k][I] for k in range(3))
        s = st[I]
        push, deep = crag(x, y, z)
        ledge = (x > LEDGE[1] - 5) & (y > LEDGE[2] - 10) & (y < LEDGE[3] + 10)
        push = np.where(ledge, np.clip(push - 2.2, -6, 0.7), push) * (0.30 + 0.70 * step(1.0, 12.0, z))
        edge = coast(x, y) > -6
        push = np.where(edge, push * 0.55 + 0.3, push)
        P[I] += n[I] * (push * s)[:, None]
        cav[I] = np.clip(0.85 * deep + np.clip(-push * 0.07, 0, 0.35), 0, 1) * s
    cav = np.maximum(
        cav,
        step(4.4, 2.4, way + 2.4 * fbm(PX * 0.25, PY * 0.25, 0, 2, 79))
        * step(108, 122, PZ)
        * np.clip(0.55 + 1.1 * fbm(PX * 0.6, PY * 0.6, 0, 2, 80), 0, 1),
    )  # trodden by the men with the guns
    return P, paint(PX, PY, PZ), cav, snow


def _plate(name, P, tone, cav, snow, skip=None):
    r, c = P.shape[:2]
    i = np.arange(r * c).reshape(r, c)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    if skip is not None:
        q = q[~skip[:-1, :-1].ravel()]
    me = bpy.data.meshes.new(name)
    me.vertices.add(r * c)
    me.vertices.foreach_set("co", P.astype(np.float32).ravel())
    me.loops.add(len(q) * 4)
    me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel())
    me.polygons.add(len(q))
    me.polygons.foreach_set("loop_start", np.arange(0, len(q) * 4, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
    me.update(calc_edges=True)
    me.color_attributes.new("Tone", "FLOAT_COLOR", "POINT").data.foreach_set(
        "color", np.concatenate([tone, np.ones((r, c, 1))], -1).astype(np.float32).ravel()
    )
    for k, v in (("cav", cav), ("snow", snow)):
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", v.astype(np.float32).ravel())
    me.set_sharp_from_angle(angle=radians(42))
    me.materials.append(stone_mat())
    return object_in(name, me)


HEART = (
    -128.0,
    -4.0,
)  # the mountain is one sheet of rays from here, points at even steps along the slope: so every face gets its share


def _dome():
    L = G.FOOT[:-1]
    c = np.array(HEART)
    L = c + (L - c) * (1 + 11.0 / np.hypot(*(L - c).T))[:, None]
    L = np.vstack([L, L[:1]])
    a = np.unwrap(np.arctan2(L[:, 1] - c[1], L[:, 0] - c[0]))
    step_ = np.hypot(*np.diff(L, axis=0).T) / np.where(
        0.5 * (L[1:, 0] + L[:-1, 0]) < -205, 2.6, np.where(0.5 * (L[1:, 0] + L[:-1, 0]) > -40, 1.05, 1.25)
    )
    cum = np.concatenate([[0], np.cumsum(step_)])
    n = int(cum[-1])
    u = np.linspace(0, cum[-1], n + 1)
    th = np.interp(u, cum, a)
    rad = np.interp(u, cum, np.hypot(*(L - c).T))
    th[-1] = th[0] + (a[-1] - a[0])
    q = np.linspace(0, 1, 330)
    R_ = rad[:, None] * q[None]
    X, Y = c[0] + R_ * np.cos(th)[:, None], c[1] + R_ * np.sin(th)[:, None]
    Z = height(X, Y, False)
    dr = np.diff(R_, axis=1)
    W = np.sqrt(dr**2 + np.minimum(np.abs(np.diff(Z, axis=1)), 4.0 * dr) ** 2)
    k = np.hanning(33)[1:-1]
    k /= k.sum()
    m = len(k) // 2
    W = np.apply_along_axis(lambda w: np.convolve(np.concatenate([w[-m - 1 : -1], w, w[1 : m + 1]]), k, "valid"), 0, W)
    s_ = np.concatenate([np.zeros((len(W), 1)), np.cumsum(W, 1)], 1)
    N_ = int(np.percentile(s_[:, -1], 80) / 1.02)
    v = np.linspace(0, 1, N_)
    D = np.stack([np.interp(v * w[-1], w, r_) for w, r_ in zip(s_, R_)])
    D[:, 0] = 0.3
    return c[0] + D * np.cos(th)[:, None], c[1] + D * np.sin(th)[:, None]


def _under(x, y, d=0.0):
    """Inside the foot of the mountain, d studs further in."""
    c = np.array(HEART)
    L = G.FOOT
    L = c + (L - c) * (1 + (11.0 - d) / np.hypot(*(L - c).T))[:, None]
    near = (x > -262) & (x < -8) & (y > -166) & (y < 150)
    o = np.zeros(np.shape(x), bool)
    o[near] = G.inside(x[near], y[near], L)
    return o


def _lean(x, y, e=2.2):
    """How steep the land is over a few steps (rise per stud)."""
    return np.hypot(
        height(x + e, y, False) - height(x - e, y, False), height(x, y + e, False) - height(x, y - e, False)
    ) / (2 * e)


def land(s, fine=()):
    """The whole land as one sheet, plus finer patches near a low camera: fine = [(x0, x1, y0, y1, cell)]. A patch covers only ground one can walk on, the cliffs stay with the big sheets, whose points follow the slope."""
    PX, PY = _grid()
    data = _sheet(PX, PY)
    gone = (coast(PX, PY) - 40 - 0.1 * np.abs(PY) > 0) | _under(PX, PY, 4.0)
    D = _dome()
    X0, Y0 = D
    D = _sheet(*D)
    hid = np.zeros(D[0].shape[:2], bool)
    for x0, x1, y0, y1, _ in fine:
        for (x, y), P, h in (((PX, PY), data[0], gone), ((X0, Y0), D[0], hid)):
            q = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y))
            I = np.where(q > 0)
            if len(I[0]):
                g = _lean(x[I], y[I])
                P[..., 2][I] -= 1.6 * step(1.0, 3.0, q[I]) * step(1.5, 0.9, g)
                h[I] |= (q[I] > 7) & (g < 0.7)
    _plate("Narrows mountain", *D, skip=hid if hid.any() else None)
    o = _plate("Narrows land", *data, skip=gone)
    print("LAND", PX.shape, X0.shape, len(o.data.polygons), flush=True)
    for x0, x1, y0, y1, st in fine:
        X, Y = np.meshgrid(np.arange(x0, x1 + st, st), np.arange(y0, y1 + st, st))
        D = _sheet(X, Y)
        steep = _lean(X, Y) > 1.45
        e = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
        D[0][..., 2] += (0.10 * fbm(X * 0.9, Y * 0.9, 0, 3, 90) + 0.03 * gn(X * 3.1, Y * 3.1, 0, 91)) * step(0, 3, e)
        w = G.line_dist(X, Y, ROUTE)[0]
        cold = D[3] * step(0, 3, e)
        D[0][..., 2] += cold * (
            0.55 * fbm(X * 0.16, Y * 0.26, 0, 3, 92)
            + 0.16 * np.abs(gn(X * 0.7 + 2 * gn(X * 0.2, Y * 0.2, 0, 94), Y * 0.35, 0, 93))
            - step(3.4, 2.2, w) * (0.34 + 0.42 * gn(X * 1.1, Y * 1.1, 0, 95) + 0.24 * gn(X * 2.3, Y * 2.3, 0, 96))
            + 0.30 * step(1.1, 0.2, np.abs(w - 3.6))
        )
        _plate("Narrows ground", *D, skip=steep)
    return o


# ================================================================ stones
def boulder(seed, detail=4, flat=0.8):
    """A block of the same limestone. About 2 studs across, origin a little under its middle."""
    r = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
    v = np.array([q.co for q in bm.verts])
    e = r.uniform(0.42, 0.62)
    v = np.sign(v) * np.abs(v) ** e
    v *= np.array([r.uniform(0.9, 1.3), r.uniform(0.7, 1.05), r.uniform(0.6, 0.9) * flat])
    x, y, z = v.T
    o = seed * 7.3
    d = cells(x * 0.95 + o, y * 0.95, z * 1.3, seed)
    k = step(0.14, 0, d[1] - d[0])
    f = 0.24 * (d[2] - 0.5) - 0.07 * k + 0.16 * fbm(x * 0.9 + o, y * 0.9, z * 0.9, 3, 80) + 0.05 * gn(o, 0, z * 5, 81)
    n = v / np.linalg.norm(v, axis=1)[:, None]
    v = v + n * f[:, None]
    v[:, 2] += 0.32
    for q, c in zip(bm.verts, v):
        q.co = c
    me = bpy.data.meshes.new(f"Boulder {seed}")
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    m = len(v)
    tone = np.ones((m, 4))
    tone[:, :3] = C("#c4b594")
    me.color_attributes.new("Tone", "FLOAT_COLOR", "POINT").data.foreach_set("color", tone.astype(np.float32).ravel())
    for key_, val in (("cav", 0.8 * k), ("snow", np.zeros(m))):
        me.attributes.new(key_, "FLOAT", "POINT").data.foreach_set("value", val.astype(np.float32))
    me.materials.append(stone_mat(True))
    return me


def _iced(me):
    m = me.copy()
    m.name = me.name + " snow"
    m.attributes["snow"].data.foreach_set("value", np.ones(len(m.vertices), np.float32))
    return m


def _free(x, y, clear, margin=0.0):
    """Nothing stands on the road, the path, the ledge, the climb, the rise or in front of the table."""
    if abs(x) < 23 + margin and abs(y) < 112:
        return False
    if hypot(x - RISE[0], y - RISE[1]) < 13 + margin or margin >= 2 and -14 < x < 90 and -172 < y < -122:
        return False  # and no tree between the table and the sea
    if LEDGE[0] - 4 < x < LEDGE[1] + 3 and LEDGE[2] - 6 < y < LEDGE[3] + 4:
        return False
    return not any(a - margin < x < b + margin and c - margin < y < d + margin for a, b, c, d in clear)


def _slope(X, Y):
    e = 0.7
    z = height(X, Y)
    return z, 1 / np.sqrt(1 + ((height(X + e, Y) - z) / e) ** 2 + ((height(X, Y + e) - z) / e) ** 2)


def _skin(L, sink=0.35):
    """Plants on the cliff: moves them from the plain height field to the broken face the picture shows (see _sheet), so none hangs in the air."""
    if not L:
        return L
    A = np.array([p[:3] for p in L], float)
    x, y, z = A.T
    e = 0.7
    gx, gy = (height(x + e, y) - height(x - e, y)) / (2 * e), (height(x, y + e) - height(x, y - e)) / (2 * e)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=1)[:, None]
    r = np.hypot(x + 60, y)
    st = step(0.86, 0.66, n[:, 2]) * (0.3 * step(1000, 600, r) + 0.7 * step(470, 250, r))
    push, _ = crag(x, y, z)
    ledge = (x > LEDGE[1] - 5) & (y > LEDGE[2] - 10) & (y < LEDGE[3] + 10)
    push = np.where(ledge, np.clip(push - 2.2, -6, 0.7), push) * (0.30 + 0.70 * step(1.0, 12.0, z))
    push = np.where(coast(x, y) > -6, push * 0.55 + 0.3, push)
    A += n * ((push - sink * step(0.9, 0.6, n[:, 2])) * np.where(st > 0.01, st, 0))[:, None]
    return [(*a, *p[3:]) for a, p in zip(A.tolist(), L)]


def _scatter(q, n, box, clear, ok, margin=0.0):
    """n tries in a box -> (x, y, z, how flat) of the places that pass ok(x, y, z, flat, path distance)."""
    X, Y = np.array([q.uniform(*box[:2]) for _ in range(n)]), np.array([q.uniform(*box[2:]) for _ in range(n)])
    Z, N_ = _slope(X, Y)
    dp, dr = G.line_dist(X, Y, PATH)[0], G.line_dist(X, Y, ROUTE)[0]
    c = coast(X, Y)
    return [
        (x, y, z, f)
        for x, y, z, f, d, e, g in zip(X, Y, Z, N_, dp, dr, c)
        if d > 6 + margin and e > 9 + margin and _free(x, y, clear, margin) and ok(x, y, z, f, g)
    ]


SHOALS = []  # stones in the water, they get foam: (x, y, r)


def rocks(s, clear=(), k=1.0, seed=5, near=None):
    q = random.Random(seed)
    M = [boulder(i, 4) for i in range(7)] + [boulder(i, 3) for i in range(10, 15)]
    big, small = [], []
    add = lambda L, x, y, z, r, sink=0.25: L.append((x, y, z - sink * r, q.uniform(0, tau), r))
    SHOALS.clear()
    for _i in range(int(150 * k)):  # rubble under the cliff
        y = q.uniform(-125, 112)
        r = q.choice((0.5, 0.6, 0.8, 1.0, 1.3, 1.8))
        x = -23.0 - r * 0.9 - q.uniform(0, 1.5) if abs(y) < 88 else -30 - q.uniform(0, 18)
        if _free(x, y, clear):
            add(big if r > 0.9 else small, x, y, max(0, min(2.5, ground(x + 1.2, y))), r)
    for _i in range(int(120 * k)):  # the edge above the sea, and stones in the water
        y = q.uniform(-150, 140)
        e = float(np.interp(y, G._yy, G._XE))
        r = q.choice((0.5, 0.7, 0.9, 1.2, 1.7))
        x = e - q.uniform(0.6, 3.2) - 0.5 * r
        if x - r > 22.4 or abs(y) > 95:
            add(big if r > 0.9 else small, x, y, ground(x, y), r)
    for _i in range(int(110 * k)):
        y = q.uniform(-230, 240)
        e = float(np.interp(y, G._yy, G._XE))
        r = q.choice((1.2, 1.6, 2.2, 3.0, 4.2))
        x = e + abs(q.gauss(0, 9)) + 1.5
        z = SEA - q.uniform(0.0, 0.5) * r
        if coast(x, y) > 0.6:
            big.append((x, y, z - 0.2 * r, q.uniform(0, tau), r))
            SHOALS.append((x, y, r))
    for box, n, sz in (
        ((-300, -24, -200, 190), 1500, (0.5, 2.4)),
        ((-330, 160, -520, -96), 700, (0.3, 1.5)),
        ((-120, 90, 90, 330), 260, (0.3, 1.6)),
    ):
        for x, y, z, _f in _scatter(q, int(n * k), box, clear, lambda x, y, z, f, c: c < -4 and f > 0.72):
            r = q.uniform(*sz) * q.uniform(0.4, 1)
            add(big if r > 0.9 else small, x, y, z, r, 0.3)
    ice = [_iced(m) for m in M[:7]]
    edge = []  # stones at the edges of the climb, with snow on them
    for _i in range(int(90 * min(1, 1.5 * k))):
        j = q.randrange(len(ROUTE) - 1)
        a = ROUTE[j] + (ROUTE[j + 1] - ROUTE[j]) * q.random()
        d = ROUTE[j + 1] - ROUTE[j]
        w = 1 / hypot(d[0], d[1])
        h = q.choice((-1, 1)) * q.uniform(6.4, 11.5)
        x, y = a[0] - d[1] * w * h, a[1] + d[0] * w * h
        r = q.uniform(0.4, 2.1) * q.uniform(0.5, 1)
        if (
            a[2] > 128
            and hypot(x - G.NOSE[0], y - G.NOSE[1]) > 10
            and _free(x, y, clear)
            and G.line_dist(np.array([x]), np.array([y]), ROUTE)[0][0] > 5.8 + r
        ):
            edge.append((x, y, ground(x, y) - 0.25 * r, q.uniform(0, tau), r))
    many("Stones in snow", ice, edge)
    if near:  # pebbles and grit where the camera is low, also on the road
        P_ = [boulder(i, 2) for i in range(20, 25)]
        x, y, r = near
        a, l = np.random.default_rng(3).uniform(0, tau, 1500), r * np.random.default_rng(4).random(1500) ** 0.6
        X, Y = x + l * np.cos(a), y + l * np.sin(a)
        keep = (gn(X * 0.12, Y * 0.12, 0, 13) > -0.12) & (coast(X, Y) < -2) & (_slope(X, Y)[1] > 0.88)
        many(
            "Pebbles",
            P_,
            [
                (
                    u,
                    v,
                    ground(u, v) - 0.02,
                    q.uniform(0, tau),
                    q.choice((0.05, 0.07, 0.09, 0.12, 0.18, 0.28)) * q.uniform(0.7, 1.2),
                )
                for u, v in zip(X[keep], Y[keep])
            ],
        )
    many("Boulders", M[:7], big)
    many("Stones", M[7:], small)
    print("STONES", len(big), len(small), flush=True)


# ================================================================ plants
def leaf_mat():
    m = bpy.data.materials.get("Leaves")
    if m:
        return m
    m = material().copy()
    m.name = "Leaves"
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.8
    t = nt.nodes.new("ShaderNodeBsdfTranslucent")
    nt.links.new(b.inputs["Base Color"].links[0].from_socket, t.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.35
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(t.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def leafy(g, r, c, rad, n, cols, size, inner="#3c4a24", flat=1.0):
    """A clump: a dark core and leaves standing off it."""
    c = V(c)
    g.ball(c, (rad * 0.70, rad * 0.70, rad * 0.70 * flat), inner, 9)
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = i * 2.39996 + r.uniform(-0.3, 0.3)
        w = sqrt(max(0, 1 - z * z))
        d = V((w * cos(a), w * sin(a), z))
        p = c + V((d.x, d.y, d.z * flat)) * rad * r.uniform(0.74, 1.06)
        u = d.cross(V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.3, 1)))).normalized()
        v = (d * r.uniform(0.5, 1.0) + u.cross(d) * r.uniform(-0.7, 0.7) + V((0, 0, 0.25))).normalized()
        L = size * r.uniform(0.7, 1.3)
        k = cols[min(len(cols) - 1, int((0.5 + 0.5 * z + r.uniform(-0.25, 0.25)) * len(cols)))] if z > -0.9 else cols[0]
        g.panel(
            [p - u * L * 0.05, p + v * L * 0.45 - u * L * 0.34, p + v * L, p + v * L * 0.45 + u * L * 0.34],
            k,
            uv=[(0, 0)] * 4,
        )


def olive(seed):
    """An old olive: twisted grey trunk, silver green crown in several clouds."""
    r = random.Random(seed + 40)
    g = Mesh()
    H = r.uniform(8.5, 11)
    p = V((0, 0, -0.5))
    w = r.uniform(0.75, 0.95)
    d = V((r.uniform(-0.25, 0.25), r.uniform(-0.25, 0.25), 1))
    bark = ("#8d7f6c", "#7a6c5a", "#998a75")
    for i in range(4):
        q = p + d * H * 0.11 + V((r.uniform(-0.35, 0.35), r.uniform(-0.35, 0.35), 0))
        g.tube(p, q + (q - p) * 0.08, w * (1.25 if i == 0 else 1), bark[i % 3], 8, w * 0.88)
        if i < 3:
            g.ball(q, (w * 0.95, w * 0.95, w * 0.7), bark[(i + 1) % 3], 7)
        p = q
        w *= 0.86
    n = r.choice((4, 5))
    cols = ("#5a6638", "#76824a", "#93a066", "#b3bf8c")
    for i in range(n):
        a = i * tau / n + r.uniform(-0.4, 0.4)
        e = p + V((cos(a) * r.uniform(1.7, 2.7), sin(a) * r.uniform(1.7, 2.7), r.uniform(1.6, 3.2)))
        m = p.lerp(e, 0.5) + V((0, 0, -0.3))
        g.tube(p, m, w * 0.62, bark[i % 3], 6, w * 0.5)
        g.tube(m, e, w * 0.5, bark[i % 3], 6, w * 0.25)
        leafy(g, r, e + V((0, 0, 0.5)), r.uniform(1.7, 2.4), 170, cols, 0.95, "#4a5433", 0.8)
    leafy(g, r, p + V((0, 0, 3.6)), 2.4, 190, cols, 0.95, "#4a5433", 0.8)
    o = g.finish("Olive", None, leaf_mat())
    me = o.data
    bpy.data.objects.remove(o)
    return me


def cypress(seed):
    r = random.Random(seed + 60)
    g = Mesh()
    H = r.uniform(17, 23)
    g.tube((0, 0, -0.5), (0, 0, 2.4), 0.42, "#6d5a45", 7, 0.36)
    cols = ("#24401f", "#31532a", "#3f6630", "#557a3a")
    n = 10
    W = r.uniform(1.55, 1.95)
    for i in range(n):
        u = i / (n - 1)
        rad = W * (sin(pi * min(1, 0.16 + 0.84 * u) ** 0.8) ** 0.7 * (1 - 0.55 * u) + 0.12)
        leafy(
            g,
            r,
            (r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12), 1.9 + (H - 3.2) * u),
            rad,
            90,
            cols,
            1.1,
            "#1d331b",
            1.35,
        )
    o = g.finish("Cypress", None, leaf_mat())
    me = o.data
    bpy.data.objects.remove(o)
    return me


def bush(seed, kind=0):
    r = random.Random(seed + 80)
    g = Mesh()
    cols, core = (
        (("#56682c", "#738439", "#93a04a", "#b3b562"), "#46542a"),
        (("#5f6a36", "#7c8240", "#8f8a72", "#a79aa0"), "#4c5230"),
        (("#7c7034", "#9a8a40", "#bda650", "#d8c068"), "#5c5226"),
    )[kind]
    for i in range(r.choice((3, 4, 5))):
        a = i * 2.2 + r.uniform(-0.3, 0.3)
        q = r.uniform(0.55, 1.0)
        leafy(g, r, (cos(a) * 0.75, sin(a) * 0.75, q * 0.45), q, 120, cols, 0.50, core, 0.8)
    o = g.finish("Bush", None, leaf_mat())
    me = o.data
    bpy.data.objects.remove(o)
    return me


def tuft(seed):
    r = random.Random(seed + 95)
    g = Mesh()
    cols = ("#cdb06a", "#b89a56", "#dcc486", "#9a8a48") if seed < 5 else ("#7f9a34", "#98ab44", "#b8b45c", "#6a8430")
    for _i in range(16):
        a = r.uniform(0, tau)
        L = r.uniform(0.5, 1.25)
        d = V((cos(a), sin(a), 0))
        p = d * r.uniform(0, 0.16)
        u = V((-d.y, d.x, 0)) * 0.045
        e = p + d * L * r.uniform(0.25, 0.6) + V((0, 0, L))
        g.panel([p - u, p + u, e], r.choice(cols), uv=[(0, 0)] * 3)
    o = g.finish("Tuft", None, leaf_mat())
    me = o.data
    bpy.data.objects.remove(o)
    return me


def plants(s, clear=(), k=1.0, seed=8, near=None):
    """Olives, cypresses, thyme and dry grass. near=(x, y, r): dense dry grass round a low camera."""
    q = random.Random(seed)
    O, Y_, Bs = (
        [olive(i) for i in range(4)],
        [cypress(i) for i in range(3)],
        [bush(i, 0) for i in range(4)] + [bush(i, 1) for i in range(3)] + [bush(i, 2) for i in range(3)],
    )
    ol, cy, bu, tu = [], [], [], []
    host = lambda x, y: -96 < x < 78 and -440 < y < -92  # the plain where the armies stand
    for box, n in (((-330, 170, -640, -100), 420), ((-240, 70, 95, 420), 170), ((-300, -30, -170, 170), 260)):
        for x, y, z, _f in _scatter(
            q,
            int(n * k),
            box,
            clear,
            lambda x, y, z, f, c: (
                c < -9
                and f > 0.80
                and z < 120
                and not (host(x, y) and hypot(x + 84, y + 118) > 16)
                and not (hypot(x - CAMP[0], y - CAMP[1]) < 62 and abs(x) < 48)
            ),
            2.0,
        ):
            (cy if gn(x * 0.02, y * 0.02, 0, 9) + q.uniform(-0.25, 0.25) > 0.16 else ol).append(
                (x, y, z - 0.1, q.uniform(0, tau), q.uniform(0.75, 1.2))
            )
    for x, y, r in (
        (-52, 104, 1.0),
        (-44, 117, 1.1),
        (46, 118, 0.95),
        (-60, -112, 1.0),
        (-70, -120, 1.15),
        (-50, -104, 0.85),
        (64, -100, 0.9),
        (60, -186, 1.1),
    ):
        if _free(x, y, clear) and coast(x, y) < -4:
            cy.append((x, y, ground(x, y) - 0.1, x, r))
    for box, n, g_ in (
        ((-180, -24, -170, 150), 6500, 0.60),
        ((-300, -180, -190, 190), 2600, 0.60),
        ((-330, 170, -560, -96), 2600, 0.8),
        ((-200, 80, 92, 420), 1100, 0.8),
        ((22.5, 34, -100, 110), 240, 0.8),
    ):
        for x, y, z, _f in _scatter(
            q,
            int(n * k),
            box,
            clear,
            lambda x, y, z, f, c: (
                c < -1.5
                and (f > g_ or g_ < 0.7 and f > 0.25 and q.random() < 0.22)
                and z < SNOWLINE - 8
                and (gn(x * 0.03, y * 0.03, 0, 10) > -0.18 or f < 0.9)
                and not (host(x, y) and q.random() < 0.7)
            ),
        ):
            bu.append(
                (
                    x,
                    y,
                    z - 0.05,
                    q.uniform(0, tau),
                    q.uniform(0.6, 1.7),
                    q.choice((0, 1, 2, 3, 0, 1, 2, 3, 7, 8, 9, 7, 8, 4, 5, 6)),
                )
            )
    if near:
        for x, y, z, _f in _scatter(
            q,
            int(2600 * k),
            (near[0] - near[2], near[0] + near[2], near[1] - near[2], near[1] + near[2]),
            clear,
            lambda x, y, z, f, c: c < -1 and f > 0.8,
        ):
            tu.append((x, y, z - 0.03, q.uniform(0, tau), q.uniform(0.6, 1.5)))
    for x, y, z, _f in _scatter(
        q,
        int(5200 * k),
        (-140, 90, -260, 200),
        clear,
        lambda x, y, z, f, c: c < -1 and f > 0.8 and gn(x * 0.06, y * 0.06, 0, 12) > -0.1,
    ):
        tu.append((x, y, z - 0.03, q.uniform(0, tau), q.uniform(0.6, 1.4)))
    for _ in range(int(1500 * k)):  # the grass of Napoleon's rise
        a, l = q.uniform(0, tau), 17 * sqrt(q.random())
        x, y = RISE[0] + l * cos(a), RISE[1] + l * sin(a)
        tu.append(
            (x, y, ground(x, y) - 0.03, a * 3, q.uniform(0.45, 1.0), q.randrange(5, 9) if q.random() < 0.75 else 2)
        )
    tu = [p if len(p) > 5 else (*p, q.randrange(5)) for p in tu]
    bu = _skin(bu)
    many("Olives", O, ol)
    many("Cypresses", Y_, cy)
    many("Bushes", Bs, bu)
    many("Dry grass", [tuft(i) for i in range(9)], tu, False)
    print("PLANTS", len(ol), len(cy), len(bu), len(tu), flush=True)


# ================================================================ the sea
_G = 0.0527
WAVES = [
    (74, 0.40, 8, 0.3),
    (51, 0.32, -24, 1.9),
    (36, 0.27, 31, 4.0),
    (26, 0.20, -8, 2.2),
    (19, 0.155, 47, 5.1),
    (14, 0.115, -41, 0.9),
    (10.5, 0.085, 18, 3.3),
    (7.6, 0.060, -63, 1.4),
    (5.6, 0.042, 66, 2.8),
    (4.1, 0.030, 5, 0.2),
]


class Swell:
    """The waves as numbers: z(x, y, f), tilt(x, y, f). The water sheet moves by the same formula."""

    def __init__(w, amp, wind, focus, scale=1.0):
        w.amp, w.focus = amp, focus
        w.w = [
            (
                tau / (L * scale) * sin(wind + radians(d)),
                tau / (L * scale) * cos(wind + radians(d)),
                a,
                ph,
                sqrt(_G * tau / (L * scale)),
                sin(wind + radians(d)),
                cos(wind + radians(d)),
            )
            for L, a, d, ph in WAVES
        ]

    def calm(w, x, y):
        r = np.hypot(np.asarray(x) - w.focus[0], np.asarray(y) - w.focus[1])
        return (0.12 + 0.88 * step(0.0, 26.0, coast(x, y))) / (1 + (r / 900) ** 2)

    def z(w, x, y, f):
        return SEA + w.amp * float(w.calm(x, y)) * sum(
            a * sin(kx * x + ky * y + ph - o * f) for kx, ky, a, ph, o, _, _ in w.w
        )

    def tilt(w, x, y, f, d=3.0):
        return (w.z(x + d, y, f) - w.z(x - d, y, f)) / (2 * d), (w.z(x, y + d, f) - w.z(x, y - d, f)) / (2 * d)

    def nodes(w):
        g = bpy.data.node_groups.new("Swell", "GeometryNodeTree")
        for d in ("INPUT", "OUTPUT"):
            g.interface.new_socket("Geometry", in_out=d, socket_type="NodeSocketGeometry")
        N = Net(g)
        new = g.nodes.new
        i, o = new("NodeGroupInput"), new("NodeGroupOutput")
        p = new("GeometryNodeInputPosition").outputs[0]
        at = new("GeometryNodeInputNamedAttribute")
        at.data_type = "FLOAT"
        at.inputs[0].default_value = "calm"
        calm = N.m("MULTIPLY", at.outputs[0], w.amp)
        t = new("GeometryNodeInputSceneTime").outputs["Frame"]
        off = z = None
        for kx, ky, a, ph, om, dx, dy in w.w:
            th = N.m("ADD", N.v("DOT_PRODUCT", p, (kx, ky, 0), out=1), N.m("SUBTRACT", ph, N.m("MULTIPLY", t, om)))
            sn, cs = N.m("MULTIPLY", N.m("SINE", th), a), N.m("MULTIPLY", N.m("COSINE", th), a * 0.85)
            v = N.v("SCALE", (dx, dy, 0), scale=cs)
            c = N.n("CombineXYZ")
            N.put(c.inputs[2], sn)
            v = N.v("ADD", v, c.outputs[0])
            off = N.v("ADD", off, v) if off else v
            z = N.m("ADD", z, sn) if z else sn
        sp = new("GeometryNodeSetPosition")
        g.links.new(i.outputs[0], sp.inputs[0])
        g.links.new(N.v("SCALE", off, scale=calm), sp.inputs["Offset"])
        st = new("GeometryNodeStoreNamedAttribute")
        st.data_type = "FLOAT"
        st.domain = "POINT"
        st.inputs["Name"].default_value = "crest"
        g.links.new(sp.outputs[0], st.inputs[0])
        g.links.new(N.m("MULTIPLY", z, 1 / sum(q[2] for q in w.w)), st.inputs["Value"])
        g.links.new(st.outputs[0], o.inputs[0])
        return g


def sea(
    s,
    time="day",
    focus=(40, -20),
    amp=None,
    wind=1.9,
    segs=360,
    hulls=(),
    scale=1.0,
    caps=None,
    rough=0.10,
    ripple=0.34,
):
    """Water to the horizon, finest at focus, turquoise over the shallows, foam where it meets rock. hulls: (object, half length, half beam, centre y) of ships near the lens."""
    amp = amp if amp is not None else (4.2 if time == "storm" else 1.0)
    scale = 1.9 if time == "storm" and scale == 1.0 else scale
    caps = caps if caps is not None else (0.20 if time == "storm" else 0.62)
    W = Swell(amp, wind, focus, scale)
    q = 1 + tau / segs
    r0 = 0.8
    rings = int(math.log(6200 / r0) / math.log(q))
    r = r0 * q ** np.arange(rings + 1)
    a = np.arange(segs) * tau / segs
    X, Y = focus[0] + r[:, None] * np.cos(a), focus[1] + r[:, None] * np.sin(a)
    c = coast(X, Y)
    keep = c > -16 - 0.02 * r[:, None]
    i = np.arange(X.size).reshape(X.shape)
    j = np.roll(i, -1, 1)
    F = np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)
    k = keep.ravel()
    F = F[k[F].any(1)]
    used = np.unique(F)
    re = np.zeros(X.size, np.int32)
    re[used] = np.arange(len(used))
    F = re[F]
    x, y, c = X.ravel()[used], Y.ravel()[used], c.ravel()[used]
    deep = np.where(c < 0, c, c * 0.8)
    for sx, sy, sr in SHOALS:
        m = np.abs(x - sx) < sr + 10
        deep[m] = np.minimum(deep[m], 0.7 + 3.6 * (np.hypot(x[m] - sx, y[m] - sy) - sr * 1.0))
    me = bpy.data.meshes.new("Sea")
    n = len(x)
    me.vertices.add(n)
    me.vertices.foreach_set("co", np.stack([x, y, np.full(n, SEA)], 1).astype(np.float32).ravel())
    me.loops.add(len(F) * 4)
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 4, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.update(calc_edges=True)
    for name, v in (("calm", W.calm(x, y)), ("deep", deep)):
        me.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", v.astype(np.float32))
    col_ = {k: linear_rgb(v) for k, v in WATER[time].items()}
    m = bpy.data.materials.new("Sea water")
    m.use_nodes = True
    nt = m.node_tree
    N = Net(nt)
    b = nt.nodes["Principled BSDF"]
    tm = N.n("Value")
    t = tm.outputs[0]
    for f in (1, s.n + 1):
        t.default_value = f / 24
        t.keyframe_insert("default_value", frame=f)
    linear(nt)
    pos = N.n("NewGeometry").outputs["Position"]
    att = lambda n: socket(nt, n).outputs["Fac"]
    far = N.n("CameraData").outputs["View Distance"]

    def drift(x, y, z):
        c = N.n("CombineXYZ")
        N.put(c.inputs[0], N.m("MULTIPLY", t, x))
        N.put(c.inputs[1], N.m("MULTIPLY", t, y))
        N.put(c.inputs[2], N.m("MULTIPLY", t, z))
        return c.outputs[0]

    r1, r2 = (
        N.noise(N.v("ADD", pos, drift(-0.9, 0.5, 0.5)), 0.30, 5, 0.58, 0.5),
        N.noise(N.v("ADD", pos, drift(-0.6, 0.8, 0.7)), 1.1, 3, 0.5, 0.4),
    )
    r3 = N.noise(N.v("ADD", N.v("MULTIPLY", pos, (1, 0.45, 1)), drift(-1.5, 0.4, 0.4)), 0.055, 4, 0.6, 0.3)
    bp = N.n("Bump")
    N.put(bp.inputs["Height"], N.m("ADD", N.m("ADD", r1, N.m("MULTIPLY", r2, 0.42)), N.m("MULTIPLY", r3, 2.2)))
    bp.inputs["Distance"].default_value = 1.1
    N.put(bp.inputs["Strength"], N.m("DIVIDE", ripple, N.m("ADD", 1.0, N.m("DIVIDE", far, 420.0))))
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    dp, crest = att("deep"), att("crest")
    slow = N.noise(N.v("ADD", pos, drift(0.25, 0.15, 0.1)), 0.020, 4, 0.55, 0.4)
    weed = N.noise(pos, 0.055, 4, 0.6, 0.5)
    wob = N.noise(pos, 0.32, 3, 0.55)
    col = N.mix(
        N.step(N.m("ADD", N.m("MULTIPLY", crest, 0.35), N.m("MULTIPLY", N.m("SUBTRACT", slow, 0.5), 1.8)), -0.35, 0.45),
        col_["deep"],
        col_["mid"],
    )
    d2 = N.m("ADD", dp, N.m("MULTIPLY", N.m("SUBTRACT", slow, 0.5), 60.0))
    col = N.mix(N.step(d2, 95.0, 22.0), col, col_["mid"])
    col = N.mix(
        N.m("MULTIPLY", N.step(N.m("ADD", dp, N.m("MULTIPLY", N.m("SUBTRACT", weed, 0.5), 34.0)), 46.0, 6.0), 0.95),
        col,
        col_["shallow"],
    )
    col = N.mix(
        N.m("MULTIPLY", N.m("MULTIPLY", N.step(weed, 0.54, 0.64), N.step(dp, 62.0, 24.0)), 0.55), col, col_["deep"]
    )
    col = N.mix(N.m("MULTIPLY", N.step(crest, 0.22, 0.75), 0.70), col, col_["glass"])
    lp = N.v("ADD", N.v("MULTIPLY", pos, (1, 1, 0.3)), drift(-0.35, 0.2, 0.35))

    def cells_(sc):
        v = N.n("TexVoronoi")
        v.feature = "DISTANCE_TO_EDGE"
        v.inputs["Scale"].default_value = sc
        w = N.n("TexNoise")
        nt.links.new(pos, w.inputs["Vector"])
        w.inputs["Scale"].default_value = sc * 0.9
        w.inputs["Detail"].default_value = 2
        nt.links.new(
            N.v("ADD", lp, N.v("SCALE", N.v("SUBTRACT", w.outputs[1], (0.5, 0.5, 0.5)), scale=1.1 / sc)),
            v.inputs["Vector"],
        )
        return v.outputs["Distance"]

    e1, e2 = cells_(0.30), cells_(0.85)
    dens = N.m(
        "MULTIPLY",
        N.step(N.m("ADD", crest, N.m("MULTIPLY", N.m("SUBTRACT", r1, 0.5), 1.1)), caps, caps + 0.55),
        0.70 if amp > 2 else 0.45,
    )
    surge = N.m("MULTIPLY", N.m("SINE", N.m("ADD", N.m("MULTIPLY", t, 2.0), N.m("MULTIPLY", slow, 30.0))), 0.7)
    edge = N.m("ADD", N.m("ADD", dp, N.m("MULTIPLY", N.m("SUBTRACT", wob, 0.5), 3.4)), surge)
    line = N.step(edge, 1.9, 0.9)
    saw = N.m(
        "FRACT", N.m("ADD", N.m("ADD", N.m("MULTIPLY", dp, 0.13), N.m("MULTIPLY", t, 0.22)), N.m("MULTIPLY", wob, 0.8))
    )
    dens = N.m("MAXIMUM", dens, N.m("MULTIPLY", N.m("MULTIPLY", N.step(saw, 0.30, 0.98), N.step(dp, 17.0, 2.0)), 0.95))
    dens = N.m("MAXIMUM", dens, N.step(edge, 6.5, 1.2))
    for ob, hl, hb, yc in hulls:
        tc = N.n("TexCoord")
        tc.object = ob
        p = N.v("MULTIPLY", N.v("ADD", tc.outputs["Object"], (0, -yc, 0)), (1, 1, 0))
        k0 = N.v("LENGTH", N.v("MULTIPLY", p, (1 / hb, 1 / hl, 0)), out=1)
        k1 = N.v("LENGTH", N.v("MULTIPLY", p, (1 / hb**2, 1 / hl**2, 0)), out=1)
        d = N.m(
            "ADD",
            N.m("DIVIDE", N.m("MULTIPLY", k0, N.m("SUBTRACT", k0, 1.0)), N.m("MAXIMUM", k1, 1e-4)),
            N.m("MULTIPLY", N.m("SUBTRACT", wob, 0.5), 1.8),
        )
        dens = N.m("MAXIMUM", dens, N.step(d, 3.4, 0.0, 0.0, 0.95))
        line = N.m("MAXIMUM", line, N.step(d, 0.7, 0.2))
    lace = N.m(
        "MAXIMUM",
        N.step(N.m("SUBTRACT", N.m("MULTIPLY", dens, 0.42), e1), 0.0, 0.09),
        N.m("MULTIPLY", N.step(N.m("SUBTRACT", N.m("MULTIPLY", dens, 0.30), e2), 0.0, 0.07), 0.8),
    )
    foam = N.m("MAXIMUM", N.m("MULTIPLY", lace, N.step(dens, 0.02, 0.2)), line, clamp=True)
    foam = N.m("MULTIPLY", foam, N.step(far, 2600.0, 700.0))
    nt.links.new(N.mix(foam, col, col_["white"]), b.inputs["Base Color"])
    N.put(
        b.inputs["Roughness"],
        N.m("ADD", rough, N.m("ADD", N.m("MULTIPLY", foam, 0.6), N.step(far, 60.0, 1500.0, 0.0, 0.22)), clamp=True),
    )
    b.inputs["IOR"].default_value = 1.33
    me.materials.append(m)
    o = object_in("Sea", me)
    o.modifiers.new("Swell", "NODES").node_group = W.nodes()
    o.visible_shadow = False
    s.water = W
    print("SEA", n, flush=True)
    return W


# ================================================================ the battery on the ledge
def cannon(drop=0.0, hero=True):
    """A French field gun like those of the film. drop: degrees the barrel looks down."""
    k = f"French gun {drop:g} {'hero' if hero else 'crowd'}"
    if k in bpy.data.meshes:
        return bpy.data.meshes[k]
    me = mesh_of(vehicles.cannon("French", hero, -drop if drop else 9, sides=None if hero else 9), k)
    me.name = k
    return me


def _stores():
    """What stands behind a gun: a pyramid of balls, a chest, a bucket, a sponge."""
    if "Gun stores" in bpy.data.meshes:
        return bpy.data.meshes["Gun stores"]
    g = Mesh()
    R_ = 0.42
    for k, n in enumerate((4, 3, 2, 1)):
        for i in range(n):
            for j in range(n):
                g.ball(
                    ((i - (n - 1) / 2) * 2 * R_ - 1.6, (j - (n - 1) / 2) * 2 * R_, R_ + k * R_ * 1.42),
                    (R_,) * 3,
                    "#2b2d36" if (i + j + k) % 3 else "#373a46",
                    12,
                )
    g.box((1.5, 0.1, 0.62), (2.4, 1.5, 1.1), "#3e66b4", 0.05)
    g.box((1.5, 0.1, 1.22), (2.55, 1.65, 0.16), "#5d3c30", 0.04)
    for h in (-1, 1):
        g.box((1.5 + h * 0.8, 0.1, 0.72), (0.16, 1.58, 1.16), "#2a2c36", 0.02)
    for h in (-1, 1):
        g.beam((1.5 + h * 1.25, -0.3, 0.8), (1.5 + h * 1.25, 0.5, 0.8), 0.12, 0.12, "#c9a66b", 0.02)
    g.box((1.5, -0.74, 0.95), (0.34, 0.06, 0.4), "#f0b04a", 0.02)
    with g.at(T((3.6, -0.3, 0))):
        g.turned([(0, 0.02), (0, 0.40), (0.80, 0.50), (0.80, 0.44), (0.55, 0.42), (0.55, 0.02)], "#7a4a2e", 16, False)
        for z_ in (0.08, 0.62):
            g.turned([(z_, 0.42 + 0.1 * z_), (z_ + 0.09, 0.435 + 0.1 * z_)], "#2a2c36", 16, False, False)
    g.tube((3.3, 0.9, 0.12), (-2.6, 1.35, 0.14), 0.08, "#8a5228", 8)
    g.tube((-2.6, 1.35, 0.14), (-3.3, 1.40, 0.14), 0.28, "#efe6d2", 10)
    return mesh_of(g, "Gun stores")


def battery(s, n=10, drop=26, aim_at=(-2.0, 6.0), hero=True, back=3.1, stores=True):
    """The guns on the ledge, muzzles over the edge, all looking down at one place. Returns [(object, x, y, yaw)], the form that _borodino.fire(s, gun, frame, smoke) takes. stores: ball pyramids and chests at the back of the ledge."""
    if stores:
        ys = [LEDGE[2] + 4.5 + (LEDGE[3] - LEDGE[2] - 9) * (i + 0.5) / max(1, n - 1) for i in range(n - 1)]
        many(
            "Gun stores",
            _stores(),
            [
                (x, y, ground(x, y), pi / 2 + 0.15 * sin(i * 2.3), 1.0)
                for i, y in enumerate(ys)
                for x in (LEDGE[0] + 3.6 + 0.6 * sin(i * 1.7),)
                if i % 4 != 3
            ],
        )
    out = []
    for i in range(n):
        y = LEDGE[2] + 4.5 + (LEDGE[3] - LEDGE[2] - 9) * (i / max(1, n - 1))
        x = float(G.brink(y)) - back
        a = atan2(aim_at[0] - x, -(aim_at[1] - y))
        a = pi / 2 + 0.45 * (a - pi / 2)
        o = object_in(f"Gun on the ledge {i}", cannon(drop, hero))
        o.location = (x, y, ground(x, y))
        o.rotation_euler = (0, 0, a)
        out.append((o, x, y, a))
    return out


# ================================================================ all together
def narrows(
    s,
    time="day",
    parts=("land", "sea", "plants", "rocks"),
    focus=None,
    clear=(),
    fine=(),
    look=None,
    sea_kw=None,
    near=None,
    k=1.0,
    banners=None,
    drop=0.0,
):
    """banners: the two GEOGRAPHY banners behind the wall, in every shot until they fall (Q72b). drop: how much lower than the wall the plain in the south lies (0 = level, 11 = the road climbs up to them)."""
    G.lower_plain(drop)
    clean(s)
    light_up(s, time, look)
    s.z = ground
    if focus is None:
        focus = (max(30.0, s.marks[0][1][0]), s.marks[0][1][1]) if s.marks else (40.0, -20.0)
    if "land" in parts:
        land(s, fine)
    if "rocks" in parts:
        rocks(s, clear, k, near=near)
    if "plants" in parts:
        plants(s, clear, k, near=near)
    if time == "storm":
        soak()
    if "sea" in parts:
        sea(s, time, focus, **(sea_kw or {}))
    if "camp" in parts:
        things.camp(s, clear=clear, light=2.0 if time in ("night", "five", "storm") else 0.8)
    if banners or (banners is None and s.id not in FALLEN):
        standards(s)
    return s


FALLEN = ("Q72b", "Q73", "Q74", "Q75", "Q76")
BANNERS = ((-15.0, 52.0, 0), (15.0, 52.0, 2))  # x, y, wind; 34 high, 14 wide


def standards(s, which=BANNERS):
    """The two standards of the enemy, always at the same place behind the wall."""
    return [geo_banner(s, (x, y, ground(x, y)), 0, 34, 14, k) for x, y, k in which]
