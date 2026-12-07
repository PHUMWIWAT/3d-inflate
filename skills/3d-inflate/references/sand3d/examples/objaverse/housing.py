# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "model" by Darthv4der, https://sketchfab.com/3d-models/dd2de70a125d423193085f3f04b825dc, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-dd2de70a125d423193085f3f04b825dc   sand3d 1.5.0
# Family: power tool   source: objaverse   joints: 0   f-score: 1.0
# Entry function: housing()

import sand3d as s3d


def housing():
    body = s3d.at(main_body(), z=-56.25)
    band = s3d.at(reinforcing_band(), x=81, z=-75)
    twin = s3d.transform(s3d.copy(band), mirror="x")
    cap = s3d.at(end_cap(), x=120, z=-56.25)
    image = s3d.transform(s3d.copy(cap), mirror="x")
    return s3d.assembly("housing", body, band, twin, cap, image)


def main_body(w=180, d=112.5, h=112.5, corner=17, recess_w=102, recess_d=36, recess_depth=9, slope=11, panel_w=118, panel_h=53, panel_t=1.5):
    solid = s3d.extrude("body", s3d.rect(w=h, d=d, chamfer=corner), h=w)
    solid = s3d.at(solid, x=-w/2, z=h/2, ry=90)
    tool = s3d.loft("top_recess", s3d.at(s3d.rect(w=recess_w-2*slope, d=recess_d-2*slope), z=h-recess_depth), s3d.at(s3d.rect(w=recess_w, d=recess_d), z=h), s3d.at(s3d.rect(w=recess_w, d=recess_d), z=h+panel_t))
    solid = s3d.cut(solid, tool)
    panel = s3d.at(s3d.box("side_panel", w=panel_w, d=panel_t*2, h=panel_h), y=d/2, z=(h-panel_h)/2)
    other = s3d.transform(s3d.copy(panel), mirror="y")
    solid = s3d.join(solid, panel, other)
    s3d.material(solid, "painted_metal", color="#777b7d")
    return s3d.group("main_body", solid)


def reinforcing_band(w=18, d=150, h=150, corner=17):
    solid = s3d.extrude("band", s3d.rect(w=h, d=d, chamfer=corner), h=w)
    solid = s3d.at(solid, x=-w/2, z=h/2, ry=90)
    s3d.material(solid, "painted_metal", color="#85898a")
    return s3d.group("reinforcing_band", solid)


def end_cap(w=61, d=112.5, h=112.5, shoulder=22.5, tip=75, corner=17, opening=56.25, opening_corner=11, pocket_depth=19, side_w=27, side_h=42, side_depth=3, side_x=41.5):
    base = s3d.extrude("cap_base", s3d.rect(w=h, d=d, chamfer=corner), h=shoulder)
    nose = s3d.loft("nose", s3d.at(s3d.rect(w=h, d=d, chamfer=corner), z=shoulder-0.5), s3d.at(s3d.rect(w=tip, d=tip, chamfer=corner), z=w-0.5))
    solid = s3d.join(base, nose)
    solid = s3d.pocket(solid, s3d.rect(w=opening, d=opening, chamfer=opening_corner), depth=pocket_depth, on=solid.face("end"))
    solid = s3d.at(solid, x=-w/2, z=h/2, ry=90)
    slope = (d-tip)/2/(w-shoulder)
    side_y = d/2-(side_x-shoulder)*slope
    frame = s3d.Frame(origin=(side_x-w/2, side_y, h/2), normal=(slope, 1, 0), up=(0, 0, 1))
    solid = s3d.pocket(solid, s3d.rect(w=side_w, d=side_h), depth=side_depth, on=frame)
    frame_image = s3d.Frame(origin=(side_x-w/2, -side_y, h/2), normal=(slope, -1, 0), up=(0, 0, 1))
    solid = s3d.pocket(solid, s3d.rect(w=side_w, d=side_h), depth=side_depth, on=frame_image)
    s3d.material(solid, "painted_metal", color="#777b7d")
    return s3d.group("end_cap", solid)
