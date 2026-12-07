# 12 — MLO Interiors and Map Mods for FiveM (GTA V) and RedM (RDR2)

> **Scope.** This document covers **maps and interiors**: placing entities with `.ymap`, building
> MLO interiors (`.ytyp` with rooms, portals and entity sets), editing or removing vanilla map
> content, packaging the result as a FiveM/RedM resource, and controlling interiors at runtime.
> The **single-prop pipeline** (Blender → Sollumz → `.ydr/.ytd/.ybn/.ytyp`, spawning a prop) is
> already in [07 — Pipeline to FiveM / RedM](07-fivem-redm-pipeline.md); this doc links to it
> rather than repeating it. Low-poly budgets and QC for single props are in
> [08](08-low-poly-and-qc.md).
>
> **Research date:** 2026-12-07. Versions quoted (Sollumz 2.9.1, CodeWalker master as of
> 2025-04, FiveM docs) are as of that date.
>
> **Source labels used below**
> - No label = backed by a **primary source** (docs.fivem.net, FiveM/CodeWalker/Sollumz source
>   code or official docs, native database) linked next to the claim.
> - **[secondary]** = cfx.re forum post, mod-site listing or other community source.
> - **[unverified]** = could not be confirmed in a primary source; treat as a lead, not a fact.
> - **[practice]** = common community practice / author guidance, not a documented engine rule.

---

## Table of contents

