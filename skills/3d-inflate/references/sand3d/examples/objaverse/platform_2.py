# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Palet Interior" by zunchomultimedia, https://sketchfab.com/3d-models/b17adaefaae942e885a88a7029456aeb, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-b17adaefaae942e885a88a7029456aeb   sand3d 1.5.0
# Family: container   source: objaverse   joints: 0   f-score: 1.0
# Entry function: platform()

import sand3d as s3d


def platform():
    frame = s3d.at(cross_frame(), z=-57)
    middle = s3d.at(middle_strip(), x=4, z=-88)
    intermediate = s3d.at(intermediate_strip(), x=217, z=-88)
    intermediate_image = s3d.at(intermediate_strip(), x=-209, z=-88)
    outer = s3d.at(outer_strip(), x=423, z=-88)
    outer_image = s3d.transform(s3d.copy(outer), mirror="x")
    return s3d.assembly("platform", frame, middle, intermediate, intermediate_image, outer, outer_image)


def cross_frame(w=953, d=127, h=136, front=-533, middle=-19, rear=520):
    beams = []
    for y in (front, middle, rear):
        beam = s3d.at(s3d.box("cross_beam", w=w, d=d, h=h), y=y, z=-10)
        s3d.material(beam, "oak", color="#58412f")
        beams.append(beam)
    return s3d.group("cross_frame", *beams)


def middle_strip(w=130, d=1198, t=31, rise=147):
    lower = plank(w=w, d=d, t=t)
    upper = s3d.at(plank(w=w, d=d, t=t), z=rise)
    return s3d.group("middle_strip", lower, upper)


def plank(w, d, t):
    ob = s3d.box("plank", w=w, d=d, h=t)
    s3d.chamfer(ob, d=t/20)
    s3d.material(ob, "oak", color="#6d513d")
    return ob


def intermediate_strip(w=130, d=1198, t=31, rise=147):
    lower = plank(w=w, d=d, t=t)
    upper = s3d.at(plank(w=w, d=d, t=t), z=rise)
    return s3d.group("intermediate_strip", lower, upper)


def outer_strip(w=130, d=1198, t=31, rise=147):
    lower = plank(w=w, d=d, t=t)
    upper = s3d.at(plank(w=w, d=d, t=t), z=rise)
    return s3d.group("outer_strip", lower, upper)
