# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_desk_with_drawer_04cc1a88d9734b57abdeb511f0e2867e, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_desk_with_drawer_04cc1a88d9734b57abdeb511f0e2867e   sand3d 1.5.0
# Family: desk_with_drawer   source: articraft   joints: 1   f-score: 1.0
# Entry function: writing_desk()

import sand3d as s3d


def writing_desk():
    desk = desk_frame()
    drawer = drawer_part()
    f = s3d.local(desk, 0, 0, 0)
    drawer = s3d.at(drawer, on=f)
    s3d.joint("drawer_pull", drawer, f, kind="prismatic", axis="-Y", range=(0, 350))
    return s3d.assembly("writing_desk", desk, drawer)


def desk_frame(top_w=1200, top_d=600, top_t=20, leg_w=40, leg_h=730):
    top = s3d.at(s3d.extrude("top", s3d.rect(top_w, top_d), top_t, both=True), z=740)
    leg_fl = s3d.at(
        s3d.extrude("leg_fl", s3d.rect(leg_w, leg_w), leg_h, both=True), x=-560, y=-260, z=365
    )
    leg_fr = s3d.at(
        s3d.extrude("leg_fr", s3d.rect(leg_w, leg_w), leg_h, both=True), x=560, y=-260, z=365
    )
    leg_bl = s3d.at(
        s3d.extrude("leg_bl", s3d.rect(leg_w, leg_w), leg_h, both=True), x=-560, y=260, z=365
    )
    leg_br = s3d.at(
        s3d.extrude("leg_br", s3d.rect(leg_w, leg_w), leg_h, both=True), x=560, y=260, z=365
    )
    apron_left = s3d.at(s3d.extrude("apron_left", s3d.rect(20, 480), 80, both=True), x=-560, z=690)
    apron_right = s3d.at(s3d.extrude("apron_right", s3d.rect(20, 480), 80, both=True), x=560, z=690)
    apron_back = s3d.at(s3d.extrude("apron_back", s3d.rect(1080, 20), 80, both=True), y=260, z=690)
    runner_left = s3d.at(
        s3d.extrude("runner_left", s3d.rect(20, 530), 90, both=True), x=-310, y=-15, z=685
    )
    runner_right = s3d.at(
        s3d.extrude("runner_right", s3d.rect(20, 530), 90, both=True), x=310, y=-15, z=685
    )
    runner_bottom_left = s3d.at(
        s3d.extrude("runner_bottom_left", s3d.rect(20, 530), 10, both=True), x=-290, y=-15, z=645
    )
    runner_bottom_right = s3d.at(
        s3d.extrude("runner_bottom_right", s3d.rect(20, 530), 10, both=True), x=290, y=-15, z=645
    )
    part = s3d.group(
        "desk_frame",
        top,
        leg_fl,
        leg_fr,
        leg_bl,
        leg_br,
        apron_left,
        apron_right,
        apron_back,
        runner_left,
        runner_right,
        runner_bottom_left,
        runner_bottom_right,
    )
    s3d.material(part, "plastic", color="#555555")
    return part


def drawer_part(width=590, depth=400, height=68, wall=15):
    body = s3d.shell(
        s3d.extrude("box", s3d.rect(width, depth), height, both=True), wall, open="top"
    )
    body = s3d.at(body, y=-80, z=686)
    front_panel = s3d.at(
        s3d.extrude("front_panel", s3d.rect(640, 20), 85, both=True), y=-290, z=682.5
    )
    handle = s3d.at(s3d.extrude("handle", s3d.rect(100, 20), 20, both=True), y=-310, z=690)
    part = s3d.group("drawer", body, front_panel, handle)
    s3d.material(part, "plastic", color="#555555")
    return part
