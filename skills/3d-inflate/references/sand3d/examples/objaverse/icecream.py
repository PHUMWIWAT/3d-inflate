# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "icecream" by madexc, https://sketchfab.com/3d-models/43ca76b2b63645a1b3552f9de5580ce2, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-43ca76b2b63645a1b3552f9de5580ce2   sand3d 1.5.0
# Family: food and drink   source: objaverse   joints: 0   f-score: 1.0
# Entry function: icecream()

import sand3d as s3d


def icecream():
    part = s3d.at(pixel_icecream(), x=-6, y=3)
    return s3d.assembly("icecream", part)


def pixel_icecream(w=84, d=6, h=120, pixel=6, rim=6, inset=1):
    bands = [(2,1), (4,1), (6,2), (8,2), (10,2), (12,3), (14,4), (12,2), (10,1), (8,1), (4,1)]
    edge = []
    z = 0
    for width, height in bands:
        edge.extend([(width*pixel/2,z), (width*pixel/2,z+height*pixel)])
        z += height*pixel
    points = edge + [(-x,z) for x,z in reversed(edge)]
    outline = s3d.poly(points)
    body = s3d.extrude("dark_border", outline, h=d)
    s3d.material(body, "plastic", color="#0c0e13")
    inner = s3d.offset(outline, t=-rim)
    fill = s3d.extrude("interior", inner, h=inset)
    lower_tool = s3d.at(s3d.box("lower_mask", w=w, d=h, h=d*3), y=-h/4, z=-d)
    lower = s3d.intersect(s3d.copy(fill), lower_tool)
    upper_tool = s3d.at(s3d.box("upper_mask", w=w, d=h, h=d*3), y=h*3/4, z=-d)
    upper = s3d.intersect(fill, upper_tool)
    s3d.material(lower, "plastic", color="#bd8725")
    s3d.material(upper, "plastic", color="#ee81a2")
    lower_back = s3d.at(s3d.copy(lower), z=d-inset)
    upper_back = s3d.at(s3d.copy(upper), z=d-inset)
    body = s3d.cut(body, s3d.copy(lower), s3d.copy(upper), s3d.copy(lower_back), s3d.copy(upper_back))
    body = s3d.at(body, y=d/2, rx=90)
    lower = s3d.at(lower, y=d/2, rx=90)
    upper = s3d.at(upper, y=d/2, rx=90)
    lower_back = s3d.at(lower_back, y=d/2, rx=90)
    upper_back = s3d.at(upper_back, y=d/2, rx=90)
    return s3d.group("pixel_icecream", body, lower, upper, lower_back, upper_back)
