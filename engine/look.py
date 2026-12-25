"""The film look: one low sun, a painted sky, air that thickens with distance, contact shadows, motion blur.

cine(scene, "gold", exposure=0.3) works on any finished scene. The moods are in moods.py."""

import bpy
from mathutils import Vector as V

from .anim import key
from .colour import linear_rgb
from .moods import MOODS
from .nodes import Net


def sky(s, c):
    old = [o for o in s.objects if o.name.startswith("Sky |")]
    dome = old[0]
    for o in old[1:]:
        bpy.data.objects.remove(o)
    m = bpy.data.materials.new("Battle sky")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = Net(nt)
    d = N.v("SCALE", N.n("NewGeometry").outputs["Incoming"], scale=-1.0)
    x = N.n("SeparateXYZ")
    nt.links.new(d, x.inputs[0])
    z = x.outputs[2]
    h, lo, mid, top = (linear_rgb(q) for q in c["sky"])
    base = N.mix(N.step(z, -0.02, 0.10), h, lo)
    base = N.mix(N.step(z, 0.06, 0.30), base, mid)
    base = N.mix(N.step(z, 0.26, 0.75), base, top)
    sd = -V(c["way"]).normalized()
    k = N.m("MAXIMUM", N.v("DOT_PRODUCT", d, tuple(sd), out=1), 0.0)
    # clouds on a flat ceiling, so they shrink towards the horizon the way real ones do
    den = N.m("ADD", N.m("MAXIMUM", z, 0.0), 0.16)
    p = N.n("CombineXYZ")
    N.put(p.inputs[0], N.m("DIVIDE", x.outputs[0], den))
    N.put(p.inputs[1], N.m("DIVIDE", x.outputs[1], den))
    N.put(p.inputs[2], c.get("seed", 3.0))
    p = p.outputs[0]
    f = lambda q: N.noise(q, 0.62, 7, 0.52, 0.25)
    a = f(p)
    b = f(N.v("ADD", p, tuple(V((sd.x, sd.y, 0)).normalized() * 0.22)))
    cov = 1 - c["cover"]
    body = N.m("MULTIPLY", N.step(a, cov - 0.06, cov + 0.20), N.step(z, 0.015, 0.14))
    lit = N.step(N.m("SUBTRACT", a, b), -0.10, 0.10)
    lit = N.m("ADD", N.m("MULTIPLY", lit, 0.75), N.m("MULTIPLY", N.m("POWER", k, 5.0), 0.55), clamp=True)
    cl = N.mix(lit, linear_rgb(c["cloud"][1]), linear_rgb(c["cloud"][0]))
    cl = N.mix(N.step(z, 0.02, 0.30), base, cl)  # low clouds melt into the haze
    col = N.mix(N.m("MULTIPLY", body, 0.92), base, cl)
    g = linear_rgb(c["glow"][0])
    G = c["glow"][1]
    halo = N.m("ADD", N.m("MULTIPLY", N.m("POWER", k, 9.0), 0.42 * G), N.m("MULTIPLY", N.m("POWER", k, 90.0), 0.85 * G))
    halo = N.m("MULTIPLY", halo, N.m("SUBTRACT", 1.0, N.m("MULTIPLY", body, 0.45)))
    disc = N.m("MULTIPLY", N.step(k, 0.99930, 0.99965), 9.0)
    col = N.mix(1.0, col, N.mix(1.0, g, N.mix(0.0, N.m("ADD", halo, disc), (0, 0, 0)), "MULTIPLY"), "ADD")
    e = N.n("Emission")
    N.put(e.inputs[0], col)
    e.inputs[1].default_value = c.get("sky_power", 1.0)
    nt.links.new(e.outputs[0], N.n("OutputMaterial").inputs[0])
    dome.data = dome.data.copy()
    dome.data.materials.clear()
    dome.data.materials.append(m)
    for q in dome.data.polygons:
        q.material_index = 0
    dome.visible_shadow = False


