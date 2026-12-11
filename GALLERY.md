# Gallery

Every example in this repository, all built with the skill and all exported to FiveM. Click a name or a picture
for the full steps, the build script and the export commands.

- [Animated props](#animated-props): [Lantern post](#lantern-post) · [Glowing mushroom log](#glowing-mushroom-log) ·
  [Crystal altar](#crystal-altar) · [Apple tree](#apple-tree) · [Treasure chest](#treasure-chest)
- [Static props](#static-props): [Brewing station](#brewing-station) · [Hand tools and weapons](#hand-tools-and-weapons)
- [Particle effects](#particle-effects): [Lantern post fireflies](#lantern-post-fireflies) ·
  [Brewing station steam](#brewing-station-steam)

[← Back to README](README.md)

---

## Animated props

<table>
  <tr>
    <td align="center" width="33%">
      <a href="#glowing-mushroom-log"><img src="examples/glow_mushroom_log/preview/mushroom_boop.gif" width="260" alt="Glowing mushroom log: soft squash and stretch"></a>
    </td>
    <td align="center" width="33%">
      <a href="#crystal-altar"><img src="examples/crystal_altar/preview/altar_spin.gif" width="260" alt="Crystal altar: looping spin with a purple light"></a>
    </td>
    <td align="center" width="33%">
      <a href="#apple-tree"><img src="examples/apple_tree/preview/tree_idle.gif" width="260" alt="Apple tree: wind idle with glowing apples"></a>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="#lantern-post"><img src="examples/lantern_post/preview/lantern_sway.gif" width="260" alt="Lantern post: breeze sway, candle light and fireflies"></a>
    </td>
    <td></td>
    <td></td>
  </tr>
</table>

### Lantern post

<details>
<summary>Show stills, turntable and details</summary>

<a href="examples/lantern_post/README.md"><img src="examples/lantern_post/preview/lantern_sway.gif" width="420" alt="Lantern post: lantern swaying in a breeze with fireflies at night"></a>

A realistic hanging lantern post: hewn wooden post and arm on a stone plinth and cobbles, iron fittings,
and a carriage lantern on a chain. The glass glows, a candle-flicker light rides on the swinging lantern
bone, and fireflies drift round it. Model, clip, light and particles are one FiveM resource: one
`ensure`, and every lantern post sways and gets its fireflies by itself.

**2,016 tris · 2 bones · breeze sway loop (auto-play) · PBR wood, iron, stone · point light on a moving bone ·
firefly particles** — [steps](examples/lantern_post/README.md)

<table>
  <tr>
    <td align="center"><img src="examples/lantern_post/preview/still_night.jpg" width="300" alt="Night still"><br><sub>Night</sub></td>
    <td align="center"><img src="examples/lantern_post/preview/turntable_sheet.jpg" width="500" alt="360 degree turntable"><br><sub>360° turntable with the player</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><img src="examples/lantern_post/preview/lantern_sway_sheet.jpg" width="700" alt="Sway clip frames"><br><sub>Sway clip</sub></td>
  </tr>
</table>

</details>

### Glowing mushroom log

<details>
<summary>Show stills, turntable and details</summary>

<a href="examples/glow_mushroom_log/README.md"><img src="examples/glow_mushroom_log/preview/mushroom_boop.gif" width="420" alt="Glowing mushroom log: boop clip"></a>

A cut log with five red-capped mushrooms whose spots glow. Stems bend instead of tipping, caps trail
behind, everything squashes and stretches.

**3,012 tris · 11 bones · 3 clips (idle, wake, boop) · emissive spots** —
[steps](examples/glow_mushroom_log/README.md)

<table>
  <tr>
    <td align="center"><img src="examples/glow_mushroom_log/preview/stills_day_dusk.jpg" width="400" alt="Day and dusk stills"><br><sub>Day and dusk</sub></td>
    <td align="center"><img src="examples/glow_mushroom_log/preview/mushroom_idle_sheet.jpg" width="400" alt="Idle clip frames"><br><sub>Idle clip</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="examples/glow_mushroom_log/preview/mushroom_wake_sheet.jpg" width="400" alt="Wake clip frames"><br><sub>Wake clip</sub></td>
    <td align="center"><img src="examples/glow_mushroom_log/preview/mushroom_boop_sheet.jpg" width="400" alt="Boop clip frames"><br><sub>Boop clip</sub></td>
  </tr>
</table>

</details>

### Crystal altar

<details>
<summary>Show stills, turntable and details</summary>

<a href="examples/crystal_altar/README.md"><img src="examples/crystal_altar/preview/altar_spin.gif" width="420" alt="Crystal altar: spin clip"></a>

A dark-stone altar with glowing skull eyes, a floating purple crystal and a ring of glowing runes. One
looping clip turns the ring and the crystal; a real Sollumz point light rides on the crystal bone.

**3,476 tris · 3 bones · looping clip · purple point light on a moving bone** —
[steps](examples/crystal_altar/README.md)

<table>
  <tr>
    <td align="center"><img src="examples/crystal_altar/preview/still.jpg" width="400" alt="Altar still"><br><sub>Still</sub></td>
    <td align="center"><img src="examples/crystal_altar/preview/turntable_sheet.jpg" width="400" alt="360 degree turntable"><br><sub>360° turntable with the player</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><img src="examples/crystal_altar/preview/altar_spin_sheet.jpg" width="600" alt="Spin clip frames"><br><sub>Spin clip</sub></td>
  </tr>
</table>

</details>

### Apple tree

<details>
<summary>Show stills, turntable and details</summary>

<a href="examples/apple_tree/README.md"><img src="examples/apple_tree/preview/tree_idle.gif" width="420" alt="Apple tree: wind idle"></a>

A tree almost three times the player's height. The wind idle travels from the trunk to the branches,
leaves and apples; each of the sixteen glowing apples carries its own light.

**13,282 tris · 33 bones · wind idle clip · 16 lights, one per apple** —
[steps](examples/apple_tree/README.md)

<table>
  <tr>
    <td align="center"><img src="examples/apple_tree/preview/still_day.jpg" width="400" alt="Apple tree by day"><br><sub>Day</sub></td>
    <td align="center"><img src="examples/apple_tree/preview/still_dusk.jpg" width="400" alt="Apple tree at dusk"><br><sub>Dusk</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="examples/apple_tree/preview/turntable_sheet.jpg" width="400" alt="360 degree turntable"><br><sub>360° turntable with the player</sub></td>
    <td align="center"><img src="examples/apple_tree/preview/tree_idle_sheet.jpg" width="400" alt="Idle clip frames"><br><sub>Idle clip</sub></td>
  </tr>
</table>

</details>

### Treasure chest

<details>
<summary>Show stills, turntable and details</summary>

<a href="examples/animated_chest/README.md"><img src="examples/animated_chest/preview/chest_open_sheet.png" width="600" alt="Treasure chest: open clip frames"></a>

The worked example of the rigging and animation route: the lid opens on its back hinge and the latch
swings as it lifts.

**144 tris · 3 bones · 3 clips** — [steps](examples/animated_chest/README.md)

</details>

---

## Static props

### Brewing station

<details>
<summary>Show stills, turntable and details</summary>

<a href="examples/brewing_station/README.md"><img src="examples/brewing_station/preview/pbr_three_quarter.png" width="420" alt="Brewing station with PBR materials"></a>

An alchemist's table built with Blender Python: cauldron on an iron stand, a book on a lectern, potions,
a candle, an hourglass, a mortar and pestle, a retort stand and papers. Free CC0 PBR materials from
ambientCG on chosen parts.

**4,408 tris · procedural · PBR variant on the table and cauldron** — [steps](examples/brewing_station/README.md)

<table>
  <tr>
    <td align="center"><img src="examples/brewing_station/preview/turn_000.png" width="200" alt="Front"><br><sub>0°</sub></td>
    <td align="center"><img src="examples/brewing_station/preview/turn_090.png" width="200" alt="Side"><br><sub>90°</sub></td>
    <td align="center"><img src="examples/brewing_station/preview/turn_180.png" width="200" alt="Back"><br><sub>180°</sub></td>
    <td align="center"><img src="examples/brewing_station/preview/top.png" width="200" alt="Top"><br><sub>Top</sub></td>
  </tr>
</table>

</details>

### Hand tools and weapons

<details>
<summary>Show stills, turntable and details</summary>

<a href="examples/hand_tools/README.md"><img src="examples/hand_tools/preview/turn_045.png" width="420" alt="Hand tools lineup"></a>

Four hard-surface props made with the skill's hard-surface helpers: a fixed-blade knife, a claw hammer,
a combination wrench (booleans for the ring and open ends) and a generic, unbranded pistol.

**Knife 1,408 · hammer 580 · wrench 776 · pistol 2,954 tris · hard surface** —
[steps](examples/hand_tools/README.md)

<table>
  <tr>
    <td align="center"><img src="examples/hand_tools/preview/knife.png" width="300" alt="Knife close-up"><br><sub>Knife</sub></td>
    <td align="center"><img src="examples/hand_tools/preview/pistol.png" width="300" alt="Pistol close-up"><br><sub>Pistol</sub></td>
    <td align="center"><img src="examples/hand_tools/preview/top.png" width="300" alt="Top view"><br><sub>Top</sub></td>
  </tr>
</table>

</details>

---

## Particle effects

### Lantern post fireflies

<details>
<summary>Show stills, turntable and details</summary>

<a href="examples/lantern_post/README.md"><img src="examples/lantern_post/preview/lantern_sway.gif" width="420" alt="Fireflies around the lantern post"></a>

Fireflies round the lantern: the game's `core/ent_amb_dust_motes` cloned into `lantern_fx.ypt` without
Catalyst (fewer, longer-lived, yellow-green, and made emissive so they glow at night), merged into the
lantern post's own resource. The GIF's fireflies are a Blender stand-in; in game they are drifting glow
motes. Not seen in game yet.

**1 attach point · cloned game effect with `emissive` · same resource as the prop** —
[steps](examples/lantern_post/README.md) · [how it works](docs/15-particles-ptfx-catalyst-fivem.md)

</details>

### Brewing station steam

<details>
<summary>Show stills, turntable and details</summary>

<a href="examples/brewing_station/README.md#steam-particle-effects"><img src="examples/brewing_station/preview/ptfx_steam.gif" width="420" alt="Brewing station with steam rising from the cauldron and the retort flask"></a>

Steam over the cauldron and a thin wisp from the retort flask. Two `ptfx_*` attach points are placed
from the model itself (the brew surface and the flask mouth). A generated FiveM resource plays the game's
`core/ent_amb_steam` there on every brewing station near the player; tested in game, the effects sit
exactly on the attach points. The GIF is a Blender particle preview of the placement only: the game's
`ent_amb_steam` is a much thinner, straighter plume.

**2 attach points · game effect `core/ent_amb_steam` · no `.ypt` needed** —
[steps](examples/brewing_station/README.md#steam-particle-effects) · [how it works](docs/15-particles-ptfx-catalyst-fivem.md)

</details>

---

## Add your own

Each example is a folder under `examples/` with a `README.md`, its build script and a `preview/` folder.
To show it here, add a section with one hero image (a GIF for animated props, a three-quarter render for
static ones), one line of stats, and a row of extra views. Keep GIFs under about 5 MB so GitHub shows them.
