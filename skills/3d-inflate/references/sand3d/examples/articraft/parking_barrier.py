# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_barrier_gate_fa1d028f5e4b44eabbe7ec74f19ea254, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_barrier_gate_fa1d028f5e4b44eabbe7ec74f19ea254   sand3d 1.5.0
# Family: barrier_gate   source: articraft   joints: 1   f-score: 1.0
# Entry function: parking_barrier()

import sand3d as s3d


def parking_barrier():
    housing = housing_part()
    f = s3d.local(housing, 0, 230, 900, 0, 0, 0)
    boom = s3d.at(boom_part(), on=f)
    s3d.joint("housing_to_boom", boom, f, kind="revolute", axis="-Y", range=(0, 90))
    return s3d.assembly("parking_barrier", housing, boom)


def housing_part(
    base_size=(500, 500, 50),
    column_size=(300, 300, 1000),
    cap_size=(320, 320, 50),
    pin_radius=40,
    pin_length=150,
):
    base = s3d.at(
        s3d.extrude("base_plate", s3d.rect(base_size[0], base_size[1]), base_size[2], both=True),
        z=base_size[2] / 2,
    )
    column = s3d.at(
        s3d.extrude("column", s3d.rect(column_size[0], column_size[1]), column_size[2], both=True),
        z=column_size[2] / 2,
    )
    cap = s3d.at(
        s3d.extrude("cap", s3d.rect(cap_size[0], cap_size[1]), cap_size[2], both=True),
        z=1000 + cap_size[2] / 2,
    )
    pin = s3d.at(
        s3d.extrude("hinge_pin", s3d.circle(2 * pin_radius), pin_length, both=True),
        y=200,
        z=900,
        rx=90,
    )
    part = s3d.group("housing", base, column, cap, pin)
    s3d.material(part, "plastic", color="#777777")
    return part


def boom_part(arm_length=3000, arm_width=50, arm_height=100, weight_size=(400, 80, 200)):
    arm = s3d.at(s3d.extrude("arm", s3d.rect(arm_length, arm_width), arm_height, both=True), x=1000)
    weight = s3d.at(
        s3d.extrude(
            "counterweight", s3d.rect(weight_size[0], weight_size[1]), weight_size[2], both=True
        ),
        x=-300,
    )
    part = s3d.group("boom", arm, weight)
    s3d.material(part, "plastic", color="#777777")
    return part
