# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_padlock_with_shackle_0001, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_padlock_with_shackle_0001   sand3d 1.5.0
# Family: padlock_with_shackle   source: articraft   joints: 1   f-score: 1.0
# Entry function: security_padlock()

import sand3d as s3d
import math


def security_padlock():
    body = body_part()
    f = s3d.local(body, -13, 0, 55)
    shackle = s3d.at(shackle_part(), on=f)
    s3d.joint(
        "shackle_hinge", shackle, f, kind="revolute", axis="+Z", range=(0, math.degrees(1.70))
    )
    return s3d.assembly("security_padlock", body, shackle)


def body_part():
    shell = s3d.loft(
        "body_shell",
        s3d.at(s3d.rect(46, 22, r=4.8), z=0),
        s3d.at(s3d.rect(46, 22, r=4.8), z=30),
        s3d.at(s3d.rect(41, 22, r=4.2), z=48),
        s3d.at(s3d.rect(38, 22, r=3.4), z=55),
    )
    s3d.material(shell, "brass", color="#ba993b")
    bottom = s3d.at(s3d.extrude("bottom_plate", s3d.rect(40, 19.8), 3, both=True), z=1.5)
    s3d.material(bottom, "steel", color="#cc d1 d9".replace(" ", ""))
    plate = s3d.at(s3d.extrude("front_face_plate", s3d.rect(30, 1.2), 34, both=True), y=10.6, z=29)
    s3d.material(plate, "steel", color="#59616b")
    plug = s3d.at(s3d.extrude("key_plug", s3d.circle(16.4), 2.4, both=True), y=10.9, z=19.5, rx=90)
    s3d.material(plug, "steel", color="#59616b")
    slot = s3d.at(s3d.extrude("key_slot", s3d.rect(2, 2.6), 10.5, both=True), y=11.1, z=19.8)
    s3d.material(slot, "plastic", color="#1a1a1c")
    notch = s3d.at(s3d.extrude("ward_notch", s3d.rect(6, 2.6), 1.8, both=True), y=11.1, z=16.7)
    s3d.material(notch, "plastic", color="#1a1a1c")
    left = s3d.at(s3d.extrude("left_bore", s3d.circle(8.8), 12, both=True), x=-13, z=49)
    right = s3d.at(s3d.extrude("right_bore", s3d.circle(8.8), 12, both=True), x=13, z=49)
    s3d.material(left, "plastic", color="#1a1a1c")
    s3d.material(right, "plastic", color="#1a1a1c")
    return s3d.group("body", shell, bottom, plate, plug, slot, notch, left, right)


def shackle_part():
    rod = s3d.wire(
        "shackle_rod",
        s3d.spline(
            [
                (0, 0, 0),
                (0, 0, 16),
                (2, 0, 26),
                (9, 0, 35),
                (17, 0, 35),
                (24, 0, 26),
                (26, 0, 16),
                (26, 0, 0),
            ]
        ),
        6.8,
    )
    s3d.material(rod, "steel", color="#cdd1d9")
    return s3d.group("shackle", rod)
