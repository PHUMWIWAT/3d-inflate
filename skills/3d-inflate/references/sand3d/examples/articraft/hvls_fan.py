# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_ceiling_fan_5d491b0874af42648771ab621e17c042, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_ceiling_fan_5d491b0874af42648771ab621e17c042   sand3d 1.5.0
# Family: ceiling_fan   source: articraft   joints: 1   f-score: 1.0
# Entry function: hvls_fan()

import sand3d as s3d


def hvls_fan():
    base = base_part()
    hub_core = hub_part()
    fixed_children = []
    for i in range(3):
        arm = blade_arm()
        fa = s3d.local(hub_core, 0, 0, -50, rx=8, rz=i * 120)
        arm = s3d.at(arm, on=fa)
        blade = blade_part()
        fb = s3d.local(arm, 0, 0, 0)
        blade = s3d.at(blade, on=fb)
        fixed_children.append(s3d.group(f"blade_set_{i}", arm, blade))
    hub = s3d.group("hub_with_blades", hub_core, *fixed_children)
    f = s3d.local(base, 0, 0, 0)
    hub = s3d.at(hub, on=f)
    s3d.joint("base_to_hub", hub, f, kind="continuous", axis="+Z")
    return s3d.assembly("hvls_fan", base, hub)


def base_part():
    bracket = s3d.at(s3d.extrude("ceiling_bracket", s3d.rect(300, 300), 20, both=True), z=1160)
    rod = s3d.at(s3d.extrude("downrod", s3d.circle(80), 1000, both=True), z=650)
    housing = s3d.at(s3d.extrude("motor_housing", s3d.circle(500), 150, both=True), z=75)
    for ob in (bracket, rod, housing):
        s3d.material(ob, "steel", color="#b2b2b2")
    return s3d.group("base", bracket, rod, housing)


def hub_part():
    body = s3d.at(s3d.extrude("hub_body", s3d.circle(600), 100, both=True), z=-50)
    s3d.material(body, "steel", color="#b2b2b2")
    return s3d.group("hub", body)


def blade_arm():
    arm = s3d.at(s3d.extrude("arm_body", s3d.rect(1300, 80), 20, both=True), x=850)
    s3d.material(arm, "steel", color="#b2b2b2")
    return s3d.group("blade_arm", arm)


def blade_part():
    blade = s3d.at(s3d.extrude("paddle", s3d.rect(2200, 300), 20, both=True), x=2100, z=15)
    s3d.material(blade, "steel", color="#b2b2b2")
    return s3d.group("blade", blade)
