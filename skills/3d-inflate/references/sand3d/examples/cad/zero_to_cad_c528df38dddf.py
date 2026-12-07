# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: Zero-To-CAD (ADSKAILab/Zero-To-CAD-1m), sample 87c95abb-31d4-15d7-a1be-c528df38dddf, Apache-2.0; modified: rewritten as a sand3d program
# Original licence: Apache-2.0
# Asset id: zero-to-cad-87c95abb-31d4-15d7-a1be-c528df38dddf   sand3d 1.5.0
# Family: 108   source: zero-to-cad   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d

PIPE_RADIUS = 10.0
WALL_THICKNESS = 2.0
ELBOW_LENGTH = 30.0
FLANGE_THICKNESS = 5.0
FLANGE_EXTENSION = 8.0
THREAD_DIAMETER = 8.0
THREAD_LENGTH = 15.0
CHAMFER_DIST = 0.5
REVOLVE_ANGLE = 270

PIPE_OUTER_RADIUS = PIPE_RADIUS + WALL_THICKNESS
FLANGE_OUTER_RADIUS = PIPE_OUTER_RADIUS + FLANGE_EXTENSION
elbow = s3d.revolve("Elbow", [(PIPE_RADIUS, 0), (PIPE_OUTER_RADIUS, 0), (PIPE_OUTER_RADIUS, ELBOW_LENGTH), (FLANGE_OUTER_RADIUS, ELBOW_LENGTH), (FLANGE_OUTER_RADIUS, ELBOW_LENGTH + FLANGE_THICKNESS), (PIPE_RADIUS, ELBOW_LENGTH + FLANGE_THICKNESS)], angle=REVOLVE_ANGLE)
s3d.chamfer(elbow, CHAMFER_DIST)
