"""Build a stylised log with five glowing-spotted mushrooms as separate parts, ready to rig.

    blender -b -P examples/glow_mushroom_log/build_mushroom_log.py -- out/glow_mushroom_log

Writes <out>/mushroom_log.glb and <out>/mushroom_log_atlas.png. Z = 0 is the ground, front = -Y,
the open cut end of the log faces +X. Parts (origins at their pivots):

    mushroom_log_body          root, origin at bottom centre (static wood)
    mushroom_log_stem_<k>      origin where the stem leaves the log, parent: body
    mushroom_log_cap_<k>       origin at the top of its stem, parent: its stem

k = big, left, top, tiny, right. Two materials:
    mushroom_log_atlas   256x128 gradient atlas (cap red > orange > cream, stem, bark grain,
                         end-grain rings): smooth gradients instead of flat swatches, so the
                         shapes read soft
    mushroom_log_glow    the spots on the caps; emission, exported with --emissive auto
Smooth shading everywhere except the sharp rim where the bark meets the cut end grain.
"""

import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

SEED = 7
L, R = 0.70, 0.20            # log length (X) and radius
LOG_SIDES, LOG_SEGS = 16, 5
GLOW = (1.0, 0.80, 0.34)     # warm spot glow

# atlas bands (v ranges, rows of a 256x128 image; v = 0 is the bottom row)
CAP_V, STEM_V, BARK_V, END_V = (0.02, 0.23), (0.27, 0.48), (0.52, 0.73), (0.77, 0.98)

# name, x along the log, angle from the top toward the front (deg, + = front),
# top offset from the base, bend control offset, cap radius, stem radius
MUSHROOMS = [
    ("big",   -0.16, -35, (-0.07, 0.05, 0.52), (0.03, 0.00, 0.24), 0.21, 0.042),
    ("left",  -0.30,  68, (-0.17, -0.06, 0.22), (-0.11, -0.07, 0.03), 0.11, 0.026),
    ("top",    0.04,  12, (0.00, -0.015, 0.09), (0.00, -0.01, 0.045), 0.10, 0.024),
    ("tiny",  -0.06,  30, (0.01, -0.02, 0.05), (0.00, -0.01, 0.025), 0.042, 0.011),
    ("right",  0.22, -28, (0.07, 0.03, 0.15), (0.00, 0.00, 0.08), 0.066, 0.015),
]
SPOTS = {"big": 14, "left": 8, "top": 8, "tiny": 3, "right": 5}


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c0, c1, t):
    return tuple(lerp(a, b, t) for a, b in zip(c0, c1))


def ramp(stops, t):
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            k = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
            k = k * k * (3 - 2 * k)
            return mix(c0, c1, k)
    return stops[-1][1]


