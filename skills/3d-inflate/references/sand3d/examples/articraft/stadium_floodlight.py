# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_floodlight_mast_with_tilt_head_7dc6ede51a214ad984b17a7ff4da71c1, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_floodlight_mast_with_tilt_head_7dc6ede51a214ad984b17a7ff4da71c1   sand3d 1.5.0
# Family: floodlight_mast_with_tilt_head   source: articraft   joints: 4   f-score: 1.0
# Entry function: stadium_floodlight()

import sand3d as s3d


def stadium_floodlight():
    pole = pole_part()
    arm = cross_arm_part()
    f = s3d.local(pole, 0, 0, 15000, 0, 0, 0)
    arm = s3d.at(arm, on=f)
    heads = []
    for i, x in enumerate((-1500, -500, 500, 1500)):
        head = lamp_head()
        pivot = s3d.local(arm, x, 0, 600, 0, 0, 0)
        head = s3d.at(head, on=pivot)
        s3d.joint(f"tilt_{i}", head, pivot, kind="revolute", axis="+X", range=(-57.3, 57.3))
        heads.append(head)
    return s3d.assembly("stadium_floodlight", pole, arm, *heads)


def pole_part(radius=200, length=15000, flange_radius=250, flange_thickness=100):
    mast = s3d.extrude("mast", s3d.circle(2 * radius), length, both=True)
    mast = s3d.at(mast, z=length / 2)
    flange = s3d.extrude("top_flange", s3d.circle(2 * flange_radius), flange_thickness, both=True)
    flange = s3d.at(flange, z=length - flange_thickness / 2)
    part = s3d.group("pole", mast, flange)
    return s3d.material(part, "steel", color="#555555")


def cross_arm_part():
    beam = s3d.extrude("beam", s3d.rect(4000, 200), 200, both=True)
    beam = s3d.at(beam, z=100)
    pieces = [beam]
    for i, x in enumerate((-1500, -500, 500, 1500)):
        base = s3d.extrude(f"bracket_base_{i}", s3d.rect(700, 200), 50, both=True)
        pieces.append(s3d.at(base, x=x, z=225))
        left = s3d.extrude(f"bracket_left_{i}", s3d.rect(50, 200), 500, both=True)
        pieces.append(s3d.at(left, x=x - 325, z=500))
        right = s3d.extrude(f"bracket_right_{i}", s3d.rect(50, 200), 500, both=True)
        pieces.append(s3d.at(right, x=x + 325, z=500))
    part = s3d.group("cross_arm", *pieces)
    return s3d.material(part, "steel", color="#555555")


def lamp_head():
    body = s3d.extrude("body", s3d.rect(560, 250), 560, both=True)
    bezel = s3d.extrude("bezel", s3d.rect(580, 50), 580, both=True)
    bezel = s3d.at(bezel, y=150)
    heatsink = s3d.extrude("heatsink", s3d.rect(500, 50), 500, both=True)
    heatsink = s3d.at(heatsink, y=-150)
    pin = s3d.extrude("pivot_pin", s3d.circle(60), 660, both=True)
    pin = s3d.at(pin, ry=90)
    part = s3d.group("lamp_head", body, bezel, heatsink, pin)
    return s3d.material(part, "steel", color="#555555")
