# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: CADFS (VladPyatov/CADFS), sample 00307932, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: cadfs-00307932   sand3d 1.5.0
# Family: 103   source: cadfs   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d

BOTTOM_RADIUS = 27.4
FIRST_OUTER_RADIUS = 33.0
FIRST_HEIGHT = 6.48
SECOND_RADIUS = 26.53
SECOND_HEIGHT = 12.07
THIRD_RADIUS = 32.19
THIRD_HEIGHT = 18.63
FOURTH_RADIUS = 24.7
FOURTH_HEIGHT = 25.1
FIFTH_RADIUS = 34.12
FIFTH_HEIGHT = 36.01
TOP_RADIUS = 25.42
TOP_HEIGHT = 43.53

s3d.revolve("RevolvedProfile", [(0, 0), (BOTTOM_RADIUS, 0), (FIRST_OUTER_RADIUS, FIRST_HEIGHT), (SECOND_RADIUS, SECOND_HEIGHT), (THIRD_RADIUS, THIRD_HEIGHT), (FOURTH_RADIUS, FOURTH_HEIGHT), (FIFTH_RADIUS, FIFTH_HEIGHT), (TOP_RADIUS, TOP_HEIGHT), (0, TOP_HEIGHT)])
