# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_service_access_panel_acb10c6aae7140aeb19e52f13571d4f2, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_service_access_panel_acb10c6aae7140aeb19e52f13571d4f2   sand3d 1.5.0
# Family: service_access_panel   source: articraft   joints: 1   f-score: 1.0
# Entry function: service_access_panel()

import sand3d as s3d


def service_access_panel():
    frame = frame_part()
    f = s3d.local(frame, -248, 0, -5)
    door = s3d.at(door_part(), on=f, z=15)
    s3d.joint("frame_to_door", door, f, kind="revolute", axis="+Y", range=(0, 2 * 180 / 3.14))
    return s3d.assembly("service_access_panel", frame, door)


def frame_part(outer_w=600, outer_h=800, inner_w=500, inner_h=700, depth=20):
    outer = s3d.extrude("frame_body", s3d.rect(outer_w, outer_h), depth, both=True)
    inner = s3d.extrude("opening", s3d.rect(inner_w, inner_h), depth + 2, both=True)
    body = s3d.material(s3d.cut(outer, inner), "aluminium", color="#b2b2b2")
    hx = -inner_w / 2 + 2
    k0 = s3d.at(s3d.extrude("frame_knuckle_0", s3d.circle(10), 40, both=True), x=hx, z=10, rx=90)
    k1 = s3d.at(
        s3d.extrude("frame_knuckle_1", s3d.circle(10), 40, both=True), x=hx, y=80, z=10, rx=90
    )
    k2 = s3d.at(
        s3d.extrude("frame_knuckle_2", s3d.circle(10), 40, both=True), x=hx, y=-80, z=10, rx=90
    )
    return s3d.group("frame", body, k0, k1, k2)


def door_part(door_w=496, door_h=696, door_depth=10):
    panel = s3d.at(
        s3d.extrude("door_panel", s3d.rect(door_w, door_h), door_depth, both=True),
        x=door_w / 2,
        z=-door_depth / 2,
    )
    k0 = s3d.at(s3d.extrude("door_knuckle_0", s3d.circle(10), 40, both=True), y=40, rx=90)
    k1 = s3d.at(s3d.extrude("door_knuckle_1", s3d.circle(10), 40, both=True), y=-40, rx=90)
    latch = s3d.at(s3d.extrude("latch", s3d.rect(20, 60), 5, both=True), x=door_w - 20, z=2)
    return s3d.group("door", panel, k0, k1, latch)
