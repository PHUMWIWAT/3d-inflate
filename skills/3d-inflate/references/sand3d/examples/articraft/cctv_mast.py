# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_cctv_mast_with_pantilt_camera_head_ca1ce313f957469eac329629767c028d, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_cctv_mast_with_pantilt_camera_head_ca1ce313f957469eac329629767c028d   sand3d 1.5.0
# Family: cctv_mast_with_pantilt_camera_head   source: articraft   joints: 3   f-score: 1.0
# Entry function: cctv_mast()

import sand3d as s3d


def cctv_mast():
    base = base_part()
    inner_pole = inner_pole_part()
    f = s3d.local(base, 0, 0, 200)
    inner_pole = s3d.at(inner_pole, on=f)
    s3d.joint("mast_extension", inner_pole, f, kind="prismatic", axis="+Z", range=(0, 1800))
    pan_head = pan_head_part()
    f2 = s3d.local(inner_pole, 0, 0, 2000)
    pan_head = s3d.at(pan_head, on=f2)
    s3d.joint("pan", pan_head, f2, kind="revolute", axis="+Z", range=(-180, 180))
    camera = camera_part()
    f3 = s3d.local(pan_head, 0, 0, 250)
    camera = s3d.at(camera, on=f3)
    s3d.joint("tilt", camera, f3, kind="revolute", axis="+Y", range=(-90, 90))
    return s3d.assembly("cctv_mast", base, inner_pole, pan_head, camera)


def base_part():
    ballast = s3d.at(s3d.extrude("ballast", s3d.rect(800, 800), 200, both=True), z=100)
    outer = s3d.at(s3d.extrude("outer_pole", s3d.circle(160) - s3d.circle(120), 2000), z=200)
    for ob in (ballast, outer):
        s3d.material(ob, "steel", color="#666666")
    return s3d.group("base", ballast, outer)


def inner_pole_part():
    tube = s3d.at(s3d.extrude("inner_pole_tube", s3d.circle(110), 2000, both=True), z=1000)
    s3d.material(tube, "steel", color="#666666")
    return s3d.group("inner_pole", tube)


def pan_head_part():
    base = s3d.at(s3d.extrude("pan_base", s3d.rect(150, 200), 50, both=True), z=25)
    left = s3d.at(s3d.extrude("pan_arm_left", s3d.rect(120, 40), 250, both=True), y=80, z=175)
    right = s3d.at(s3d.extrude("pan_arm_right", s3d.rect(120, 40), 250, both=True), y=-80, z=175)
    for ob in (base, left, right):
        s3d.material(ob, "steel", color="#666666")
    return s3d.group("pan_head", base, left, right)


def camera_part():
    body = s3d.at(s3d.extrude("camera_body", s3d.rect(250, 120), 120, both=True), x=50)
    lens = s3d.at(s3d.extrude("lens", s3d.circle(80), 80, both=True), x=215, ry=90)
    for ob in (body, lens):
        s3d.material(ob, "steel", color="#666666")
    return s3d.group("camera", body, lens)
