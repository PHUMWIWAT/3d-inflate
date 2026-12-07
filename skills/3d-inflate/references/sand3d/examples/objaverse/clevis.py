# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Figura 10" by joshua.-., https://sketchfab.com/3d-models/841a0f7468b140439d6279ae62a22a71, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-841a0f7468b140439d6279ae62a22a71   sand3d 1.5.0
# Family: fastener or hardware   source: objaverse   joints: 0   f-score: 1.0
# Entry function: clevis()

import sand3d as s3d


def clevis():
    # Measured part centres in the world; the reflected arm is across x = -7.33.
    base = s3d.at(bridge(), x=-7.33, y=-3.8)
    arm = s3d.at(fork_arm(), x=-24.16, y=-20.4)
    twin = s3d.transform(s3d.copy(arm), mirror="x", x=2 * -7.33)
    tab = s3d.at(tongue(), x=-7.33, y=23.91)
    return s3d.assembly("clevis", base, arm, twin, tab)


def bridge(w=44.66, d=11.2, h=33.35):
    solid = s3d.box("bridge", w=w, d=d, h=h)
    s3d.material(solid, kind="steel", color="#888888")
    return s3d.group("bridge", solid)


def fork_arm(w=11, d=44.77, h=33.35, bore=11.1):
    r = h / 2
    cy = -d / 2 + r
    outline = s3d.poly([(d / 2, 0), (cy, 0), s3d.arc(center=(cy, r), r=r, start=-90, end=-270), (d / 2, h)])
    frame = s3d.Frame(origin=(-w / 2, 0, 0), normal=(1, 0, 0), up=(0, 0, 1))
    solid = s3d.extrude("arm", outline, h=w, on=frame)
    s3d.hole(solid, d=bore, on=frame.move(x=cy, y=r))
    s3d.material(solid, kind="steel", color="#888888")
    return s3d.group("fork_arm", solid)


def tongue(w=16, d=67.11, h=33.35, bore=11.1):
    r = h / 2
    cy = d / 2 - r
    outline = s3d.poly([(-d / 2, 0), (cy, 0), s3d.arc(center=(cy, r), r=r, start=-90, end=90), (-d / 2, h)])
    frame = s3d.Frame(origin=(-w / 2, 0, 0), normal=(1, 0, 0), up=(0, 0, 1))
    solid = s3d.extrude("tongue", outline, h=w, on=frame)
    s3d.hole(solid, d=bore, on=frame.move(x=cy, y=r))
    s3d.material(solid, kind="steel", color="#888888")
    return s3d.group("tongue", solid)