def air(s, c):
    """Every surface fades into lit air: thicker far away and near the ground, brighter towards the sun."""
    g = bpy.data.node_groups.new("Battle air", "ShaderNodeTree")
    g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    N = Net(g)
    i, o = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    dist = N.n("CameraData").outputs["View Distance"]
    geo = N.n("NewGeometry")
    p = N.n("SeparateXYZ")
    g.links.new(geo.outputs["Position"], p.inputs[0])
    near = c.get("near", 16)
    t = N.m("MAXIMUM", N.m("SUBTRACT", dist, near), 0.0)
    a = N.m("SUBTRACT", 1.0, N.m("EXPONENT", N.m("DIVIDE", t, -0.55 * c["far"])))
    h = N.m(
        "ADD", 0.45, N.m("MULTIPLY", 0.55, N.m("EXPONENT", N.m("DIVIDE", N.m("MAXIMUM", p.outputs[2], 0.0), -c["low"])))
    )
    a = N.m("MULTIPLY", N.m("MULTIPLY", a, h), c["thick"], clamp=True)
    k = N.m("MAXIMUM", N.v("DOT_PRODUCT", geo.outputs["Incoming"], tuple(V(c["way"]).normalized()), out=1), 0.0)
    e = N.n("Emission")
    N.put(e.inputs[0], N.mix(N.m("POWER", k, 4.0), linear_rgb(c["air"][0]), linear_rgb(c["air"][1])))
    N.put(e.inputs[1], N.m("ADD", c.get("air_power", 0.62), N.m("MULTIPLY", N.m("POWER", k, 10.0), 0.5)))
    lp = N.n("LightPath")
    a = N.m("MULTIPLY", a, lp.outputs["Is Camera Ray"])
    mx = N.n("MixShader")
    N.put(mx.inputs[0], a)
    g.links.new(i.outputs[0], mx.inputs[1])
    g.links.new(e.outputs[0], mx.inputs[2])
    g.links.new(mx.outputs[0], o.inputs[0])
    for m in bpy.data.materials:
        if m.name.startswith("Dust puff"):
            for n in m.node_tree.nodes:
                if n.type == "EMISSION":
                    n.inputs[1].default_value *= c.get("dust", 0.72)
        if (
            not m.use_nodes
            or m.name.startswith(("Battle sky", "Dust puff", "Cyclorama", "Rain", "Mote"))
            or not m.users
        ):
            continue
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
        if not out or not out.inputs[0].links:
            continue
        src = out.inputs[0].links[0].from_socket
        # drop the old scenery-only haze
        while (
            src.node.type == "MIX_SHADER"
            and any(l.from_node.type == "EMISSION" for l in src.node.inputs[2].links)
            and any(l.from_node.type == "MAP_RANGE" for l in src.node.inputs[0].links)
        ):
            src = src.node.inputs[1].links[0].from_socket
        q = nt.nodes.new("ShaderNodeGroup")
        q.node_tree = g
        nt.links.new(src, q.inputs[0])
        nt.links.new(q.outputs[0], out.inputs[0])


def earth(s, c):
    """Darker, uneven, trampled ground instead of one clean green."""
    tint, mud, amount = c["ground"]
    tint = tuple(tint)
    seen = set()
    for o in s.objects:
        if o.type != "MESH" or not o.name.startswith(
            (
                "The valley",
                "Open ring",
                "Old tracks",
                "Pratzen",
                "Frost",
                "The ridge",
                "The heights",
                "Pasture",
                "Waterloo",
                "Clay",
                "Tufts",
                "Ground scatter",
            )
        ):
            continue
        for m in o.data.materials:
            if not m or m in seen or not m.use_nodes:
                continue
            seen.add(m)
            nt = m.node_tree
            b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not b:
                continue
            N = Net(nt)
            inp = b.inputs["Base Color"]
            src = inp.links[0].from_socket if inp.links else tuple(inp.default_value)[:3]
            if o.name.startswith("Open ring") and inp.links:  # its clay path turns blood red under a low sun
                hs = N.n("HueSaturation")
                hs.inputs["Saturation"].default_value = 0.55
                hs.inputs["Value"].default_value = 0.9
                nt.links.new(src, hs.inputs["Color"])
                src = hs.outputs[0]
            col = N.mix(1.0, src, tint, "MULTIPLY")
            if not o.name.startswith(("Tufts", "Ground scatter")):
                pos = N.n("NewGeometry").outputs["Position"]
                w = N.noise(pos, 0.055, 6, 0.6, 0.4)
                f = N.noise(pos, 0.9, 4, 0.6)
                k = N.m(
                    "MULTIPLY",
                    N.step(
                        N.m("ADD", w, N.m("MULTIPLY", N.m("SUBTRACT", f, 0.5), 0.35)),
                        0.56 - 0.22 * amount,
                        0.66 - 0.12 * amount,
                    ),
                    min(1, amount * 1.3),
                )
                col = N.mix(
                    k, col, N.mix(N.step(f, 0.3, 0.7), linear_rgb(mud), tuple(x * 1.6 for x in linear_rgb(mud)))
                )
                col = N.mix(
                    1.0,
                    col,
                    N.mix(N.step(N.noise(pos, 0.022, 3), 0.35, 0.65), (0.72, 0.72, 0.78), (1.12, 1.08, 1.0)),
                    "MULTIPLY",
                )
            N.put(inp, col)


