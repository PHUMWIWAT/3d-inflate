# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "L600 Primary Fuel Cell" by QuakeShambler, https://sketchfab.com/3d-models/5b0dc6df49374923801a4ba395113528, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-5b0dc6df49374923801a4ba395113528   sand3d 1.5.0
# Family: machine or industrial   source: objaverse   joints: 0   f-score: 1.0
# Entry function: spool()

import sand3d as s3d


def spool():
    core = s3d.at(barrel(), z=-150)
    cap = s3d.at(end_disc(), y=-259, z=-163.65)
    other = s3d.at(opposite_disc(), y=259, z=-163.65)
    return s3d.assembly("spool", core, cap, other)


def barrel(diameter=300, length=438):
    solid = s3d.at(s3d.cylinder("barrel", d=diameter, h=length), rx=90, y=length/2, z=diameter/2)
    s3d.material(solid, "plastic", color="#262626")
    return s3d.group("barrel_group", solid)


def end_disc(diameter=327.3, thickness=82, inner_radius=158, face_radius=131, outer_bevel=27, inner_bevel=6, lip=4, lip_radius=140):
    radius = diameter/2
    profile = s3d.poly([(0, 0), (inner_radius, 0), (radius, inner_bevel), (radius, thickness-outer_bevel), (lip_radius, thickness-lip), (face_radius, thickness), (0, thickness)])
    solid = s3d.at(s3d.revolve("disc", profile), rx=90, y=thickness/2, z=radius)
    s3d.material(solid, "plastic", color="#868580")
    return s3d.group("end_disc_group", solid)


def opposite_disc(diameter=327.3, thickness=82, inner_radius=158, face_radius=131, outer_bevel=27, inner_bevel=6, lip=4, lip_radius=140):
    radius = diameter/2
    profile = s3d.poly([(0, 0), (inner_radius, 0), (radius, inner_bevel), (radius, thickness-outer_bevel), (lip_radius, thickness-lip), (face_radius, thickness), (0, thickness)])
    solid = s3d.at(s3d.revolve("disc", profile), rx=-90, y=-thickness/2, z=radius)
    s3d.material(solid, "plastic", color="#868580")
    return s3d.group("opposite_disc_group", solid)
