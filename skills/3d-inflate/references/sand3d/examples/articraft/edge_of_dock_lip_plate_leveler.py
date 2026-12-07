# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_dock_loading_ramp_291cf013e1154e70aabf0b22ad31b111, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_dock_loading_ramp_291cf013e1154e70aabf0b22ad31b111   sand3d 1.5.0
# Family: dock_loading_ramp   source: articraft   joints: 2   f-score: 1.0
# Entry function: edge_of_dock_lip_plate_leveler()

import sand3d as s3d


def edge_of_dock_lip_plate_leveler():
    frame = dock_frame()
    df = s3d.local(frame, 0, 0, 0)
    deck = s3d.at(deck_part(), on=df)
    s3d.joint("dock_to_deck", deck, df, kind="revolute", axis="-Y", range=(-14.8969, 21.772))
    lf = s3d.local(deck, 1850, 0, 0)
    lip = s3d.at(lip_part(), on=lf)
    s3d.joint("deck_to_lip", lip, lf, kind="revolute", axis="+Y", range=(-10.313, 40.107))
    return s3d.assembly("edge_of_dock_lip_plate_leveler", frame, deck, lip)


def dock_frame():
    a = s3d.material(
        s3d.at(s3d.extrude("mount_beam", s3d.rect(260, 2220), 220, both=True), x=-130, z=-110),
        "steel",
        color="#3d424a",
    )
    b = s3d.material(
        s3d.at(s3d.extrude("mount_drop_plate", s3d.rect(80, 2220), 80, both=True), x=-40, z=-260),
        "steel",
        color="#3d424a",
    )
    return s3d.group("dock_frame", a, b)


def deck_part(length=1850, width=2100, thickness=50):
    c = "#54595e"
    a = s3d.material(
        s3d.at(
            s3d.extrude("deck_plate", s3d.rect(length, width), thickness, both=True),
            x=length / 2,
            z=-thickness / 2,
        ),
        "steel",
        color=c,
    )
    b = s3d.material(
        s3d.at(
            s3d.extrude("left_stiffener", s3d.rect(1480, 110), 110, both=True),
            x=920,
            y=-640,
            z=-105,
        ),
        "steel",
        color=c,
    )
    d = s3d.material(
        s3d.at(s3d.extrude("center_stiffener", s3d.rect(1520, 120), 120, both=True), x=950, z=-110),
        "steel",
        color=c,
    )
    e = s3d.material(
        s3d.at(
            s3d.extrude("right_stiffener", s3d.rect(1480, 110), 110, both=True),
            x=920,
            y=640,
            z=-105,
        ),
        "steel",
        color=c,
    )
    return s3d.group("deck", a, b, d, e)


def lip_part(length=420, width=2100):
    profile = s3d.poly([(0, -22.5), (300, -22.5), (420, -12), (420, 0), (0, 0)])
    shape = s3d.extrude(
        "lip_shell",
        profile,
        width,
        both=True,
        on=s3d.Frame((0, 0, 0), normal=(0, -1, 0), up=(0, 0, 1)),
    )
    return s3d.group("lip", s3d.material(shape, "painted_metal", color="#d6b02e"))
