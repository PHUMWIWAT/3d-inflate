# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_retractable_bollard_10229ca9241d4e529e4ab717316e67c2, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_retractable_bollard_10229ca9241d4e529e4ab717316e67c2   sand3d 1.5.0
# Family: retractable_bollard   source: articraft   joints: 2   f-score: 1.0
# Entry function: flush_mount_bollard()

import sand3d as s3d


def flush_mount_bollard():
    sleeve = s3d.material(s3d.group("sleeve", sleeve_socket()), "steel", color="#404549")
    post = s3d.material(s3d.group("post", post_tube()), "aluminium", color="#b8bdc2")
    cap = s3d.material(
        s3d.group("crown_cap", cap_plug(), crown_flange(), lock_head()),
        "aluminium",
        color="#787d82",
    )
    f1 = s3d.local(sleeve, 0, 0, 0)
    post = s3d.at(post, on=f1)
    s3d.joint("sleeve_to_post", post, f1, kind="prismatic", axis="-Z", range=(0, 930))
    f2 = s3d.local(post, 0, 0, 920)
    cap = s3d.at(cap, on=f2)
    s3d.joint("post_to_crown_cap", cap, f2, kind="continuous", axis="+Z")
    return s3d.assembly("flush_mount_bollard", sleeve, post, cap)


def sleeve_socket():
    socket = s3d.extrude("sleeve_socket", s3d.circle(164) - s3d.circle(134), 1180)
    socket = s3d.at(socket, z=-1180)
    flange = s3d.extrude("sleeve_flange", s3d.circle(220) - s3d.circle(134), 18)
    guide = s3d.extrude("sleeve_guide", s3d.circle(148) - s3d.circle(127), 60)
    guide = s3d.at(guide, z=-60)
    return s3d.join(socket, flange, guide)


def post_tube():
    tube = s3d.extrude("post_tube", s3d.circle(127) - s3d.circle(111), 1160)
    return s3d.at(tube, z=-240)


def cap_plug():
    ob = s3d.extrude("cap_plug", s3d.circle(111), 48, both=True)
    return s3d.at(ob, z=-22)


def crown_flange():
    ob = s3d.extrude("crown_flange", s3d.circle(148), 18, both=True)
    return s3d.at(ob, z=11)


def lock_head():
    ob = s3d.extrude("lock_head", s3d.circle(46), 20, both=True)
    return s3d.at(ob, z=40)
