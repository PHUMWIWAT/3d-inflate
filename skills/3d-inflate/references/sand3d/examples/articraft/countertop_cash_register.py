# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_cash_register_7c2a950953a54de0be06a463eae1316f, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_cash_register_7c2a950953a54de0be06a463eae1316f   sand3d 1.5.0
# Family: cash_register   source: articraft   joints: 2   f-score: 1.0
# Entry function: countertop_cash_register()

import sand3d as s3d


def countertop_cash_register():
    body = body_part()
    drawer = drawer_part()
    display = display_part()
    f = s3d.local(body, 203, 0, 50)
    drawer = s3d.at(drawer, on=f)
    s3d.joint("body_to_drawer", drawer, f, kind="prismatic", axis="+X", range=(0, 170))
    f = s3d.local(body, -145, 0, 262)
    display = s3d.at(display, on=f)
    s3d.joint("body_to_display", display, f, kind="revolute", axis="+Y", range=(-12, 28))
    return s3d.assembly("countertop_cash_register", body, drawer, display)


def body_part():
    base = s3d.at(s3d.extrude("body_shell", s3d.rect(380, 420, r=10), 115), x=10)
    upper = s3d.extrude(
        "upper",
        s3d.poly([(-105, 115), (135, 115), (135, 150), (55, 205), (-60, 224), (-105, 186)]),
        300,
        on=s3d.Frame((0, 150, 0), (0, -1, 0)),
    )
    support = s3d.extrude(
        "support",
        s3d.poly([(-168, 115), (-122, 115), (-122, 238), (-148, 238), (-168, 193)]),
        90,
        on=s3d.Frame((0, 45, 0), (0, -1, 0)),
    )
    shelf = s3d.at(s3d.box("shelf", 60, 110, 14), x=-145, z=238)
    ob = s3d.cut(
        s3d.join(base, upper, support, shelf), s3d.at(s3d.box("cavity", 300, 340, 74), x=55, z=13)
    )
    s3d.material(ob, "plastic", color="#3b3d42")
    return s3d.group("body", ob)


def drawer_part():
    ob = s3d.at(s3d.box("drawer", 275, 326, 60), x=-137.5, z=-30)
    inner = s3d.at(s3d.box("inner", 255, 306, 52), x=-132, z=-14)
    ob = s3d.cut(ob, inner)
    ob = s3d.join(
        ob,
        s3d.at(s3d.box("front", 20, 348, 82), x=10, z=-41),
        s3d.at(s3d.box("skid_l", 235, 28, 7), x=-125, y=-105, z=-37),
        s3d.at(s3d.box("skid_r", 235, 28, 7), x=-125, y=105, z=-37),
    )
    s3d.material(ob, "plastic", color="#303337")
    return s3d.group("drawer", ob)


def display_part():
    housing = s3d.at(s3d.box("display_housing", 40, 148, 90), x=-22, z=7, ry=-12)
    barrel = s3d.at(s3d.cylinder("barrel", 20, 110), rx=90, y=-55, ry=-12)
    ob = s3d.join(housing, barrel)
    s3d.material(ob, "plastic", color="#121416")
    return s3d.group("display", ob)