def srgb_to_linear(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# --------------------------------------------------------------------------- atlas

CAP_STOPS = [(0.0, (0.62, 0.05, 0.24)), (0.30, (0.82, 0.12, 0.34)), (0.50, (0.88, 0.20, 0.36)),
             (0.56, (0.95, 0.62, 0.26)), (0.70, (0.98, 0.72, 0.34)), (0.76, (0.97, 0.90, 0.74)),
             (0.90, (0.98, 0.93, 0.80)), (0.95, (0.86, 0.75, 0.60)), (1.0, (0.80, 0.68, 0.54))]
STEM_STOPS = [(0.0, (0.74, 0.62, 0.50)), (0.35, (0.92, 0.86, 0.76)), (1.0, (0.98, 0.95, 0.88))]


def atlas_pixels(w=256, h=128):
    rnd = random.Random(SEED)
    streak = [rnd.uniform(-1, 1) for _ in range(h)]
    px = []
    for y in range(h):
        v = (y + 0.5) / h
        for x in range(w):
            u = (x + 0.5) / w
            if v < 0.25:                                   # cap: centre -> rim -> underside
                c = ramp(CAP_STOPS, u)
            elif v < 0.5:                                  # stem: base -> top
                c = ramp(STEM_STOPS, u)
            elif v < 0.75:                                 # bark: grain streaks along the log
                s = streak[y] * 0.5 + 0.5 * math.sin(u * 9.0 + y * 1.7) * 0.3
                c = mix((0.58, 0.33, 0.16), (0.80, 0.52, 0.28), 0.5 + 0.45 * s)
                if abs(streak[y]) > 0.85:                  # a few dark grooves
                    c = mix(c, (0.40, 0.21, 0.10), 0.6)
            else:                                          # end grain: rings, then bark rim
                if u > 0.90:
                    c = mix((0.78, 0.50, 0.26), (0.62, 0.36, 0.18), (u - 0.9) / 0.1)
                else:
                    ring = 0.5 + 0.5 * math.cos(u * math.pi * 2 * 5.5)
                    base = mix((0.93, 0.82, 0.60), (0.88, 0.74, 0.50), u)
                    c = mix(base, (0.78, 0.60, 0.38), ring ** 6 * 0.8)
                    if u < 0.05:
                        c = mix(c, (0.70, 0.52, 0.32), 0.5)
            px += [*srgb_to_linear(c), 1.0]
    return px


def make_materials(out_dir):
    img = bpy.data.images.new("mushroom_log_atlas", 256, 128)
    img.pixels = atlas_pixels()
    img.filepath_raw = os.path.join(out_dir, "mushroom_log_atlas.png")
    img.file_format = "PNG"
    img.save()
    atlas = bpy.data.materials.new("mushroom_log_atlas")
    atlas.use_nodes = True
    nt = atlas.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.75

    glow = bpy.data.materials.new("mushroom_log_glow")
    glow.use_nodes = True
    g = next(n for n in glow.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    g.inputs["Base Color"].default_value = (*GLOW, 1.0)
    g.inputs["Emission Color"].default_value = (*GLOW, 1.0)
    g.inputs["Emission Strength"].default_value = 6.0
    g.inputs["Roughness"].default_value = 0.4
    return atlas, glow


# --------------------------------------------------------------------------- helpers

def finish(name, bm, mats, origin, parent=None, sharp_edges=()):
    """bm is in world space; the object origin goes to `origin`."""
    bmesh.ops.translate(bm, verts=bm.verts, vec=-Vector(origin))
    for f in bm.faces:
        f.smooth = True
    for e in sharp_edges:
        e.smooth = False
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = origin
    if parent is not None:
        bpy.context.view_layer.update()
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def set_uvs(bm, uv_of_vert, faces=None):
    """uv_of_vert(face, vert) -> (u, v) per loop."""
    uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
    for f in faces if faces is not None else bm.faces:
        for lp in f.loops:
            lp[uv].uv = uv_of_vert(f, lp.vert)


def band(rng, t):
    return lerp(rng[0], rng[1], min(1.0, max(0.0, t)))


# --------------------------------------------------------------------------- log

def log_radius(theta, x):
    return R * (1.0 + 0.035 * math.sin(3 * theta + 4.0 * x) + 0.02 * math.sin(7 * theta + 1.3))


def build_log():
    """Faceted-but-smooth bark tube; both ends cut with a bark rim and recessed end grain."""
    bm = bmesh.new()
    n = LOG_SIDES
    xs = [lerp(-L / 2, L / 2, i / (LOG_SEGS - 1)) for i in range(LOG_SEGS)]
    ang = [2 * math.pi * i / n for i in range(n)]

    def p(theta, x, scale=1.0, dx=0.0):
        r = log_radius(theta, x) * scale
        return Vector((x + dx, math.sin(theta) * r, math.cos(theta) * r))

    rings = [[bm.verts.new(p(a, x)) for a in ang] for x in xs]
    bark = []
    for i in range(LOG_SEGS - 1):
        for j in range(n):
            j2 = (j + 1) % n
            f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
            bark.append((f, i, j))
    uv = bm.loops.layers.uv.new("UVMap")
    for f, i, j in bark:                       # u along the log, v around it (no wrap seam)
        for lp in f.loops:
            k = rings[i].index(lp.vert) if lp.vert in rings[i] else rings[i + 1].index(lp.vert)
            ii = i if lp.vert in rings[i] else i + 1
            jj = k if not (j == n - 1 and k == 0) else n
            lp[uv].uv = (ii / (LOG_SEGS - 1), band(BARK_V, jj / n))

    sharp = []
    for side, outer in ((1, rings[-1]), (-1, rings[0])):
        x = xs[-1] if side > 0 else xs[0]
        rim = [bm.verts.new(p(a, x, 0.86, side * 0.004)) for a in ang]
        inner = [bm.verts.new(p(a, x, 0.82, -side * 0.012)) for a in ang]
        mids = [[bm.verts.new(p(a, x, s, -side * (0.012 + d))) for a in ang]
                for s, d in ((0.55, 0.004), (0.25, 0.008))]
        centre = bm.verts.new((x - side * 0.022, 0.0, 0.0))
        loops = [outer, rim, inner] + mids
        us = [1.0, 0.93, 0.88, 0.55, 0.25]
        faces = []
        for a_ring, b_ring, ua, ub in zip(loops, loops[1:], us, us[1:]):
            for j in range(n):
                j2 = (j + 1) % n
                quad = (a_ring[j], a_ring[j2], b_ring[j2], b_ring[j])
                f = bm.faces.new(quad if side > 0 else tuple(reversed(quad)))
                faces.append((f, {a_ring[j]: ua, a_ring[j2]: ua, b_ring[j]: ub, b_ring[j2]: ub}))
        last = mids[-1]
        for j in range(n):
            tri = (last[j], last[(j + 1) % n], centre)
            f = bm.faces.new(tri if side > 0 else tuple(reversed(tri)))
            faces.append((f, {last[j]: 0.25, last[(j + 1) % n]: 0.25, centre: 0.0}))
        for f, us_of in faces:
            for lp in f.loops:
                lp[uv].uv = (us_of[lp.vert], band(END_V, 0.5))
        for j in range(n):                     # sharp where the bark turns into the cut end
            e = bm.edges.get((outer[j], outer[(j + 1) % n]))
            if e:
                sharp.append(e)
            e = bm.edges.get((inner[j], inner[(j + 1) % n]))
            if e:
                sharp.append(e)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.material_index = 0
    return bm, sharp


# --------------------------------------------------------------------------- mushrooms

def frame_from(t, up_hint=Vector((0, 0, 1))):
    t = t.normalized()
    side = up_hint.cross(t)
    if side.length < 1e-4:
        side = Vector((1, 0, 0)).cross(t)
    side.normalize()
    return side, t.cross(side)


def bezier(b, c, e, t):
    return b * (1 - t) ** 2 + c * 2 * (1 - t) * t + e * t * t


def build_stem(base, ctrl, top, r, cap_r):
    """Bent, tapered tube from inside the log to inside the cap, closed at both ends."""
    bm = bmesh.new()
    sides, segs = 8, 7
    rings, us = [], []
    end = top + (top - ctrl).normalized() * min(0.03, cap_r * 0.25)   # pokes into the cap
    for i in range(segs + 1):
        t = i / segs
        pt = bezier(base, ctrl, end, t)
        tan = bezier(base, ctrl, end, min(1, t + 0.01)) - bezier(base, ctrl, end, max(0, t - 0.01))
        a, b = frame_from(tan, Vector((0, 1, 0)) if abs(tan.normalized().z) > 0.9 else Vector((0, 0, 1)))
        rad = r * (1.55 - 0.55 * min(1, t * 3.5)) * (1 - 0.12 * math.sin(math.pi * t)) * (1 + 0.15 * t ** 4)
        rings.append([bm.verts.new(pt + (a * math.cos(2 * math.pi * k / sides)
                                         + b * math.sin(2 * math.pi * k / sides)) * rad)
                      for k in range(sides)])
        us.append(t)
    uv = bm.loops.layers.uv.new("UVMap")
    for i in range(segs):
        for k in range(sides):
            k2 = (k + 1) % sides
            f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            for lp in f.loops:
                lp[uv].uv = (us[i] if lp.vert in rings[i] else us[i + 1], band(STEM_V, 0.5))
    for ring, u in ((rings[0], 0.0), (rings[-1], 1.0)):
        f = bm.faces.new(ring)
        for lp in f.loops:
            lp[uv].uv = (u, band(STEM_V, 0.5))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# cap profile: (radius fraction, height as a fraction of cap radius, atlas u)
CAP_PROFILE = [(0.00, 0.50, 0.00), (0.28, 0.47, 0.22), (0.52, 0.38, 0.44), (0.72, 0.27, 0.64),
               (0.88, 0.16, 0.80), (0.99, 0.06, 0.87), (1.03, -0.01, 0.90), (0.96, -0.05, 0.95),
               (0.70, -0.01, 0.97), (0.40, 0.03, 1.00), (0.12, 0.05, 1.00), (0.00, 0.05, 1.00)]
TOP_RINGS = 6   # profile entries 0..5 are the top surface


def cap_top_height(rf):
    pts = CAP_PROFILE[:TOP_RINGS]
    for (r0, z0, _), (r1, z1, _) in zip(pts, pts[1:]):
        if rf <= r1:
            return lerp(z0, z1, (rf - r0) / (r1 - r0))
    return pts[-1][1]


def wave(theta, rf, phase):
    return (1 + rf * (0.06 * math.sin(5 * theta + phase) + 0.03 * math.sin(9 * theta + 2 * phase)),
            rf * 0.035 * math.sin(4 * theta + phase * 1.7))


def build_cap(origin, up, r, rnd, n_spots):
    """Wide wavy cap (top dome, thick rim, underside) plus raised glowing spots."""
    bm = bmesh.new()
    sides = 16 if r > 0.06 else 12
    phase = rnd.uniform(0, 6.28)
    spin = rnd.uniform(0, 6.28)
    rot = Vector((0, 0, 1)).rotation_difference(up.normalized()).to_matrix() @ Matrix.Rotation(spin, 3, "Z")

    def place(local):
        return origin + rot @ local

    uv = bm.loops.layers.uv.new("UVMap")
    rings = []
    for rf, zf, _u in CAP_PROFILE:
        if rf == 0.0:
            rings.append(None)
            continue
        ring = []
        for k in range(sides):
            th = 2 * math.pi * k / sides
            wr, wz = wave(th, rf, phase)
            ring.append(bm.verts.new(place(Vector((math.cos(th) * rf * r * wr, math.sin(th) * rf * r * wr,
                                                   (zf + wz) * r - 0.04 * r)))))
        rings.append(ring)
    top_c = bm.verts.new(place(Vector((0, 0, CAP_PROFILE[0][1] * r - 0.04 * r))))
    bot_c = bm.verts.new(place(Vector((0, 0, CAP_PROFILE[-1][1] * r - 0.04 * r))))

    def put(f, us):
        f.material_index = 0
        for lp in f.loops:
            lp[uv].uv = (us[lp.vert], band(CAP_V, 0.5))

    first, last = rings[1], rings[-2]
    for k in range(sides):
        k2 = (k + 1) % sides
        put(bm.faces.new((top_c, first[k], first[k2])), {top_c: 0.0, first[k]: CAP_PROFILE[1][2], first[k2]: CAP_PROFILE[1][2]})
        put(bm.faces.new((bot_c, last[k2], last[k])), {bot_c: 1.0, last[k]: 1.0, last[k2]: 1.0})
    for i in range(1, len(rings) - 2):
        a, b = rings[i], rings[i + 1]
        ua, ub = CAP_PROFILE[i][2], CAP_PROFILE[i + 1][2]
        for k in range(sides):
            k2 = (k + 1) % sides
            put(bm.faces.new((a[k], b[k], b[k2], a[k2])), {a[k]: ua, a[k2]: ua, b[k]: ub, b[k2]: ub})
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # glowing spots: little closed lenses sitting on the top surface, spread out (no overlaps)
    placed = []
    tries = 0
    while len(placed) < n_spots and tries < 400:
        tries += 1
        rf = rnd.uniform(0.12, 0.78)
        th = rnd.uniform(0, 2 * math.pi)
        size = r * rnd.uniform(0.07, 0.11) * (1.2 if rf > 0.5 else 1.0)
        pos2 = Vector((math.cos(th) * rf * r, math.sin(th) * rf * r))
        if any((pos2 - q).length < (size + s2) * 1.35 for q, s2 in placed):
            continue
        placed.append((pos2, size))
        wr, wz = wave(th, rf, phase)
        z = (cap_top_height(rf) + wz) * r - 0.04 * r
        local = Vector((pos2.x * wr, pos2.y * wr, z))
        dz = (cap_top_height(min(1, rf + 0.02)) - cap_top_height(max(0, rf - 0.02))) / 0.04
        n_local = Vector((-math.cos(th) * dz, -math.sin(th) * dz, 1.0)).normalized()
        spot(bm, place(local), rot @ n_local, size, uv)
    return bm


def spot(bm, centre, normal, size, uv):
    """Closed lens: domed top, flat bottom sunk into the cap. 6 sides, 12 triangles."""
    a, b = frame_from(normal, Vector((0, 0, 1)) if abs(normal.z) < 0.9 else Vector((1, 0, 0)))
    ring = [bm.verts.new(centre + normal * size * 0.12 + (a * math.cos(t) + b * math.sin(t)) * size)
            for t in (2 * math.pi * k / 6 for k in range(6))]
    top = bm.verts.new(centre + normal * size * 0.42)
    bottom = bm.verts.new(centre - normal * size * 0.35)
    faces = []
    for k in range(6):
        faces.append(bm.faces.new((ring[k], ring[(k + 1) % 6], top)))
        faces.append(bm.faces.new((ring[(k + 1) % 6], ring[k], bottom)))
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    for f in faces:
        f.material_index = 1
        for lp in f.loops:
            lp[uv].uv = (0.5, 0.5)


# --------------------------------------------------------------------------- main

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.abspath(argv[0] if argv else "out/glow_mushroom_log")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True)
    atlas, glow = make_materials(out)
    rnd = random.Random(SEED)

    log_bm, sharp = build_log()
    lift = -min(v.co.z for v in log_bm.verts)          # rest the log on the ground
    bmesh.ops.translate(log_bm, verts=log_bm.verts, vec=Vector((0, 0, lift)))
    body = finish("mushroom_log_body", log_bm, [atlas], (0, 0, 0), sharp_edges=sharp)

    for name, x, phi_deg, top_off, ctrl_off, cap_r, stem_r in MUSHROOMS:
        phi = math.radians(phi_deg)
        theta = -phi                                    # log_radius angle: from +Z toward +Y
        surf_r = log_radius(theta, x)
        normal = Vector((0, -math.sin(phi), math.cos(phi)))
        surface = Vector((x, 0, lift)) + normal * surf_r
        base = surface - normal * 0.03                  # starts inside the wood
        top = surface + Vector(top_off)
        ctrl = surface + Vector(ctrl_off)
        stem = finish(f"mushroom_log_stem_{name}", build_stem(base, ctrl, top, stem_r, cap_r),
                      [atlas], surface, parent=body)
        up = ((top - ctrl).normalized() * 0.35 + Vector((0, 0, 1)) * 0.65).normalized()
        finish(f"mushroom_log_cap_{name}", build_cap(top, up, cap_r, rnd, SPOTS[name]),
               [atlas, glow], top, parent=stem)

    # centre the whole prop's footprint on the origin: move the body's mesh, and its child stems
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    shift = Vector((-(min(p.x for p in pts) + max(p.x for p in pts)) / 2,
                    -(min(p.y for p in pts) + max(p.y for p in pts)) / 2, 0))
    body.data.transform(Matrix.Translation(shift))
    for ch in body.children:
        ch.location += shift

    path = os.path.join(out, "mushroom_log.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True)
    tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons)
    print(f"parts: {len([o for o in bpy.data.objects if o.type == 'MESH'])}, triangles: {tris}")
    print(f"wrote: {path}")


if __name__ == "__main__":
    main()
