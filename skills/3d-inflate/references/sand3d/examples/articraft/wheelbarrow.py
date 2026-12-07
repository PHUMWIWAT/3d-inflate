# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_wheelbarrow_fce0ab9389b549d5954aa645a41ba66f, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_wheelbarrow_fce0ab9389b549d5954aa645a41ba66f   sand3d 1.5.0
# Family: wheelbarrow   source: articraft   joints: 1   f-score: 1.0
# Entry function: wheelbarrow()

import sand3d as s3d


def wheelbarrow():
    tray = tray_part()
    frame = frame_part()
    root = s3d.group("root", tray, frame)
    wheel = wheel_part()
    pivot = s3d.local(root, 700, 0, -20)
    wheel = s3d.at(wheel, on=pivot)
    s3d.joint("wheel_joint", wheel, pivot, kind="continuous", axis="+Y")
    return s3d.assembly("wheelbarrow", root, wheel)


def box_center(name, w, d, h):
    return s3d.extrude(name, s3d.rect(w, d), h, both=True)


def tray_part():
    bottom = s3d.at(s3d.rect(400, 500), z=0)
    top = s3d.at(s3d.rect(800, 650), z=300)
    tub = s3d.loft("tray_mesh", bottom, top)
    s3d.shell(tub, 20, open="end")
    s3d.material(tub, "painted_metal", color="#555555")
    return tub


def frame_part():
    bars = [
        s3d.at(box_center("frame_mesh", 1600, 40, 40), x=-50, y=220, rz=-6),
        s3d.at(box_center("bar2", 1600, 40, 40), x=-50, y=-220, rz=6),
        s3d.at(box_center("bar3", 40, 400, 40), x=300),
        s3d.at(box_center("bar4", 40, 500, 40), x=-200),
        s3d.at(box_center("bar5", 40, 40, 200), x=-400, y=256, z=-100),
        s3d.at(box_center("bar6", 40, 40, 200), x=-400, y=-256, z=-100),
    ]
    frame = s3d.join(bars[0], *bars[1:])
    frame = s3d.at(frame, z=-20)
    s3d.material(frame, "steel", color="#555555")
    return frame


def wheel_part():
    left = s3d.at(s3d.extrude("wheel_mesh", s3d.circle(400), 60, both=True), rx=90, y=100)
    right = s3d.at(s3d.extrude("wheel_mesh2", s3d.circle(400), 60, both=True), rx=90, y=-100)
    axle = s3d.at(s3d.extrude("axle", s3d.circle(40), 300, both=True), rx=90)
    wheel = s3d.join(left, right, axle)
    s3d.material(wheel, "rubber", color="#333333")
    return wheel
