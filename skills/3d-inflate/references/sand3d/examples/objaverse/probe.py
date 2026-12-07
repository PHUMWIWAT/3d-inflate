# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Syringe 3" by sirfizx, https://sketchfab.com/3d-models/49f884fea23b4154889b472b8398c2de, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-49f884fea23b4154889b472b8398c2de   sand3d 1.5.0
# Family: medical or personal care   source: objaverse   joints: 0   f-score: 1.0
# Entry function: probe()

import sand3d as s3d


def probe():
    sleeve = s3d.at(upper_sleeve(), z=98)
    rim = s3d.at(flange(), z=138.5)
    body = s3d.at(lower_body(), z=43)
    return s3d.assembly("probe", sleeve, rim, body)


def upper_sleeve(d=19.71, h=42, bevel=2):
    solid = s3d.cylinder("upper_sleeve", d=d, h=h)
    solid = s3d.chamfer(solid, d=bevel, edges="bottom")
    s3d.material(solid, "plastic", color="#689191")
    return s3d.group("upper_sleeve", solid)


def flange(w=50.78, d=19.71, h=3):
    solid = s3d.extrude("flange", s3d.ellipse(w=w, d=d), h=h)
    s3d.material(solid, "plastic", color="#689191")
    top_button_placed = s3d.at(top_button(), z=2.4)
    return s3d.group("flange", solid, top_button_placed)


def top_button(w=18, d=16, h=10.8, stem_w=14, stem_d=13, cap=1):
    stem = s3d.extrude("button_stem", s3d.ellipse(w=stem_w, d=stem_d), h=h-cap/2)
    lid = s3d.at(s3d.extrude("button_cap", s3d.ellipse(w=w, d=d), h=cap), z=h-cap)
    solid = s3d.join(stem, lid)
    s3d.material(solid, "plastic", color="#e4e4e4")
    return s3d.group("top_button", solid)


def lower_body(d=16, h=56, rounding=2):
    solid = s3d.cylinder("lower_body", d=d, h=h)
    solid = s3d.fillet(solid, r=rounding, edges="bottom")
    s3d.material(solid, "plastic", color="#9fe796")
    tip_placed = s3d.at(tip(), z=-41.3)
    return s3d.group("lower_body", solid, tip_placed)


def tip(d=4, end_d=2, h=44):
    solid = s3d.cone("tip", d=end_d, d2=d, h=h)
    s3d.material(solid, "steel", color="#e4e4e4")
    return s3d.group("tip", solid)
