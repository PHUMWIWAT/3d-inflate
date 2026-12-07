# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_sliding_security_gate_ded75ed0cfa044909b3b734e53b8bcbc, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_sliding_security_gate_ded75ed0cfa044909b3b734e53b8bcbc   sand3d 1.5.0
# Family: sliding_security_gate   source: articraft   joints: 1   f-score: 1.0
# Entry function: sliding_security_gate()

import sand3d as s3d


def sliding_security_gate():
    support = support_frame()
    leaf_part = gate_leaf()
    f = s3d.local(support, 1370, 0, 2175)
    leaf = s3d.at(leaf_part, on=f)
    s3d.joint("frame_to_gate", leaf, f, kind="prismatic", axis="-X", range=(0, 1230))
    return s3d.assembly("sliding_security_gate", support, leaf)


def support_frame():
    dark = "#474d54"
    galv = "#a1a8b3"

    def box(n, dims, x=0, y=0, z=0, color=dark):
        ob = s3d.extrude(n, s3d.rect(dims[0], dims[1]), dims[2], both=True)
        return s3d.material(s3d.at(ob, x=x, y=y, z=z), "steel", color=color)

    return s3d.group(
        "support_frame",
        box("left_post", (100, 100, 2200), x=-1180, z=1100),
        box("right_post", (100, 100, 2200), x=1500, z=1100),
        box("track_top_plate", (2820, 140, 16), x=160, z=2208),
        box("track_front_lip", (2820, 14, 128), x=160, y=63, z=(2208 - 8 + 2080) / 2),
        box("track_back_lip", (2820, 14, 128), x=160, y=-63, z=(2208 - 8 + 2080) / 2),
        box("strike_plate", (50, 50, 1700), x=1425, z=950, color=galv),
    )


def gate_leaf():
    def box(n, dims, x=0, y=0, z=0, color="#a1a8b3"):
        ob = s3d.extrude(n, s3d.rect(dims[0], dims[1]), dims[2], both=True)
        return s3d.material(s3d.at(ob, x=x, y=y, z=z), "steel", color=color)

    return s3d.group(
        "gate_leaf",
        box("right_trolley", (100, 40, 50), color="#474d54"),
        box("left_trolley", (100, 40, 50), x=-1050, color="#474d54"),
        box("right_hanger", (24, 16, 220), z=-135),
        box("left_hanger", (24, 16, 220), x=-1050, z=-135),
        box("top_rail", (1350, 40, 60), x=-675, z=-270),
        box("bottom_rail", (1350, 40, 60), x=-675, z=-2010),
        box("right_stile", (60, 40, 1680), x=-30, z=-1140),
        box("left_stile", (60, 40, 1680), x=-1320, z=-1140),
        box("mid_rail", (1230, 30, 50), x=-675, z=-1140),
        box("inner_bar_a", (50, 30, 1680), x=-420, z=-1140),
        box("inner_bar_b", (50, 30, 1680), x=-680, z=-1140),
        box("inner_bar_c", (50, 30, 1680), x=-940, z=-1140),
    )
