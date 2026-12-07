# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "20 Lbs Dumbbells" by Yanez-Designs, https://sketchfab.com/3d-models/9f1520a479b34af7bc2c2fbcc2f362f5, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-9f1520a479b34af7bc2c2fbcc2f362f5   sand3d 1.5.0
# Family: sports equipment   source: objaverse   joints: 0   f-score: 1.0
# Entry function: dumbbell()

import sand3d as s3d
import math


def dumbbell():
    main = s3d.at(handle(), y=0.6, z=-22)
    return s3d.assembly("dumbbell", main)


def handle(d=40, length=190, collar_d=44, collar_l=8, h=44):
    rod = s3d.at(s3d.cylinder("grip", d=d, h=length), y=-length/2, z=h/2, rx=-90)
    collar = s3d.at(s3d.cylinder("collar", d=collar_d, h=collar_l), y=-length/2, z=h/2, rx=-90)
    other = s3d.at(s3d.copy(collar), y=length/2-collar_l)
    rod = s3d.join(rod, collar, other)
    s3d.material(rod, "rubber", color="#616063")
    head = s3d.at(end_head(), y=-133.5, z=h/2-58.1)
    opposite = s3d.at(opposite_head(), y=133.5, z=h/2-58.1)
    return s3d.group("handle", rod, head, opposite)


def end_head(w=116.2, depth=82, bevel=6, bevel_depth=18):
    frame = s3d.Frame(origin=(0, depth/2, w/2), normal=(0, -1, 0), up=(0, 0, 1)).turn(rz=22.5)
    ob = s3d.extrude("head", s3d.polygon(n=8, d=w/math.cos(math.radians(22.5))), h=depth, on=frame)
    ob = s3d.chamfer(ob, d=bevel, d2=bevel_depth, edges="top bottom")
    s3d.material(ob, "rubber", color="#616063")
    return s3d.group("end_head", ob)


def opposite_head(w=116.2, depth=82, bevel=6, bevel_depth=18):
    frame = s3d.Frame(origin=(0, depth/2, w/2), normal=(0, -1, 0), up=(0, 0, 1)).turn(rz=22.5)
    ob = s3d.extrude("head", s3d.polygon(n=8, d=w/math.cos(math.radians(22.5))), h=depth, on=frame)
    ob = s3d.chamfer(ob, d=bevel, d2=bevel_depth, edges="top bottom")
    s3d.material(ob, "rubber", color="#616063")
    return s3d.group("opposite_head", ob)
