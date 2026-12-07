# Low-Poly Standards

Starting values; adjust to the target server.

## Triangle budget (LOD0)

| `--type` | Examples | Budget |
|----------|----------|--------|
| `tiny` | bottle, cup, phone, food | 300 – 3,000 |
| `small` | small sign, plush, box | 1,000 – 6,000 |
| `medium` | chair, table, bin, lantern | 3,000 – 12,000 |
| `large` | shop sign, cabinet, kiosk | 8,000 – 30,000 |
| `very-large` | structure, stage | 20,000 – 80,000 |

`scripts/validation/check_mesh.py --type <name>` checks against the upper value.

These budgets are sized for FiveM, which streams props of this size without trouble. For a
strict low-poly look or a crowded server, pass a lower `--max-tris`. A single GTA geometry is
limited to 65,535 vertices; split larger meshes by material so each part stays under it.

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
- Image-to-3D output: retopology or decimate, then rebake the texture.
