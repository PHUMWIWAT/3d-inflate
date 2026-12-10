# Rigging, Skeletons and Animation (FiveM first, RedM later)

This adds bones and animation on top of the normal pipeline. Nothing before it changes: build the
model as separate parts (SKILL.md, Separate Parts), check it, run the 360° check, then rig. A
static prop still goes through `sollumz_export_ydr.py`; only a model that has to move goes
through this route.

Checked against Sollumz 2.9.1 in Blender 5.3 (headless). Not spawn-tested in game yet: say so in
every report.

## Pick the route

| What moves | Route | Output |
|---|---|---|
| Parts of a prop (lid, door, drawer, wheel, lever, sign arm) | **A. Animated prop**: `rig_parts.py` → `sollumz_export_animated.py` | skinned `.ydr` + `.ycd.xml` + `.ytyp` |
| A ped (player or NPC) doing a new motion: emote, idle, sit, work loop | **B. Ped animation**: import the game skeleton with Sollumz → `animate_bones.py` or hand keys → `--ycd-only` | `.ycd.xml` only |
| A ped holding / using the new prop | B for the ped clip + `AttachEntityToEntity` to a hand bone in Lua | `.ycd` + the static prop |
| Clothing or a new ped body | Skin to the game ped skeleton, export `.ydd` (component) / `.yft` with Sollumz | not scripted yet (see Roadmap) |
| Scrolling / flowing texture (water, screens, belts) | UV animation (Sollumz material UV transforms) | not scripted yet |

Ask which one when it is not clear. A ped never gets a new skeleton: its clips must use the game's
bone names and tags (see Bone IDs).

## Route A: animated prop

```bash
blender -b -P scripts/blender/rig_parts.py -- --input out/chest.glb --output out/chest_rig.blend \
    --name treasure_chest --anim anims/chest.json --preview out/chest_anim/
blender -b -P scripts/export/sollumz_export_animated.py -- --input out/chest_rig.blend \
    --name treasure_chest --resource out/anim_props --test-command
```

Then convert `stream/treasure_chest.ycd.xml` to a binary `.ycd` (YCD to binary, below).
Worked example: `examples/animated_chest/` (repo root).

What `rig_parts.py` does:

1. One armature named `<name>`; root bone `<name>_root` at the model origin (Sollumz gives the root
   tag 0).
2. One bone per **movable** part, its head at the part's origin (that is why every part's origin
   must sit on its hinge / axle), parented like the parts (`chest_lid` → `chest_latch`).
   Movable = the parts keyed in `--anim`, or `--movable "door_*,lid"`, or every part.
   Non-movable parts ride on the nearest movable ancestor's bone, else the root.
3. Rigid skin: every vertex of a part 100 % on its bone (vertex group = bone name, Armature
   modifier). This is how GTA animates props: the part turns as one piece.
   `--soft "*_stem_*,*_tail"` makes the matching parts bend instead (stems, tails, antennae,
   cloth flaps): each vertex is shared between the parent bone and the part's own bone, 100 %
   parent at the pivot to 100 % own bone at the far end (smoothstep), at most 2 weights per
   vertex. A rotation then curves the part like a bending stalk. Rigid stays the default.
4. Weight check: every vertex has 1-4 bone weights summing to 1 (GTA limit: 4 per vertex).
5. `--anim` keys the clips (format below), `--preview` renders frame 0, middle and end of every
   clip. **Look at them**: the part must swing around the right edge and not pass through others.
6. Saves the `.blend` (the master for later changes). `--glb` also writes a rigged GLB.

What `sollumz_export_animated.py` does:

1. Joins the skinned parts into one model (materials as in the static export: BC1 texture, normal
   and spec maps embedded), makes the **armature the drawable** (that is how Sollumz stores a
   skinned `.ydr`) and adds bone flags `RotX/Y/Z TransX/Y/Z` on every non-root bone.
2. Collision `--collision mesh` (default): a static bound of the rest (closed) pose.
3. One clip dictionary named `--dict` (default `--name`); every action becomes one animation
   `<clip>_anim` and one clip `<clip>`.
4. `.ytyp` archetype with `clipDictionary = <dict>` and the flag "Has Anim (YCD)".
5. Reads the `.ydr` and `.ycd.xml` back and compares bones, triangles and clip names.
   Must end with `RESULT: OK`.

In game (`--test-command` adds `client_anim_test.lua`):

```
/animprop treasure_chest treasure_chest chest_open
/propclip treasure_chest chest_close
```

Lua for a real script: `RequestAnimDict(dict)` until `HasAnimDictLoaded`, then
`PlayEntityAnim(obj, clip, dict, 8.0, loop, true, false, 0.0, 0)`.

