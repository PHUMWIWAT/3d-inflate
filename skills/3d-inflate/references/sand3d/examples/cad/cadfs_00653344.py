# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: CADFS (VladPyatov/CADFS), sample 00653344, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: cadfs-00653344   sand3d 1.5.0
# Family: 107   source: cadfs   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d

HALF_WIDTH = 7.3
BOTTOM_Y = -9.75
ARC_CENTER_Y = 2.45
ARC_RADIUS = HALF_WIDTH
HOLE_CENTER_Y = 0.25
HOLE_RADIUS = 2.0
OFFSET_DISTANCE = 25.0
EXTRUSION_DEPTH = 24.0

profile = s3d.poly([
    (-HALF_WIDTH, BOTTOM_Y),
    (HALF_WIDTH, BOTTOM_Y),
    (HALF_WIDTH, ARC_CENTER_Y),
    s3d.arc(center=(0, ARC_CENTER_Y), r=ARC_RADIUS, start=0, end=180),
])
body = s3d.extrude("D profile", profile, EXTRUSION_DEPTH)
s3d.hole(body, HOLE_RADIUS * 2, on=(0, HOLE_CENTER_Y))
s3d.at(body, z=OFFSET_DISTANCE)
