# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_pickup_tailgate_2b7cbfc2df7943e8a5b36ac57e4c92a8, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_pickup_tailgate_2b7cbfc2df7943e8a5b36ac57e4c92a8   sand3d 1.5.0
# Family: pickup_tailgate   source: articraft   joints: 1   f-score: 1.0
# Entry function: pickup_tailgate()

import sand3d as s3d


def pickup_tailgate():
    bed = bed_frame()
    f = s3d.local(bed, 0, 0, 50)
    tail = s3d.at(tailgate_part(), on=f)
    s3d.joint("tailgate_hinge", tail, f, kind="revolute", axis="+X", range=(0, 90))
    return s3d.assembly("pickup_tailgate", bed, tail)


def bed_frame():
    floor = s3d.transform(s3d.extrude("bed_shell", s3d.rect(1600, 800), 50, both=True), y=400, z=25)
    left = s3d.transform(
        s3d.extrude("left", s3d.rect(50, 900), 600, both=True), x=-825, y=350, z=300
    )
    right = s3d.transform(
        s3d.extrude("right", s3d.rect(50, 900), 600, both=True), x=825, y=350, z=300
    )
    front = s3d.transform(s3d.extrude("front", s3d.rect(1700, 50), 600, both=True), y=775, z=300)
    # CadQuery cylinder(height, radius): its XZ-plane well has a 400 mm diameter and 600 mm axis length.
    well1 = s3d.at(
        s3d.extrude("well1", s3d.circle(400), 600, both=True), x=-800, y=400, z=50, rx=90
    )
    well2 = s3d.at(s3d.extrude("well2", s3d.circle(400), 600, both=True), x=800, y=400, z=50, rx=90)
    bed = s3d.join(floor, left, right, front, well1, well2)
    s3d.hole(
        bed,
        16,
        depth=60,
        on=[s3d.Frame((-825, 0, 50), (1, 0, 0)), s3d.Frame((825, 0, 50), (1, 0, 0))],
    )
    s3d.material(bed, "painted_metal", color="#334c99")
    return s3d.group("bed_frame", bed)


def tailgate_part():
    body = s3d.at(s3d.extrude("tailgate_shell", s3d.rect(1580, 80), 530, both=True), y=-40, z=265)
    tool = s3d.at(s3d.extrude("stamp_tool", s3d.rect(1400, 20), 300, both=True), y=-80, z=265)
    body = s3d.cut(body, tool)
    rib1 = s3d.at(s3d.extrude("rib1", s3d.rect(1400, 10), 50, both=True), y=5, z=150)
    rib2 = s3d.at(s3d.extrude("rib2", s3d.rect(1400, 10), 50, both=True), y=5, z=350)
    pin1 = s3d.at(s3d.extrude("pin1", s3d.circle(30), 20, both=True), x=-800, rx=90)
    pin2 = s3d.at(s3d.extrude("pin2", s3d.circle(30), 20, both=True), x=800, rx=90)
    body = s3d.join(body, rib1, rib2, pin1, pin2)
    s3d.material(body, "painted_metal", color="#334c99")
    cap = s3d.at(s3d.extrude("top_cap", s3d.rect(1590, 90), 20, both=True), y=-45, z=540)
    s3d.material(cap, "plastic", color="#1a1a1a")
    return s3d.group("tailgate", body, cap)
