# Low-Poly Standards

Rules for game-ready props; the triangle count is chosen per job.

## Triangle count (LOD0)

There is no fixed budget per asset type. Size and detail do not track each other: a small prop
may need fine detail and a big sign may need very little, and FiveM handles dense props well.
Pick the count per job:

- Use the user's or server's number when there is one, and pass it as `--max-tris N`.
- Otherwise build for the look: enough triangles for a clean silhouette and the requested
  detail, no more. Detail smaller than what is visible at play distance goes into the texture.
- Hard engine limit: one GTA geometry holds at most 65,535 vertices. Split bigger meshes by
  material so each part stays under it.

`scripts/validation/check_mesh.py --max-tris N` fails a model over N; without it the count is only
reported.

LODs (when made): LOD1 ≈ 50%, LOD2 ≈ 25%, Very Low ≈ 10% of LOD0.

## Units, origin, orientation

- 1 Blender unit = 1 m = 1 GTA unit. Model at real size.
- Origin at the bottom centre; lowest point at Z = 0; centred in X/Y.
- Z up; the front faces −Y in Blender.
- Apply all transforms before export.
- Check size against the 1.818 m player (`scale/README.md`).

## Topology

- Triangles or quads only; no n-gons at export.
- Manifold (no open edges) for solid objects. Flat signs/cards may be open on purpose.
- No duplicate vertices, zero-area faces or overlapping faces.
- Consistent winding; normals point outward.
- Hard edges via sharp edges / split normals, not extra geometry.
- Detail smaller than what is visible at play distance goes into the texture, not the mesh.

## Reducing polys

- Inflate: fewer edge points and a larger interior max area first; decimate last.
- Procedural: lower segment counts on cylinders, spheres and revolves.
- Decimate (Collapse) with boundary/outline vertices protected; check the silhouette after.
- Image-to-3D output: `scripts/blender/image_to_3d_cleanup.py --max-tris N --rebake` (decimate, new
  UVs, colour + normal map baked from the dense mesh; `image-to-3d.md`).
