# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_glove_compartment_door_4d551894c9cf4e3db24f63428e55c7a9, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_glove_compartment_door_4d551894c9cf4e3db24f63428e55c7a9   sand3d 1.5.0
# Family: glove_compartment_door   source: articraft   joints: 1   f-score: 1.0
# Entry function: glove_compartment()

import sand3d as s3d


def glove_compartment():
    dashboard = dashboard_part()
    door = door_part()
    f = s3d.local(dashboard, 0, -200, -100, 0, 0, 0)
    door = s3d.at(door, on=f)
    s3d.joint("door_hinge", door, f, kind="revolute", axis="+X", range=(0, 90))
    return s3d.assembly("glove_compartment", dashboard, door)


def dashboard_part(w=600, d=400, h=400, opening_w=400, opening_h=200, opening_depth=310):
    shell = s3d.extrude("housing", s3d.rect(w, d), h, both=True)
    frame = s3d.Frame(origin=(0, -210, 0), normal=(0, 1, 0), up=(0, 0, 1))
    tool = s3d.extrude("opening_tool", s3d.rect(opening_w, opening_h), opening_depth, on=frame)
    s3d.cut(shell, tool)
    s3d.material(shell, "plastic", color="#b2b2b2")
    return s3d.group("dashboard", shell)


def door_part(w=390, thickness=20, h=190, barrel_length=390):
    panel = s3d.at(s3d.extrude("panel", s3d.rect(w, thickness), h, both=True), y=10, z=98)
    barrel = s3d.at(s3d.extrude("hinge_barrel", s3d.circle(10), barrel_length, both=True), ry=90)
    handle = s3d.at(s3d.extrude("handle", s3d.rect(80, 20), 30, both=True), y=-10, z=160)
    for ob in (panel, barrel, handle):
        s3d.material(ob, "plastic", color="#b2b2b2")
    return s3d.group("door", panel, barrel, handle)
