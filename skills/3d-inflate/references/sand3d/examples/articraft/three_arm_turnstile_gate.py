# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_turnstile_gates_7fa8afe3190a4e27af2d73bfbce16dec, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_turnstile_gates_7fa8afe3190a4e27af2d73bfbce16dec   sand3d 1.5.0
# Family: turnstile_gates   source: articraft   joints: 1   f-score: 1.0
# Entry function: three_arm_turnstile_gate()

import sand3d as s3d
import math


def three_arm_turnstile_gate():
    frame = frame_part()
    f = s3d.local(frame, 0, 0, 1000)
    r = s3d.at(rotor(), on=f)
    s3d.joint("frame_to_rotor", r, f, kind="continuous", axis="+Z")
    return s3d.assembly("three_arm_turnstile_gate", frame, r)


def frame_part():
    p = []

    def block(n, w, d, h, x, y, z, k, c):
        return s3d.material(
            s3d.at(s3d.extrude(n, s3d.rect(w, d), h, both=True), x=x, y=y, z=z), k, color=c
        )

    p.append(block("base_plinth", 1300, 1300, 60, 0, 0, 30, "plastic", "#242629"))
    for x in (-570, 570):
        for y in (-570, 570):
            p.append(
                block(
                    f"post_{'r' if x > 0 else 'l'}_{'f' if y > 0 else 'b'}",
                    80,
                    80,
                    1120,
                    x,
                    y,
                    620,
                    "painted_metal",
                    "#575e66",
                )
            )
    for n, x, y, w, d in [
        ("top_beam_front", 0, 570, 1060, 80),
        ("top_beam_back", 0, -570, 1060, 80),
        ("top_beam_right", 570, 0, 80, 1060),
        ("top_beam_left", -570, 0, 80, 1060),
    ]:
        p.append(block(n, w, d, 80, x, y, 1180, "painted_metal", "#575e66"))
    for n, r, l, z, k, c in [
        ("center_column", 60, 890, 505, "painted_metal", "#575e66"),
        ("bearing_housing", 100, 120, 890, "plastic", "#242629"),
    ]:
        p.append(
            s3d.material(s3d.at(s3d.extrude(n, s3d.circle(2 * r), l, both=True), z=z), k, color=c)
        )
    return s3d.group("frame", *p)


def rotor():
    p = [
        s3d.material(
            s3d.extrude("hub_drum", s3d.circle(240), 100, both=True), "steel", color="#babfc7"
        ),
        s3d.material(
            s3d.at(s3d.extrude("top_cap", s3d.circle(100), 60, both=True), z=80),
            "plastic",
            color="#242629",
        ),
    ]
    for i in range(3):
        a = 90 + i * 120
        for n, r, l, rad, k, c in [
            (f"arm_{i}", 22, 400, 305, "steel", "#babfc7"),
            (f"arm_tip_{i}", 28, 80, 490, "plastic", "#242629"),
        ]:
            ob = s3d.at(s3d.extrude(n, s3d.circle(2 * r), l, both=True), ry=90, rz=a)
            ob = s3d.transform(
                ob, x=rad * math.cos(math.radians(a)), y=rad * math.sin(math.radians(a))
            )
            p.append(s3d.material(ob, k, color=c))
    return s3d.group("rotor", *p)
