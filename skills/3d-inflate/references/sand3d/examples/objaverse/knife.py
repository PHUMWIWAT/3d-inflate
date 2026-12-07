# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Pisau" by Bachtiar_A, https://sketchfab.com/3d-models/582404a8531a4eab8324cdaf87dff792, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-582404a8531a4eab8324cdaf87dff792   sand3d 1.5.0
# Family: hand tool   source: objaverse   joints: 0   f-score: 1.0
# Entry function: knife()

import sand3d as s3d


def knife():
    handle_placed = s3d.at(handle(), x=-0.2, z=-48.5)
    neck_placed = s3d.at(neck(), z=63)
    return s3d.assembly("knife", handle_placed, neck_placed)


def handle(w=36.8, d=13.8, h=113, waist_w=32, waist_d=12.8, waist_z=56.5, butt_w=26, butt_d=6, bevel_h=6, shoulder_h=12, shoulder_w=30, shoulder_d=10):
    levels = [(0,butt_w,butt_d),(bevel_h,w,d),(waist_z,waist_w,waist_d),(h-shoulder_h,w,d),(h,shoulder_w,shoulder_d)]
    pieces = []
    for lower, upper in zip(levels[:-1], levels[1:]):
        piece = s3d.loft("handle_segment", s3d.station(z=lower[0], w=lower[1], d=lower[2], n=8), s3d.station(z=upper[0], w=upper[1], d=upper[2], n=8))
        pieces.append(piece)
    solid = s3d.join(pieces[0], pieces[1:])
    s3d.material(solid, "plastic", color="#723000")
    return s3d.group("handle_group", solid)


def neck(w=25, d=10, h=20):
    solid = s3d.extrude("neck", s3d.poly([(0,-d/2),(w/2,0),(0,d/2),(-w/2,0)]), h=h)
    s3d.material(solid, "plastic", color="#723000")
    blade_placed = s3d.at(blade(), z=h-1)
    return s3d.group("neck_group", solid, blade_placed)


def blade(w=25, d=10, h=119.5, tip_h=25, tip_w=0.1):
    solid = s3d.extrude("blade", s3d.poly([(0,-d/2),(w/2,0),(0,d/2),(-w/2,0)]), h=h-tip_h)
    tip = s3d.loft("point", s3d.station(z=h-tip_h, w=w, d=d, n=1), s3d.station(z=h, w=tip_w, d=tip_w*d/w, n=1))
    solid = s3d.join(solid, tip)
    s3d.material(solid, "steel", color="#b3b3b3")
    return s3d.group("blade_group", solid)
