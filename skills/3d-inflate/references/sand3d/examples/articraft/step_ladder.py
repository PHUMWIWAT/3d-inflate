# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_simple_aframe_step_ladder_91dec6dcb59142e4a08c568e19348a43, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_simple_aframe_step_ladder_91dec6dcb59142e4a08c568e19348a43   sand3d 1.5.0
# Family: simple_aframe_step_ladder   source: articraft   joints: 1   f-score: 1.0
# Entry function: step_ladder()

import sand3d as s3d


def step_ladder():
    front = front_frame()
    rear = rear_frame()
    f = s3d.local(front, 0, 80, 1160, 0, 0, 0)
    rear = s3d.at(rear, on=f)
    s3d.joint("front_to_rear", rear, f, kind="revolute", axis="+X", range=(0, 0.6 * 180 / 3.14))
    return s3d.assembly("step_ladder", front, rear)


def front_frame(rail_w=25, rail_d=80, height=1180, width=375):
    left_rail = s3d.at(
        s3d.extrude("left_rail", s3d.rect(rail_w, rail_d), height, both=True), x=-187.5, z=590
    )
    right_rail = s3d.at(
        s3d.extrude("right_rail", s3d.rect(rail_w, rail_d), height, both=True), x=187.5, z=590
    )
    tread_1 = s3d.at(s3d.extrude("tread_1", s3d.rect(350, 80), 25, both=True), z=300)
    tread_2 = s3d.at(s3d.extrude("tread_2", s3d.rect(350, 80), 25, both=True), z=600)
    tread_3 = s3d.at(s3d.extrude("tread_3", s3d.rect(350, 80), 25, both=True), z=900)
    cap = s3d.at(s3d.extrude("top_cap_plate", s3d.rect(450, 160), 40, both=True), y=30, z=1200)
    skirt_l = s3d.at(
        s3d.extrude("top_cap_left_skirt", s3d.rect(25, 160), 100, both=True), x=-212.5, y=30, z=1130
    )
    skirt_r = s3d.at(
        s3d.extrude("top_cap_right_skirt", s3d.rect(25, 160), 100, both=True), x=212.5, y=30, z=1130
    )
    pin = s3d.at(s3d.extrude("hinge_pin", s3d.circle(12), 450, both=True), x=0, y=80, z=1160, ry=90)
    part = s3d.group(
        "front_frame", left_rail, right_rail, tread_1, tread_2, tread_3, cap, skirt_l, skirt_r, pin
    )
    s3d.material(part, "painted_metal", color="#555555")
    return part


def rear_frame(support_w=25, support_d=30, height=1160):
    left = s3d.at(
        s3d.extrude("left_support", s3d.rect(support_w, support_d), height, both=True),
        x=-187.5,
        y=-15,
        z=-580,
    )
    right = s3d.at(
        s3d.extrude("right_support", s3d.rect(support_w, support_d), height, both=True),
        x=187.5,
        y=-15,
        z=-580,
    )
    brace1 = s3d.at(s3d.extrude("cross_brace_1", s3d.rect(350, 20), 40, both=True), y=-15, z=-400)
    brace2 = s3d.at(s3d.extrude("cross_brace_2", s3d.rect(350, 20), 40, both=True), y=-15, z=-800)
    part = s3d.group("rear_frame", left, right, brace1, brace2)
    s3d.material(part, "painted_metal", color="#555555")
    return part
