# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Wooden Dock" by Lxmoso, https://sketchfab.com/3d-models/6bac99bd389c478ba4807a4375bf8779, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-6bac99bd389c478ba4807a4375bf8779   sand3d 1.5.0
# Family: garden or outdoor   source: objaverse   joints: 0   f-score: 1.0
# Entry function: dock()

import sand3d as s3d


def dock():
    deck_placed = s3d.at(deck(), x=-0.5, y=-2334, z=518)
    posts_placed = s3d.at(posts(), x=-55.5, y=-2945, z=-13)
    return s3d.assembly("dock", deck_placed, posts_placed)


def deck(w=4880, d=4668, h=44, spine=1111, return_x=-1334, edge_x=-2445, arm_y=-3557, return_y=-2223, cx=-0.5, cy=-2334):
    outline = [(0, 0), (spine, 0), (spine, arm_y), (edge_x+w, arm_y), (edge_x+w, -d), (edge_x, -d), (edge_x, return_y), (return_x, return_y), (return_x, arm_y), (0, arm_y)]
    profile = s3d.poly([(x-cx, y-cy) for x, y in outline])
    solid = s3d.extrude("deck", profile, h=h)
    s3d.material(solid, "wood" if False else "plastic", color="#7c5332", roughness=0.85)
    return s3d.group("deck_group", solid)


def posts(diameter=222, h=771, rounding=36, cx=-55.5, cy=-2945, bank_x=-1889.5, bank_y=-3556, pitch=1111, spine_x=558.5, spine_y=-1667, bottom_y=-4668):
    post = s3d.cylinder("post", d=diameter, h=h)
    s3d.fillet(post, r=rounding, edges="top bottom")
    s3d.material(post, "plastic", color="#000000", roughness=0.7)
    bank = s3d.at(s3d.copy(post), on=s3d.grid(nx=2, ny=3, px=pitch, py=pitch), x=bank_x-cx, y=bank_y-cy)
    spine = s3d.at(s3d.copy(post), on=s3d.grid(nx=2, ny=2, px=pitch, py=pitch), x=spine_x-cx, y=spine_y-cy)
    bottom = s3d.at(s3d.copy(post), on=s3d.grid(nx=3, px=pitch), x=pitch-cx, y=bottom_y-cy)
    cross = s3d.at(post, on=s3d.grid(nx=3, px=pitch), x=pitch-cx, y=bank_y-cy)
    return s3d.group("posts_group", bank, spine, bottom, cross)
