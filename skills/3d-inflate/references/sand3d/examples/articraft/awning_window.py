# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_hinged_window_or_hatch_0c1c772ee77541ebb4af778074444ce6, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_hinged_window_or_hatch_0c1c772ee77541ebb4af778074444ce6   sand3d 1.5.0
# Family: hinged_window_or_hatch   source: articraft   joints: 1   f-score: 1.0
# Entry function: awning_window()

import sand3d as s3d


def awning_window():
    frame = frame_part()
    f = s3d.local(frame, 0, 245, 50)
    sash = s3d.at(sash_part(), on=f)
    s3d.joint("frame_to_sash", sash, f, kind="revolute", axis="-X", range=(0, 60.1606))
    return s3d.assembly("awning_window", frame, sash)


def frame_part():
    shell = s3d.cut(
        s3d.extrude("frame_shell", s3d.rect(800, 600), 100, both=True),
        s3d.extrude("frame_opening", s3d.rect(700, 500), 102, both=True),
    )
    left = s3d.at(
        s3d.extrude("hinge_left_frame", s3d.circle(30), 50, both=True), x=-245, y=245, z=50, ry=90
    )
    right = s3d.at(
        s3d.extrude("hinge_right_frame", s3d.circle(30), 50, both=True), x=245, y=245, z=50, ry=90
    )
    s3d.material(shell, "aluminium", color="#777777")
    s3d.material(left, "steel", color="#777777")
    s3d.material(right, "steel", color="#777777")
    return s3d.group("frame", shell, left, right)


def sash_part():
    shell = s3d.cut(
        s3d.extrude("sash_shell", s3d.rect(690, 490), 40, both=True),
        s3d.extrude("sash_opening", s3d.rect(610, 410), 42, both=True),
    )
    shell = s3d.at(shell, y=-245, z=-30)
    glass = s3d.at(s3d.extrude("glass", s3d.rect(610, 410), 10, both=True), y=-245, z=-30)
    left = s3d.at(s3d.extrude("hinge_left_sash", s3d.circle(30), 50, both=True), x=-195, ry=90)
    right = s3d.at(s3d.extrude("hinge_right_sash", s3d.circle(30), 50, both=True), x=195, ry=90)
    s3d.material(shell, "aluminium", color="#777777")
    s3d.material(glass, "glass", color="#777777")
    s3d.material(left, "steel", color="#777777")
    s3d.material(right, "steel", color="#777777")
    return s3d.group("sash", shell, glass, left, right)
