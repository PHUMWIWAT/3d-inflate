# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "ahahahahahahahahahahahahahahahahahahah" by mcdanmil002, https://sketchfab.com/3d-models/cc2cbd5e3e3440838fd263e4da842e62, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-cc2cbd5e3e3440838fd263e4da842e62   sand3d 1.5.0
# Family: lighting   source: objaverse   joints: 0   f-score: 1.0
# Entry function: upright_set()

import sand3d as s3d


def upright_set():
    post = s3d.at(upright(), x=4, y=11)
    broad = s3d.at(broad_base(), x=-214, y=-29)
    compact = s3d.at(compact_base(), x=200, y=-25)
    ring = s3d.at(open_ring(), x=-6, y=-207)
    return s3d.assembly("upright_set", post, broad, compact, ring)


def upright(d=72, top_d=47, h=1800):
    post = s3d.cone("upright", d=d, d2=top_d, h=h)
    s3d.material(post, "steel", color="#777875")
    return s3d.group("upright", post)


def broad_base(w=341, d=324, h=72, peg_w=64, peg_d=84, peg_h=140, peg_y=-20):
    base = s3d.scale(s3d.sphere("broad_dome", d=w), s=(1, d/w, h/w))
    peg = s3d.at(s3d.scale(s3d.sphere("rounded_peg", d=peg_w), s=(1, peg_d/peg_w, peg_h/peg_w)), y=peg_y)
    base = s3d.join(base, peg)
    s3d.material(base, "steel", color="#858682")
    return s3d.group("broad_base", base)


def compact_base(w=313, d=296, h=72, peg_d=74, peg_h=158, peg_x=-6, peg_y=-11):
    base = s3d.scale(s3d.sphere("compact_dome", d=w), s=(1, d/w, h/w))
    peg = s3d.at(s3d.scale(s3d.sphere("rounded_peg", d=peg_d), s=(1, 1, peg_h/peg_d)), x=peg_x, y=peg_y, z=h-peg_h/2-peg_h/20)
    base = s3d.join(base, peg)
    s3d.material(base, "steel", color="#858682")
    return s3d.group("compact_base", base)


def open_ring(w=178, d=154, h=36, wall=7):
    ring = s3d.extrude("ring", s3d.ellipse(w=w, d=d), h=h)
    s3d.pocket(ring, s3d.ellipse(w=w-2*wall, d=d-2*wall))
    s3d.material(ring, "steel", color="#777875")
    return s3d.group("open_ring", ring)
