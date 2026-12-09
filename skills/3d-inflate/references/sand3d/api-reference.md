# Sand3D API reference (sand3d 1.7.0)

Generated from the installed package with `inspect` (signature and first docstring paragraph),
so names and defaults are real for this version. Re-generate after an upgrade:
`python scripts/sand3d/api_reference.py > references/sand3d/api-reference.md`.
How often each call is used in real programs, with keywords and an example call: `api-usage.md`.
Full docs: https://sand3d.sandflow.ai/ (reference pages per group). Lengths are in the program
unit (millimetres by default, see `units`); angles in degrees.

## Solids

| Call | What it does |
|------|--------------|
| `body(name, plan, top, bottom, n=2)` | Solid along Y from its views, where they draw it: plan (y, width), side top and bottom (y, z) or numbers; superellipse sections. |
| `box(name, w, d, h)` | On Z = 0, centred in X and Y. |
| `cone(name, d, h, d2=0)` | Along Z, from Z = 0. |
| `cylinder(name, d, h)` | Along Z, from Z = 0. |
| `dome(name, d, h)` | Cap on Z = 0. |
| `extrude(name, profile, h=None, taper=0, twist=0, both=False, h2=None, on=None, until=None)` | Prism up Z (taper > 0 narrows it upward), or `until` a plane or solid; on a face, by `on`. |
| `helix(d, pitch, h, left=False)` | Coil path up Z. |
| `hull(name, points)` | Closed convex hull of points, where they are given, with crisp planar faces. |
| `loft(name, *sections, follow=False, loop=False, tip='round', rings=0)` | Through placed sections, capped; loop: a ring. |
| `revolve(name, profile, angle=360)` | X radius, Y height, turned about Z. |
| `sphere(name, d)` | On Z = 0. |
| `spiral(d, d2, turns, h=0, left=False)` | Spiral path from diameter d to d2, geometrically, rising h over turns turns. |
| `sweep(name, profile, path, scale=1, twist=0, frenet=False, *, tip='round', rings=0)` | Profile along a path. |
| `torus(name, d, d_wire)` | Ring about Z, on Z = 0. |
| `tube(name, d, d_in, h)` | Along Z, from Z = 0. |
| `wedge(name, w, d, h, top=0)` | Box narrowed on top. |
| `wire(name, path, d, closed=None, fillet=0, *, tip='round', rings=0)` | Round wire along a path: (x, y, z) points, a spline, an arc, a helix; fillet rounds the corners of points, d / 2 at least. |

## Profiles and paths

| Call | What it does |
|------|--------------|
| `arc(center=(0, 0), r=1, start=0, end=360, *, through=None, to=None)` | Arc from start to end, anticlockwise if end > start: a path, or a poly run. |
| `circle(d)` | Centred. |
| `ellipse(w, d)` | Centred. |
| `mirror(p, flip='x')` | Plus its image, `flip` negated. |
| `offset(p, t)` | Grown by `t`. |
| `poly(pts, fillet=0, chamfer=0)` | Outline through points, arcs, splines. |
| `polygon(n, d)` | Regular polygon, corner on +X. |
| `rect(w, d, r=0, chamfer=0)` | Centred; corners rounded or cut. |
| `slot(l, d)` | Round-ended slot along X. |
| `spline(pts, closed=False, tangents=None, loop=False)` | Smooth curve; closed: a profile; loop: a ring path. |
| `station(z, w, d, x=0, y=0, n=2, taper=0)` | Loft section at height z; n and taper as superellipse. |
| `stroke(path, t)` | A band t wide along an open path, centred on it: a closed outline. |
| `superellipse(w, d, n=2, taper=0)` | Ellipse (n=2) to box (n=4); taper narrows its +Y side, an egg. |
| `tangent_arc(to)` | Poly run: arc leaving tangent. |
| `text(s, size, font=None)` | Centred outline. |
| `wrap(*profiles)` | Convex outline round profiles. |

## Edits

