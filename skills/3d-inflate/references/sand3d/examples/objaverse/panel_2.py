# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Locker - lowpoly" by nathdec, https://sketchfab.com/3d-models/3a38c6d58a324b3f81d9633b31e55ede, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-3a38c6d58a324b3f81d9633b31e55ede   sand3d 1.5.0
# Family: furniture   source: objaverse   joints: 0   f-score: 1.0
# Entry function: panel()

import sand3d as s3d


def panel():
    placed = s3d.at(block(), y=-340)
    return s3d.assembly("panel", placed)


def block(w=810, d=450, h=1800, channel=240, front=25, cap=52.5, recess=5, panel_w=204, panel_x=260):
    body = s3d.box("housing", w=w, d=d, h=h)
    tool = s3d.at(s3d.box("channel", w=channel, d=d, h=h-2*cap), y=-front, z=cap)
    body = s3d.cut(body, tool)
    inset = s3d.at(s3d.box("rear_inset", w=panel_w, d=recess*2, h=h-2*cap), x=panel_x, y=-d/2, z=cap)
    twin = s3d.transform(s3d.copy(inset), mirror="x")
    body = s3d.cut(body, inset, twin)
    s3d.material(body, "painted_metal", color="#42484e")
    ledges = s3d.at(rear_ledges(), y=-150, z=775)
    blade = s3d.at(projecting_strip(), x=62, y=-314.7, z=cap)
    return s3d.group("block_group", body, ledges, blade)


def rear_ledges(w=28, d=13, h=77, x_a=-322, x_b=194, z_offset=150):
    a = s3d.at(s3d.box("ledge", w=w, d=d, h=h), x=x_a, y=-76, z=z_offset)
    b = s3d.at(s3d.copy(a), x=x_b)
    s3d.material(a, "painted_metal", color="#777a7d")
    s3d.material(b, "painted_metal", color="#777a7d")
    return s3d.group("rear_ledges_group", a, b)


def projecting_strip(h=1695, root_x=63, root_y=87.7, inner_x=58, inner_y=115.7, tip_x=-53, tip_y=-102.3, back_x=-68, back_y=-94.3):
    blade = s3d.extrude("blade", s3d.poly(pts=[(back_x, back_y), (tip_x, tip_y), (root_x, root_y), (inner_x, inner_y)]), h=h)
    s3d.material(blade, "painted_metal", color="#42484e")
    return s3d.group("projecting_strip_group", blade)
