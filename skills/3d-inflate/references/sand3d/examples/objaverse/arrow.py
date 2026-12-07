# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Arrow" by Michinata, https://sketchfab.com/3d-models/96822a215da6497ba350a9d80d174eb0, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-96822a215da6497ba350a9d80d174eb0   sand3d 1.5.0
# Family: weapon or armour   source: objaverse   joints: 0   f-score: 1.0
# Entry function: arrow()

import sand3d as s3d


def arrow():
    base = s3d.at(shaft(), y=-128.5, z=-6.062)
    return s3d.assembly("arrow", base)


def shaft(w=14, d=755, h=12.124):
    wood = s3d.extrude("wood", s3d.polygon(n=6, d=w), h=d)
    wood = s3d.at(wood, rx=90, y=d/2, z=h/2)
    s3d.material(wood, "wood" if False else "oak", color="#8a663f")
    tip = s3d.at(point(), y=-390.5, z=h/2)
    feather = s3d.at(upright_vane(), y=311, z=h/2)
    spread = s3d.at(splayed_vane(), y=311, z=h/2-13.8)
    image = s3d.transform(s3d.copy(spread), mirror="x")
    return s3d.group("shaft", wood, tip, feather, spread, image)


def point(w=19, d=26, h=14):
    metal = s3d.loft("metal", s3d.station(z=0, w=0.1, d=0.1), s3d.station(z=d*0.7, w=w, d=h), s3d.station(z=d, w=14, d=12.124))
    metal = s3d.at(metal, rx=-90, y=-d/2)
    s3d.material(metal, "steel", color="#5e6579")
    return s3d.group("point", metal)


def upright_vane(w=14, d=152, h=27.6, tip_w=2, tip_d=146, sweep=22):
    feather = s3d.loft("feather", s3d.station(z=0, w=w, d=d, y=-9.5, n=100), s3d.station(z=h, w=tip_w, d=tip_d, y=-9.5+sweep, n=100))
    s3d.material(feather, "plastic", color="#913f36")
    return s3d.group("upright_vane", feather)


def splayed_vane(w=14, d=152, h=27.6, tip_w=2, tip_d=146, sweep=22):
    feather = s3d.loft("feather", s3d.station(z=0, w=w, d=d, y=-9.5, n=100), s3d.station(z=h, w=tip_w, d=tip_d, y=-9.5+sweep, n=100))
    feather = s3d.at(feather, ry=120, z=h/2)
    s3d.material(feather, "plastic", color="#913f36")
    return s3d.group("splayed_vane", feather)
