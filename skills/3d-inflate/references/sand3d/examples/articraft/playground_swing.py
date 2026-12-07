# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_playground_swing_0002, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_playground_swing_0002   sand3d 1.5.0
# Family: playground_swing   source: articraft   joints: 1   f-score: 1.0
# Entry function: playground_swing()

import sand3d as s3d
import math


def playground_swing():
    support = support_frame()
    frame = s3d.local(support, z=2120)
    seat = s3d.at(swing_seat(), on=frame)
    s3d.joint("seat_swing", seat, frame, kind="revolute", axis="+Y", range=(-45, 45))
    return s3d.assembly("playground_swing", support, seat)


def rod(name, a, b, radius, color):
    dx, dy, dz = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    yaw = math.degrees(math.atan2(dy, dx)) if dx * dx + dy * dy > 1e-18 else 0
    pitch = math.degrees(math.atan2(math.sqrt(dx * dx + dy * dy), dz))
    ob = s3d.extrude(name, s3d.circle(2 * radius), length, both=True)
    ob = s3d.at(ob, x=(a[0] + b[0]) / 2, y=(a[1] + b[1]) / 2, z=(a[2] + b[2]) / 2, ry=pitch, rz=yaw)
    return s3d.material(ob, "steel", color=color)


def support_frame():
    green = "#386b45"
    pieces = [rod("crossbeam", (0, -760, 2200), (0, 760, 2200), 50, green)]
    for label, y in (("left", -640), ("right", 640)):
        for side, x in (("front", 780), ("rear", -780)):
            pieces.append(rod(label + "_" + side + "_leg", (x, y, 0), (0, y, 2200), 40, green))
        spread = 780 * (1 - 720 / 2200)
        pieces.append(rod(label + "_spreader", (-spread, y, 720), (spread, y, 720), 25, green))
    for side, sign in (("left", -1), ("right", 1)):
        y = sign * 170
        for plate, ps in (("inner", -1), ("outer", 1)):
            ob = s3d.extrude(side + "_" + plate + "_hanger_plate", s3d.rect(28, 6), 65, both=True)
            pieces.append(s3d.material(s3d.at(ob, y=y + ps * 17, z=2112.5), "steel", color=green))
        pieces.append(
            rod(side + "_pivot_pin", (0, y - 20, 2120), (0, y + 20, 2120), 4.5, "#a8adb8")
        )
    return s3d.group("support_frame", *pieces)


def swing_seat():
    seat = s3d.extrude("seat_panel", s3d.rect(180, 460), 40, both=True)
    pieces = [s3d.material(s3d.at(seat, z=-1520), "plastic", color="#1f1f21")]
    toprel = 600 - 2120 + 20
    for side, sign in (("left", -1), ("right", 1)):
        y = sign * 170
        pieces.append(rod(side + "_pivot_hub", (0, y - 11, 0), (0, y + 11, 0), 12, "#303033"))
        pieces.append(rod(side + "_hanger_rod", (0, y, -2), (0, y, toprel - 8), 9, "#a8adb8"))
    return s3d.group("swing_seat", *pieces)
