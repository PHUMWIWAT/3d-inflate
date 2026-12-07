# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_hingeddoor_cabinet_2f7c31a3bd514baeb8460a0c5763540d, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_hingeddoor_cabinet_2f7c31a3bd514baeb8460a0c5763540d   sand3d 1.5.0
# Family: hingeddoor_cabinet   source: articraft   joints: 2   f-score: 1.0
# Entry function: wall_cabinet()

import sand3d as s3d
import math


def wall_cabinet():
    cabinet = cabinet_part(w=600, d=300, t=20, h=760)
    left_frame = s3d.local(cabinet, -300, -150, 400)
    left_door = s3d.at(left_door_part(w=298, t=20, h=800), on=left_frame)
    s3d.joint(
        "cabinet_to_left_door",
        left_door,
        left_frame,
        kind="revolute",
        axis="-Z",
        range=(0, math.degrees(1.92)),
    )
    right_frame = s3d.local(cabinet, 300, -150, 400)
    right_door = s3d.at(right_door_part(w=298, t=20, h=800), on=right_frame)
    s3d.joint(
        "cabinet_to_right_door",
        right_door,
        right_frame,
        kind="revolute",
        axis="+Z",
        range=(0, math.degrees(1.92)),
    )
    return s3d.assembly("wall_cabinet", cabinet, left_door, right_door)


def cabinet_part(w=600, d=300, t=20, h=760):
    top = s3d.at(s3d.extrude("top_panel", s3d.rect(w, d), t, both=True), z=h + 30)
    bottom = s3d.at(s3d.extrude("bottom_panel", s3d.rect(w, d), t, both=True), z=t / 2)
    left = s3d.at(
        s3d.extrude("left_panel", s3d.rect(t, d), h, both=True), x=-(w - t) / 2, z=h / 2 + t
    )
    right = s3d.at(
        s3d.extrude("right_panel", s3d.rect(t, d), h, both=True), x=(w - t) / 2, z=h / 2 + t
    )
    back = s3d.at(
        s3d.extrude("back_panel", s3d.rect(w - 2 * t, t), h, both=True), y=(d - t) / 2, z=h / 2 + t
    )
    shelf = s3d.at(s3d.extrude("shelf", s3d.rect(w - 2 * t, d - 20), t, both=True), y=-10, z=400)
    part = s3d.group("cabinet", top, bottom, left, right, back, shelf)
    s3d.material(part, "plastic", color="#b2b2b2")
    return part


def left_door_part(w=298, t=20, h=800):
    panel = s3d.at(s3d.extrude("left_door_panel", s3d.rect(w, t), h, both=True), x=w / 2, y=-t / 2)
    part = s3d.group("left_door", panel)
    s3d.material(part, "plastic", color="#b2b2b2")
    return part


def right_door_part(w=298, t=20, h=800):
    panel = s3d.at(
        s3d.extrude("right_door_panel", s3d.rect(w, t), h, both=True), x=-w / 2, y=-t / 2
    )
    part = s3d.group("right_door", panel)
    s3d.material(part, "plastic", color="#b2b2b2")
    return part
