# RedM Assets (RDR2) — not yet verified

RedM is the next target. Treat everything here as unconfirmed and say so in your report.

- Export tool: **Sollumz_RDR** — still being evaluated.
- RDR2 uses the same file family (`.ydr`, `.ytd`, `.ytyp`, …) but **different format versions and shaders**
  from GTA V. GTA V files do not work in RedM as is; export with a tool that supports RDR2.
- The Blender-side steps (scale, origin, UVs, budgets, QC) are the same as for FiveM (`fivem-assets.md`).

## Resource manifest

```lua
fx_version 'cerulean'
game 'rdr3'
rdr3_warning 'I acknowledge that this is a prerelease build of RedM, and I am aware my resources *will* become incompatible once RedM ships.'
```

## Open questions

- Does Sollumz_RDR fully export ydr / ytd / ytyp, and which Blender version does it need?
- Which shaders and texture sizes are supported?
- How is a ytyp loaded in RedM?
- Spawn-test a prop on a real RedM server.
