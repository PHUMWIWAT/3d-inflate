# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_mailbox_with_front_access_door_4541f2490fb34fa29ec73940edff78c4, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_mailbox_with_front_access_door_4541f2490fb34fa29ec73940edff78c4   sand3d 1.5.0
# Family: mailbox_with_front_access_door   source: articraft   joints: 2   f-score: 1.0
# Entry function: mailbox()

import sand3d as s3d
import math


def mailbox():
    post = post_part()
    body = body_part()
    mount = s3d.group("post_mount", post, body)
    door_frame = s3d.local(body, 0, -240, 1250)
    door = s3d.at(door_part(), on=door_frame)
    s3d.joint("door_hinge", door, door_frame, kind="revolute", axis="+X", range=(0, 90))
    flag_frame = s3d.local(body, 82, -100, 1300)
    flag = s3d.at(flag_part(), on=flag_frame)
    s3d.joint("flag_hinge", flag, flag_frame, kind="revolute", axis="+X", range=(-90, 0))
    return s3d.assembly("mailbox", mount, door, flag)


def post_part():
    p = s3d.extrude("post_mesh", s3d.rect(100, 100), 1200)
    board = s3d.at(s3d.extrude("mounting_board", s3d.rect(140, 450), 50), z=1200)
    s3d.join(p, board)
    s3d.material(p, "oak", color="#664d33")
    return s3d.group("post", p)


def body_part(width=160, side_height=140, depth=480, thickness=2):
    r = width / 2
    profile = s3d.poly(
        [(-r, 0), (r, 0), (r, side_height), s3d.arc((0, side_height), r, 0, 180), (-r, side_height)]
    )
    shell = s3d.extrude(
        "body_mesh", profile, -depth, on=s3d.Frame((0, -depth / 2, 1250), (0, -1, 0))
    )
    s3d.material(shell, "painted_metal", color="#33343e")
    return s3d.group("body", shell)


def door_part(width=160, side_height=140, thickness=2):
    r = width / 2
    profile = s3d.poly(
        [(-r, 0), (r, 0), (r, side_height), s3d.arc((0, side_height), r, 0, 180), (-r, side_height)]
    )
    panel = s3d.extrude("door_mesh", profile, thickness, on=s3d.Frame((0, 0, 0), (0, -1, 0)))
    handle = s3d.extrude("door_handle", s3d.rect(40, 10), 20, on=s3d.Frame((0, 0, 160), (0, -1, 0)))
    s3d.join(panel, handle)
    s3d.material(panel, "painted_metal", color="#33343e")
    return s3d.group("door", panel)


def flag_part():
    rod = s3d.extrude("flag_rod", s3d.circle(6), 150)
    plate = s3d.extrude(
        "flag_plate", s3d.rect(60, 40), 2, both=True, on=s3d.Frame((30, -1, 130), (0, -1, 0))
    )
    s3d.join(rod, plate)
    s3d.material(rod, "painted_metal", color="#cc1a1a")
    return s3d.group("flag", rod)
