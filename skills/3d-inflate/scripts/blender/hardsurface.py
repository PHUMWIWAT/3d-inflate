"""Hard-surface helpers for weapons, tools and other machined props (Blender 4.2+ / 5.x).

Import from a build script that runs inside Blender:

    import sys; sys.path.insert(0, "<skill>/scripts/blender")
    import hardsurface as hs

Every builder works in metres and returns a new mesh object linked to the scene.
Profiles are side views drawn in the XZ plane (as if you traced a side-view picture of the
object, looking along +Y); thickness goes along Y, centred on Y = 0.

The usual recipe for one part:
    ob = hs.profile_prism("handle", outline, thickness=0.022, mat=WOOD)   # or blade / lathe / sweep / box
    hs.boolean(ob, cutter)                                               # optional holes and slots
    hs.finish(ob, bevel=0.004, segments=2)                               # chamfer + smooth-by-angle + weighted normals

API notes (checked against Blender 5.3):
- Auto Smooth is gone (4.1+). Smooth shading = polygon use_smooth plus Mesh.set_sharp_from_angle(angle);
  sharp edges live in the "sharp_edge" boolean edge attribute, bevel weights in "bevel_weight_edge".
- bmesh.ops.bevel uses OFFSET / SHARP / NONE enums; the Bevel *modifier* uses OFFSET / MITER_SHARP /
  FSTR_NONE. Do not mix them up.
- Boolean modifier solvers: FLOAT, EXACT (default), MANIFOLD (4.5+, fast, needs closed meshes).
- Modifiers are applied here without bpy.ops (new_from_object on the evaluated object), so the
  helpers work headless and keep custom normals.
"""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

__all__ = ["profile_prism", "blade", "lathe", "sweep", "box", "circle_pts", "rounded_rect_pts", "cleanup",
           "boolean", "join", "finish", "apply_modifiers", "transform", "tris", "palette_atlas"]


# ---------------------------------------------------------------- internals
def _to_object(name, bm, mat=None, matrix=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if matrix is not None:
        me.transform(matrix)
    if mat is not None:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _thick(t, i):
    return t[i] if isinstance(t, (list, tuple)) else t


# ---------------------------------------------------------------- shapes
def circle_pts(r, n=16, cx=0.0, cz=0.0, start=0.0):
    """Points of a circle (or an n-gon: n=6 gives a hexagon) in the XZ plane."""
    return [(cx + r * math.cos(start + 2 * math.pi * i / n), cz + r * math.sin(start + 2 * math.pi * i / n))
            for i in range(n)]


def rounded_rect_pts(x0, z0, x1, z1, r, n=3):
    """Rectangle with rounded corners (n points per corner) in the XZ plane."""
    pts = []
    for cx, cz, a0 in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def profile_prism(name, pts, thickness, mat=None, y=0.0, matrix=None):
    """Extrude a closed side-view outline [(x, z), ...] along Y.

    thickness may be one number or one value per point (tapering grips, wedge-shaped heads).
    Concave outlines are fine. Keep points in order around the outline, no repeats.
    """
    bm = bmesh.new()
    n = len(pts)
    front = [bm.verts.new((x, y - _thick(thickness, i) / 2, z)) for i, (x, z) in enumerate(pts)]
    back = [bm.verts.new((x, y + _thick(thickness, i) / 2, z)) for i, (x, z) in enumerate(pts)]
    bm.faces.new(front)
    bm.faces.new(back[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], front[j], back[j], back[i]))
    if isinstance(thickness, (list, tuple)):  # caps are no longer planar
        caps = [f for f in bm.faces if len(f.verts) > 4]
        bmesh.ops.triangulate(bm, faces=caps, quad_method="BEAUTY", ngon_method="BEAUTY")
    return _to_object(name, bm, mat, matrix)


