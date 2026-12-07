# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: Zero-To-CAD (ADSKAILab/Zero-To-CAD-1m), sample 56491849-a8e0-aa46-c0c6-3a56fcdc581d, Apache-2.0; modified: rewritten as a sand3d program
# Original licence: Apache-2.0
# Asset id: zero-to-cad-56491849-a8e0-aa46-c0c6-3a56fcdc581d   sand3d 1.5.0
# Family: 106   source: zero-to-cad   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d

DUCT_LENGTH = 80.0
DUCT_WIDTH = 40.0
DUCT_HEIGHT = 30.0
WALL_THICKNESS = 1.0
HOLE_DIAMETER = 3.0
HOLE_SPACING = 10.0
NUM_HOLES = 6
CHAMFER_SIZE = 0.5

DUCT = s3d.extrude("duct", s3d.rect(DUCT_LENGTH, DUCT_WIDTH, chamfer=CHAMFER_SIZE), DUCT_HEIGHT)
INTERIOR = s3d.at(s3d.box("interior", DUCT_LENGTH - 2 * WALL_THICKNESS, DUCT_WIDTH - 2 * WALL_THICKNESS, DUCT_HEIGHT - 2 * WALL_THICKNESS), z=WALL_THICKNESS)
s3d.cut(DUCT, INTERIOR)
s3d.hole(DUCT, HOLE_DIAMETER, depth=2 * WALL_THICKNESS, on=s3d.grid(NUM_HOLES, 1, HOLE_SPACING).move(z=DUCT_HEIGHT))
