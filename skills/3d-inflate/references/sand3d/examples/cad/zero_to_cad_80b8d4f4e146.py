# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: Zero-To-CAD (ADSKAILab/Zero-To-CAD-1m), sample 3dcd461d-ed57-0664-c05f-80b8d4f4e146, Apache-2.0; modified: rewritten as a sand3d program
# Original licence: Apache-2.0
# Asset id: zero-to-cad-3dcd461d-ed57-0664-c05f-80b8d4f4e146   sand3d 1.5.0
# Family: 105   source: zero-to-cad   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d

PLATE_WIDTH = 80.0
PLATE_HEIGHT = 60.0
PLATE_THICKNESS = 8.0
FIN_WIDTH = 6.0
FIN_THICKNESS = 4.0
FIN_SPACING = 15.0
FIN_COUNT = 5
HOLE_DIAMETER = 4.0
LATTICE_ROWS = 5
LATTICE_COLS = 6
LATTICE_SPACING = 12.0
CHAMFER_DIST = 1.0
MARGIN = 10.0

plate = s3d.extrude("plate", s3d.poly([(-39, -30), (39, -30), (40, -29), (40, 29), (39, 30), (-39, 30), (-40, 29), (-40, -29)]), PLATE_THICKNESS)
s3d.hole(plate, HOLE_DIAMETER, on=s3d.grid(4, 3, LATTICE_SPACING, LATTICE_SPACING).move(y=4))
