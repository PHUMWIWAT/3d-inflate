# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "I have a microphone now :>" by dashr-lol, https://sketchfab.com/3d-models/1f4e5ea82d9e4e8bb6f4262f0355c7c9, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-1f4e5ea82d9e4e8bb6f4262f0355c7c9   sand3d 1.5.0
# Family: musical instrument   source: objaverse   joints: 0   f-score: 1.0
# Entry function: plunger()

import sand3d as s3d


def plunger():
    body_placed = s3d.at(body(), z=215)
    head_placed = s3d.at(head(), z=334)
    rod_placed = s3d.at(rod(), z=148)
    return s3d.assembly("plunger", body_placed, head_placed, rod_placed)


def body(w=34, d=37, h=120):
    solid = s3d.extrude("body", s3d.ellipse(w=w, d=d), h=h)
    s3d.material(solid, "plastic", color="#ee0a0a")
    return s3d.group("body_group", solid)


def head(h=53.6, neck_r=18, shoulder_r=23, shoulder_z=5, lower_r=27, lower_z=12, step_r=28, step_z=15, rim_lower_r=34, rim_lower_z=18, rim_r=37.2, rim_z=23, rim_upper_r=36, rim_upper_z=27, upper_r=32, upper_z=31, dome_r=28, dome_z=34, crown_r=25, crown_z=40, cap_r=19, cap_z=47, tip_r=12, tip_z=51):
    outline = s3d.poly([(0, 0), (neck_r, 0), s3d.spline([(neck_r, 0), (shoulder_r, shoulder_z), (lower_r, lower_z), (step_r, step_z), (rim_lower_r, rim_lower_z), (rim_r, rim_z), (rim_upper_r, rim_upper_z), (upper_r, upper_z), (dome_r, dome_z), (crown_r, crown_z), (cap_r, cap_z), (tip_r, tip_z), (0, h)]), (0, 0)])
    solid = s3d.revolve("head", outline)
    s3d.material(solid, "plastic", color="#872fb9")
    return s3d.group("head_group", solid)


def rod(d=3, h=68):
    solid = s3d.cylinder("rod", d=d, h=h)
    s3d.material(solid, "plastic", color="#872fb9")
    end_ball_placed = s3d.at(end_ball(), z=-10.4)
    return s3d.group("rod_group", solid, end_ball_placed)


def end_ball(d=13):
    solid = s3d.sphere("ball", d=d)
    s3d.material(solid, "plastic", color="#f609ee")
    return s3d.group("end_ball_group", solid)
