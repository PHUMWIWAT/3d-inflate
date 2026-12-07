"""Real GTA V lights (Sollumz Lights) embedded in an exported drawable: they light up the
surroundings, unlike an emissive shader, which only makes its own surface look bright.
Optional corona (the soft halo sprite around a lamp) and volume (light shaft).

Used by sollumz_export_ydr.py and sollumz_export_animated.py through --light point|spot.
See docs/11-sollumz-emissive-and-collision.md, A7.

Placement (--light-pos auto): the area-weighted centre of the faces whose material glows
(--emissive), else the centre of the model's bounding box. Colour (--light-color auto): the
glow material's emission colour, or the mean of the bright pixels of its texture, else white.
In a skinned drawable (the animated exporter) a light position is stored in the space of its bone
(bone ID 0 = the root bone; the Sollumz importer reads it back that way), so the light is always
bound to a bone with Sollumz's own bone constraint: --light-bone auto = the bone with the most
weight on the glowing faces (the light moves with it), root = static, or a bone name.
"""

import math
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

SOLLUMZ = "bl_ext.user_default.sollumz"
FLASH = ("constant", "random", "candle", "fire", "electric", "strobe", "disco", "alarm",
         "once_per_second", "twice_per_second", "five_per_second", "on_when_raining")
ALL_HOURS = (1 << 24) - 1


def add_args(p, animated=False):
    g = p.add_argument_group("light (a real light that lights the surroundings, docs/11 A7)")
    g.add_argument("--light", choices=("none", "point", "spot"), default="none",
                   help="add a Sollumz light to the drawable (default none)")
    g.add_argument("--light-pos", default="auto",
                   help="auto (centre of the glowing faces, else the model centre) or x,y,z in metres")
    g.add_argument("--light-color", default="auto",
                   help="auto (glow colour of the emissive material, else white) or r,g,b 0-1 or #rrggbb")
    g.add_argument("--light-intensity", type=float, default=2.0,
                   help="game intensity (default 2; Rockstar wall light 1, streetlight 32)")
    g.add_argument("--light-range", type=float, default=6.0, help="falloff distance in metres (default 6)")
    g.add_argument("--light-falloff-exp", type=float, default=32.0,
                   help="falloff exponent (default 32; Rockstar presets use 64-96)")
    g.add_argument("--light-cone", type=float, default=45.0,
                   help="spot: outer cone angle in degrees, 1-90 (default 45)")
    g.add_argument("--light-dir", default="0,0,-1", help="spot: direction x,y,z (default straight down)")
    g.add_argument("--corona", type=float, default=0.5,
                   help="corona (halo sprite) size, 0 = no corona (default 0.5)")
    g.add_argument("--corona-intensity", type=float, default=1.0)
    g.add_argument("--corona-only", action="store_true",
                   help="draw only the corona, do not light anything (cheap fake glow)")
    g.add_argument("--light-flash", choices=FLASH, default="constant", help="flicker pattern (default constant)")
    g.add_argument("--light-hours", default="always",
                   help="always, night (20:00-06:00) or H1-H2 in 24 h, e.g. 18-7")
    g.add_argument("--light-shadows", action="store_true", help="cast dynamic shadows (costly)")
    g.add_argument("--light-volume", type=float, default=0.0,
                   help="volume (visible light shaft / fog glow) intensity, 0 = off")
    if animated:
        g.add_argument("--light-bone", default="auto",
                       help="bone the light follows: auto (most weight on the glowing faces), root "
                            "(static) or a bone name")


def _floats(text, n, what, p):
    try:
        v = [float(x) for x in text.split(",")]
    except ValueError:
        v = []
    if len(v) != n:
        p.error(f"{what}: give {n} comma-separated numbers, got '{text}'")
    return v


def hours_bits(text):
    text = text.strip().lower()
    if text == "always":
        return ALL_HOURS
    if text == "night":
        text = "20-6"
    try:
        h1, h2 = (int(x) % 24 for x in text.split("-"))
    except ValueError:
        return None
    bits, h = 0, h1
    while True:  # hourN covers N-1:00 to N:00, bit N-1; bit h = hour h:00-h+1:00
        bits |= 1 << h
        h = (h + 1) % 24
        if h == h2:
            return bits
        if h == h1:
            return ALL_HOURS


