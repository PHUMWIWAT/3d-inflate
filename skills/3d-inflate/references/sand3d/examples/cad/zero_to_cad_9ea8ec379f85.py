# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: Zero-To-CAD (ADSKAILab/Zero-To-CAD-1m), sample 4dcb992e-7736-3702-0b8e-9ea8ec379f85, Apache-2.0; modified: rewritten as a sand3d program
# Original licence: Apache-2.0
# Asset id: zero-to-cad-4dcb992e-7736-3702-0b8e-9ea8ec379f85   sand3d 1.5.0
# Family: 101   source: zero-to-cad   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d
LEG_LENGTH = 50.0
LEG_THICKNESS = 4.0
BRACE_WIDTH = 30.0
CLEARANCE_HOLE_DIAMETER = 6.0
CHAMFER_SIZE = 1.0
RIB_HEIGHT = 5.0
RIB_WIDTH = 6.0
RIB_LENGTH = LEG_LENGTH - 2 * LEG_THICKNESS
brace = s3d.extrude("Brace", s3d.poly([(-25, -23.75), (25, -23.75), (25, -19.75), (-21, -19.75), (-21, 26.25), (-25, 26.25)], chamfer=CHAMFER_SIZE), BRACE_WIDTH)
s3d.hole(brace, CLEARANCE_HOLE_DIAMETER, on=(-23, -21.75))
rib = s3d.box("Rib", RIB_LENGTH, RIB_HEIGHT, RIB_WIDTH)
rib = s3d.at(rib, x=0, y=-23.75, z=BRACE_WIDTH / 2 - RIB_WIDTH / 2)
s3d.join(brace, rib)