Idles that should always run (a swaying lantern, a turning fan, a flapping flag): `--autoplay <clip>`
with `--resource` adds `client_anim_auto.lua`, which loops the clip on every copy of the prop near
the player (spawned by any script, placed in a map, streamed in later), each at a random point of
the loop. Several props in one resource each keep their own row. Example: `examples/lantern_post/`.

Soft, cute motion (mushrooms, plants, creatures): `--soft "<patterns>"` on the bending parts,
`"scale"` keys for squash and stretch, and cap/head keys that trail the stem/body by a few frames.

Glow on an animated prop: `--emissive auto` on `sollumz_export_animated.py`; add `--light point` for
real light that spreads onto the surroundings (it follows the glowing bone, `--light-bone`). Many
glowing pieces (fruit, bulbs, gems): `--light-each island --light-max N` gives each piece its own
light on its own bone. All light flags: `fivem-assets.md`. Examples: `examples/glow_mushroom_log/`,
`examples/apple_tree/`.

## Route B: ped animation

1. The user extracts the ped model from their own game files with CodeWalker (RPF Explorer →
   `x64v.rpf/models/cdimages/componentpeds_mp_m_freemode_01.rpf` or `streamedpeds_*`); for an
   NPC use its `.yft`/`.ydd`. Never ship game files in the skill or a resource.
2. Import it in Blender with Sollumz (File > Import > Sollumz). The armature keeps the game bone
   names and tags. Save the `.blend`.
3. Key the motion: by hand in Blender (Pose mode, one action per clip), or from a spec:

   ```bash
   blender -b -P scripts/blender/animate_bones.py -- --input ped.blend --spec anims/wave.json \
       --output ped_anims.blend --armature <armature name>
   ```

   Keys go on game bones such as `SKEL_R_UpperArm`, `SKEL_R_Forearm`, `SKEL_Head`.
4. Export only the clip dictionary:

   ```bash
   blender -b -P scripts/export/sollumz_export_animated.py -- --input ped_anims.blend \
       --ycd-only --dict my_emotes --out out/emotes
   ```

5. Convert to binary, stream it in a resource, test with `/playanim my_emotes wave`
   (`TaskPlayAnim(ped, dict, clip, 8.0, -8.0, -1, flag, 0.0, false, false, false)`;
   flag 0 = once, 1 = loop, 49 = loop + upper body only + player can move).

Ped rules:

- Do not rename, add or delete bones of a game skeleton; do not move them in Edit mode. Animate
  in Pose mode only.
- Mostly rotation. Translation only on `SKEL_ROOT` (root motion) and the pelvis; translating limb
  bones stretches the skin.
- Keep the feet planted with IK in Blender while you author, but the exported clip is baked
  keys: IK constraints and drivers are not exported. Bake (Pose > Animation > Bake Action, visual
  keying) before exporting.
- Male and female freemode skeletons are close but not the same; test a clip on the one it was
  made for.
- Facial animation uses the facial bones (`FB_*`, `FACIAL_*`) and is a separate clip; leave it out
  unless asked.

## Animation spec (animate_bones.py, rig_parts.py --anim)

```json
{
  "fps": 30,
  "clips": {
    "chest_open": {"end": 30, "interp": "BEZIER",
                   "keys": {"chest_lid": [[0, {"rot": [0, 0, 0]}], [30, {"rot": [-105, 0, 0]}]]}},
    "idle_bob":   {"end": 60, "cycle": true,
                   "keys": {"chest_body": [[0, {"loc": [0, 0, 0]}], [30, {"loc": [0, 0, 0.03]}]]}}
  }
}
```

- `rot`: degrees about the **model axes** (X right, Y back, Z up; the front is −Y), around the
  bone head. The script converts it to the bone's local quaternion, so bone roll never matters.
  Sign check: a lid hinged at the back opens with a negative X rotation.
- `loc`: metres from the rest position, model axes. `end`: last frame; the clip is `end / fps` s.
- `scale`: `[x, y, z]` factors along the model axes (1 = rest) around the bone head, for squash
  and stretch (`[1.1, 1.1, 0.8]` squashes, `[0.95, 0.95, 1.15]` stretches). Child parts scale
  with their parent. Only bones that have a `scale` in a clip get a scale track (the `.ycd`
  BoneScale track, type 2); the exporter sets the ScaleX/Y/Z bone flags. Example with soft stems,
  scale and glow: `examples/glow_mushroom_log/`.
- `interp`: LINEAR (default), BEZIER (ease in and out), CONSTANT. `cycle: true` repeats frame 0
  at `end` so a loop does not pop.
- Clip names: lower case ASCII, no spaces. They become the in-game clip names.

## Bone IDs (tags), skeletons and what must match

- Every bone has a **tag** (bone ID, 0-65535). Animations address bones by tag, not by name.
- Sollumz computes the tag from the bone name with the game's hash (`calc_tag_hash`); the root bone
  is 0. A skeleton imported from the game keeps its original tags (manual tags).
