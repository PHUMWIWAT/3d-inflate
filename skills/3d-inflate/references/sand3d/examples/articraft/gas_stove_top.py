# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_stove_top_f7da97f628904aa888527754f31c17d0, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_stove_top_f7da97f628904aa888527754f31c17d0   sand3d 1.5.0
# Family: stove_top   source: articraft   joints: 5   f-score: 1.0
# Entry function: gas_stove_top()

import sand3d as s3d


def gas_stove_top():
    base = cooktop()
    attached = []
    for i, (x, y) in enumerate([(-220, -120), (220, -120), (-220, 140), (220, 140)]):
        frame = s3d.local(base, x, y, 79.5)
        attached.append(s3d.at(burner(i), on=frame))
    root = s3d.group("base", base, *attached)
    knobs = []
    for i, x in enumerate([-200, -100, 0, 100, 200]):
        frame = s3d.local(root, x, -259.5, 50, 90, 0, 0)
        child = s3d.at(knob(i), on=frame)
        s3d.joint(f"base_to_knob_{i}", child, frame, kind="continuous", axis="normal")
        knobs.append(child)
    return s3d.assembly("gas_stove_top", root, *knobs)


def cooktop():
    visual = s3d.extrude("base_visual", s3d.rect(760, 520, r=10), 100)
    visual = s3d.cut(visual, s3d.at(s3d.extrude("inset_tool", s3d.rect(720, 480), 20), z=80))
    s3d.material(visual, "brushed_steel", color="#b3b3b3")
    return s3d.group("base", visual)


def burner(i):
    visual = s3d.at(s3d.cylinder(f"burner_{i}_visual", 100, 15), z=7.5)
    s3d.material(visual, "steel", color="#1a1a1a")
    return s3d.group(f"burner_{i}", visual)


def knob(i):
    visual = s3d.extrude(f"knob_{i}_visual", s3d.circle(45), 20)
    s3d.material(visual, "plastic", color="#262626")
    return s3d.group(f"knob_{i}", visual)