def validate(p, a):
    if a.light == "none":
        return
    if a.light_pos != "auto":
        a.light_pos = _floats(a.light_pos, 3, "--light-pos", p)
    c = a.light_color.strip()
    if c.startswith("#") and len(c) == 7:
        a.light_color = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    elif c != "auto":
        a.light_color = _floats(c, 3, "--light-color", p)
    a.light_dir = _floats(a.light_dir, 3, "--light-dir", p)
    if Vector(a.light_dir).length < 1e-6:
        p.error("--light-dir must not be 0,0,0")
    if not 1 <= a.light_cone <= 90:
        p.error("--light-cone must be between 1 and 90 degrees")
    if a.light_intensity < 0 or a.light_range <= 0:
        p.error("--light-intensity must be >= 0 and --light-range > 0")
    if hours_bits(a.light_hours) is None:
        p.error("--light-hours: always, night or H1-H2 (e.g. 18-7)")


def _glow_faces(ob, glow):
    me = ob.data
    return [poly for poly in me.polygons if poly.material_index in glow]


def _bright_mean(img, max_side=64):
    w, h = img.size
    if not w or not h:
        return None
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    rgb = px.reshape(-1, 4)[:, :3]
    step = max(1, (w * h) // (max_side * max_side))
    rgb = rgb[::step]
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    bright = rgb[lum >= np.percentile(lum, 75)]
    return tuple(float(x) for x in (bright if len(bright) else rgb).mean(axis=0))


def plan(ob, a, glow, emission_color, base_color_image):
    """Work out position and colour BEFORE the materials are converted (that drops the emission data).
    glow = indices of the emissive materials. Returns a dict, or None without --light."""
    if a.light == "none":
        return None
    notes = []
    faces = _glow_faces(ob, glow) if glow else []
    mw = ob.matrix_world
    if a.light_pos != "auto":
        pos = Vector(a.light_pos)
        where = "given"
    elif faces:
        area = sum(f.area for f in faces) or 1.0
        pos = mw @ (sum((f.center * f.area for f in faces), Vector()) / area)
        where = f"centre of {len(faces)} glowing face(s)"
    else:
        corners = [mw @ Vector(c) for c in ob.bound_box]
        pos = sum(corners, Vector()) / 8
        where = "model centre (no glowing material)"
    color, src = (1.0, 1.0, 1.0), "white"
    if a.light_color != "auto":
        color, src = tuple(a.light_color), "given"
    elif glow:
        mat = ob.data.materials[min(glow)]
        c = emission_color(mat)
        img = base_color_image(mat)
        if c is not None and c != (1.0, 1.0, 1.0):
            color, src = c, f"emission colour of {mat.name}"
        elif img is not None and (m := _bright_mean(img)) is not None:
            color, src = m, f"bright pixels of {img.name}"
        elif c is not None:
            color, src = c, f"emission colour of {mat.name}"
    peak = max(color)
    if peak > 1e-4:
        color = tuple(min(1.0, x / peak) for x in color)  # hue only; brightness is --light-intensity
    bone = None
    if getattr(a, "light_bone", None) not in (None, "root"):
        bone = _pick_bone(ob, faces, a.light_bone)
    notes.append(f"light plan: {a.light} at ({pos.x:.3f}, {pos.y:.3f}, {pos.z:.3f}) [{where}], colour "
                 f"({', '.join(f'{x:.2f}' for x in color)}) [{src}]" + (f", follows bone {bone}" if bone else ""))
    return {"pos": pos, "color": color, "bone": bone, "notes": notes}


def _pick_bone(ob, faces, wanted):
    names = [vg.name for vg in ob.vertex_groups]
    if wanted != "auto":
        if wanted not in names:
            print(f"ERROR: --light-bone: no bone named {wanted} (vertex groups: {', '.join(names)})",
                  file=sys.stderr)
            sys.exit(2)
        return wanted
    if not names:
        return None
    verts = {i for f in faces for i in f.vertices} if faces else range(len(ob.data.vertices))
    total = {}
    for i in verts:
        for g in ob.data.vertices[i].groups:
            total[g.group] = total.get(g.group, 0.0) + g.weight
    if not total:
        return None
    return ob.vertex_groups[max(total, key=total.get)].name


def add(drawable, pl, a):
    """Create the light under the drawable. Returns notes."""
    if pl is None:
        return []
    props = sys.modules[SOLLUMZ + ".sollumz_properties"]
    bh = sys.modules[SOLLUMZ + ".tools.blenderhelper"]
    stype = props.LightType.SPOT if a.light == "spot" else props.LightType.POINT
    data = bpy.data.lights.new(name=f"{drawable.name}_light", type="SPOT" if a.light == "spot" else "POINT")
    data.sollum_type = stype
    obj = bh.create_blender_object(props.SollumType.LIGHT, f"{drawable.name}_light", data)
    obj.parent = drawable
    rot = Vector(a.light_dir).normalized().to_track_quat("-Z", "Y").to_matrix().to_4x4()
    obj.matrix_world = Matrix.Translation(pl["pos"]) @ rot

    data.color = pl["color"]
    lp = data.light_properties
    lp.intensity = a.light_intensity
    lp.falloff = a.light_range
    lp.falloff_exponent = a.light_falloff_exp
    lp.corona_size = a.corona
    lp.corona_intensity = a.corona_intensity
    lp.flashiness = a.light_flash.upper()
    lp.volume_intensity = a.light_volume
    if a.light == "spot":
        lp.cone_outer_angle = math.radians(a.light_cone)
        lp.cone_inner_angle = math.radians(a.light_cone) * 0.5
    fl = data.light_flags
    fl.corona_only = a.corona_only
    fl.cast_shadows = a.light_shadows
    fl.dynamic_shadows = a.light_shadows
    fl.draw_volume = a.light_volume > 0
    data.time_flags.total = str(hours_bits(a.light_hours))

    bound = ""
    if drawable.type == "ARMATURE":
        arm = drawable
        name = pl["bone"]
        if not name or name not in arm.data.bones:
            name = next((b.name for b in arm.data.bones if b.parent is None), None)
        if name is None:
            return ["light: the armature has no bones"]
        want = obj.matrix_world.copy()
        bpy.context.view_layer.update()
        bone_world = arm.matrix_world @ arm.data.bones[name].matrix_local
        obj.parent = None
        obj.matrix_basis = bone_world.inverted() @ want  # offset in bone space, as Sollumz stores it
        bh.add_child_of_bone_constraint(obj, arm, name)
        obj.parent = drawable
        obj.matrix_parent_inverse = Matrix()
        bpy.context.view_layer.update()
        drift = (obj.matrix_world.translation - want.translation).length
        bound = f", bone {name}" + (f" (WARNING: rest position off by {drift:.3f} m)" if drift > 1e-3 else "")

    return [f"light: {a.light}, intensity {a.light_intensity:g}, range {a.light_range:g} m, "
            f"falloff exp {a.light_falloff_exp:g}"
            + (f", cone {a.light_cone:g} deg" if a.light == "spot" else "")
            + (f", corona {a.corona:g}" if a.corona > 0 else ", no corona")
            + (" (corona only)" if a.corona_only else "")
            + (f", flicker {a.light_flash}" if a.light_flash != "constant" else "")
            + f", hours {a.light_hours}"
            + (", shadows" if a.light_shadows else "")
            + (f", volume {a.light_volume:g}" if a.light_volume > 0 else "")
            + f", flags {fl.total}, time flags {data.time_flags.total}{bound}"]


def read_back():
    """Lights present in the scene after a Sollumz import: list of short descriptions."""
    out = []
    for o in bpy.data.objects:
        if o.type == "LIGHT" and getattr(o.data, "sollum_type", "") not in ("", "sollumz_light_none"):
            lp = o.data.light_properties
            c = tuple(round(x, 2) for x in o.data.color)
            p = o.matrix_world.translation
            con = next((k for k in o.constraints if k.type == "COPY_TRANSFORMS" and k.subtarget), None)
            out.append(f"{o.data.type.lower()} at ({p.x:.2f}, {p.y:.2f}, {p.z:.2f}) intensity {lp.intensity:g} "
                       f"range {lp.falloff:g} corona {lp.corona_size:g} colour {c} flags {o.data.light_flags.total}"
                       + (f" bone {con.subtarget}" if con else ""))
    return out
