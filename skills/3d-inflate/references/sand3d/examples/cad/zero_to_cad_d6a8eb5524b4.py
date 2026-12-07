# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: Zero-To-CAD (ADSKAILab/Zero-To-CAD-1m), sample 42b9d21c-5de9-8e9a-9e75-d6a8eb5524b4, Apache-2.0; modified: rewritten as a sand3d program
# Original licence: Apache-2.0
# Asset id: zero-to-cad-42b9d21c-5de9-8e9a-9e75-d6a8eb5524b4   sand3d 1.5.0
# Family: 104   source: zero-to-cad   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d

OUTER_RADIUS = 30.0
HEIGHT = 60.0
LIP_HEIGHT = 8.0
LIP_THICKNESS = 4.0
SHELL_THICKNESS = 3.0
FILLET_RADIUS = 0.8
VENT_WIDTH = 20.0
VENT_HEIGHT = 30.0
VENT_DEPTH = 5.0
HOLE_DIAMETER = 5.0
HOLE_SPACING = 20.0

BODY_HEIGHT = HEIGHT - LIP_HEIGHT
INNER_BODY_RADIUS = OUTER_RADIUS - SHELL_THICKNESS

body = s3d.cylinder("Body", 2 * OUTER_RADIUS, BODY_HEIGHT)
inside = s3d.at(s3d.cylinder("Interior", 2 * INNER_BODY_RADIUS, BODY_HEIGHT - SHELL_THICKNESS), z=SHELL_THICKNESS)
s3d.cut(body, inside)
s3d.fillet(body, FILLET_RADIUS, edges="all")
