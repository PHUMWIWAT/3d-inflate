# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Milk Bottle" by naraharoufi, https://sketchfab.com/3d-models/4ccf0fa531124ac29b4c8173471f8e1b, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-4ccf0fa531124ac29b4c8173471f8e1b   sand3d 1.5.0
# Family: packaging   source: objaverse   joints: 0   f-score: 1.0
# Entry function: bottle()

import sand3d as s3d


def bottle():
    body_placed = s3d.at(body(), z=-86.27)
    shoulder_placed = s3d.at(shoulder(), z=118)
    return s3d.assembly("bottle", body_placed, shoulder_placed)


def body(d=105.6, h=204.77, base_d=95, base_h=8, groove_z=153.27, groove_pitch=10, groove_depth=2, groove_half=5):
    r = d / 2
    g = groove_z
    solid = s3d.revolve("body", s3d.poly([(0, 0), (base_d / 2, 0), (r, base_h), (r, g), (r-groove_depth, g+groove_half), (r, g+groove_pitch), (r-groove_depth, g+groove_pitch+groove_half), (r, g+2*groove_pitch), (r, h), (0, h)]))
    s3d.material(solid, "plastic", color="#aa7a54")
    return s3d.group("body_group", solid)


def shoulder(d=105.6, top_d=49.5, h=62.5):
    solid = s3d.cone("shoulder", d=d, d2=top_d, h=h)
    s3d.material(solid, "plastic", color="#aa7a54")
    neck_collar_placed = s3d.at(neck_collar(), z=h-0.5)
    return s3d.group("shoulder_group", solid, neck_collar_placed)


def neck_collar(d=50, top_d=40, h=12):
    solid = s3d.cone("neck_collar", d=d, d2=top_d, h=h)
    s3d.material(solid, "plastic", color="#cccccc")
    cap_placed = s3d.at(cap(), z=h-1)
    return s3d.group("neck_collar_group", solid, cap_placed)


def cap(d=46, h=23, top_t=1):
    solid = s3d.cylinder("cap", d=d, h=h)
    s3d.material(solid, "plastic", color="#cccccc")
    top = s3d.at(s3d.cylinder("cap_top", d=d, h=top_t), z=h-top_t)
    s3d.material(top, "plastic", color="#aa7a54")
    solid = s3d.join(solid, top)
    return s3d.group("cap_group", solid)
