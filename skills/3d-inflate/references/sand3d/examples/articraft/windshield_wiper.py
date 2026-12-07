# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_windshield_wiper_assembly_2c145b57c5ed4b0c8d85be8eafda7707, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_windshield_wiper_assembly_2c145b57c5ed4b0c8d85be8eafda7707   sand3d 1.5.0
# Family: windshield_wiper_assembly   source: articraft   joints: 2   f-score: 1.0
# Entry function: windshield_wiper()

import sand3d as s3d


def windshield_wiper():
    motor_housing = motor_housing_part()
    sweep_frame = s3d.local(motor_housing, 0, 80, 40)
    sweep_arm = s3d.at(sweep_arm_part(), on=sweep_frame)
    s3d.joint(
        "arm_sweep",
        sweep_arm,
        sweep_frame,
        kind="revolute",
        axis="+Z",
        range=(-0.2 * 180 / 3.14, 1.5 * 180 / 3.14),
    )
    blade_frame = s3d.local(sweep_arm, 390, 0, 0)
    blade_carrier = s3d.at(blade_carrier_part(), on=blade_frame)
    s3d.joint(
        "blade_roll",
        blade_carrier,
        blade_frame,
        kind="revolute",
        axis="+X",
        range=(-0.3 * 180 / 3.14, 0.3 * 180 / 3.14),
    )
    return s3d.assembly("windshield_wiper", motor_housing, sweep_arm, blade_carrier)


def motor_housing_part(width=120, depth=100, height=80):
    housing_body = s3d.at(
        s3d.extrude("housing_body", s3d.rect(width, depth), height, both=True), z=-height / 2
    )
    bracket = s3d.at(s3d.extrude("bracket", s3d.rect(40, 80), 40, both=True), y=40, z=-20)
    spindle = s3d.at(s3d.extrude("spindle", s3d.circle(30), 100, both=True), y=80, z=-10)
    part = s3d.group("motor_housing", housing_body, bracket, spindle)
    s3d.material(part, "aluminium", color="#808080")
    return part


def sweep_arm_part(length=350, width=30, thickness=15):
    arm_hub = s3d.extrude("arm_hub", s3d.circle(40), 20, both=True)
    arm_bar = s3d.at(s3d.extrude("arm_bar", s3d.rect(length, width), thickness, both=True), x=195)
    arm_pin = s3d.at(s3d.extrude("arm_pin", s3d.circle(10), 30, both=True), x=385, ry=90)
    part = s3d.group("sweep_arm", arm_hub, arm_bar, arm_pin)
    s3d.material(part, "aluminium", color="#808080")
    return part


def blade_carrier_part(length=500, width=20, thickness=15):
    carrier_frame = s3d.extrude("carrier_frame", s3d.rect(width, length), thickness, both=True)
    rubber_blade = s3d.at(
        s3d.extrude("rubber_blade", s3d.rect(5, length), thickness, both=True), z=-15
    )
    part = s3d.group("blade_carrier", carrier_frame, rubber_blade)
    s3d.material(part, "rubber", color="#808080")
    return part
