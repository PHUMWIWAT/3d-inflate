# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_create-a-simple-articulated-wooden-treasure-ches_20260426_041424_077397_f1a1c34c, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_create-a-simple-articulated-wooden-treasure-ches_20260426_041424_077397_f1a1c34c   sand3d 1.5.0
# Family: treasure_chest_with_hinged_lid   source: articraft   joints: 1   f-score: 1.0
# Entry function: wooden_treasure_chest()

import sand3d as s3d


def wooden_treasure_chest():
    chest = chest_part()
    f = s3d.local(chest, -230, 0, 364)
    lid = s3d.at(lid_part(), on=f)
    s3d.joint("lid_hinge", lid, f, kind="revolute", axis="-Y", range=(0, 78))
    return s3d.assembly("wooden_treasure_chest", chest, lid)


def chest_part(depth=460, width=820, height=360, wall=20, floor=25):
    outer = s3d.extrude("body_shell", s3d.rect(depth, width), height)
    inner = s3d.at(
        s3d.extrude("void", s3d.rect(depth - 2 * wall, width - 2 * wall), height - floor), z=floor
    )
    shell = s3d.cut(outer, inner)
    s3d.material(shell, "oak", color="#8c5729")
    clasp = s3d.at(s3d.extrude("body_clasp", s3d.rect(6, 100), 80, both=True), x=233, z=180)
    s3d.material(clasp, "brass", color="#bf9e40")
    return s3d.group("chest", shell, clasp)


def lid_part(depth=460, width=880, radius=230, thickness=18):
    outer = s3d.poly([(0, 0), (460, 0), s3d.arc(center=(230, 0), r=230, start=0, end=180)])
    # Half-round arch shell with a concentric inner cutout.
    inner = s3d.poly([(18, 0), (442, 0), s3d.arc(center=(230, 0), r=212, start=0, end=180)])
    frame = s3d.Frame((0, 0, 0), (0, -1, 0))
    shell = s3d.extrude("lid_shell", outer, width, both=True, on=frame)
    void = s3d.extrude("lid_void", inner, width - 2 * thickness, both=True, on=frame)
    shell = s3d.cut(shell, void)
    s3d.material(shell, "oak", color="#8c5729")
    clasp = s3d.at(s3d.extrude("lid_clasp", s3d.rect(6, 80), 140, both=True), x=463, z=-66)
    s3d.material(clasp, "brass", color="#bf9e40")
    return s3d.group("lid", shell, clasp)
