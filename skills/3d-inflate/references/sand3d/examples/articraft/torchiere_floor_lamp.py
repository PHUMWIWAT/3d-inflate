# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_floor_lamp_1349350a18bb424a89e34e8c31531fa9, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_floor_lamp_1349350a18bb424a89e34e8c31531fa9   sand3d 1.5.0
# Family: floor_lamp   source: articraft   joints: 1   f-score: 1.0
# Entry function: torchiere_floor_lamp()

import sand3d as s3d
import math


def torchiere_floor_lamp():
    lower = lower_body()
    upper = upper_assembly()
    f = s3d.local(lower, z=840)
    upper = s3d.at(upper, on=f)
    s3d.joint(
        "column_swivel",
        upper,
        f,
        kind="revolute",
        axis="+Z",
        range=(-1.75 * 180 / math.pi, 1.75 * 180 / math.pi),
    )
    return s3d.assembly("torchiere_floor_lamp", lower, upper)


def lower_body():
    a = s3d.material(
        s3d.extrude("weighted_base", s3d.circle(340), 45, both=True), "plastic", color="#1a1a1c"
    )
    a = s3d.at(a, z=22.5)
    b = s3d.at(s3d.extrude("base_hub", s3d.circle(60), 16, both=True), z=53)
    s3d.material(b, "plastic", color="#1a1a1c")
    c = s3d.at(s3d.extrude("lower_column", s3d.circle(24), 759, both=True), z=(61 + 820) / 2)
    s3d.material(c, "aluminium", color="#a8adb5")
    d = s3d.at(s3d.extrude("lower_swivel_collar", s3d.circle(56), 28, both=True), z=826)
    s3d.material(d, "plastic", color="#4d4f54")
    return s3d.group("lower_body", a, b, c, d)


def upper_assembly():
    a = s3d.at(s3d.extrude("upper_swivel_collar", s3d.circle(56), 28, both=True), z=14)
    s3d.material(a, "plastic", color="#4d4f54")
    b = s3d.at(s3d.extrude("upper_column", s3d.circle(24), 740, both=True), z=398)
    s3d.material(b, "aluminium", color="#a8adb5")
    c = s3d.at(s3d.extrude("socket_stem", s3d.circle(36), 44, both=True), z=784)
    s3d.material(c, "plastic", color="#4d4f54")
    d = s3d.at(s3d.extrude("socket_cap", s3d.circle(96), 14, both=True), z=806)
    s3d.material(d, "plastic", color="#4d4f54")
    e = s3d.at(s3d.extrude("switch_knob", s3d.circle(12), 30, both=True), x=53, z=796, ry=90)
    s3d.material(e, "plastic", color="#4d4f54")
    profile = [
        (36, 0),
        (70, 12),
        (130, 50),
        (188, 105),
        (226, 148),
        (212, 139),
        (172, 110),
        (114, 60),
        (52, 24),
        (0, 10),
    ]
    shade = s3d.at(s3d.revolve("shade_bowl", profile), z=810)
    s3d.material(shade, "glass", color="#e6e0d1")
    return s3d.group("upper_assembly", a, b, c, d, e, shade)
