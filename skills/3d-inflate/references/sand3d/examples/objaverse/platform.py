# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "4242 - EDIFICIO GARAGEM" by centrodeconsultoriaemprotensao, https://sketchfab.com/3d-models/571ef576befe42ba9f9ab7a86efe7ad4, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-571ef576befe42ba9f9ab7a86efe7ad4   sand3d 1.5.0
# Family: building   source: objaverse   joints: 0   f-score: 1.0
# Entry function: platform()

import sand3d as s3d
import math


def platform():
    deck_placed = s3d.at(deck(), x=14373, y=3967, z=530.1)
    supports_placed = s3d.at(supports(), x=14373, y=3967)
    return s3d.assembly("platform", deck_placed, supports_placed)


def deck(h=86, cx=14373, cy=3967, outline=((10387,4339),(14135,522),(18359,4782),(15682,7412),(14432,6152),(13533,7036),(13397,6870),(13131,7131))):
    profile = s3d.poly([(x-cx,y-cy) for x,y in outline])
    slab = s3d.extrude("deck", profile, h=h)
    s3d.material(slab, "aluminium", color="#999999")
    return s3d.group("deck_group", slab)


def supports(h=540, w=35, d=69, angle=45, cx=14373, cy=3967, xs=(11425,12742,14059), ys=(-8750,-7496,-6298,-5101), edge_x=10405, edge_ys=(-9592,-8867,-7682,-6216,-5036,-4309), wing_xs=(15430,16330), wing_ys=(-9570,-8730,-7300,-5875), ends=(-9590,-4290), extra=((14314,-4630),(14528,-4628),(14538,-5864))):
    a = math.radians(angle)
    ox = cx*math.cos(a)+cy*math.sin(a)
    oy = -cx*math.sin(a)+cy*math.cos(a)
    points = [(x,y) for x in xs for y in ys]
    points += [(edge_x,y) for y in edge_ys]
    points += [(x,y) for x in xs for y in ends]
    points += [(x,y) for x in wing_xs for y in wing_ys]
    points += list(extra)
    posts=[]
    for x,y in points:
        post=s3d.box("post", w=w, d=d, h=h)
        s3d.material(post, "aluminium", color="#888888")
        posts.append(s3d.at(post, x=x-ox, y=y-oy))
    return s3d.group("supports_group", s3d.transform(s3d.group("post_layout", *posts), rz=angle))