def lights(s, c, face=1.0, segs=None):
    """segs: [(first frame, last frame, camera direction)]. The sun stays on the +X side of the field and swings only a little per camera.

    A mood with still=True has a sun that never moves: the light then stays right for a place the film comes back to."""
    for o in list(s.objects):
        if o.type == "LIGHT" and o.name.split(".")[0] in ("Low sun", "Sky fill", "Sunbreak"):
            bpy.data.objects.remove(o)
        elif o.type == "LIGHT" and o.name.startswith("Face light"):
            o.data.energy *= face
    made = []

    def lamp(name, color, power, d, shadow, angle=0.02, f0=1, f1=None):
        q = bpy.data.lights.new(name, "SUN")
        q.color, q.energy, q.use_shadow, q.angle = linear_rgb(color), power, shadow, angle
        o = bpy.data.objects.new(name, q)
        s.collection.objects.link(o)
        o.rotation_euler = V(d).to_track_quat("-Z", "Y").to_euler()
        if f0 > 1:
            key(o, 1, hide_render=True)
        if f0 > 1 or f1:
            key(o, f0, hide_render=False)
        if f1:
            key(o, f1 + 1, hide_render=True)
        made.append(o)

    kf, kz = c.get("front", 0.42), c.get("high", 0.55)
    sx = c.get("sunside", -1)
    for f0, f1, cam in segs or [(1, None, s.camera.matrix_world.to_quaternion() @ V((0, 0, -1)))]:
        cam = V(cam).normalized()
        cam.z = 0
        cam = cam.normalized() if cam.length > 0.25 else V((0, 1, 0))
        if not c.get("still"):
            lamp("Battle sun", *c["sun"], V((sx, 0, 0)) + cam * kf + V((0, 0, -kz)), True, f0=f0, f1=f1)
        lamp("Battle rim", *c["rim"], -cam + V((-0.55 * sx, 0, -0.62)), c.get("rimshadow", True), 0.1, f0, f1)
        lamp("Battle fill", *c["fill"], cam * 0.9 + V((-0.5 * sx, 0, -0.35)), False, f0=f0, f1=f1)
    if c.get("still"):
        lamp("Still sun", *c["sun"], c.get("sunway", c["way"]), True, c.get("soft", 0.012))
    bg = s.world.node_tree.nodes["Background"].inputs
    bg[0].default_value = (*linear_rgb(c["world"][0]), 1)
    bg[1].default_value = c["world"][1]
    return made


def engine(s, blur=0.25, gi=True, look="AgX - Medium High Contrast"):
    e = s.eevee
    e.use_raytracing = gi
    e.ray_tracing_method = "SCREEN"
    if gi:
        e.ray_tracing_options.resolution_scale = "2"
        e.ray_tracing_options.trace_max_roughness = 0.35
        e.ray_tracing_options.use_denoise = True
        e.use_fast_gi = True
        e.fast_gi_method = "GLOBAL_ILLUMINATION"
        e.fast_gi_resolution = "2"
        e.fast_gi_ray_count = 2
        e.fast_gi_step_count = 8
        e.fast_gi_distance = 14
        e.fast_gi_thickness_near = 0.5
    if blur:
        s.render.use_motion_blur = True
        s.render.motion_blur_shutter = blur
        s.render.motion_blur_position = "START"
        e.motion_blur_steps = 1
    s.view_settings.look = look


def cine(s, mood, face=0.6, blur=0.25, gi=True, look="AgX - Medium High Contrast", segs=None, **over):
    c = {**MOODS[mood], **over}
    s.frame_set(over.get("at", s.frame_start))
    bpy.context.view_layer.update()
    sky(s, c)
    earth(s, c)
    lights(s, c, face, segs)
    air(s, c)
    engine(s, blur, gi, look)
    s.view_settings.exposure += c["exposure"]
    return c
