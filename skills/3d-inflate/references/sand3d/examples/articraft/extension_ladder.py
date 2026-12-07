# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_extension_ladder_3dd41401f7df4809ba1ca6fc1286b7a1, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_extension_ladder_3dd41401f7df4809ba1ca6fc1286b7a1   sand3d 1.5.0
# Family: extension_ladder   source: articraft   joints: 2   f-score: 1.0
# Entry function: extension_ladder()

import sand3d as s3d


def extension_ladder():
    base = base_section()
    fly = fly_section()
    support = support_bar()
    f1 = s3d.local(base, 0, 0, 680)
    fly = s3d.at(fly, on=f1)
    s3d.joint("fly_slide", fly, f1, kind="prismatic", axis="+Z", range=(0, 1050))
    f2 = s3d.local(base, 27, 0, 300)
    support = s3d.at(support, on=f2)
    s3d.joint("support_hinge", support, f2, kind="revolute", axis="+Y", range=(0, 111.726))
    return s3d.assembly("extension_ladder", base, fly, support)


def _box(name, size, xyz, color, kind):
    ob = s3d.extrude(name, s3d.rect(size[0], size[1]), size[2], both=True)
    ob = s3d.at(ob, x=xyz[0], y=xyz[1], z=xyz[2])
    return s3d.material(ob, kind, color=color)


def _cyl(name, r, length, xyz, color, kind):
    ob = s3d.extrude(name, s3d.circle(2 * r), length, both=True)
    ob = s3d.at(ob, x=xyz[0], y=xyz[1], z=xyz[2], rx=90)
    return s3d.material(ob, kind, color=color)


def base_section():
    c_rail = "#c2c9d1"
    c_rung = "#b3bac4"
    c_h = "#3d424a"
    c_f = "#1a1a1c"
    a = []
    for side, i in [(-1, 0), (1, 1)]:
        web = side * 190
        lip = side * 174
        a += [
            _box(f"rail_web_{i}", (28, 10, 2850), (0, web, 1425), c_rail, "aluminium"),
            _box(f"rail_front_{i}", (7, 22, 2850), (10.5, lip, 1425), c_rail, "aluminium"),
            _box(f"rail_back_{i}", (7, 22, 2850), (-10.5, lip, 1425), c_rail, "aluminium"),
            _box(f"foot_{i}", (34, 50, 30), (0, side * 179, 15), c_f, "rubber"),
            _box(f"hinge_plate_{i}", (10, 18, 70), (16, side * 178, 300), c_h, "steel"),
        ]
    for i in range(9):
        a.append(_box(f"rung_{i}", (10, 338, 28), (-11, 0, 420 + 280 * i), c_rung, "aluminium"))
    a.append(_box("top_cap", (18, 370, 60), (-11, 0, 2820), c_h, "steel"))
    return s3d.group("base_section", *a)


def fly_section():
    c_rail = "#c2c9d1"
    c_rung = "#b3bac4"
    c_h = "#3d424a"
    a = []
    for side, i in [(-1, 0), (1, 1)]:
        a += [
            _box(f"rail_{i}", (12, 18, 2450), (0, side * 169, 1225), c_rail, "aluminium"),
            _box(f"rail_head_{i}", (16, 22, 160), (0, side * 169, 2370), c_rail, "aluminium"),
        ]
    for i in range(8):
        a.append(_box(f"rung_{i}", (10, 324, 28), (11, 0, 300 + 280 * i), c_rung, "aluminium"))
    a.append(_box("bottom_stile", (18, 324, 50), (11, 0, 65), c_h, "steel"))
    return s3d.group("fly_section", *a)


def support_bar():
    c_h = "#3d424a"
    c_f = "#1a1a1c"
    a = []
    for side, i in [(-1, 0), (1, 1)]:
        a += [
            _cyl(f"hinge_{i}", 6, 24, (0, side * 178, 0), c_h, "steel"),
            _box(f"arm_{i}", (12, 20, 720), (0, side * 178, 360), c_h, "steel"),
            _box(f"pad_{i}", (30, 40, 16), (10, side * 180, 708), c_f, "rubber"),
        ]
    a.append(_box("footbar", (12, 400, 22), (0, 0, 710), c_h, "steel"))
    return s3d.group("support_bar", *a)
