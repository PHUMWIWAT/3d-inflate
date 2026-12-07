# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_flip_phone_7a70ac94ee9740728d33e5f1f0e0267c, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_flip_phone_7a70ac94ee9740728d33e5f1f0e0267c   sand3d 1.5.0
# Family: flip_phone   source: articraft   joints: 1   f-score: 1.0
# Entry function: dual_screen_flip_phone()

import sand3d as s3d


def dual_screen_flip_phone():
    lower = lower_body()
    upper = upper_body()
    f = s3d.local(lower, 0, 0, 10, 0, 0, 0)
    upper = s3d.at(upper, on=f)
    s3d.joint("lower_to_upper_hinge", upper, f, kind="revolute", axis="+Z", range=(0, 180))
    return s3d.assembly("dual_screen_flip_phone", lower, upper)


def lower_body():
    shell = s3d.material(
        s3d.extrude("shell", s3d.rect(68, 78, r=9), 8, both=True), "plastic", color="#2e3036"
    )
    shell = s3d.at(shell, x=-42, z=4)
    glass = s3d.material(
        s3d.extrude("display_face", s3d.rect(60, 70, r=6), 0.8, both=True), "glass", color="#14191f"
    )
    glass = s3d.at(glass, x=-42, z=8.4)
    active = s3d.material(
        s3d.extrude("active_display", s3d.rect(52, 60, r=4), 0.2, both=True),
        "glass",
        color="#29576b",
    )
    active = s3d.at(active, x=-42, z=8.9)
    strap = s3d.material(
        s3d.extrude("hinge_strap", s3d.rect(16, 58), 1.6, both=True), "steel", color="#17191b"
    )
    strap = s3d.at(strap, x=-4, z=9.2)
    knuckle = s3d.material(
        s3d.extrude("hinge_knuckle", s3d.circle(9.2), 1.6, both=True), "steel", color="#17191b"
    )
    knuckle = s3d.at(knuckle, z=9.2)
    return s3d.group("lower_body", shell, glass, active, strap, knuckle)


def upper_body():
    shell = s3d.material(
        s3d.extrude("shell", s3d.rect(68, 78, r=9), 8, both=True), "plastic", color="#2e3036"
    )
    shell = s3d.at(shell, x=42, z=4.4)
    glass = s3d.material(
        s3d.extrude("display_face", s3d.rect(60, 70, r=6), 0.8, both=True), "glass", color="#14191f"
    )
    glass = s3d.at(glass, x=42, z=8.8)
    active = s3d.material(
        s3d.extrude("active_display", s3d.rect(52, 60, r=4), 0.2, both=True),
        "glass",
        color="#29576b",
    )
    active = s3d.at(active, x=42, z=9.3)
    earpiece = s3d.material(
        s3d.extrude("earpiece", s3d.rect(14, 2.2), 0.2, both=True), "plastic", color="#2e3036"
    )
    earpiece = s3d.at(earpiece, x=42, y=26, z=9.2)
    strap = s3d.material(
        s3d.extrude("hinge_strap", s3d.rect(16, 58), 1.6, both=True), "steel", color="#17191b"
    )
    strap = s3d.at(strap, x=7, z=1.6)
    knuckle = s3d.material(
        s3d.extrude("hinge_knuckle", s3d.circle(9.2), 1.6, both=True), "steel", color="#17191b"
    )
    knuckle = s3d.at(knuckle, z=0.8)
    return s3d.group("upper_body", shell, glass, active, earpiece, strap, knuckle)