def blade(name, pts, spine, edge_idx, grind, edge=0.0008, mat=None, matrix=None):
    """A blade with a flat grind: full `spine` thickness in the middle, a ground bevel `grind`
    metres wide along the outline, thinned to `edge` metres at the points in edge_idx.

    Points not in edge_idx keep the full thickness (spine, ricasso, tang).
    """
    bm = bmesh.new()
    n = len(pts)
    front = [bm.verts.new((x, -spine / 2, z)) for x, z in pts]
    back = [bm.verts.new((x, spine / 2, z)) for x, z in pts]
    f_cap = bm.faces.new(front)
    b_cap = bm.faces.new(back[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for cap in (f_cap, b_cap):
        bmesh.ops.inset_region(bm, faces=[cap], thickness=grind, depth=0.0, use_even_offset=True)
    for i in edge_idx:
        front[i].co.y = -edge / 2
        back[i].co.y = edge / 2
    return _to_object(name, bm, mat, matrix)


def lathe(name, prof, segs=16, mat=None, matrix=None, smooth=True):
    """Revolve a profile [(radius, z), ...] around Z. radius 0 makes a pole (closed end);
    an open end with radius > 0 gets a flat cap."""
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r <= 1e-7:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / segs),
                                        r * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            k2 = (k + 1) % segs
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[k], b[k2]))
            elif len(b) == 1:
                bm.faces.new((a[k], b[0], a[k2]))
            else:
                bm.faces.new((a[k], a[k2], b[k2], b[k]))
    for ring in (rings[0], rings[-1]):
        if len(ring) > 1:
            bm.faces.new(ring)
    for f in bm.faces:
        f.smooth = smooth
    return _to_object(name, bm, mat, matrix)


