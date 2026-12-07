# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_car_sunroof_cassette_0272065bc46346d79a6c90271dc77b34, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_car_sunroof_cassette_0272065bc46346d79a6c90271dc77b34   sand3d 1.5.0
# Family: car_sunroof_cassette   source: articraft   joints: 1   f-score: 1.0
# Entry function: sunroof_cassette()

import sand3d as s3d


def sunroof_cassette():
    frame = cassette_frame()
    fixed = s3d.at(fixed_glass(), on=s3d.local(frame, 0, 0, 0))
    vent_frame = s3d.local(frame, 0, 0, 0)
    vent = s3d.at(sliding_vent(), on=vent_frame)
    s3d.joint("vent_slide", vent, vent_frame, kind="prismatic", axis="+X", range=(0, 300))
    return s3d.assembly("sunroof_cassette", frame, fixed, vent)


def cassette_frame():
    outer = s3d.extrude("frame_visual", s3d.rect(1000, 800), 60, both=True)
    inner = s3d.extrude("frame_cut", s3d.rect(900, 700), 100, both=True)
    frame = s3d.cut(outer, inner)
    # Cut the recessed rail zone, retaining perimeter rails above and below the slot.
    rails = s3d.extrude("rail_slot", s3d.rect(940, 740), 22, both=True)
    rails = s3d.at(rails, z=-10)
    frame = s3d.cut(frame, rails)
    cross = s3d.at(s3d.extrude("crossbar", s3d.rect(20, 740), 15, both=True), x=140, z=12.5)
    frame = s3d.join(frame, cross)
    return s3d.group("cassette_frame", frame)


def fixed_glass():
    seal_o = s3d.extrude("fixed_seal", s3d.rect(342, 742), 10, both=True)
    seal_i = s3d.extrude("seal_opening", s3d.rect(300, 700), 20, both=True)
    seal = s3d.cut(seal_o, seal_i)
    seal = s3d.at(seal, x=300, z=25)
    pane = s3d.at(s3d.extrude("fixed_glass_pane", s3d.rect(310, 710), 5, both=True), x=300, z=25)
    s3d.material(pane, "glass", color="#a9cbd0", opacity=0.35)
    return s3d.group("fixed_glass", seal, pane)


def sliding_vent():
    outer = s3d.extrude("vent_frame", s3d.rect(600, 742), 22, both=True)
    opening = s3d.extrude("vent_opening", s3d.rect(500, 660), 30, both=True)
    rim = s3d.cut(outer, opening)
    rim = s3d.at(rim, x=-160, z=-10)
    pane = s3d.at(s3d.extrude("vent_glass", s3d.rect(520, 680), 6, both=True), x=-160, z=-10)
    s3d.material(pane, "glass", color="#a9cbd0", opacity=0.35)
    return s3d.group("sliding_vent", rim, pane)
