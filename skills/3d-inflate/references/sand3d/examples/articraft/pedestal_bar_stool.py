# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_swivel_bar_stool_f4fe2d5bfd374b929d470fab67fcc788, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_swivel_bar_stool_f4fe2d5bfd374b929d470fab67fcc788   sand3d 1.5.0
# Family: swivel_bar_stool   source: articraft   joints: 1   f-score: 1.0
# Entry function: pedestal_bar_stool()

import sand3d as s3d


def pedestal_bar_stool():
    base = base_part()
    seat = seat_part()
    f = s3d.local(base, 0, 0, 700)
    seat = s3d.at(seat, on=f)
    s3d.joint("seat_swivel", seat, f, kind="continuous", axis="+Z")
    return s3d.assembly("pedestal_bar_stool", base, seat)


def base_part(radius=220, thickness=50, post_radius=30, post_length=650):
    base_shell = s3d.revolve(
        "base_shell",
        [
            (0, -thickness / 2),
            (radius, -thickness / 2),
            (radius, thickness / 2 - 15),
            (radius - 15, thickness / 2),
            (0, thickness / 2),
        ],
    )
    post_shell = s3d.at(
        s3d.extrude("post_shell", s3d.circle(2 * post_radius), post_length, both=True),
        z=thickness / 2 + post_length / 2,
    )
    s3d.material(base_shell, "plastic", color="#555555")
    s3d.material(post_shell, "steel", color="#555555")
    return s3d.group("base", base_shell, post_shell)


def seat_part(radius=180, thickness=60, chamfer=10):
    seat_shell = s3d.revolve(
        "seat_shell",
        [
            (0, -thickness / 2),
            (radius - chamfer, -thickness / 2),
            (radius, -thickness / 2 + chamfer),
            (radius, thickness / 2 - chamfer),
            (radius - chamfer, thickness / 2),
            (0, thickness / 2),
        ],
    )
    s3d.material(seat_shell, "plastic", color="#555555")
    return s3d.group("seat", seat_shell)