def sweep(name, path, radius, segs=8, mat=None, matrix=None, cap=True):
    """A round tube along a polyline [(x, y, z), ...]; radius may be one value or one per point.
    Good for bars, rods, wire handles, pipes and grip wraps."""
    path = [Vector(p) for p in path]
    bm = bmesh.new()
    rings = []
    prev_n = None
    for i, p in enumerate(path):
        if i == 0:
            t = (path[1] - p).normalized()
        elif i == len(path) - 1:
            t = (p - path[i - 1]).normalized()
        else:
            t = ((p - path[i - 1]).normalized() + (path[i + 1] - p).normalized()).normalized()
        if prev_n is None:
            up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            nrm = t.cross(up).normalized()
        else:  # parallel transport keeps the rings from twisting
            nrm = (prev_n - t * prev_n.dot(t)).normalized()
        prev_n = nrm
        bi = t.cross(nrm)
        r = radius[i] if isinstance(radius, (list, tuple)) else radius
        rings.append([bm.verts.new(p + r * (math.cos(2 * math.pi * k / segs) * nrm +
                                            math.sin(2 * math.pi * k / segs) * bi)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            k2 = (k + 1) % segs
            f = bm.faces.new((a[k], a[k2], b[k2], b[k]))
            f.smooth = True
    if cap:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    return _to_object(name, bm, mat, matrix)


def box(name, size, loc=(0, 0, 0), mat=None, rot=None):
    """Axis-aligned box of size (x, y, z) centred at loc; rot = Euler or Matrix (optional)."""
    bm = bmesh.new()
    m = Matrix.Translation(loc)
    if rot is not None:
        m = m @ (rot.to_matrix().to_4x4() if hasattr(rot, "to_matrix") else rot)
    m = m @ Matrix.Diagonal((*size, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    return _to_object(name, bm, mat)


# ---------------------------------------------------------------- operations
def apply_modifiers(ob):
    """Apply all modifiers without bpy.ops (works headless, keeps custom normals)."""
    if not ob.modifiers:
        return ob
    dg = bpy.context.evaluated_depsgraph_get()
    old = ob.data
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    ob.modifiers.clear()
    ob.data = me
    me.name = old.name
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return ob


def boolean(target, cutter, operation="DIFFERENCE", solver="EXACT", keep_cutter=False):
    """Cut (or UNION / INTERSECT) cutter into target and apply it. The cutter must be closed.
    Use a cutter a little larger than the cut so faces never sit exactly on each other."""
    md = target.modifiers.new("bool", "BOOLEAN")
    md.operation = operation
    md.object = cutter
    try:
        md.solver = solver
    except TypeError:
        pass
    cutter.hide_set(True)
    cutter.hide_render = True
    apply_modifiers(target)
    if not keep_cutter:
        me = cutter.data
        bpy.data.objects.remove(cutter)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    return target


def join(name, objs):
    """Join objects into one mesh object (materials merged). Returns the joined object."""
    bm = bmesh.new()
    mats = []
    for o in objs:
        me = o.data.copy()
        me.transform(o.matrix_world)
        remap = []
        for m in me.materials:
            if m is None or m.name not in [x.name for x in mats]:
                mats.append(m)
            remap.append([x.name if x else None for x in mats].index(m.name if m else None))
        for p in me.polygons:
            p.material_index = remap[p.material_index] if remap else 0
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    ob = _to_object(name, bm)
    for m in mats:
        ob.data.materials.append(m)
    return ob


def cleanup(ob, dist=1e-5):
    """Remove zero-area faces and zero-length edges, then triangulate n-gons.

    A bevel over boolean-cut geometry clamps some widths to zero and leaves degenerate faces; the
    glTF exporter's own triangulation of holed or concave n-gons can leave open edges. Doing both
    here, before the normals are set, keeps check_mesh.py happy."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.dissolve_degenerate(bm, dist=dist, edges=bm.edges[:])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=dist * 0.1)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4],
                          quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.dissolve_degenerate(bm, dist=dist, edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def finish(ob, bevel=0.0015, segments=1, angle=30.0, weighted=True, harden=False, profile=0.5):
    """Make a part read as a machined game asset:

    1. chamfer every edge sharper than `angle` degrees (Bevel modifier, limit ANGLE) so edges catch
       light instead of looking razor-thin;
    2. smooth shading split at the same angle (set_sharp_from_angle replaces Auto Smooth);
    3. Weighted Normal (keep_sharp) so big flat faces shade flat and the chamfers carry the curve.

    bevel: width in metres (0 = skip). Rule of thumb for props held in one hand: 1-2 mm on metal
    parts, 3-6 mm with 2-3 segments on grips you want rounded.
    """
    a = math.radians(angle)
    if bevel > 0:
        md = ob.modifiers.new("chamfer", "BEVEL")
        md.width = bevel
        md.segments = segments
        md.limit_method = "ANGLE"
        md.angle_limit = a
        md.profile = profile
        md.use_clamp_overlap = True
        md.miter_outer = "MITER_ARC"
        md.harden_normals = harden
        apply_modifiers(ob)
    cleanup(ob)
    me = ob.data
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=a)
    if weighted and not harden:
        md = ob.modifiers.new("wnormal", "WEIGHTED_NORMAL")
        md.keep_sharp = True
        md.mode = "FACE_AREA"
        md.weight = 50
        apply_modifiers(ob)  # replaces ob.data: do not reuse `me` after this
    ob.data.update()
    return ob


def transform(objs, matrix):
    """Bake a matrix into the mesh data of each object (used to lay a finished tool flat)."""
    for o in objs:
        o.data.transform(matrix)
        o.data.update()


def tris(objs):
    return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)


# ---------------------------------------------------------------- texture
def palette_atlas(objs, colours, png_path, name="palette", glow=(), cell_px=8, roughness=0.6):
    """Replace flat-colour materials with one palette texture (one swatch per material).

    colours: {material_name: "rrggbb"}. Materials named in `glow` stay separate (for an emissive
    shader). Every face's UVs land in the middle of its swatch, so any UV layout works.
    """
    names = [m for m in colours if m not in glow]
    n = max(1, math.ceil(math.sqrt(len(names))))
    size = n * cell_px
    img = bpy.data.images.new(name, size, size)
    pix = [1.0] * (size * size * 4)
    for idx, mname in enumerate(names):
        h = colours[mname]
        rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        cx, cy = idx % n, idx // n
        for yy in range(cy * cell_px, cy * cell_px + cell_px):
            for xx in range(cx * cell_px, cx * cell_px + cell_px):
                o = (yy * size + xx) * 4
                pix[o:o + 3] = rgb
    img.pixels = pix
    img.filepath_raw = png_path
    img.file_format = "PNG"
    img.save()
    img.pack()

    pal = bpy.data.materials.new(name)
    pal.use_nodes = True
    nt = pal.node_tree
    bsdf = next(nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = roughness
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    d = 0.25 / n
    offs = [(-d, -d), (d, -d), (d, d), (-d, d)]
    for o in objs:
        me = o.data
        old = [m.name if m else None for m in me.materials]
        keep = [bpy.data.materials[g] for g in glow if g in old]
        slots = [pal] + keep
        uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")
        idx_new = []
        for poly in me.polygons:
            mname = old[poly.material_index] if old else names[0]
            if mname in glow:
                c = (0.5, 0.5)
                idx_new.append([s.name for s in slots].index(mname))
            else:
                i = names.index(mname)
                c = ((i % n + 0.5) / n, (i // n + 0.5) / n)
                idx_new.append(0)
            for k, li in enumerate(poly.loop_indices):
                du, dv = offs[k % 4]
                uv.data[li].uv = (c[0] + du, c[1] + dv)
        me.materials.clear()
        for s in slots:
            me.materials.append(s)
        me.polygons.foreach_set("material_index", idx_new)
        me.update()
    return pal
