# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Toalheiro Duplo St. Claire - B06002RG" by bracci, https://sketchfab.com/3d-models/cfc34e83ef8e4dcc8b3a038c6d55c524, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-cfc34e83ef8e4dcc8b3a038c6d55c524   sand3d 1.5.0
# Family: bathroom fixture   source: objaverse   joints: 0   f-score: 1.0
# Entry function: towel_rail()

import sand3d as s3d


def towel_rail():
    rail = s3d.at(outer_rail(), y=-122, z=18)
    support = s3d.at(wall_support(), x=270, y=-65.5, z=0)
    twin = s3d.transform(s3d.copy(support), mirror="x")
    return s3d.assembly("towel_rail", rail, support, twin)


def outer_rail(length=514, diameter=19, h=24, tip=36, collar=24):
    shaft = s3d.at(s3d.cylinder("rail", d=diameter, h=length), x=-length/2, z=h/2, ry=90)
    end = s3d.revolve("turned_tip", s3d.poly([(0,0),(collar/2,0),(collar/2,3),(diameter/2,6),(7,12),(8,18),(11,24),(10,29),(7,34),(0,tip)]))
    end = s3d.at(end, x=length/2, z=h/2, ry=90)
    twin = s3d.transform(s3d.copy(end), mirror="x")
    shaft = s3d.join(shaft, end, twin)
    s3d.material(shaft, "chrome", color="#b9bbbd")
    return s3d.group("outer_rail", shaft)


def wall_support(w=60, d=131, h=60, arm=19, collar=24, reach=122, center_y=65.5):
    outline = s3d.poly([(0,0),(w/2,0),(w/2,8),(26,11),(19,15),(13,22),(arm/2,29),(arm/2,36),(11,38),(11,41),(arm/2,43),(arm/2,94),(collar/2,96),(collar/2,99),(6,102),(6,reach),(0,reach)])
    solid = s3d.revolve("bell_and_arm", outline)
    solid = s3d.at(solid, y=center_y, z=h/2, rx=90)
    s3d.material(solid, "chrome", color="#b9bbbd")
    inner = s3d.at(inner_rail(), x=-135, y=center_y-56, z=h/2-6)
    return s3d.group("wall_support", solid, inner)


def inner_rail(length=271, diameter=12):
    solid = s3d.at(s3d.cylinder("slender_rail", d=diameter, h=length), x=-length/2, z=diameter/2, ry=90)
    s3d.material(solid, "chrome", color="#b9bbbd")
    return s3d.group("inner_rail", solid)
