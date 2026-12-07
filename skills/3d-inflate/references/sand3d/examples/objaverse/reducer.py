# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "V-60 COFEE" by jrcr34, https://sketchfab.com/3d-models/1d9eeb2be2f241f48ef07f1f417b6dcf, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-1d9eeb2be2f241f48ef07f1f417b6dcf   sand3d 1.5.0
# Family: kitchen appliance   source: objaverse   joints: 0   f-score: 1.0
# Entry function: reducer()

import sand3d as s3d


def reducer():
    base = s3d.at(bell_base(), z=0)
    collar = s3d.at(shoulder_collar(), z=58)
    return s3d.assembly("reducer", base, collar)


def bell_base(h=60, profile=((0,0),(53,0),(56,1),(59,2),(61,7),(61.35,9),(61,12),(33,60),(0,60))):
    solid = s3d.revolve("bell", s3d.poly(profile))
    s3d.material(solid, "plastic", color="#7f6666", roughness=0.65)
    return s3d.group("bell_base", solid)


def shoulder_collar(h=48, foot_r=34, shoulder_r=37, waist_r=27, lip_r=30, bore_r=21, throat_r=18, shoulder_z=6, waist_z=24, lip_z=45):
    outline = s3d.poly([(0,0), (foot_r,0), (foot_r-1,2), (shoulder_r-1,shoulder_z-2), (shoulder_r,shoulder_z), (shoulder_r-1,shoulder_z+3), (waist_r+1,waist_z-2), (waist_r,waist_z), (waist_r,waist_z+3), (lip_r,lip_z), (lip_r-1,h-1), (foot_r-9,h), (bore_r,h), (throat_r,h-18), (0,3)])
    solid = s3d.revolve("collar", outline)
    s3d.material(solid, "plastic", color="#abad9e", roughness=0.65)
    sleeve = s3d.at(neck_sleeve(), z=39)
    return s3d.group("shoulder_collar", solid, sleeve)


def neck_sleeve(h=33, profile=((25,0),(29,31),(28,32),(27,33),(25,33),(20,0))):
    solid = s3d.revolve("sleeve", s3d.poly(profile))
    s3d.material(solid, "plastic", color="#7f6666", roughness=0.65)
    mouth = s3d.at(mouth_tube(), z=13)
    return s3d.group("neck_sleeve", solid, mouth)


def mouth_tube(h=30, profile=((22,0),(27,20),(28,30),(27,30),(21,0))):
    solid = s3d.revolve("mouth", s3d.poly(profile))
    s3d.material(solid, "plastic", color="#ffffff", roughness=0.55)
    return s3d.group("mouth_tube", solid)
