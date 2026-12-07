# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_ceiling_light_fixture_adef192b4bd141ab8f2b2e5994e8d5c6, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_ceiling_light_fixture_adef192b4bd141ab8f2b2e5994e8d5c6   sand3d 1.5.0
# Family: ceiling_light_fixture   source: articraft   joints: 1   f-score: 1.0
# Entry function: ceiling_light()

import sand3d as s3d


def ceiling_light():
    dark = lambda ob: s3d.material(ob, "painted_metal", color="#262626")
    base = s3d.group(
        "base",
        dark(s3d.at(s3d.extrude("canopy", s3d.circle(120), 25, both=True), z=-12.5)),
        dark(s3d.at(s3d.extrude("stem", s3d.circle(24), 40, both=True), z=-45)),
        dark(s3d.at(s3d.extrude("housing_top", s3d.circle(400), 5, both=True), z=-67.5)),
        dark(s3d.at(s3d.extrude("housing_shell", s3d.circle(400) - s3d.circle(390), 120), z=-190)),
        s3d.material(
            s3d.at(s3d.extrude("socket", s3d.circle(30), 20, both=True), z=-80),
            "plastic",
            color="#cccccc",
        ),
        s3d.material(s3d.at(s3d.sphere("bulb", 70), z=-160), "glass", color="#fff2cc"),
        dark(
            s3d.at(s3d.extrude("latch_receiver", s3d.rect(10, 20), 10, both=True), x=-204, z=-185)
        ),
        dark(
            s3d.at(
                s3d.extrude("hinge_knuckle_base_1", s3d.circle(10), 10, both=True),
                x=204,
                y=15,
                z=-190.5,
                rx=90,
            )
        ),
        dark(
            s3d.at(
                s3d.extrude("hinge_knuckle_base_2", s3d.circle(10), 10, both=True),
                x=204,
                y=-15,
                z=-190.5,
                rx=90,
            )
        ),
    )
    door = s3d.group(
        "diffuser_door",
        dark(
            s3d.at(s3d.extrude("door_frame", s3d.circle(400) - s3d.circle(360), 9), x=-204, z=-9.5)
        ),
        s3d.material(
            s3d.at(s3d.extrude("diffuser_panel", s3d.circle(364), 5, both=True), x=-204, z=-5),
            "glass",
            color="#e6e6e6",
            opacity=0.8,
        ),
        dark(s3d.at(s3d.extrude("latch_tab", s3d.rect(10, 20), 9, both=True), x=-408, z=-5)),
        dark(s3d.at(s3d.extrude("hinge_knuckle_door", s3d.circle(10), 20, both=True), rx=90)),
    )
    hinge_frame = s3d.local(base, 204, 0, -190.5)
    door = s3d.at(door, on=hinge_frame)
    s3d.joint("door_hinge", door, hinge_frame, kind="revolute", axis="-Y", range=(0, 89.954))
    return s3d.assembly("ceiling_light", base, door)
