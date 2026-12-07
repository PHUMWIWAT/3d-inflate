# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: CADFS (VladPyatov/CADFS), sample 00171545, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: cadfs-00171545   sand3d 1.5.0
# Family: 1   source: cadfs   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d

AXIS_OFFSET = 11.47
INNER_RADIUS = 6.6
MAIN_OUTER_RADIUS = 6.95
FLANGE_RADIUS = 8.0
FLANGE_WIDTH = 1.4
OVERALL_WIDTH = 4.5
FLANGE_STEP_WIDTH = 1.05
CHAMFER_WIDTH = 0.2

ring = s3d.revolve("RevolvedChamferedRing", [(INNER_RADIUS, 0), (INNER_RADIUS, OVERALL_WIDTH), (MAIN_OUTER_RADIUS - CHAMFER_WIDTH, OVERALL_WIDTH), (MAIN_OUTER_RADIUS, OVERALL_WIDTH - CHAMFER_WIDTH), (MAIN_OUTER_RADIUS, FLANGE_WIDTH), (FLANGE_RADIUS, FLANGE_WIDTH), (FLANGE_RADIUS, 0)])
s3d.at(ring, x=0, y=0, z=0, rx=0, ry=90)
