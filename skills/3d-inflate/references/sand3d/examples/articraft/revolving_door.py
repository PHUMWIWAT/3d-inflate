# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_revolving_door_0501b79a6ce748d3907895c42f2bba8d, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_revolving_door_0501b79a6ce748d3907895c42f2bba8d   sand3d 1.5.0
# Family: revolving_door   source: articraft   joints: 1   f-score: 1.0
# Entry function: revolving_door()

import sand3d as s3d


def revolving_door():
    base = base_part()
    rotor = rotor_part()
    f = s3d.local(base, 0, 0, 0)
    rotor = s3d.at(rotor, on=f)
    s3d.joint("rotor_spin", rotor, f, kind="continuous", axis="+Z")
    return s3d.assembly("revolving_door", base, rotor)


def base_part(radius=900, wall_outer=850, wall_inner=810, height=2200):
    floor_plate = s3d.at(s3d.extrude("floor_plate", s3d.circle(2 * radius), 20, both=True), z=10)
    central_post = s3d.at(s3d.extrude("central_post", s3d.circle(50), 2180, both=True), z=1110)
    bottom_collar = s3d.at(s3d.extrude("bottom_collar", s3d.circle(80), 30, both=True), z=35)
    canopy = s3d.at(s3d.extrude("canopy", s3d.circle(2 * radius), 100, both=True), z=2250)
    walls = s3d.extrude(
        "enclosure_walls", s3d.circle(2 * wall_outer) - s3d.circle(2 * wall_inner), height
    )
    tri1 = s3d.extrude("door_cut_a", s3d.poly([(0, 0), (600, 1200), (-600, 1200)]), 2500)
    tri2 = s3d.extrude("door_cut_b", s3d.poly([(0, 0), (600, -1200), (-600, -1200)]), 2500)
    walls = s3d.cut(walls, tri1, tri2)
    walls = s3d.at(walls, z=30)
    for ob in (floor_plate, central_post, bottom_collar, canopy, walls):
        s3d.material(ob, "steel", color="#777777")
    return s3d.group("base", floor_plate, central_post, bottom_collar, canopy, walls)


def rotor_part(height=2100, outer_radius=40, inner_radius=26):
    hub = s3d.extrude("hub", s3d.circle(2 * outer_radius) - s3d.circle(2 * inner_radius), height)
    blade_profile = s3d.rect(
        760,
        20,
    )
    blade1 = s3d.at(s3d.extrude("blade1", blade_profile, height), x=420)
    blade2 = s3d.at(
        s3d.extrude("blade2", blade_profile, height, on=s3d.Frame().turn(rz=120)), x=420
    )
    blade3 = s3d.at(
        s3d.extrude("blade3", blade_profile, height, on=s3d.Frame().turn(rz=240)), x=420
    )
    rotor = s3d.join(hub, blade1, blade2, blade3)
    rotor = s3d.at(rotor, z=50)
    s3d.material(rotor, "steel", color="#777777")
    return s3d.group("rotor", rotor)
