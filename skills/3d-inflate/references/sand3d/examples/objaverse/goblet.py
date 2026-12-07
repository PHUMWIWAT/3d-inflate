# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Cup Of King" by 3Dtrickster, https://sketchfab.com/3d-models/3b5c830c77c7442a8c87b3c297c45c8c, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-3b5c830c77c7442a8c87b3c297c45c8c   sand3d 1.5.0
# Family: tableware   source: objaverse   joints: 0   f-score: 1.0
# Entry function: goblet()

import sand3d as s3d


def goblet():
    foot_placed = s3d.at(foot(), z=-90.5)
    stem_placed = s3d.at(stem(), z=-69.5)
    return s3d.assembly("goblet", foot_placed, stem_placed)


def foot(r=49.5, h=23, wall=3, neck=18):
    profile = s3d.poly([(0,wall),(r-wall,0),(r,wall),(r,wall*2),(32,11.5),(neck,h-wall),(neck-1,h),(neck-wall-1,h),(neck-wall-2,h-wall),(29,9.5),(r-wall,wall+1),(0,wall*2)])
    solid = s3d.revolve("foot", profile)
    s3d.material(solid, kind="brass", color="#816c07", roughness=0.48)
    return s3d.group("foot_group", solid)


def stem(r=15, inner=12, h=51, flare=18, collar_z=22.5, collar_h=3):
    profile = s3d.poly([(flare,0),(r,7.5),(r,collar_z-collar_h/2),(r+1,collar_z),(r,collar_z+collar_h/2),(r,h),(inner,h),(inner,7.5),(flare-3,0)])
    solid = s3d.revolve("stem", profile)
    s3d.material(solid, kind="brass", color="#816c07", roughness=0.48)
    bowl_placed = s3d.at(bowl(), z=49)
    return s3d.group("stem_group", solid, bowl_placed)


def bowl(r=61, h=110, wall=3, neck=15, shoulder=55.5, lower=55, upper=99, band=3):
    profile = s3d.poly([(neck,0),(39,26.5),(lower,44.5),(r,shoulder),(r,shoulder+5),(r-1,shoulder+6),(r,shoulder+7),(r,shoulder+11),(r-1,shoulder+12),(r-2,73.5),(r-1,92.5),(r,92.5),(r,96.5),(r-1,97.5),(r,upper),(r,h-1),(r-1,h),(r-wall,h-wall),(r-wall,64.5),(52,48.5),(36,27.5),(neck-wall,wall),(neck-wall,0)])
    solid = s3d.revolve("bowl", profile)
    s3d.material(solid, kind="brass", color="#816c07", roughness=0.48)
    return s3d.group("bowl_group", solid)
