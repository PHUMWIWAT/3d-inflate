# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: CADFS (VladPyatov/CADFS), sample 00520619, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: cadfs-00520619   sand3d 1.5.0
# Family: 0   source: cadfs   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d

THICKNESS = 25.4
HOLE_RADIUS = 6.35
HOLE_DIAMETER = 2 * HOLE_RADIUS
OUTER_X0 = -29.54
OUTER_Y0 = -2.31
OUTER_X1 = -11.32
OUTER_Y1 = 27.38
OUTER_X2 = 22.54
OUTER_Y2 = 19.23
OUTER_X3 = 25.25
OUTER_Y3 = -15.49
OUTER_X4 = -6.93
OUTER_Y4 = -28.8

block = s3d.extrude("PentagonalBlock", s3d.poly([
    (OUTER_X0, OUTER_Y0),
    (OUTER_X1, OUTER_Y1),
    (OUTER_X2, OUTER_Y2),
    (OUTER_X3, OUTER_Y3),
    (OUTER_X4, OUTER_Y4),
]), THICKNESS)
s3d.hole(block, HOLE_DIAMETER, on=(0, 0))
