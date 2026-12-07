# Source: Sand3D CAD dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-cad
# Original object: CADFS (VladPyatov/CADFS), sample 00197217, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: cadfs-00197217   sand3d 1.5.0
# Family: 102   source: cadfs   joints: 0   f-score: 1.0
# Entry function: none, the program builds the object as it runs

import sand3d as s3d

BASE_X = 1488
BASE_Y = 2288
BASE_DEPTH = 18
FOOT_WIDTH = 100
FOOT_DEPTH = 100
FOOT_HEIGHT = 80
RAIL_WIDTH = 100
RAIL_LENGTH = 2300
RAIL_HEIGHT = 18

plate = s3d.box("MainPlate", BASE_X, BASE_Y, BASE_DEPTH)
feet = s3d.at(s3d.box("Support", FOOT_WIDTH, FOOT_DEPTH, FOOT_HEIGHT), on=s3d.grid(3, 5, 700, 550).move(z=-FOOT_HEIGHT))
rails = s3d.at(s3d.box("UndersideRail", RAIL_WIDTH, RAIL_LENGTH, RAIL_HEIGHT), on=s3d.grid(3, 1, 700).move(z=-(FOOT_HEIGHT + RAIL_HEIGHT)))
s3d.join(plate, feet, rails)
