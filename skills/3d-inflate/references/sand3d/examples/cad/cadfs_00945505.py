# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: CADFS (VladPyatov/CADFS), sample 00945505, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: cadfs-00945505   sand3d 1.5.0
# Family: 10   source: cadfs   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d

HALF_WIDTH = 20.0
NOTCH_HALF_WIDTH = 5.0
NOTCH_DEPTH = 5.0
CORNER_RADIUS = 5.0
LENGTH = 300.0

D = HALF_WIDTH - NOTCH_DEPTH
W = NOTCH_HALF_WIDTH
H = HALF_WIDTH
profile = s3d.poly([
    (-H, H), (-W, H), (-W, D), (W, D), (W, H),
    (H, H), (H, W), (D, W), (D, -W), (H, -W),
    (H, -H), (W, -H), (W, -D), (-W, -D), (-W, -H),
    (-H, -H), (-H, -W), (-D, -W), (-D, W), (-H, W),
])
part = s3d.extrude("Part", profile, LENGTH, both=True)
s3d.fillet(part, CORNER_RADIUS, edges="side")
