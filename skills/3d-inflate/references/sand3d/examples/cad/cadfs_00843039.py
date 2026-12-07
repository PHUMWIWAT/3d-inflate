# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: CADFS (VladPyatov/CADFS), sample 00843039, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: cadfs-00843039   sand3d 1.5.0
# Family: 100   source: cadfs   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d

PLATE_WIDTH = 5.0
PLATE_HEIGHT = 3.0
CORNER_RADIUS = 0.936
PLATE_THICKNESS = 1.0
HOLE_Y = -2.46
HOLE_RADIUS_LEFT = 0.53
HOLE_RADIUS_RIGHT = 0.544
HOLE_X_LEFT = 2.97
HOLE_X_RIGHT = 6.1
TAB_WIDTH = 0.662
TAB_HEIGHT = 3.0
TAB_DEPTH = 1.0
TAB_FILLET = 0.2

plate = s3d.extrude("Plate", s3d.rect(PLATE_WIDTH, PLATE_HEIGHT, r=CORNER_RADIUS), PLATE_THICKNESS)
s3d.hole(plate, 2 * HOLE_RADIUS_LEFT, on=(HOLE_X_LEFT - 4.53, HOLE_Y + 2.46))
s3d.hole(plate, 2 * HOLE_RADIUS_RIGHT, on=(HOLE_X_RIGHT - 4.53, HOLE_Y + 2.46))
tab = s3d.extrude("Tab", s3d.rect(TAB_WIDTH, TAB_HEIGHT), TAB_DEPTH)
s3d.fillet(tab, TAB_FILLET)
s3d.at(tab, z=PLATE_THICKNESS)
