# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Easy & Affordable Stress Toy" by emsweservice, https://sketchfab.com/3d-models/2f040cecfd78498c875a3477bd1d2f7b, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-2f040cecfd78498c875a3477bd1d2f7b   sand3d 1.5.0
# Family: toy or game   source: objaverse   joints: 0   f-score: 1.0
# Entry function: tabbed_plates()

import sand3d as s3d


def tabbed_plates():
    base = s3d.at(plain_plate(), x=50, y=15.385, z=0)
    waist = s3d.at(waisted_plate(), x=50, y=-30.77, z=0)
    return s3d.assembly("tabbed_plates", base, waist)


def plain_plate(w=100, d=30.77, h=6, tab_y=3, tab_z=5.5):
    plate = s3d.box("plate", w=w, d=d, h=h)
    s3d.material(plate, "aluminium", color="#929493")
    inner = s3d.at(inner_tab(), x=0, y=tab_y-d/2, z=tab_z)
    outer = s3d.at(outer_tab(), x=0, y=d/2-tab_y, z=tab_z)
    return s3d.group("plain_plate", plate, inner, outer)


def inner_tab(w=8, d=6, h=28.78, bore=4, top_margin=4.28):
    tab = s3d.box("inner_tab", w=w, d=d, h=h)
    s3d.hole(tab, d=bore, on=tab.face("-Y").move(y=h-top_margin))
    s3d.material(tab, "aluminium", color="#929493")
    return s3d.group("inner_tab", tab)


def outer_tab(w=8, d=6, h=28.78, bore=4, top_margin=4.28):
    tab = s3d.box("outer_tab", w=w, d=d, h=h)
    s3d.hole(tab, d=bore, on=tab.face("-Y").move(y=h-top_margin))
    s3d.material(tab, "aluminium", color="#929493")
    return s3d.group("outer_tab", tab)


def waisted_plate(w=100, d=30.77, h=3, waist_w=18, waist_d=17):
    outline = s3d.poly([(-w/2,-d/2),(-waist_w/2,-d/2),(-waist_w/2,-waist_d/2),(waist_w/2,-waist_d/2),(waist_w/2,-d/2),(w/2,-d/2),(w/2,d/2),(waist_w/2,d/2),(waist_w/2,waist_d/2),(-waist_w/2,waist_d/2),(-waist_w/2,d/2),(-w/2,d/2)])
    plate = s3d.extrude("waisted_plate", outline, h=h)
    s3d.material(plate, "aluminium", color="#929493")
    return s3d.group("waisted_plate", plate)
