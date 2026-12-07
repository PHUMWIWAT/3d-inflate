# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_sliding_window_eb85aa0793734454ac1d8c6ce9bcf7be, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_sliding_window_eb85aa0793734454ac1d8c6ce9bcf7be   sand3d 1.5.0
# Family: sliding_window   source: articraft   joints: 1   f-score: 1.0
# Entry function: sliding_window()

import sand3d as s3d


def sliding_window():
    outer = outer_frame()
    fixed_f = s3d.local(outer, -270, 35, 0, 0, 0, 0)
    fixed = s3d.at(fixed_sash(), on=fixed_f)
    sliding_f = s3d.local(outer, 270, 0, 0, 0, 0, 0)
    sliding = s3d.at(sliding_sash(), on=sliding_f)
    s3d.joint("sliding_joint", sliding, sliding_f, kind="prismatic", axis="-X", range=(0, 540))
    return s3d.assembly("sliding_window", outer, fixed, sliding)


def outer_frame(width=1200, height=1000, depth=100, opening_width=1100, opening_height=900):
    frame = s3d.extrude(
        "outer_frame_mesh",
        s3d.rect(width, height) - s3d.rect(opening_width, opening_height),
        depth,
        both=True,
        on=s3d.Frame((0, 0, 0), (0, -1, 0)),
    )
    s3d.material(frame, "aluminium", color="#555555")
    return s3d.group("outer_frame", frame)


def fixed_sash(width=580, height=920, depth=30, glass_width=480, glass_height=820, glass_depth=10):
    sash = s3d.extrude(
        "fixed_sash_mesh",
        s3d.rect(width, height) - s3d.rect(glass_width, glass_height),
        depth,
        both=True,
        on=s3d.Frame((0, 0, 0), (0, -1, 0)),
    )
    glass = s3d.extrude(
        "fixed_sash_glass",
        s3d.rect(glass_width, glass_height),
        glass_depth,
        both=True,
        on=s3d.Frame((0, 0, 0), (0, -1, 0)),
    )
    s3d.join(sash, glass)
    s3d.material(sash, "aluminium", color="#555555")
    return s3d.group("fixed_sash", sash)


def sliding_sash(
    width=580, height=920, depth=30, glass_width=480, glass_height=820, glass_depth=10
):
    sash = s3d.extrude(
        "sliding_sash_mesh",
        s3d.rect(width, height) - s3d.rect(glass_width, glass_height),
        depth,
        both=True,
        on=s3d.Frame((0, 0, 0), (0, -1, 0)),
    )
    glass = s3d.extrude(
        "sliding_sash_glass",
        s3d.rect(glass_width, glass_height),
        glass_depth,
        both=True,
        on=s3d.Frame((0, 0, 0), (0, -1, 0)),
    )
    s3d.join(sash, glass)
    s3d.material(sash, "aluminium", color="#555555")
    return s3d.group("sliding_sash", sash)