- Sollumz ships a table of about 800 game bones (`sollumz/tools/BoneProperties.xml`: name, tag,
  flags). "Apply Bone Properties → To Armature / To Selected Bones"
  (`bpy.ops.sollumz.apply_bone_properties_to_armature`) sets the game tag and flags on bones whose
  names match (`SKEL_Pelvis`, `SKEL_Spine0`…, `SKEL_L_Hand`, `PH_R_Hand`, `IK_Head`…). Use it when
  a skeleton was rebuilt by hand with game bone names.
- Ped hierarchy, simplified: `SKEL_ROOT` → `SKEL_Pelvis` → thighs / calves / feet / toes, and
  `SKEL_Spine_Root` → `SKEL_Spine0-3` → clavicles → upper arms → forearms → hands → fingers, and
  `SKEL_Neck_1` → `SKEL_Head`. Extra families: `PH_*` (prop holders, attach points), `IK_*`
  (IK targets), `MH_*`/`RB_*` (helper and roll bones driven by expressions), `FB_*` (face).
- Attach a prop to a ped hand with the bone index from `GetPedBoneIndex(ped, 57005)` (right hand
  tag 57005, left 18905) and `AttachEntityToEntity`.
- A prop clip plays on any model whose skeleton has bones with the same tags, so two props can
  share a clip dictionary if their movable bones have the same names.

Keep per skeleton (when building a bone table): name, tag, parent, rest head position, flags,
and whether animation, IK or physics drives it.

## YCD to binary (CodeWalker)

Sollumz 2.9 writes clip dictionaries only as CodeWalker XML (`<dict>.ycd.xml`). FiveM needs the
binary `.ycd`. Options:

1. **CodeWalker RPF Explorer** (the user, Windows): Tools → RPF Explorer, go to a folder or a
   mods RPF you own (never edit the original game RPFs), turn on Edit mode if asked, then
   Import XML and pick `<dict>.ycd.xml`; CodeWalker writes `<dict>.ycd` there. Copy that into the
   resource `stream/` folder and delete the `.ycd.xml` from `stream/`.
2. **`scripts/export/codewalker_xml_to_binary.ps1`** (Windows PowerShell 5.1) loads the user's
   `CodeWalker.Core.dll` and converts headless; tested with CodeWalker 30 (`examples/lantern_post/`).
   Windows PowerShell 5.1 cannot start a script whose own path contains `[ ]` ("wildcard character
   pattern is not valid"): run it from the repository by a relative path, and give `-Path` as a full
   path. If it still fails, fall back to option 1.

The `.ydr` and `.ytyp` are binary already. In the report, say whether the `.ycd` was converted.

## Blender rules that break animation export

- Rotation mode **Quaternion** on pose bones (animate_bones.py sets it). Euler keys still export
  but Sollumz converts them; quaternion avoids flips.
- Start every action at frame 0; the action's frame range is the clip length
  (`use_frame_range` is set by the script).
- Apply object transforms before rigging (rig_parts.py bakes them); the armature object stays at
  the origin with no rotation or scale.
- One armature per drawable; at most 4 weights per vertex; no unweighted vertices.
- Bone names must be unique and ASCII; avoid renaming bones after keying (the action paths keep
  the old name and the export skips them with a warning).
- Blender 5.x actions are layered (slots, channelbags). Use Sollumz's `action_fcurves()` or the
  `iter_fcurves()` helper in animate_bones.py instead of `action.fcurves`.
- NLA strips are not exported; each clip is its own action. Sollumz's "Apply NLA" can bake a
  stack into one action if needed.

## Test and report

- Previews from `--preview`: frame 0, middle, end of every clip; parts move around the right
  pivot, nothing passes through other parts, the end pose is the intended one.
- Exporter: `RESULT: OK`, read-back bones = rig bones, read-back clips = actions.
- In game (the user): `/animprop` plays, the prop does not pop at the start or end, collision is
  where expected, nothing stretches.
- Report: route, bones (name, parent, pivot), clips (name, frames, seconds, loop or not), files,
  whether the `.ycd` was converted, and that it is not spawn-tested.

## RedM

Do not reuse GTA V `.ycd` or skeletons in RedM. RDR2 has its own skeletons, formats and tags.
Sollumz_RDR has early RDR YCD code, but no file it writes has been confirmed to work in game:
treat RedM animation as unsupported until it is tested (`references/redm-assets.md`).

## Roadmap (not scripted yet)

- Clothing / ped components: skin to the freemode skeleton, export `.ydd`, `.ymt` metadata.
- Fragments (`.yft`) with physics bones (breakable or swinging parts).
- UV animation clips (Sollumz material UV transforms).
- Clip tags and properties (events such as sound or VFX at a phase) through `clip_properties.tags`.
- Weighted, bending skin for creatures (auto weights + weight limit + normalise).