| Call | What it does |
|------|--------------|
| `bend(ob, angle, axis='+Y', toward='+Z', *, step=None)` | Curl along its own axis toward a perpendicular direction, angle in degrees. |
| `blend(ob, *others, r, step=None)` | Fuse others in, creases filled to about radius r on voxels of r / 5; its faces are all blend. |
| `chamfer(ob, d, edges='all', d2=None, angle=None)` | Bevel named edges. |
| `copy(ob, name=None)` | Copy with joints. A string names a single object. Lists copy in order and accept only a dict to rename parts and joints. |
| `cut(ob, *tools)` | Subtract tools. |
| `delete(ob)` | Remove it. |
| `dent(ob, points, r, depth, *, coords='local')` | Press hollows at points. |
| `displace(ob, amount, size, noise='perlin', octaves=1, seed=0, direction='normal', fade=None, *, faces=None, coords='local', step=None)` | Push the surface out and in by up to amount, features size across: noise perlin cells ridged turbulence or a callable; direction normal, radial or "+Z"…; ... |
| `fillet(ob, r, edges='all')` | Round named edges. |
| `hole(ob, d, on=(0, 0), depth=None, cbore=None, csk=None)` | On frames or points: through, or `depth` deep. |
| `intersect(ob, tool)` | Keep the common part. |
| `join(ob, *others)` | Fuse others in; ob's material wins: group keeps each its own. |
| `lay(ob, over, reach=None, *, step=None)` | Seat a placed part on a surface: every point keeps its height above the part's own Z = 0 plane, measured from the surface of `over` under it. |
| `merge(*obs)` | No boolean. |
| `pocket(ob, profile, depth=None, on=None)` | Profile cut in from a face. |
| `scale(ob, s)` | About its origin; a group or an assembly whole, by one factor s > 0. |
| `seat(host, part)` | Take out of host the volume part fills, as it sits at rest; part untouched. |
| `shell(ob, t, open=None)` | Hollow; open named faces, or the flat faces looking "+Y", "-X +X". |
| `soften(ob, r, angle=30)` | Round all sharp edges. |
| `split(ob, frame, keep='above')` | By a frame's plane. |
| `taper(ob, s, axis='+Y')` | Scale sections across its own axis, from 1 at the near end to ratio s > 0. |
| `twist(ob, angle, axis='+Y', *, step=None)` | Turn sections about its own axis, right handed, angle in degrees at the far end. |

## Frames and placement

| Call | What it does |
|------|--------------|
| `Frame(origin=(0, 0, 0), normal=(0, 0, 1), up=None)` | A place to build on. |
| `Frames(iterable=(), /)` | Frames, as the distributors give them: the list moves, turns and offsets as one frame does, each frame along its own axes — on a ring, X points outward. ... |
| `along(path, pitch=None, count=None, spin=0, span=(0, 1))` | Along a path. |
| `at(ob, x=None, y=None, z=None, rx=None, ry=None, rz=None, on=None, anchor=None, *, scale=None)` | Place it: set what is given, keep the rest; anchor: "-Z", "+Y-Z"…. |
| `bbox(ob, which)` | Frame on its bounding box: a side "+X", an edge "+X-Y", a corner "+X-Y+Z". |
| `branches(length, d, levels=3, children=3, attach=(0.45, 0.9), angle=45, azimuth=137.508, length_ratio=0.55, diameter_ratio=0.55, tip_ratio=0.15, jitter=0, seed=0, on=None, wander=0, droop=0, *, step=None)` | Depth-first axes and leaf-tip frames, straight or smoothly curved. |
| `grid(nx, ny=1, px=0, py=0, stagger=False, on=None)` | On a grid. |
| `local(ob, x=0, y=0, z=0, rx=0, ry=0, rz=0)` | Frame at (x, y, z) of its own space, turned (rx, ry, rz) degrees. |
| `phyllotaxis(n, d, h=0, angle=137.508, on=None)` | Frames on a disc, or facing out from a cylinder when h > 0. |
| `ring(n, r, start=0, angle=360, on=None)` | On a circle. |
| `scatter(n, size, seed=0, surface=False, on=None)` | Evenly spread radial frames inside an ellipsoid or on its surface. |
| `snap(targets, points, direction=None)` | On a surface. |
| `transform(ob, x=0, y=0, z=0, rx=0, ry=0, rz=0, mirror=None)` | Move it by, as a parent would; its placement, not its mesh. |
| `vary(value, spread, n, seed=0)` | Values within spread of value, most near it. |

