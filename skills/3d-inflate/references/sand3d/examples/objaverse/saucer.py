# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Ufo" by avuyra, https://sketchfab.com/3d-models/14f780dfb3474a2091abd3871af1c131, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-14f780dfb3474a2091abd3871af1c131   sand3d 1.5.0
# Family: aircraft or spacecraft   source: objaverse   joints: 0   f-score: 1.0
# Entry function: saucer()

import sand3d as s3d


def saucer():
    base = s3d.at(saucer_body(), z=14360)
    collar = s3d.at(dome_collar(), z=18970)
    return s3d.assembly("saucer", base, collar)


def saucer_body(w=30000, d=27060, h=4724, belly_r=9500, recess_r=9100, recess_z=1882, hub_r=4220, hub_z=1214):
    profile = s3d.poly([(0, hub_z), (hub_r, hub_z), (hub_r, recess_z), (recess_r, recess_z), (belly_r, 0), (w/2, 3003), (13777, 3924), (11185, 4637), (9316, h), (0, h)])
    solid = s3d.revolve("saucer_skin", profile)
    solid = s3d.scale(solid, s=(1, d/w, 1))
    s3d.material(solid, "painted_metal", color="#433132", roughness=0.7)
    return s3d.group("saucer_body_group", solid)


def dome_collar(w=18632, d=16806, h=840, shoulder_r=8894, shoulder_z=557, inner_r=7545):
    profile = s3d.poly([(0, 0), (w/2, 0), (shoulder_r, shoulder_z), (inner_r, h), (0, h)])
    solid = s3d.revolve("stepped_collar", profile)
    solid = s3d.scale(solid, s=(1, d/w, 1))
    s3d.material(solid, "painted_metal", color="#433132", roughness=0.65)
    dome = s3d.at(central_dome(), z=750)
    return s3d.group("dome_collar_group", solid, dome)


def central_dome(w=15090, d=13612, h=3205):
    profile = s3d.poly([(0, 0), (w/2, 0), (7224, 704), (6477, 1814), (5710, 2379), (4971, 2699), (3393, 3175), (2989, h), (0, h)])
    solid = s3d.revolve("dome", profile)
    solid = s3d.scale(solid, s=(1, d/w, 1))
    s3d.material(solid, "painted_metal", color="#191414", roughness=0.65)
    return s3d.group("central_dome_group", solid)
