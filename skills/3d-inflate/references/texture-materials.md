# Textures and Materials

## Textures

| Topic | Standard |
|-------|----------|
| Size | Power of two: 128 / 256 / 512 / 1024. Props should not exceed 1024 |
| Format in YTD | DDS — DXT1 (no alpha), DXT5 (with alpha). The FiveM export script writes DXT1/BC1 with mips (`scripts/export/dds.py`) and embeds it in the ydr |
| Count | One texture per prop when possible (atlas) |
| Alpha | Only when needed; bleed edge colours 4–8 px past the alpha |
| Mipmaps | On |
| Texel density | Even across the whole asset |

## UVs

- One UV set (`UVMap`), all coordinates within 0..1.
- No unintended overlaps (mirrored halves sharing UVs on purpose is fine).
- Inflate fronts use a planar projection of the source image (`inflate-workflow.md`).
- Leave a few pixels of padding between islands so mipmaps do not bleed.
- Exception: repeating PBR materials (`apply_pbr.py`) tile on purpose, so their UVs go outside
  0..1. Check those models with `check_mesh.py --allow-uv-tiling`.

## PBR materials

Real surfaces (wood, metal, stone) come from ambientCG (CC0) and go only on the parts that need
them; the rest keeps the palette. Steps, tiling and FiveM limits: `pbr-ambientcg.md`.

## Materials for Sollumz

- Convert Blender materials to Sollumz shaders before export.
- Opaque props: usually `default.sps`.
- Cut-out alpha (leaves, fences, stickers): an alpha / cutout shader variant.
- Keep the material count low — each material is a separate draw call.

Exact shader names and options depend on the installed Sollumz version; check its documentation.