## Assembly

| Call | What it does |
|------|--------------|
| `Handle(root, **anchors)` | Root and anchors. |
| `assembly(name, *children, **anchors)` | Parts and anchors. |
| `attach(handle, name, *children)` | A detail, under a handle. |
| `empty_scene()` | Fresh scene. |
| `export(root, path, colors='material', *, trace=None)` | Write meshes and supported sand3d lights in metres. |
| `facets(n=None, smooth=<default>)` | Segments per full turn: a whole number from 3, or "auto". |
| `group(name, *children)` | Parent of children. |
| `units(name=None)` | Length unit: "mm" (default), "cm", "m". |

## Joints

| Call | What it does |
|------|--------------|
| `joint(name, child, on, kind='revolute', axis='normal', range=None, follows=None, ratio=1)` | How child moves on the part on was read on: revolute (range in degrees), continuous (no range), prismatic (range in the unit), free (no axis, no range); ... |
| `pose(ob, value, joint=None)` | Move the mechanism: that joint to value (degrees or the unit), an error outside its range; what it carries follows; joint= when child has two. |

## Materials

| Call | What it does |
|------|--------------|
| `material(ob, kind, color=None, roughness=None, metallic=None, opacity=None, emission=None, absorb=None, absorb_distance=None, thickness='auto', ior=None, transmission=None, scatter=None, scatter_distance=None, scatter_anisotropy=None)` | Kind: oak walnut pine birch steel brushed_steel chrome aluminium brass copper painted_metal plastic glossy_plastic rubber glass ceramic fabric velvet ... |

## Shading and resolution

| Call | What it does |
|------|--------------|
| `smooth(ob, angle=55)` | Shade a part smooth, keeping sharp the edges its faces turn by more than `angle`. |

## Lights

| Call | What it does |
|------|--------------|
| `light(name, kind='point', lm=None, lux=None, color='#ffffff', angle=None, blend=None, shadow=True, size=None)` | Kind: point spot sun ambient; lm lumens (point, spot; 800), lux (sun 100 000, ambient 10 000); shines along its own -Z |

## Fields and noise

| Call | What it does |
|------|--------------|
| `field(name, size, density, *, cell, level=0, min_component_cells=3)` | Closed level surface; see docs/api.md for sampling and array contracts. |
| `noise(x, y, z, seed=0, kind='perlin')` | Float64 noise in [-1, 1]; scalars or broadcastable arrays. |
| `waves(wavelength, direction=None, centers=None, sharpness=0, spread=0, decay=None, phase=0, seed=0)` | Return a bounded scalar/array height field in local XY, in program units. |

## Fills

| Call | What it does |
|------|--------------|
| `fill(name, container, level, clearance=None)` | Make the bounded voids below level; negative clearance overlaps the walls. |

## Tufts

| Call | What it does |
|------|--------------|
| `tufts(name, sites, height, width, blades=5, lean=20, direction=None, shape='blade', seed=0)` | One mesh, rooted at Frames in their shared parent space. |

## Ready-made parts

| Call | What it does |
|------|--------------|
| `gear(name, teeth, module, width, bore=0, angle=20)` | Involute spur gear. |
| `knurl(name, d, h, pitch=None, straight=False)` | Knurled grip; pitch 1 mm by default. |
| `thread(name, d, length, pitch, left=False)` | Threaded rod. |

## Other

| Call | What it does |
|------|--------------|
| `fingerprint()` | Digest of the source. |