1. [Concepts: ymap placement vs MLO interior](#1-concepts-ymap-placement-vs-mlo-interior)
2. [File types and their roles](#2-file-types-and-their-roles)
3. [Pipelines step by step](#3-pipelines-step-by-step)
   - 3a [Blender + Sollumz](#3a-blender--sollumz)
   - 3b [3ds Max + GIMS Evo / RAGE Evo](#3b-3ds-max--gims-evo--rage-evo)
   - 3c [CodeWalker](#3c-codewalker)
   - 3d [OpenIV](#3d-openiv)
4. [Shell vs full MLO, editing and removing vanilla content](#4-shell-vs-full-mlo-editing-and-removing-vanilla-content)
5. [Packaging as a FiveM resource](#5-packaging-as-a-fivem-resource)
6. [Runtime control (natives)](#6-runtime-control-natives)
7. [RedM specifics](#7-redm-specifics)
8. [Optimization, QA and common bugs](#8-optimization-qa-and-common-bugs)
9. [Lighting in MLOs](#9-lighting-in-mlos)
10. [Tool list](#10-tool-list)
11. [First-MLO checklist and pitfalls](#11-first-mlo-checklist-and-pitfalls)
12. [Unverified / contested points](#12-unverified--contested-points)
13. [Sources](#13-sources)

---

## 1. Concepts: ymap placement vs MLO interior

### 1.1 Archetype vs entity

- A **`.ytyp`** holds *archetypes* (model definitions: name, LOD distance, texture dictionary,
  physics dictionary, bounding box). A **`.ymap`** holds *entities* — placements of archetypes in
  the world (position, rotation, LOD distance, flags). The CodeWalker README describes the same
  split ([CodeWalker README](https://github.com/dexyfex/CodeWalker/blob/master/README.md)).
- Sollumz lists **three archetype types**: *Base* (for `.ydr/.ydd/.yft`), *Time* (objects that
  only show at certain hours, e.g. night window emissives) and *MLO* (interiors)
  ([Sollumz docs: Archetype Definition](https://docs.sollumz.org/documentation/archetype-definition.ytyp)).

### 1.2 Plain ymap placement ("map mod" / "prop map")

A plain map mod is just a `.ymap` that places existing or custom archetypes in the world. Every
entity is drawn as an exterior object; there is no room/portal culling and no per-room
timecycle. The official FiveM tutorial builds exactly this: CodeWalker project → new ymap → new
entity → set archetype → *Calculate Extents* + *Calculate All Flags* → save → generate
`_manifest.ymf` → drop into a resource's `stream/` folder
([FiveM docs Part 4](https://docs.fivem.net/docs/assets-manual/beginner-series/part-4/)).

### 1.3 MLO ("Milo") interior

An **MLO** is an archetype of type `CMloArchetypeDef` stored in a `.ytyp`. Its data block
(`CMloArchetypeDefData`) contains, per CodeWalker's reverse-engineered structure definitions
([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs)):

| Field | Meaning |
|---|---|
| `mloFlags` | Interior-wide flags |
| `entities` | The `CEntityDef`s that live inside the interior (positions are relative to the MLO) |
| `rooms` | Array of `CMloRoomDef` |
| `portals` | Array of `CMloPortalDef` |
| `entitySets` | Array of `CMloEntitySet` |
| `timeCycleModifiers` | Array of `CMloTimeCycleModifier` |

The MLO is then **instanced** in the world by a `.ymap` entity of type `CMloInstanceDef`
(a `CEntityDef` plus `groupId`, `floorId`, `defaultEntitySets`, `numExitPortals`,
`MLOInstflags`) ([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs)).
Sollumz 2.9 can create MLO instances directly ("Create MLO Instance") and add them to a map
([Sollumz docs: Entities](https://docs.sollumz.org/documentation/maps/entities)).

### 1.4 Rooms

`CMloRoomDef` fields: `name`, `bbMin`/`bbMax` (room box), `blend`, `timecycleName`,
`secondaryTimecycleName`, `flags`, `portalCount`, `floorId`, `exteriorVisibiltyDepth`,
`attachedObjects` (indices of entities in the room)
([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs)).

Room flags as labelled in CodeWalker's room editor
([EditYtypMloRoomPanel.Designer.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker/Project/Panels/EditYtypMloRoomPanel.Designer.cs)):

| Bit | Label |
|---|---|
| 1 | Freeze Vehicles |
| 2 | Freeze Peds |
| 4 | No Directional Light |
| 8 | No Exterior Lights |
| 16 | Force Freeze |
| 32 | Reduce Cars |
| 64 | Reduce Peds |
| 128 | Force Directional Light On |
| 256 | Dont Render Exterior |
| 512 | Mirror Potentially Visible |

**How the game knows which room you are in:** the **collision material** of the floor carries a
**Room ID** — Sollumz: "The 'Room ID' setting is used for setting up different rooms for MLOs"
([Sollumz docs: Collisions](https://docs.sollumz.org/documentation/collisions.ybn)); the Sollumz
interior tutorial adds that "the floor material need to be different for each room so the room ID
can be set to the material"
([Sollumz tutorial: Collisions](https://docs.sollumz.org/tutorials/creating-interiors/collisions)).
Sollumz 2.8.0 added a room-name dropdown next to the Room ID property
([Sollumz releases](https://github.com/Sollumz/Sollumz/releases)).

### 1.5 The "limbo" room

Room index 0 is conventionally **limbo** — the outside world as seen from the interior. In
Sollumz, the first room you create is made with **Create Limbo Room**; the exterior shell entity
is assigned to limbo; and portals that lead outside go **from the room to limbo**
([Sollumz tutorial: Creating ytyp](https://docs.sollumz.org/tutorials/creating-interiors/create-ytyp)).
Portals into limbo are the interior's **exit portals**; `CMloInstanceDef.numExitPortals` stores
their count, and Sollumz 2.9.1 changed exit-portal counting to use room IDs
([Sollumz v2.9.1 release notes](https://github.com/Sollumz/Sollumz/releases/tag/v2.9.1)).

### 1.6 Portals

`CMloPortalDef` fields: `roomFrom`, `roomTo`, `flags`, `mirrorPriority`, `opacity`,
`audioOcclusion`, `corners` (4 points) and `attachedObjects` (entities attached to the portal,
e.g. doors/windows)
([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs)).

Portal flags from CodeWalker's portal editor
([EditYtypMloPortalPanel.Designer.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker/Project/Panels/EditYtypMloPortalPanel.Designer.cs)):

| Bit | Label | Bit | Label |
|---|---|---|---|
| 1 | One-Way | 128 | Mirror Can See Directional |
| 2 | Link Interiors together | 256 | Mirror Using Portal Traversal |
| 4 | Mirror | 512 | Mirror Floor |
| 8 | Disable Timecycle Modifier | 1024 | Mirror Can See Exterior View |
| 16 | Mirror Using Expensive Shaders | 2048 | Water Surface |
| 32 | Low LOD Only | 4096 | Water Surface Extend To Horizon |
| 64 | Hide when door closed | 8192 | Use Light Bleed |

**Why rooms and portals matter.** RAGE renders an interior by starting in the room the camera is
in and only drawing what is visible through portals (into neighbouring rooms and, through exit
portals, the outside world). Therefore:

- A room the camera can't reach through a portal is **not drawn** → props "disappear"
  (Sollumz FAQ: an MLO that vanishes in first person is mainly caused by "the wrong Room ID in the
  floor's collision material or the portals are incorrectly assigned"
  ([Sollumz FAQ](https://docs.sollumz.org/support/faq))).
- The outside world is only drawn through **exit portals**; a wrong portal direction makes the
  exterior flicker or vanish. Forum advice: "the blue arrow should point out ie from room to limbo"
  **[secondary]** ([cfx.re thread 5283564](https://forum.cfx.re/t/solved-occlusion-portals-or-anything-else-outside-world-flickering/5283564)).
- Each room has its **own timecycle** (`timecycleName`, `secondaryTimecycleName`, `blend`), which
  is how interiors get their own lighting/fog/exposure regardless of the outdoor weather.
- The general render-culling explanation above is the widely held model of how RAGE interiors
  work; the field names are primary, but the internal algorithm itself is **[unverified]** against
  a Rockstar source.

### 1.7 Entity sets

`CMloEntitySet` = `name` (hash), `locations` (room index per entity) and `entities`
([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs)).
They are optional groups of entities that scripts switch on and off (e.g. office styles,
upgrades, heist boards) with `ACTIVATE_INTERIOR_ENTITY_SET` (see §6). An MLO instance can list
`defaultEntitySets` that are on by default. Sollumz supports entity sets, a visibility toggle per
set (2.8.1) and entity-set entities attached to portals (2.4.2)
([Sollumz features](https://docs.sollumz.org/features),
[Sollumz releases](https://github.com/Sollumz/Sollumz/releases)).

### 1.8 Timecycle modifiers

Two kinds:

1. **Per-room timecycle** — `CMloRoomDef.timecycleName` / `secondaryTimecycleName` (see above).
2. **MLO timecycle modifier spheres** — `CMloTimeCycleModifier`: `name`, `sphere`, `percentage`,
   `range`, `startHour`, `endHour`. Ymaps can also carry `timeCycleModifiers` boxes for
   exteriors ([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs)).

Custom timecycle definitions are loaded with the data file type **`TIMECYCLEMOD_FILE`**
([FiveM docs: Data Files](https://docs.fivem.net/docs/game-references/data-files/)). Sollumz has
gizmos for MLO timecycle modifiers (2.7.2) ([Sollumz releases](https://github.com/Sollumz/Sollumz/releases)).
A portal flag (8) can disable the timecycle modifier across that portal (table above).

### 1.9 Interior proxies and LOD

- Each placed MLO becomes an **interior proxy** in the game. Rockstar DLCs ship an
  `interiorproxies.meta` that is mounted with the data file type **`INTERIOR_PROXY_ORDER_FILE`**
  (example path `dlc_mpgunrunning:/common/data/interiorproxies.meta`)
  ([FiveM docs: Data Files](https://docs.fivem.net/docs/game-references/data-files/)).
- Community finding: add-on interiors without a proxy-order entry can make players/entities
  flicker or go invisible when crossing portals; registering the MLO ymaps in an
  `interiorproxies.meta` fixed it **[secondary]**
  ([cfx.re thread 778397](https://forum.cfx.re/t/onesync-people-stuttering-blinking-and-going-invisible-inside-interiors-mlos/778397)).
- **LOD:** the MLO instance has its own `lodDist`; the building's exterior shell is a normal
  exterior entity with its own LOD chain (§2.7). The entity flag "Interior LOD" (64) exists in
  CodeWalker's entity editor
  ([EditYmapEntityPanel.Designer.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker/Project/Panels/EditYmapEntityPanel.Designer.cs));
  its exact behaviour is **[unverified]**.

---

## 2. File types and their roles

### 2.1 Overview table

| Ext | What it is | Role in maps/MLOs | Source |
|---|---|---|---|
| `.ydr` | Drawable: one model (meshes, shaders, optional embedded textures, optional embedded bounds, lights) | Shells, interior props | [07](07-fivem-redm-pipeline.md), [Sollumz features](https://docs.sollumz.org/features) |
| `.ydd` | Drawable dictionary: several drawables in one file | Groups of map pieces / peds | [gtamods .ydd](https://gtamods.com/wiki/.ydd) (stub) |
| `.yft` | Fragment: model + physics hierarchy (breakables, vehicles, dynamic props) | Breakable windows, dynamic props | [gtamods .yft](https://gtamods.com/wiki/.yft) (stub) |
| `.ytd` | Texture dictionary | Shared textures; `+hi.ytd` HD variants | [Sollumz: Texture Dictionaries](https://docs.sollumz.org/documentation/texture-dictionaries) |
| `.ybn` | Static bounds (collision) | Walls/floors + **Room IDs**; `hi@` and `ma@` variants | [Sollumz: Collisions](https://docs.sollumz.org/documentation/collisions.ybn) |
| `.ytyp` | Archetype definitions (Base / Time / MLO) | The MLO itself (rooms, portals, entity sets) | [Sollumz: ytyp](https://docs.sollumz.org/documentation/archetype-definition.ytyp) |
| `.ymap` | Map data: entities, MLO instances, occluders, car gens, timecycle boxes, LOD lights, grass | Placement | [Sollumz: Maps](https://docs.sollumz.org/documentation/maps) |
| `_manifest.ymf` | Packfile manifest: ymap parent/dependency info, HD TXD bindings | Needed "to load the models correctly" | [FiveM Part 4](https://docs.fivem.net/docs/assets-manual/beginner-series/part-4/) |
| `.ynv` | Ped navigation mesh | AI walking inside interiors | [gtamods .ynv](https://gtamods.com/wiki/.ynv); editable in CodeWalker ([README](https://github.com/dexyfex/CodeWalker/blob/master/README.md) panels) |
| `.ynd` | Vehicle path nodes | Traffic paths near a map edit | [CodeWalker README](https://github.com/dexyfex/CodeWalker/blob/master/README.md) |

Notes:
- The gtamods wiki pages for these formats are mostly **stubs** as of 2026-12 (e.g. its `.ymap`
  page states it is a stub, and its `.ymf` page wrongly describes `.ymf` as a "scenarios" format);
  CodeWalker's source is the most complete public structure reference.
- FiveM **and RedM** accept **raw XML** `.ymap`/`.ytyp` (CodeWalker XML format) without converting
  to the binary PSO/RSC format, as long as the file is named e.g. `mh1_01.ymap` with no extra
  extension. They are loaded by the game's own parser, which "may behave differently in some ways
  from CodeWalker/OpenIV's parsers"
  ([FiveM cookbook, 2021](https://docs.fivem.net/docs/cookbook/2021/04/09/fyi-fivem-and-redm-support-raw-ymap-ytyp-files/)).

### 2.2 `.ydr` / `.ydd` / `.yft` — models

- Shaders: choose a Sollumz shader preset that matches the textures you have (the official
  tutorial uses `normal_spec` for diffuse + normal + specular)
  ([FiveM Part 3](https://docs.fivem.net/docs/assets-manual/beginner-series/part-3/)).
- Embedded vs `.ytd`: textures can be **embedded** in the drawable (tick "Embedded") or put in a
  shared `.ytd` ([FiveM Part 3](https://docs.fivem.net/docs/assets-manual/beginner-series/part-3/)).
  Sollumz: texture dictionaries "allow you to share textures between multiple models and reduce
  asset file sizes" ([Sollumz: Texture Dictionaries](https://docs.sollumz.org/documentation/texture-dictionaries)).
- Naming: UV map must be `UVMap 0`, colour attribute `Color 1`; wrong names can make a model
  invisible in CodeWalker ([FiveM Part 3](https://docs.fivem.net/docs/assets-manual/beginner-series/part-3/),
  [Sollumz FAQ](https://docs.sollumz.org/support/faq)).
- Export targets: **Legacy (Gen8)** and **Enhanced (Gen9)**, native binary or CodeWalker XML
  ([Sollumz FAQ](https://docs.sollumz.org/support/faq); native binary I/O since Sollumz 2.8.0 via
  the Materia library, built "in collaboration with Rockstar Games and Cfx.re" —
  [v2.8.0 notes](https://github.com/Sollumz/Sollumz/releases/tag/v2.8.0)).

### 2.3 `.ybn` — collision

- Hierarchy: `BoundComposite` → `BoundGeometryBVH` → `BoundPolyMesh` / `BoundBox` /
  `BoundPolyBox`. "A very common mistake users make is not applying a Flag Preset to the Bound
  GeometryBVH, resulting in the collision not working in game"
  ([Sollumz: Collisions](https://docs.sollumz.org/documentation/collisions.ybn)).
- **Collision materials** decide footsteps, bullet impacts, etc.; the material also carries the
  **Room ID** for MLOs and a **Procedural ID** (mainly for `ma@` ybns that scatter procedural
  objects) ([Sollumz: Collisions](https://docs.sollumz.org/documentation/collisions.ybn)).
- Three ybn families: normal, `hi@` (weapon/bullet collision) and `ma@` (procedural)
  ([Sollumz: Collisions](https://docs.sollumz.org/documentation/collisions.ybn)). When cutting a
  doorway into a vanilla building, export both `hi@name.ybn` and `name.ybn`
  ([Sollumz tutorial: Importing from CodeWalker](https://docs.sollumz.org/tutorials/creating-interiors/importing-from-codewalker)).
- **Embedded vs separate bounds.** A prop can carry its own bounds inside the `.ydr`
  ("Embedded Model Collisions" — Create Bounds → Bound GeometryBVH → Apply Flag Preset)
  ([FiveM Part 5](https://docs.fivem.net/docs/assets-manual/beginner-series/part-5/)). MLO shells
  normally use a **separate static `.ybn`** (the Sollumz tutorial copies the shell and converts it
  to a Composite) ([Sollumz tutorial: Collisions](https://docs.sollumz.org/tutorials/creating-interiors/collisions)).
  The ymap entity flag "Disable embedded Collisions" (4) and archetype flag "Override Physics
  Bounds" exist ([CodeWalker entity panel](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker/Project/Panels/EditYmapEntityPanel.Designer.cs),
  [Sollumz: Archetype Flags](https://docs.sollumz.org/documentation/archetype-definition.ytyp/archetype-flags)).
- **Physics dictionaries.** The archetype field `physicsDictionary` is "blank or same as
  Archetype Name if embedded" ([Sollumz: ytyp](https://docs.sollumz.org/documentation/archetype-definition.ytyp));
  `CMapData` has a `physicsDictionaries` array, and a ymap that uses one gets content flag 64
  ("Physics") ([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs),
  [YmapFile.cs CalcFlags](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/FileTypes/YmapFile.cs)).

### 2.4 `.ytyp` — archetypes

`CBaseArchetypeDef` fields: `lodDist`, `flags`, `specialAttribute`, `bbMin/bbMax`, `bsCentre`,
`bsRadius`, `hdTextureDist`, `name`, `textureDictionary`, `clipDictionary`,
`drawableDictionary`, `physicsDictionary`, `assetType` (`ASSET_TYPE_FRAGMENT`, `_DRAWABLE`,
`_DRAWABLEDICTIONARY`, `_ASSETLESS`), `assetName`, `extensions`
([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs)).
Time archetypes add `timeFlags`. A full flag list (Dont Fade, Draw Last, Static, Shadow Only,
Enable Door Physics, Has Anim, …) with explanations is on
[Sollumz: Archetype Flags](https://docs.sollumz.org/documentation/archetype-definition.ytyp/archetype-flags);
extensions (light shafts, particles, spawn points, ladders, doors) are on
[Sollumz: Archetype Extensions](https://docs.sollumz.org/documentation/archetype-definition.ytyp/archetype-extensions).

### 2.5 `.ymap` — placement

`CMapData` fields: `name`, `parent`, `flags`, `contentFlags`, `streamingExtentsMin/Max`,
`entitiesExtentsMin/Max`, `entities`, `containerLods`, `boxOccluders`, `occludeModels`,
`physicsDictionaries`, `instancedData` (grass), `timeCycleModifiers`, `carGenerators`,
`LODLightsSOA`, `DistantLODLightsSOA`, `block`
([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs)).

**Ymap flags** (CodeWalker labels — [EditYmapPanel.Designer.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker/Project/Panels/EditYmapPanel.Designer.cs)):
`flags`: Scripted (1), LOD (2). `contentFlags`: HD (1), LOD (2), SLOD2+ (4), Interior (8),
SLOD (16), Occlusion (32), Physics (64), LOD Lights (128), Distant Lights (256), Critical (512),
Grass (1024). CodeWalker's *Calculate All Flags* derives these from the entities' `lodLevel`,
MLO instances, physics dictionaries, grass and LOD lights
([YmapFile.cs CalcFlags](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/FileTypes/YmapFile.cs)).
Sollumz: maps marked "Scripted" "will not be loaded automatically by the game. A script will be
needed to load and unload them" ([Sollumz: Maps](https://docs.sollumz.org/documentation/maps)) —
that is what `REQUEST_IPL` does (§6).

**Extents.** *Calculate Extents* computes `entitiesExtents` from each entity's archetype bounding
box and `streamingExtents` from that box grown by the entity's `lodDist`
([YmapFile.cs CalcExtents](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/FileTypes/YmapFile.cs)).
Wrong streaming extents = the ymap is not streamed in when you are nearby. Always recalculate after
moving entities or changing LOD distances.

**Entity (`CEntityDef`) fields:** `archetypeName`, `flags`, `guid`, `position`, `rotation`
(quaternion), `scaleXY`, `scaleZ`, `parentIndex`, `lodDist`, `childLodDist`, `lodLevel`,
`numChildren`, `priorityLevel` (`PRI_REQUIRED`, `PRI_OPTIONAL_HIGH/MEDIUM/LOW`), `extensions`,
`ambientOcclusionMultiplier`, `artificialAmbientOcclusion`, `tintValue`
([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs)).
Entity flags include Static Entity (32), Interior LOD (64), Cast Static/Dynamic Shadows,
"Don't render shadows/reflections" etc.
([CodeWalker entity panel](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker/Project/Panels/EditYmapEntityPanel.Designer.cs)).

### 2.6 Occlusion

- **Box occluders** (`BoxOccluder`: centre, length/width/height, sin/cos Z) and **occlude models**
  (`OccludeModel`: bmin/bmax, vertex data, `numTris`, `flags`) live inside ymaps
  ([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs)).
  CodeWalker has editors for both (`EditYmapBoxOccluderPanel`, `EditYmapOccludeModelPanel`)
  ([repo tree](https://github.com/dexyfex/CodeWalker/tree/master/CodeWalker/Project/Panels)) and
  Sollumz imports/exports occluders ([Sollumz features](https://docs.sollumz.org/features)).
- Occluders hide whatever is behind them. A **vanilla** occluder inside the volume of a building
  you hollowed out will hide your new interior or the outside world as seen from it — see §4.4.
- **Audio occlusion** (sound through portals) is a separate system (`audioOcclusion` on portals,
  plus generated audio-occlusion files). Third-party generator: ht_mlotool **[secondary]**
  ([GitHub: Hedgehog-Technologies/ht_mlotool](https://github.com/Hedgehog-Technologies/ht_mlotool));
  CodeWalker also has audio-interior editing panels
  ([repo tree](https://github.com/dexyfex/CodeWalker/tree/master/CodeWalker/Project/Panels)).

### 2.7 LOD / SLOD hierarchy

LOD levels (`rage__eLodType`): `LODTYPES_DEPTH_HD`, `_LOD`, `_SLOD1`, `_SLOD2`, `_SLOD3`,
`_ORPHANHD`, `_SLOD4` ([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs)).
The official FiveM LOD recipe ([FiveM Part 6](https://docs.fivem.net/docs/assets-manual/beginner-series/part-6/)):

1. Make an HD model and a simplified LOD model; add both as archetypes to one ytyp.
2. HD ymap: HD entity with flag *LOD in Parent Map*, `LodLevel = LODTYPES_DEPTH_HD`.
3. LOD ymap: LOD entity at the **same coordinates**, `ChildLodDist` = HD entity's `LodDist`,
   larger `LodDist`, `LodLevel = LODTYPES_DEPTH_LOD`.
4. Set the LOD ymap as the **Parent** of the HD ymap; HD entity `ParentIndex 0`; LOD entity
   `NumChildren 1`.
5. Regenerate `_manifest.ymf`.

Sollumz 2.9 models this as map **containers** with parent containers; "each container becomes
one YMAP file" ([Sollumz: Maps](https://docs.sollumz.org/documentation/maps)).

### 2.8 `_manifest.ymf`

Generated in CodeWalker's project window (*Tools → Manifest Generator → Generate → save*); FiveM's
tutorial says this "is necessary to load the models correctly"
([FiveM Part 4](https://docs.fivem.net/docs/assets-manual/beginner-series/part-4/)). HD texture
dictionaries (`+hi.ytd`) "must be defined in your `_manifest.ymf`, under `HDTxdBindingArray`"
([Sollumz: Texture Dictionaries](https://docs.sollumz.org/documentation/texture-dictionaries)).

---

## 3. Pipelines step by step

### 3a. Blender + Sollumz

Prerequisites: Blender (FiveM's series uses 4.5.4 LTS) + Sollumz installed as an extension; the
installer offers **pyMateria** for direct binary import/export ("It is recommended to install it")
([FiveM Part 1](https://docs.fivem.net/docs/assets-manual/beginner-series/part-1/)). Sollumz
requires Blender 4.0+ ([README](https://github.com/Sollumz/Sollumz)); 2.9.1 (2026-11-10) adds
Blender 5.3 compatibility ([release](https://github.com/Sollumz/Sollumz/releases/tag/v2.9.1)).
Single-prop basics (scale, origin, UVs, shader conversion) → see [07](07-fivem-redm-pipeline.md).

Order of work for an interior (from the Sollumz "Creating Interiors" tutorial —
[index](https://docs.sollumz.org/tutorials/creating-interiors)):

1. **Pick a building** in CodeWalker; start with a one- or two-room interior
   ([Picking a building](https://docs.sollumz.org/tutorials/creating-interiors/picking-a-building)).
2. **Export from CodeWalker** (RPF Explorer → *Export to XML*): the building `.ydr`, its textures
   (save them into a folder named after the model so Sollumz auto-loads them), the relevant
   `.ybn` files (both `hi@` and normal), and the `.ymap`(s) that place the building
   ([Importing from CodeWalker](https://docs.sollumz.org/tutorials/creating-interiors/importing-from-codewalker)).
   With pyMateria, Sollumz can also import native files directly
   ([Sollumz FAQ](https://docs.sollumz.org/support/faq)).
3. **Import** the ydr + ybn first, then the ymap; align your modelling plane to the building, then
   move the model to the world origin and keep a "Location" copy for later placement
   ([Modelling](https://docs.sollumz.org/tutorials/creating-interiors/modeling)).
4. **Model** the interior shell (floor, walls, ceiling) and interior props.
5. **Materials/shaders**: Sollumz Tools → Drawables → Shader Tools → pick a shader → *Create
   shader material*; assign textures per sampler; tick *Embedded* or use a ytd
   ([FiveM Part 3](https://docs.fivem.net/docs/assets-manual/beginner-series/part-3/)).
6. **Vertex colours**: attribute `Color 1`, Face Corner, Byte Color; **green for interiors, red
   for exteriors** ([FiveM Part 3](https://docs.fivem.net/docs/assets-manual/beginner-series/part-3/),
   [Sollumz FAQ](https://docs.sollumz.org/support/faq)). See §9.
7. **Collisions**:
   - Cut a doorway in the vanilla building's ybn(s) so players can walk in
     ([Collisions tutorial](https://docs.sollumz.org/tutorials/creating-interiors/collisions)).
   - Duplicate the shell → convert to Composite → *Apply flag preset* → assign collision materials;
     **give each room's floor its own material with that room's Room ID**.
8. **Convert to Drawable** (`V` → *Convert to Drawable*) for each visible object
   ([FiveM Part 3](https://docs.fivem.net/docs/assets-manual/beginner-series/part-3/)).
9. **Create the ytyp** (Sollumz Tools → Archetype Definition → `+`):
   - Select drawables, type **Base**, *Auto-Create From Selected*.
   - Select the collision, type **MLO**, *Auto-Create From Selected*.
   - **Rooms** tab: *Create Limbo Room*, then `+` per room; for each room select the 4 corner
     vertices in edit mode and *Set Bounds From Selection*.
   - **Portals** tab: select the 4 corners of each doorway/window → create; check the arrow and
     use *Flip Direction* so room→limbo portals point **outwards**. "It is very important to go
     out from inside when limbo is one of the parts."
   - **Entities** tab: *Add Object(s) as Entity*, assign each entity to its room (shell → limbo
     in the tutorial).
   - Optional: room flags/timecycles, portal flags, entity sets, timecycle modifiers.
   ([Creating ytyp](https://docs.sollumz.org/tutorials/creating-interiors/create-ytyp))
10. **Export** (objects must be visible to export). Choose native or CW XML, and Gen8 and/or Gen9
    ([Export from Blender](https://docs.sollumz.org/tutorials/creating-interiors/export-blender),
    [Sollumz FAQ](https://docs.sollumz.org/support/faq)). If you exported XML, drag the XML into
    CodeWalker's RPF Explorer to convert to binary.
11. **Ymap**: either in Sollumz 2.9's Maps panel (MLO instance via *Create MLO Instance*, export
    containers as ymaps — [Sollumz: Entities](https://docs.sollumz.org/documentation/maps/entities))
    or in CodeWalker (next section): new entity → archetype = your MLO archetype name → paste the
    location → *Calculate flags/extents* → save → generate manifest
    ([Creating ymap](https://docs.sollumz.org/tutorials/creating-interiors/create-ymap)).
12. **Package** (§5) and test (§8).

### 3b. 3ds Max + GIMS Evo / RAGE Evo

- **GIMS Evo** (by the OpenIV team) is a 3ds Max plugin. Its GTA V listing states the current
  version can "Import and export collisions (OBN/OBD)" and "Import and export models (ODR/ODD)" —
  i.e. it works with the **openFormats** text files that OpenIV converts to/from `.ybn/.ydr/.ydd`
  ([gta5-mods.com listing](https://www.gta5-mods.com/tools/gims-evo-with-gta-v-support)
  **[secondary]**; openFormats round-trip through OpenIV is **[practice]**). It does **not**
  advertise ytyp/ymap/MLO authoring; users report problems with 3ds Max 2021+ **[secondary]**.
  OpenIV's site also hosts GIMS Evo news (e.g. Max Payne 3 export:
  [openiv.com/?p=1174](https://openiv.com/?p=1174)).
- Typical legacy GIMS workflow **[practice]**: export building from OpenIV as openFormats →
  import in Max with GIMS → model interior + collision (collision materials and room IDs) → export
  `.odr/.obn` → import into OpenIV (converts to `.ydr/.ybn`) → build the ytyp/MLO (rooms, portals)
  and ymap in **CodeWalker** (or with a separate MaxScript such as "YTYP Importer for 3DsMax"
  **[secondary]**, [listing](https://www.gta5-mods.com/tools/ytyp-importer-for-3ds-max-gta-v-modding)).
- **RAGE Evo** is described as an enhanced successor (3ds Max 2021+, 64-bit) supporting `.ydr .ydd
  .yft .ybn .ymap .ytyp .ycd .ytd`, binary and CodeWalker XML, MLO import/edit/placement, lights
  and occluders, Legacy and Enhanced, without GIMS Evo/OpenIV
  ([third-party mirror listing](https://gta5mod.net/gta-5-mods/tools/rage-evo-i-enhanced-gta-v-modding-suite-for-3ds-max-v1-0/)).
  **[unverified]** — official repo/author page not confirmed; check before relying on it.
- Recommendation for new work: Blender + Sollumz is the path documented by Cfx.re's own asset
  series ([FiveM Part 1](https://docs.fivem.net/docs/assets-manual/beginner-series/part-1/)).

### 3c. CodeWalker

Get it from the CodeWalker Discord `#releases` channel (FiveM's series used **Dev48**) and also
download the "updated nametables" RPF from `#tips-documentation`
([FiveM Part 1](https://docs.fivem.net/docs/assets-manual/beginner-series/part-1/)). The GitHub
repo has **no GitHub releases**; the latest master commits (April 2025) include a Gen9 converter
and a ModManager ([dexyfex/CodeWalker](https://github.com/dexyfex/CodeWalker)). Requirements: PC
GTA V, Windows x64, .NET 4.5+, DX11 ([README](https://github.com/dexyfex/CodeWalker/blob/master/README.md)).

**Navigation** ([README](https://github.com/dexyfex/CodeWalker/blob/master/README.md)): WASD +
mouse; `<<` opens the toolbox; `T` toolbar; right-click selects (enable on the Selection tab); `E`
edit mode, `W/E/R` move/rotate/scale gizmo, `Ctrl+Z/Y` undo/redo; `P` first-person.
`CodeWalker.exe menu` starts without loading the world.

**Project window workflow**

1. Open the Project window; *File → New → Ymap File*
   ([FiveM Part 4](https://docs.fivem.net/docs/assets-manual/beginner-series/part-4/)). Editing a
   world entity while the Project window is open adds that entity's ymap to the project
   ([README](https://github.com/dexyfex/CodeWalker/blob/master/README.md)).
2. *Ymap → New Entity*, set its **Archetype** to your model/MLO name, move it with the gizmo;
   Shift-drag duplicates.
3. Select the ymap → **Calculate Extents** and **Calculate All Flags**.
4. Save the ymap into your resource; then *Tools → Manifest Generator → Generate* and save
   `_manifest.ymf` (Part 4).
5. **To see your own assets in the world view**, put them in an RPF CodeWalker loads: Part 1
   creates a custom RPF archive for this, and Part 3 drags exported files "into our RPF" and
   restarts CodeWalker ([Part 1](https://docs.fivem.net/docs/assets-manual/beginner-series/part-1/),
   [Part 3](https://docs.fivem.net/docs/assets-manual/beginner-series/part-3/)). Opening a folder
   of loose files in the project is also shown in the Sollumz ymap tutorial
   ([Creating ymap](https://docs.sollumz.org/tutorials/creating-interiors/create-ymap)).
6. **DLC level / mods folder.** Edit the *latest* DLC version of a vanilla ymap; editing the base
   version means a newer DLC copy will override it **[secondary]**
   ([cfx.re thread 4482005](https://forum.cfx.re/t/codewalker-and-fivem/4482005)). CodeWalker's
   options let you enable DLC content and a mods folder **[practice]**; match the DLC level to your
   server's game build (`sv_enforceGameBuild`) **[practice]**.

**MLO editing in CodeWalker.** The project has dedicated panels for MLO rooms, portals and entity
sets (`EditYtypMloRoomPanel`, `EditYtypMloPortalPanel`, `EditYtypMloEntSetPanel`) — room fields
BB Min/Max, Name, Flags, Blend, Timecycle, Timecycle 2, Portal Count, Floor ID, Exterior Vis Depth;
portal fields Room From/To, Flags, Mirror Priority, Opacity, Audio Occlusion, Corners, *Add
Entity*; the ymap entity panel has an **MLO Instance** tab (MLOInstFlags, NumExitPortals, GroupID,
FloorID, DefaultEntitySets) ([Panels source](https://github.com/dexyfex/CodeWalker/tree/master/CodeWalker/Project/Panels)).
The Sollumz ytyp tutorial notes room/portal/entity assignment "can be easier to do in CodeWalker"
([Creating ytyp](https://docs.sollumz.org/tutorials/creating-interiors/create-ytyp)). A 2025 commit
fixed room bounding boxes updating on change ([commit log](https://github.com/dexyfex/CodeWalker/commits/master)).

**Collision view.** Selection tab → switch from *Entity* to *Collision* to pick ybns; export a
ybn as XML from the RPF Explorer to edit in Blender
([FiveM Part 5](https://docs.fivem.net/docs/assets-manual/beginner-series/part-5/)).

**RPF Explorer.** *Tools → RPF Explorer*: browse game archives, export XML (`Export to XML`),
save textures (*Save All Textures*), and drag XML in to convert to binary
([Sollumz FAQ](https://docs.sollumz.org/support/faq),
[Export from Blender](https://docs.sollumz.org/tutorials/creating-interiors/export-blender)).

**Gen9.** The repo contains `CodeWalker.Gen9Converter`
([repo](https://github.com/dexyfex/CodeWalker)); for FiveM Enhanced, Cfx.re publishes **Alchemist**
(§5.6).

### 3d. OpenIV

- OpenIV is "a multi-purpose editor and archive manager for PC versions of GTA V, GTA IV/EFLC and
  Max Payne 3"; **OpenIV 4.0 added Red Dead Redemption 2 support** (browsing/file names)
  ([OpenIV listing](https://www.gta5-mods.com/tools/openiv) **[secondary]**;
  [openiv.com](https://openiv.com/)).
- Uses for maps/MLOs: browse RPFs, find building/model names, extract `.ydr/.ytd/.ybn/.ymap` and
  openFormats for GIMS, edit `.meta`/`.ymt` text **[practice]**. For single-player installs it
  uses a `mods` folder via OpenIV.ASI so original archives stay untouched **[secondary]**.
- **FiveM does not need OpenIV**: assets are streamed from a resource's `stream/` folder
  ([FiveM Part 4](https://docs.fivem.net/docs/assets-manual/beginner-series/part-4/)). Never modify
  the GTA V installation for FiveM.
- **Legal notes.** Extract only from your own legally owned copy; do not redistribute Rockstar
  assets outside the platforms that permit it; for paid resources use Cfx.re **Asset Escrow** (§5.4).
  In 2017 Take-Two issued a cease-and-desist against OpenIV that was later withdrawn **[secondary,
  not re-verified in this research]**. Cfx.re (FiveM/RedM) is owned by Rockstar Games since 2023
  **[unverified in this research]**; read the current Cfx.re Platform License Agreement and
  Rockstar's mod policy before selling map work.

---

## 4. Shell vs full MLO, editing and removing vanilla content

### 4.1 Terminology **[practice]**

| Term | Meaning |
|---|---|
| **Shell** | A standalone interior model (often a `.ydr` with embedded collision, sometimes a minimal MLO) placed far from the playable map (underground/sky). Players **teleport** in via script. Cheap, reusable (housing scripts spawn shells dynamically), but no seamless walk-in. |
| **Walk-in / full MLO** | A true MLO instance placed inside a (hollowed) vanilla or custom building at its real location, with rooms and portals; players walk in through the door. |
| **Ymap prop map** | Exterior-only placement of props, no rooms/portals. |

### 4.2 Editing an existing GTA interior

- **Add props**: add entities to the MLO's `entities` (with the correct room) or to an entity set;
  or place them via an exterior ymap (they then render as exterior objects and may be culled
  incorrectly inside — **[practice]**: prefer adding them to the MLO).
- **Remove props**: delete them from the MLO archetype in the ytyp and stream the edited ytyp under
  its **original name**; or hide at runtime with `CREATE_MODEL_HIDE` (client-side only — "Network
  players do not see changes done with this"
  ([native docs](https://docs.fivem.net/natives/?_0x8A97BCA30A0CE478))).
- Rockstar interiors with switchable content (e.g. online apartments/offices) use **entity sets**
  and **IPLs**; toggle them with the natives in §6 instead of editing files.

### 4.3 Removing vanilla buildings / props

1. In CodeWalker, select the entity, note its ymap, add the ymap to the project, delete the entity,
   save with the **same file name**, stream it ([cfx.re thread 826267](https://forum.cfx.re/t/remove-default-props-with-codewalker/826267)
   **[secondary]**). Any file you stream replaces the game file of the same name **[practice]**.
2. Edit the **latest DLC** copy of the ymap or a newer DLC version will win **[secondary]**
   ([thread 4482005](https://forum.cfx.re/t/codewalker-and-fivem/4482005)).
3. **LODs:** the HD entity's LOD/SLOD parents live in *other* ymaps (`_lod`, `_slod`, `_long`…);
   remove/adjust those too or the building "comes back" from a distance **[secondary]**
   ([thread 826267](https://forum.cfx.re/t/remove-default-props-with-codewalker/826267)).
4. **Collision:** static ybns usually cover a whole block; you must edit the geometry, not stream
   an empty ybn, or neighbours lose collision **[secondary]**. Remember `hi@` variants
   ([Sollumz tutorial](https://docs.sollumz.org/tutorials/creating-interiors/importing-from-codewalker)).
5. Name conflicts: two resources streaming the same vanilla ymap → the last one loaded wins and
   the other's edits vanish **[secondary]** ([thread 4482005](https://forum.cfx.re/t/codewalker-and-fivem/4482005)).
   Coordinate shared ymap edits (e.g. one "map-edits" resource).
6. `_strm` / `_long` / `_lod` naming: vanilla ymaps are split by streaming purpose; CodeWalker's
   generated child ymaps also need streaming **[secondary]**; the gtamods stub notes `<parent>`
   links "Subfiles (_strm, _long, etc.)" to the main ymap ([gtamods .ymap](https://gtamods.com/wiki/.ymap)).

### 4.4 YMAP occlusion conflicts

- Vanilla ymaps contain box occluders and occlude models (§2.6). After hollowing a building, a
  leftover occluder can hide the new interior or the outside world viewed from inside. Delete
  occluders that intersect the interior volume from the (latest-DLC) vanilla ymap and stream it
  **[practice]** ([thread 5283564](https://forum.cfx.re/t/solved-occlusion-portals-or-anything-else-outside-world-flickering/5283564)
  **[secondary]**).
- If the exterior still flickers after occluder removal, check **portal direction**, **floor/room
  IDs**, and test with a single-room ytyp (same thread).
- Reported: occlusion edits only took effect after restarting the resource **[secondary,
  unverified]**.

---

## 5. Packaging as a FiveM resource

### 5.1 Layout

```text
my_mlo/
├── fxmanifest.lua
├── interiorproxies.meta          (optional, §5.3)
├── timecycle_mods_my_mlo.xml     (optional, custom room timecycles)
├── stream/                       (Legacy / Gen8 assets)
│   ├── my_mlo_shell.ydr
│   ├── my_mlo_props.ydr
│   ├── my_mlo.ytd
│   ├── my_mlo_col.ybn
│   ├── hi@my_mlo_col.ybn         (only if you made one)
│   ├── my_mlo.ytyp               (Base + MLO archetypes)
│   ├── my_mlo_milo_.ymap         (the CMloInstanceDef)
│   ├── edited_vanilla_ymap.ymap  (removals/occluder fixes, original name)
│   └── _manifest.ymf
└── stream_enhanced/              (optional Gen9 copies for FiveM Enhanced)
```

- The official minimal resource: create `stream/`, put game assets there, and an `fxmanifest.lua`
  ([FiveM Part 4](https://docs.fivem.net/docs/assets-manual/beginner-series/part-4/)).
- `stream_enhanced/`: "When a `stream_enhanced` folder is present, its contents are loaded instead
  of the `stream` folder on FiveM for GTAV Enhanced". Gen8 in `stream`, Gen9 in `stream_enhanced`
  keeps one resource cross-compatible ([FiveM: What's changed in Enhanced](https://docs.fivem.net/docs/developers/legacy-vs-enhanced/)).

### 5.2 `fxmanifest.lua`

Official minimal map manifest ([FiveM Part 4](https://docs.fivem.net/docs/assets-manual/beginner-series/part-4/)):

```lua
fx_version 'cerulean'
game 'gta5'
lua54 'yes'        -- Part 4 still shows it; the manifest reference says lua54 is deprecated
                   -- since June 2025 because all Lua now runs 5.4
this_is_a_map 'yes'
```

- `this_is_a_map`: "Marks this resource as being a GTA map, and reloads the map storage when the
  resource gets loaded"; `fx_version` current is `cerulean`; `game` values `gta5` (FiveM), `rdr3`
  (RedM), `common` ([Resource manifest](https://docs.fivem.net/docs/scripting-reference/resource-manifest/resource-manifest/)).
- `data_file '<TYPE>' '<path>'` "adds a data file of a specified type to the game extra content
  system" and supports globbing; files referenced must also be listed in `files {}`
  ([Resource manifest](https://docs.fivem.net/docs/scripting-reference/resource-manifest/resource-manifest/)).

Typical extended MLO manifest:

```lua
fx_version 'cerulean'
game 'gta5'
this_is_a_map 'yes'

files {
  'interiorproxies.meta',
  'timecycle_mods_my_mlo.xml',
}

data_file 'INTERIOR_PROXY_ORDER_FILE' 'interiorproxies.meta'
data_file 'TIMECYCLEMOD_FILE'         'timecycle_mods_my_mlo.xml'
-- Optional; many community MLOs add it. Type documented as "Equivalent of PERMANENT_ITYP_FILE":
data_file 'DLC_ITYP_REQUEST'          'stream/my_mlo.ytyp'
```

- Data file types `DLC_ITYP_REQUEST` ("Equivalent of PERMANENT_ITYP_FILE", mounter
  `CDLCItypFileMounter`), `INTERIOR_PROXY_ORDER_FILE` (`CInteriorProxyFileMounter`) and
  `TIMECYCLEMOD_FILE` (`TimeCycleFileMounter`) are listed in
  [FiveM docs: Data Files](https://docs.fivem.net/docs/game-references/data-files/).
- Whether `DLC_ITYP_REQUEST` is *required* for streamed ytyps is **contested**: the official
  Part 4 manifest has no `data_file` lines at all, and streamed ytyps are generally picked up from
  `stream/` **[practice]**. Add it when archetypes fail to resolve (e.g. "model not found" for
  entities from a ytyp that nothing else references). The prop doc [07](07-fivem-redm-pipeline.md)
  shows the same pattern for props.

### 5.3 `interiorproxies.meta` **[unverified format]**

Purpose: give add-on MLO instances a fixed proxy order, which the community reports fixes entity
flicker/invisibility at portals ([thread 778397](https://forum.cfx.re/t/onesync-people-stuttering-blinking-and-going-invisible-inside-interiors-mlos/778397)
**[secondary]**: copy the structure of a Rockstar DLC `interiorproxies.meta` such as
`dlc_mpgunrunning:/common/data/interiorproxies.meta`, list your `*_milo_` ymap names, and start
numbering above Rockstar's range; one file for all interiors works). Extract a real Rockstar file
with CodeWalker to get the exact XML schema rather than copying one from the internet. Some users
report broken third-party proxy files preventing a server from loading **[secondary]** — validate
the XML.

### 5.4 Escrow

- Cfx.re Asset Escrow currently supports **Lua, YFT, YDD and YDR** files; `escrow_ignore {}`
  excludes files (globs allowed, e.g. `'stream/*.yft'`); max escrowed asset size 1 GB; escrowed
  assets are distributed only via Tebex packages
  ([Asset Escrow](https://docs.fivem.net/docs/server-manual/asset-escrow/)).
- Consequence for maps: `.ytyp`, `.ymap`, `.ybn`, `.ytd` and `.ymf` are **not** in the supported
  list, so they ship unencrypted — anyone can read your room/portal setup. Only the drawables
  (`.ydr/.ydd/.yft`) are protected.

### 5.5 Server limits and size warnings

From FXServer source ([ResourceStreamComponent.cpp](https://github.com/citizenfx/fivem/blob/master/code/components/citizen-server-impl/src/ResourceStreamComponent.cpp)),
for **GTA5 only**, each streamed resource file's physical and virtual memory size is checked:

| Size (physical or virtual) | Console colour code | Message |
|---|---|---|
| > 16 MiB | `^4` | "Asset X uses N MiB of physical/virtual memory." |
| > 32 MiB | `^3` | same |
| > 48 MiB | (colour of its band) | adds "Oversized assets can and WILL lead to streaming issues (such as models not loading/rendering)." |
| > 64 MiB | `^1` | same + warning |

Practical rule: keep every `.ytd`/`.ydr` under **16 MiB physical** (shrink/compress textures,
split dictionaries). Community guide: [How-to optimize texture size](https://forum.cfx.re/t/how-to-optimize-texture-size-fixing-oversized-assets-bring-any-texture-dictionary-under-16-mb-physical-memory/1764640)
**[secondary]**. This check does **not** run for RedM (`GetGameName() == GTA5` guard in the same
source).

### 5.6 Naming collisions and Enhanced conversion

- Files in all `stream/` folders share one global namespace; names must be unique across the
  server unless you **intend** to replace a vanilla/other file **[secondary]**. Prefix everything
  (`myorg_mlo_bank_*`).
- Archetype names are hashed (joaat); two archetypes with the same name in different ytyps clash
  **[practice]**.
- **FiveM for GTAV Enhanced**: convert existing assets with **Alchemist**, Cfx.re's conversion
  tool ([Onboarding guide](https://docs.fivem.net/docs/server-manual/onboarding-guide-fivem-for-gtav-enhanced/),
  [Alchemist docs](https://docs.fivem.net/docs/alchemist/) — page linked from the guide, not
  separately read). Sollumz can export Gen9 directly and has a tutorial
  ([Asset conversion for GTAV Enhanced](https://docs.sollumz.org/tutorials/asset-conversion-for-gtav-enhanced)).

---

## 6. Runtime control (natives)

All hashes below were checked against FiveM's native database
([natives.json](https://runtime.fivem.net/doc/natives.json),
[natives_cfx.json](https://runtime.fivem.net/doc/natives_cfx.json)) and the RDR3 database
([alloc8or/rdr3-nativedb-data](https://github.com/alloc8or/rdr3-nativedb-data)). Docs page pattern:
`https://docs.fivem.net/natives/?_<hash>`.

| Purpose | GTA V native (hash) | RDR3 equivalent (hash) |
|---|---|---|
| Interior at coords | [`GET_INTERIOR_AT_COORDS`](https://docs.fivem.net/natives/?_0xB0F7F8663821D9C3) `0xB0F7F8663821D9C3` — returns 0 outside | `GET_INTERIOR_AT_COORDS` `0xCDD36C9E5C469070` |
| Interior at coords by type | `GET_INTERIOR_AT_COORDS_WITH_TYPE` `0x05B7A89BD78797FC` | `0xAAD6170AA33B13C0` |
| Interior of an entity | `GET_INTERIOR_FROM_ENTITY` `0x2107BA504071A6BB` | `0xB417689857646F61` |
| Keep loaded | [`PIN_INTERIOR_IN_MEMORY`](https://docs.fivem.net/natives/?_0x2CA429C029CCF247) `0x2CA429C029CCF247` / `UNPIN_INTERIOR` `0x261CCE7EED010641` | `0xBD3D33EABF680168` / `0x07FD1A0B814F6055` |
| Ready? | [`IS_INTERIOR_READY`](https://docs.fivem.net/natives/?_0x6726BDCCC1932F0E) `0x6726BDCCC1932F0E` | `0x941560D2D45DBFC8` |
| Entity set on | [`ACTIVATE_INTERIOR_ENTITY_SET`](https://docs.fivem.net/natives/?_0x55E86AF2712B36A1) `0x55E86AF2712B36A1` | `0x174D0AAB11CED739` |
| Entity set off | [`DEACTIVATE_INTERIOR_ENTITY_SET`](https://docs.fivem.net/natives/?_0x420BD37289EEE162) `0x420BD37289EEE162` | `0x33B81A2C07A51FFF` |
| Entity set state | `IS_INTERIOR_ENTITY_SET_ACTIVE` `0x35F7DD45E8C0A16D` | `0x32810CA2125F5842` |
| Entity set tint | `_SET_INTERIOR_ENTITY_SET_COLOR` `0xC1F1920BAF281317` | — |
| Rebuild interior | [`REFRESH_INTERIOR`](https://docs.fivem.net/natives/?_0x41F37C3427C75AE0) `0x41F37C3427C75AE0` | not found in RDR3 db |
| Disable / cap interior | `DISABLE_INTERIOR` `0x6170941419D7D8EC`, `CAP_INTERIOR` `0xD9175F941610DB54` | `DISABLE_INTERIOR` `0x3C2B92A1A07D4FCE` |
| Force room | `FORCE_ROOM_FOR_ENTITY` `0x52923C4710DD9907`, `FORCE_ROOM_FOR_GAME_VIEWPORT` `0x920D853F3E17F1DA`, `GET_ROOM_KEY_FROM_ENTITY` `0x47C2A06D4F5F424B` | `0xBC29A9894C976945`, `0x115B4AA8FB28AB43`, `0x076E46E0EB52AFC6` |
| Load/unload scripted ymap (IPL) | [`REQUEST_IPL`](https://docs.fivem.net/natives/?_0x41B4893843BBDB74) `0x41B4893843BBDB74`, `REMOVE_IPL` `0xEE6C5AD3ECE0A82D`, `IS_IPL_ACTIVE` `0x88A741E44A2B3495` | `REQUEST_IPL_HASH` `0x59767C5A7A9AE6DA`, `REMOVE_IPL_HASH` `0x5A3E5CF7B4014B96`, `IS_IPL_ACTIVE_HASH` `0xD779B9B910BD3B7C` (+ `_BY_HASH` variants) |
| Screen timecycle | `SET_TIMECYCLE_MODIFIER` `0x2C933ABF17A1DF41`, `CLEAR_TIMECYCLE_MODIFIER` `0x0F07E7745A236711` | `0xFA08722A5EA82DA7`, `0x0E3F4AF2D63491FB` |
| Hide vanilla model in radius (local only) | [`CREATE_MODEL_HIDE`](https://docs.fivem.net/natives/?_0x8A97BCA30A0CE478) `0x8A97BCA30A0CE478`, `REMOVE_MODEL_HIDE` `0xD9E3006FB3CBD765` | `0x069848B3FB3C4426`, `0x3F38A98576F6213A` |
| Doors | `ADD_DOOR_TO_SYSTEM` `0x6F8838D03D1DC226`, `DOOR_SYSTEM_SET_DOOR_STATE` `0x6BAB9442830C7F53` | `DOOR_SYSTEM_SET_DOOR_STATE` `0x6BAB9442830C7F53` |

**Cfx-only interior natives (client, FiveM)** — read/modify the interior at runtime
([natives_cfx.json](https://runtime.fivem.net/doc/natives_cfx.json)):
`GET_INTERIOR_ROOM_COUNT`, `GET_INTERIOR_ROOM_INDEX_BY_HASH`, `GET_INTERIOR_ROOM_NAME`,
`GET_/SET_INTERIOR_ROOM_EXTENTS`, `GET_/SET_INTERIOR_ROOM_FLAG`, `GET_/SET_INTERIOR_ROOM_TIMECYCLE`
([`0x31C9A848`](https://docs.fivem.net/natives/?_0x31C9A848)), `GET_INTERIOR_PORTAL_COUNT`,
`GET_/SET_INTERIOR_PORTAL_FLAG`, `GET_/SET_INTERIOR_PORTAL_ROOM_FROM/TO`,
`GET_/SET_INTERIOR_PORTAL_CORNER_POSITION`, `GET_INTERIOR_PORTAL_ENTITY_*`,
`GET_INTERIOR_POSITION`. Useful for debugging portals or switching a room's timecycle at runtime
without re-exporting.

Example (FiveM client Lua):

```lua
local coords = vector3(-1150.0, -1520.0, 10.6)   -- a point inside your MLO

CreateThread(function()
  local interior = GetInteriorAtCoords(coords.x, coords.y, coords.z)
  if interior == 0 then return end               -- 0 = no interior here
  PinInteriorInMemory(interior)
  while not IsInteriorReady(interior) do Wait(0) end

  ActivateInteriorEntitySet(interior, 'my_mlo_style_modern')
  DeactivateInteriorEntitySet(interior, 'my_mlo_style_old')
  RefreshInterior(interior)                      -- [practice] needed so changes show immediately

  -- runtime room timecycle swap (Cfx native)
  local room = GetInteriorRoomIndexByHash(interior, GetHashKey('main_room'))
  if room ~= -1 then SetInteriorRoomTimecycle(interior, room, GetHashKey('mp_gr_int01_white')) end
end)

-- scripted ymap (ymap flagged "Scripted")
RequestIpl('my_mlo_extras')        -- RemoveIpl('my_mlo_extras') to unload
```

- `RefreshInterior` after toggling entity sets is common practice **[practice]**; the native has no
  official description.
- **Teleport "doors"** (shells): fade out (`DO_SCREEN_FADE_OUT` `0x891B5B39AC6302AF`), wait,
  `SET_ENTITY_COORDS` to the interior spawn, wait for collision/`IS_INTERIOR_READY`, fade in.
  For real swinging doors in MLOs see the official door guide
  ([FiveM Part 8 – Door Creation](https://docs.fivem.net/docs/assets-manual/beginner-series/part-8/))
  and the door system natives above. Animated map objects:
  [Part 7](https://docs.fivem.net/docs/assets-manual/beginner-series/part-7/).
- RedM: call by name where your runtime exposes it; otherwise
  `Citizen.InvokeNative(0x174D0AAB11CED739, interior, 'set_name')`.

---

## 7. RedM specifics

### 7.1 What is the same

- RedM resources use the same manifest system with `game 'rdr3'`
  ([Resource manifest](https://docs.fivem.net/docs/scripting-reference/resource-manifest/resource-manifest/)).
- RDR2 still uses `.ymap`/`.ytyp` concepts (entities, archetypes, MLO interiors, entity sets —
  RDR3 has the entity-set natives in §6). RedM accepts **raw XML** `.ymap/.ytyp` in `stream/`
  ([FiveM cookbook](https://docs.fivem.net/docs/cookbook/2021/04/09/fyi-fivem-and-redm-support-raw-ymap-ytyp-files/)).

### 7.2 What differs

| Topic | RedM | Source |
|---|---|---|
| Manifest | `game 'rdr3'` plus the `rdr3_warning` line | [manifest docs](https://docs.fivem.net/docs/scripting-reference/resource-manifest/resource-manifest/); warning text **[secondary]** |
| Binary formats | RDR2 resource formats/shaders differ from GTA V; GTA V binaries cannot be streamed as-is | [07](07-fivem-redm-pipeline.md); conversion via RedM's `formats:convert` command was suggested by a Cfx contributor in 2021 **[secondary]** ([thread 2657844](https://forum.cfx.re/t/can-i-make-customm-mlos-or-edit-existing-interiors-in-redm/2657844)) |
| Binary ymap/ytyp | In 2021 "no tool currently can save RDR-format PSO/RSC files", so use text XML **[secondary, likely outdated]** | thread 2657844 |
| Natives | Different hashes; IPL natives are `REQUEST_IPL_HASH` etc. (take a hash) | [rdr3 nativedb](https://github.com/alloc8or/rdr3-nativedb-data) |
| Oversized-asset warning | Not checked by the server for RedM | [ResourceStreamComponent.cpp](https://github.com/citizenfx/fivem/blob/master/code/components/citizen-server-impl/src/ResourceStreamComponent.cpp) |
| `data_file` types | The documented list is GTA V's; RDR3 equivalents **[unverified]** | [Data Files](https://docs.fivem.net/docs/game-references/data-files/) |
| `#map` naming | The brief mentions "#map"; no source found describing RDR2 `#map`/`#typ` naming | **[unverified]** |

Minimal RedM map manifest (from a 2021 community guide **[secondary]**,
[thread 4759992](https://forum.cfx.re/t/redm-streaming-loading-ymaps-and-conversion-to-modern-ymap-xml-format/4759992);
prefer `cerulean` today, as in [07](07-fivem-redm-pipeline.md)):

```lua
fx_version 'cerulean'
game 'rdr3'
this_is_a_map 'yes'
rdr3_warning 'I acknowledge that this is a prerelease build of RedM, and I am aware my resources *will* become incompatible once RedM ships.'
```

The exact `rdr3_warning` string is checked by RedM; a missing or wrong string produces "does not
contain the RedM pre-release warning" **[secondary]**
([thread 5199422](https://forum.cfx.re/t/cant-run-my-script/5199422)). Copy it verbatim.

### 7.3 Tool support state (as of 2026-12)

| Tool | RDR2 status | Source |
|---|---|---|
| **CodeWalker** (GitHub master) | GTA V only — no RDR code in the repo tree | [repo](https://github.com/dexyfex/CodeWalker) |
| **CodeX** | Described by RedM creators as the RDR2 counterpart to CodeWalker, a paid tool by dexyfex, used for world view and ybn export | **[secondary/unverified]** — [thread 5316563](https://forum.cfx.re/t/tutorial-mlo-redm-mlo-creation-tutorial-for-redm/5316563), [thread 5361330](https://forum.cfx.re/t/tutorial-world-collisions-in-redm-edit-export-stream-blender-sollumz-codex/5361330); no official page found |
| **Sollumz** (main) | GTA V (Legacy + Enhanced) | [repo](https://github.com/Sollumz/Sollumz) |
| **Sollumz_RDR** | "Experimental fork with Red Dead Redemption 2 support"; README: "Do not use if you are not aware with Sollumz codebase. NOT FOR REGULAR USAGE"; lists YMAP as partial; last push 2026-10 | [Sollumz/Sollumz_RDR](https://github.com/Sollumz/Sollumz_RDR) |
| **OpenIV** | RDR2 support since 4.0 (browse/extract, file names) | [listing](https://www.gta5-mods.com/tools/openiv) **[secondary]** |
| **AMV tool** (WildRP) | RDR2 ambient-volume tool credited in RedM MLO tutorials | [WildRP-AMV-tool](https://github.com/WildRP/WildRP-AMV-tool) **[secondary]** |
| **spooner** (kibook) / lambda2ymap | In-game entity spawner for FiveM/RedM that outputs XML ymaps; converter for old map-editor files | [kibook/spooner](https://github.com/kibook/spooner), via thread 4759992 **[secondary]** |

RedM MLO tutorials (secondary, video-based): [YourMAPS MLO tutorial 2025](https://forum.cfx.re/t/tutorial-mlo-redm-mlo-creation-tutorial-for-redm/5316563),
[ultrahacx 2022](https://forum.cfx.re/t/tutorial-how-to-create-custom-mlo-for-redm/4828971),
[YourMAPS YBN tutorial 2025](https://forum.cfx.re/t/tutorial-world-collisions-in-redm-edit-export-stream-blender-sollumz-codex/5361330)
(covers `hi@` ybns, doorway cutting, occlusion mesh flicker).

**Bottom line for RedM:** the concepts and resource layout match FiveM, but authoring binary RDR2
assets depends on experimental (Sollumz_RDR) or closed/paid (CodeX) tools. Plan RedM MLO work as a
separate, higher-risk track and keep [07](07-fivem-redm-pipeline.md)'s "RedM (future)" caveats.

---

## 8. Optimization, QA and common bugs

### 8.1 Budgets **[practice]**

There are **no official poly/drawcall budgets** from Cfx.re or Rockstar. Guidance:

- Count **faces/triangles**, not vertices — exported vertex counts are higher because game
  vertices are face corners with unique attributes ([Sollumz FAQ](https://docs.sollumz.org/support/faq)).
- **Drawcalls ≈ number of (drawable × material/shader) groups visible.** Merge static shell
  geometry per room, reuse a small set of materials, put small clutter in a few combined drawables
  or entity sets.
- Use rooms/portals to cull: an interior split into sensible rooms renders far less than one big
  room.
- Keep each streamed file below 16 MiB physical/virtual (§5.5).
- Per-prop QC rules and the project's own triangle-limit policy: [08](08-low-poly-and-qc.md).

### 8.2 LODs

- Give the exterior shell an HD→LOD (→SLOD) chain (§2.7); interior props can rely on the MLO
  instance's `lodDist` and portal culling.
- Set `lodDist` per archetype/entity sensibly; Sollumz archetype "LOD Distance" = "Distance at
  which the object unloads" ([Sollumz: ytyp](https://docs.sollumz.org/documentation/archetype-definition.ytyp)).
- HD textures: `+hi.ytd` loaded within `hdTextureDist`; Sollumz writes the base ytd at half
  resolution and the full-res copy to `+hi` (requires mipmaps) and you must bind it in
  `_manifest.ymf` ([Sollumz: Texture Dictionaries](https://docs.sollumz.org/documentation/texture-dictionaries)).

### 8.3 Textures

- Use `.dds` textures (NVTT suggested by Cfx) ([FiveM Part 3](https://docs.fivem.net/docs/assets-manual/beginner-series/part-3/)).
- Legacy formats CodeWalker knows: A8R8G8B8, X8R8G8B8, A1R5G5B5, A8, A8B8G8R8, L8, **DXT1, DXT3,
  DXT5, ATI1, ATI2, BC7**; Gen9 uses DXGI-style formats
  ([Texture.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/Resources/Texture.cs)).
  **[practice]**: DXT1/BC1 for opaque, DXT5/BC3 for alpha, power-of-two sizes, mipmaps on,
  2048² only where it shows; most interior surfaces at 512–1024².
- Embedded textures suit unique one-off props; **shared `.ytd`** for textures reused by many
  drawables (avoid duplicate copies in memory).

### 8.4 Collision

- Use a **simplified** collision mesh (boxes for walls/floors, few polys for stairs/ramps), not a
  copy of every decorative detail **[practice]**. Apply the flag preset on the BVH
  ([Sollumz: Collisions](https://docs.sollumz.org/documentation/collisions.ybn)).
- Correct collision **materials** (concrete/wood/metal…) for footsteps and bullet effects; one
  distinct floor material per room with its Room ID.

### 8.5 Testing workflow **[practice]**

1. Preview in CodeWalker world view (your RPF / project) — check placement, rooms, portals
   (CodeWalker draws MLO bounds/portals in the project view).
2. Local FXServer with only your resource + a noclip/teleport tool; `ensure my_mlo`;
   `restart my_mlo` after each change (`this_is_a_map` reloads map storage on load —
   [manifest docs](https://docs.fivem.net/docs/scripting-reference/resource-manifest/resource-manifest/)).
3. Read the server console for oversized-asset warnings (§5.5).
4. Walk every portal in first **and** third person, day and night, with weather changes;
   check from outside at distance (LOD pop, exterior visible through windows).
5. Verify `GetInteriorAtCoords` returns non-zero inside and entity sets toggle.
6. Test with other map resources installed (ymap name conflicts).

### 8.6 Common bugs and fixes

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| Interior invisible / not loading at all | Missing `_manifest.ymf`; ymap extents not recalculated; archetype name mismatch between ymap and ytyp; ytyp not loaded | Regenerate manifest; *Calculate Extents/All Flags*; check names; try `DLC_ITYP_REQUEST` | [Part 4](https://docs.fivem.net/docs/assets-manual/beginner-series/part-4/), §5.2 |
| Model invisible in CodeWalker | UV map / colour attribute names wrong | `UVMap 0`, `Color 1` | [Sollumz FAQ](https://docs.sollumz.org/support/faq) |
| MLO disappears in first person / props vanish when moving between rooms | Wrong floor **Room ID**, wrong portal room assignment | Fix room IDs and portals | [Sollumz FAQ](https://docs.sollumz.org/support/faq) |
| Outside world flickers or vanishes from inside | Portal direction, leftover vanilla occluders, floor/room ID mismatch | Portals room→limbo pointing out; remove occluders; test single-room | [thread 5283564](https://forum.cfx.re/t/solved-occlusion-portals-or-anything-else-outside-world-flickering/5283564) **[secondary]** |
| Players/vehicles flicker or go invisible crossing portals (add-on interiors) | No interior proxy ordering | Add `interiorproxies.meta` + `INTERIOR_PROXY_ORDER_FILE` | [thread 778397](https://forum.cfx.re/t/onesync-people-stuttering-blinking-and-going-invisible-inside-interiors-mlos/778397) **[secondary]** |
| Falling through the floor / walking through walls | Flag preset not applied to BVH; no collision streamed; collision not on the floor | Apply flag preset; stream ybn; check bounds types | [Sollumz: Collisions](https://docs.sollumz.org/documentation/collisions.ybn) |
| Can't enter building | Vanilla ybn (and `hi@`) still blocks doorway | Cut the doorway in vanilla ybns and stream them under original names | [Sollumz tutorial](https://docs.sollumz.org/tutorials/creating-interiors/collisions) |
| Black/dark surfaces in MLO, pink-red glow at night | Missing vertex paint | Paint vertex colours (green interior, red exterior; gradients) | [Sollumz FAQ](https://docs.sollumz.org/support/faq) |
| Missing textures after import in Blender | Textures not exported next to the model | *Save All Textures* in CodeWalker, *Find Missing Files* in Blender | [Sollumz FAQ](https://docs.sollumz.org/support/faq) |
| Textures load late / "texture loss" / city not rendering | Oversized assets (>16–48 MiB) | Downscale/compress, split ytds | [FXServer source](https://github.com/citizenfx/fivem/blob/master/code/components/citizen-server-impl/src/ResourceStreamComponent.cpp) |
| Removed vanilla object comes back | Edited old DLC version of ymap; LOD parent in another ymap; another resource overrides same ymap | Edit latest DLC copy; remove LODs; consolidate | [threads 4482005](https://forum.cfx.re/t/codewalker-and-fivem/4482005), [826267](https://forum.cfx.re/t/remove-default-props-with-codewalker/826267) **[secondary]** |
| Entity set not showing | Wrong set name/interior ID; interior not ready; not refreshed; entities not in set's locations | Wait `IsInteriorReady`, `RefreshInterior`; check names in ytyp | §6 **[practice]** |
| Interior lighting flat / wrong colour | Room timecycle not set or custom timecycle file not loaded | Set room `timecycleName`; load `TIMECYCLEMOD_FILE` | §1.8 |
| Lights flicker / behave oddly | Old Sollumz light export bug (fixed 2.6.1) | Update Sollumz | [releases](https://github.com/Sollumz/Sollumz/releases) |
| "Physics not loading" for props in ymap | `physicsDictionary` not set / dictionary not streamed / embedded collisions disabled by entity flag 4 | Set archetype physics dictionary (or blank if embedded); check flag | [Sollumz: ytyp](https://docs.sollumz.org/documentation/archetype-definition.ytyp), [CW entity panel](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker/Project/Panels/EditYmapEntityPanel.Designer.cs) **[partly practice]** |
| Works on Legacy, broken on Enhanced | Gen8 assets on Gen9 client | Convert (Alchemist / Sollumz Gen9) into `stream_enhanced/` | [Legacy vs Enhanced](https://docs.fivem.net/docs/developers/legacy-vs-enhanced/) |

---

## 9. Lighting in MLOs

### 9.1 Lights inside drawables

Lights are embedded in `.ydr`/`.yft` ([Sollumz: Lighting](https://docs.sollumz.org/documentation/lighting-.ydr)).
CodeWalker's `LightAttributes` structure lists: Position, Colour (RGB), Flashiness, Intensity,
Flags, BoneId, Type, GroupId, TimeFlags, Falloff, FalloffExponent, CullingPlaneNormal/Offset,
ShadowBlur, VolumeIntensity, VolumeSizeScale, VolumeOuterColour, LightHash,
VolumeOuterIntensity, CoronaSize, VolumeOuterExponent, LightFadeDistance, ShadowFadeDistance,
SpecularFadeDistance, VolumetricFadeDistance, ShadowNearClip, CoronaIntensity, CoronaZBias,
Direction, Tangent, ConeInner/OuterAngle, Extent, ProjectedTextureHash; light types **Point (1),
Spot (2), Capsule (4)** ([Drawable.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/Resources/Drawable.cs)).

Sollumz supports: light presets, capsule light gizmos, culling-plane gizmo and tool, light-shaft
archetype extension, Light Effect entity extension (override lights per entity), cone-angle
clamping on export (2.9.1), and **Bake LOD Lights** that generates `lodlights`/`distlodlights`
ymaps (2.9.0) ([Sollumz releases](https://github.com/Sollumz/Sollumz/releases)).

**[practice]**: few shadow-casting lights per room (each costs a shadow pass); use
`LightFadeDistance`/`ShadowFadeDistance`; use culling planes so lights don't leak through walls;
TimeFlags to switch lights by hour.

### 9.2 Timecycle per room

Room `timecycleName`/`secondaryTimecycleName`/`blend`, MLO timecycle modifier spheres, and room
flags *No Directional Light*, *No Exterior Lights*, *Force Directional Light On* control how much
sun/exterior light affects a room (§1.4, §1.8). Rockstar timecycle names from vanilla interiors can
be reused; custom ones need a `TIMECYCLEMOD_FILE` (§5.2). Change at runtime with
`SET_INTERIOR_ROOM_TIMECYCLE` (§6).

### 9.3 Emissive

Use an emissive shader variant for screens/signs/lamp shades **[practice]**; night-only emissives
use a **Time** archetype ("Time archetypes are for time based objects such as window emissives that
only show up at night") ([Sollumz: ytyp](https://docs.sollumz.org/documentation/archetype-definition.ytyp)).

### 9.4 Baked vertex colours / AO

- GTA V shaders read **vertex colour** for baked lighting: the documented rule is **green for
  inside MLOs, red for outdoors**; "A prop will glow a pinkish red colour at nighttime, or be dark
  or black in an mlo if it has not had vertex paint applied"; real assets use gradients, not one
  flat colour ([Sollumz FAQ](https://docs.sollumz.org/support/faq),
  [FiveM Part 3](https://docs.fivem.net/docs/assets-manual/beginner-series/part-3/)).
- Interpretation commonly given **[unverified]**: R ≈ natural/sky ambient occlusion, G ≈
  artificial (interior) ambient, B often used for other shader inputs (e.g. foliage/wind) — check
  per shader; only the red/green rule above is documented.
- Entities also have `ambientOcclusionMultiplier` and `artificialAmbientOcclusion` fields in the
  ymap ([MetaTypes.cs](https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs));
  archetype flag "Use Ambient Scale" takes ambient scale from the area
  ([Sollumz: Archetype Flags](https://docs.sollumz.org/documentation/archetype-definition.ytyp/archetype-flags)).
- Workflow **[practice]**: bake AO in Blender to a vertex-colour layer, then tint toward green for
  interior surfaces (darker in corners, brighter near windows/lights).

---

## 10. Tool list

| Tool | Purpose | Platform | GTA V | RDR2 | Link | Licence / cost |
|---|---|---|---|---|---|---|
| **CodeWalker** | World viewer/editor: ymap/ytyp/MLO, ynv, ynd, RPF Explorer, manifest generator, Gen9 converter | Windows x64, .NET, DX11 | Yes | No (master) | [GitHub](https://github.com/dexyfex/CodeWalker), builds via Discord | Free; source public; GitHub detects no licence (Notice.txt has © dexyfex + MIT-style third-party text) **[licence unverified]** |
| **CodeX** | RDR2 (and reportedly GTA) world viewer/exporter | Windows | ? | Yes **[secondary]** | none official found | Paid **[secondary]** |
| **Blender** | Modelling | Win/macOS/Linux | — | — | [blender.org](https://www.blender.org/download/) | Free, GPL |
| **Sollumz** | Blender add-on: ydr/ydd/yft/ybn/ytd/ytyp (MLO rooms, portals, entity sets)/ymap/ycd, Gen8+Gen9, native binary via pyMateria | Blender 4.0+ (5.3 in 2.9.1) | Yes | No | [GitHub](https://github.com/Sollumz/Sollumz), [docs](https://docs.sollumz.org/) | GPL-3.0, free |
| **Sollumz_RDR** | Experimental RDR2 fork | Blender 4.0+ | — | Experimental | [GitHub](https://github.com/Sollumz/Sollumz_RDR) | GPL-3.0, free |
| **OpenIV** | Archive manager/editor, openFormats, SP mods folder | Windows | Yes | Since 4.0 (browse) | [openiv.com](https://openiv.com/) | Free **[licence unverified]** |
| **GIMS Evo** | 3ds Max import/export of models and collisions (openFormats) | 3ds Max (older versions) | Partial | No | [listing](https://www.gta5-mods.com/tools/gims-evo-with-gta-v-support) | Free plugin; 3ds Max is commercial |
| **RAGE Evo** | 3ds Max suite incl. ymap/ytyp/MLO | 3ds Max 2021+ | Yes **[unverified]** | No | [mirror listing](https://gta5mod.net/gta-5-mods/tools/rage-evo-i-enhanced-gta-v-modding-suite-for-3ds-max-v1-0/) | **[unverified]** |
| **Alchemist** | Cfx.re converter Legacy → Enhanced assets | — | Yes | — | [docs](https://docs.fivem.net/docs/alchemist/) | Cfx.re tool |
| **NVIDIA Texture Tools (NVTT)** | DDS compression | Win/Linux | Yes | Yes | referenced in [FiveM Part 3](https://docs.fivem.net/docs/assets-manual/beginner-series/part-3/) | Free |
| **ht_mlotool** | Audio occlusion generation for MLOs | FiveM resource + CodeWalker | Yes | — | [GitHub](https://github.com/Hedgehog-Technologies/ht_mlotool) | **[secondary]** |
| **spooner / lambda2ymap** | In-game spawner exporting ymaps; old map format converter | FiveM/RedM | Yes | Yes | [kibook/spooner](https://github.com/kibook/spooner) | **[secondary]** |
| **WildRP AMV tool** | RDR2 ambient volume tool used in RedM MLOs | — | — | Yes | [GitHub](https://github.com/WildRP/WildRP-AMV-tool) | **[secondary]** |
| **FXServer / txAdmin** | Local test server | Win/Linux | Yes | Yes | [docs](https://docs.fivem.net/docs/server-manual/setting-up-a-server/) | Free |

---

## 11. First-MLO checklist and pitfalls

### 11.1 Step-by-step "first MLO" (FiveM, Blender + Sollumz + CodeWalker)

- [ ] **Tools**: CodeWalker (Discord build) + nametables RPF; Blender LTS; Sollumz with pyMateria
      ([Part 1](https://docs.fivem.net/docs/assets-manual/beginner-series/part-1/)).
- [ ] **Pick** a small building (1–2 rooms). Note its model, ymap(s), ybn(s) incl. `hi@`.
- [ ] **Extract** model, textures, ybns, ymaps (latest DLC versions).
- [ ] **Blender**: import; align; move to origin; keep a Location reference.
- [ ] **Model** the shell + doorway, then props. Prefix every name (`myorg_mlo1_*`).
- [ ] **Shaders/textures**: Sollumz shaders; `.dds` (BC1/BC3); shared `.ytd` for shared textures.
- [ ] **UV/colour names**: `UVMap 0`, `Color 1`; vertex paint (green inside, gradients).
- [ ] **Collision**: simplified copy → Composite → flag preset → materials; one floor material
      per room with Room ID.
- [ ] **Vanilla collision**: cut the doorway in `name.ybn` and `hi@name.ybn`.
- [ ] **Convert to Drawable**, set LOD distances.
- [ ] **ytyp**: Base archetypes for drawables; MLO archetype from the collision; Rooms (limbo
      first) with bounds from vertices; Portals (4 corners, arrows pointing out room→limbo);
      Entities assigned to rooms; room timecycle; optional entity sets.
- [ ] **Export** Gen8 (and Gen9 if targeting Enhanced) — native or XML→RPF Explorer.
- [ ] **Ymap** (CodeWalker or Sollumz Maps): MLO instance at the exact Location; Calculate Extents
      + All Flags; save; **generate `_manifest.ymf`**.
- [ ] **Vanilla clean-up**: remove clashing props and occluders inside the volume; edit LOD ymaps
      if needed; save under original names.
- [ ] **Resource**: `stream/` (+ `stream_enhanced/`), `fxmanifest.lua` with `this_is_a_map 'yes'`;
      optional `interiorproxies.meta`, timecycle file, `DLC_ITYP_REQUEST`.
- [ ] **Test**: console size warnings; first/third person through every portal; day/night;
      from outside at distance; `GetInteriorAtCoords` non-zero; entity sets toggle.
- [ ] **Release**: escrow only protects ydr/ydd/yft; document required game build.

### 11.2 Pitfalls

1. **Portals facing the wrong way** or a missing portal → rooms/exterior disappear.
2. **One floor material for all rooms** → can't assign room IDs → culling breaks.
3. **No flag preset on the BVH** → no collision.
4. **Forgetting `_manifest.ymf`** or stale extents/flags after edits.
5. **Editing an old DLC ymap** (newer DLC overrides it) or **two resources** editing the same
   vanilla ymap.
6. **Leftover vanilla occluders / LOD entities** inside your hollowed building.
7. **Oversized textures** (≥16 MiB per file) → streaming failures for *everyone* on the server.
8. **Unprefixed names** colliding with other resources or vanilla archetypes.
9. **No vertex paint** → black interiors / glowing props at night.
10. **Assuming escrow hides your MLO layout** — ytyp/ymap/ybn stay readable.
11. **Shipping only Gen8** to an Enhanced server (use `stream_enhanced/`).
12. **Treating RedM as FiveM**: GTA V binaries don't load; tools are experimental/paid; keep the
    exact `rdr3_warning` string.

---

## 12. Unverified / contested points

| Claim | Status |
|---|---|
| Internal RAGE portal-culling algorithm (beyond field names and documented symptoms) | Unverified (no Rockstar source) |
| `DLC_ITYP_REQUEST` being required for streamed ytyps | Contested — official Part 4 omits it |
| `interiorproxies.meta` exact schema and numbering rules | Unverified — community reports only |
| Exact `rdr3_warning` string | From forum posts; consistent across sources but not seen on docs.fivem.net |
| CodeX: author dexyfex, paid, RDR2 capabilities | Secondary forum statements only |
| RAGE Evo feature list / authorship | Third-party mirror listing only |
| OpenIV licence terms; 2017 Take-Two C&D history; Rockstar ownership of Cfx.re | Not re-verified in this research |
| Vertex colour channel meanings beyond "green interior / red exterior" | Unverified |
| `RefreshInterior` needed after entity-set changes | Common practice; native undocumented |
| RedM `data_file` support, RDR2 `#map`/`#typ` naming | Unverified |
| Occlusion edits needing a resource restart | Single forum report |
| CodeWalker licence | No SPDX licence detected by GitHub |
| gtamods `.ymf` page ("scenarios") | Appears wrong; FiveM/Sollumz docs treat `_manifest.ymf` as the map manifest |

---

## 13. Sources

### Primary — Cfx.re / FiveM
- Resource manifest reference — https://docs.fivem.net/docs/scripting-reference/resource-manifest/resource-manifest/
- Data file types — https://docs.fivem.net/docs/game-references/data-files/
- 3D assets beginner series: Part 1 Tooling https://docs.fivem.net/docs/assets-manual/beginner-series/part-1/ ·
  Part 3 Creating assets in Blender https://docs.fivem.net/docs/assets-manual/beginner-series/part-3/ ·
  Part 4 Placing assets & map mods https://docs.fivem.net/docs/assets-manual/beginner-series/part-4/ ·
  Part 5 Collisions https://docs.fivem.net/docs/assets-manual/beginner-series/part-5/ ·
  Part 6 LODs https://docs.fivem.net/docs/assets-manual/beginner-series/part-6/ ·
  Part 7 Map animation https://docs.fivem.net/docs/assets-manual/beginner-series/part-7/ ·
  Part 8 Doors https://docs.fivem.net/docs/assets-manual/beginner-series/part-8/
- Cookbook: FiveM and RedM support raw .ymap/.ytyp — https://docs.fivem.net/docs/cookbook/2021/04/09/fyi-fivem-and-redm-support-raw-ymap-ytyp-files/
- Asset Escrow — https://docs.fivem.net/docs/server-manual/asset-escrow/
- What's changed in FiveM for GTAV Enhanced — https://docs.fivem.net/docs/developers/legacy-vs-enhanced/
- Onboarding guide FiveM for GTAV Enhanced — https://docs.fivem.net/docs/server-manual/onboarding-guide-fivem-for-gtav-enhanced/
- Alchemist docs (linked, not read) — https://docs.fivem.net/docs/alchemist/
- Native DB: https://runtime.fivem.net/doc/natives.json · https://runtime.fivem.net/doc/natives_cfx.json · per-native pages https://docs.fivem.net/natives/
- FXServer source, asset size check — https://github.com/citizenfx/fivem/blob/master/code/components/citizen-server-impl/src/ResourceStreamComponent.cpp

### Primary — CodeWalker
- Repo and README — https://github.com/dexyfex/CodeWalker
- MetaTypes.cs (CMapData, CEntityDef, CMlo*, occluders, enums) — https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs
- YmapFile.cs (CalcFlags, CalcExtents) — https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/FileTypes/YmapFile.cs
- Texture.cs — https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/Resources/Texture.cs
- Drawable.cs (LightAttributes) — https://github.com/dexyfex/CodeWalker/blob/master/CodeWalker.Core/GameFiles/Resources/Drawable.cs
- Project panels (room/portal/entity-set/ymap/entity editors) — https://github.com/dexyfex/CodeWalker/tree/master/CodeWalker/Project/Panels

### Primary — Sollumz
- Repo / README / releases — https://github.com/Sollumz/Sollumz · https://github.com/Sollumz/Sollumz/releases
- Sollumz_RDR — https://github.com/Sollumz/Sollumz_RDR
- Docs: features https://docs.sollumz.org/features · FAQ https://docs.sollumz.org/support/faq ·
  ytyp https://docs.sollumz.org/documentation/archetype-definition.ytyp ·
  archetype flags https://docs.sollumz.org/documentation/archetype-definition.ytyp/archetype-flags ·
  archetype extensions https://docs.sollumz.org/documentation/archetype-definition.ytyp/archetype-extensions ·
  collisions https://docs.sollumz.org/documentation/collisions.ybn ·
  maps https://docs.sollumz.org/documentation/maps · entities https://docs.sollumz.org/documentation/maps/entities ·
  texture dictionaries https://docs.sollumz.org/documentation/texture-dictionaries ·
  lighting https://docs.sollumz.org/documentation/lighting-.ydr
- Creating Interiors tutorial — https://docs.sollumz.org/tutorials/creating-interiors (subpages: picking-a-building,
  importing-from-codewalker, planning, modeling, collisions, create-ytyp, export-blender, create-ymap)
- Asset conversion for GTAV Enhanced — https://docs.sollumz.org/tutorials/asset-conversion-for-gtav-enhanced

### Primary — RDR3 natives
- alloc8or RDR3 native DB data — https://github.com/alloc8or/rdr3-nativedb-data

### Reference wiki (mostly stubs)
- gtamods .ymap https://gtamods.com/wiki/.ymap · .ydd https://gtamods.com/wiki/.ydd · .yft https://gtamods.com/wiki/.yft · .ynv https://gtamods.com/wiki/.ynv

### Secondary (community; treat with care)
- cfx.re 778397 — interior proxy ordering fix: https://forum.cfx.re/t/onesync-people-stuttering-blinking-and-going-invisible-inside-interiors-mlos/778397
- cfx.re 5283564 — exterior flicker, portal direction: https://forum.cfx.re/t/solved-occlusion-portals-or-anything-else-outside-world-flickering/5283564
- cfx.re 826267 — removing default props: https://forum.cfx.re/t/remove-default-props-with-codewalker/826267
- cfx.re 4482005 — DLC level overrides: https://forum.cfx.re/t/codewalker-and-fivem/4482005
- cfx.re 4759992 — RedM ymap streaming + rdr3_warning: https://forum.cfx.re/t/redm-streaming-loading-ymaps-and-conversion-to-modern-ymap-xml-format/4759992
- cfx.re 5199422 — RedM pre-release warning error: https://forum.cfx.re/t/cant-run-my-script/5199422
- cfx.re 2657844 — RedM MLO, formats:convert: https://forum.cfx.re/t/can-i-make-customm-mlos-or-edit-existing-interiors-in-redm/2657844
- cfx.re 5316563 — RedM MLO tutorial (YourMAPS, mentions CodeX): https://forum.cfx.re/t/tutorial-mlo-redm-mlo-creation-tutorial-for-redm/5316563
- cfx.re 5361330 — RedM YBN tutorial: https://forum.cfx.re/t/tutorial-world-collisions-in-redm-edit-export-stream-blender-sollumz-codex/5361330
- cfx.re 4828971 — RedM MLO tutorial (ultrahacx, 2022): https://forum.cfx.re/t/tutorial-how-to-create-custom-mlo-for-redm/4828971
- cfx.re 1764640 — texture size optimisation how-to: https://forum.cfx.re/t/how-to-optimize-texture-size-fixing-oversized-assets-bring-any-texture-dictionary-under-16-mb-physical-memory/1764640
- OpenIV listing — https://www.gta5-mods.com/tools/openiv · site https://openiv.com/
- GIMS Evo listing — https://www.gta5-mods.com/tools/gims-evo-with-gta-v-support
- YTYP Importer for 3ds Max — https://www.gta5-mods.com/tools/ytyp-importer-for-3ds-max-gta-v-modding
- RAGE Evo (mirror listing) — https://gta5mod.net/gta-5-mods/tools/rage-evo-i-enhanced-gta-v-modding-suite-for-3ds-max-v1-0/
- ht_mlotool — https://github.com/Hedgehog-Technologies/ht_mlotool
- kibook/spooner — https://github.com/kibook/spooner
- WildRP AMV tool — https://github.com/WildRP/WildRP-AMV-tool
