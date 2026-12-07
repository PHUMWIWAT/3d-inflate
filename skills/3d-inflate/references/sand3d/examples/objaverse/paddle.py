# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Tabla Picar Low" by EmpDevTeam, https://sketchfab.com/3d-models/ef1cd3f57b9a4480bf6952647ab7df78, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-ef1cd3f57b9a4480bf6952647ab7df78   sand3d 1.5.0
# Family: cookware   source: objaverse   joints: 0   f-score: 1.0
# Entry function: paddle()

import sand3d as s3d


def paddle():
    board = s3d.at(paddle_board(), y=64.18, z=-10.654)
    return s3d.assembly("paddle", board)


def paddle_board(w=145, h=18.94, lower=2.368, center=64.18, end=239.18, heel=-110.82, corner_y=-104, shoulder_y=104, shoulder_end=128, neck_y=134, neck_mid=158, waist_y=184, grip_y=226, corner_x=48, neck_x=13, mid_x=10, waist_x=9, grip_x=17, inset=5, zero=0):
    outline = s3d.poly([(zero,end-center),(-grip_x,grip_y-center),(-waist_x,waist_y-center),(-mid_x,neck_mid-center),(-neck_x,neck_y-center),(-corner_x,shoulder_end-center),(-w/2,shoulder_y-center),(-w/2,corner_y-center),(-corner_x,heel-center),(corner_x,heel-center),(w/2,corner_y-center),(w/2,shoulder_y-center),(corner_x,shoulder_end-center),(neck_x,neck_y-center),(mid_x,neck_mid-center),(waist_x,waist_y-center),(grip_x,grip_y-center)])
    slab = s3d.at(s3d.extrude("slab", outline, h=h-lower), z=lower)
    under_outline = s3d.poly([(-neck_x,shoulder_end-center),(-corner_x+inset/2,shoulder_end-inset-center),(-w/2+inset,shoulder_y-inset/2-center),(-w/2+inset,corner_y+inset-center),(-corner_x,heel+inset-center),(corner_x,heel+inset-center),(w/2-inset,corner_y+inset-center),(w/2-inset,shoulder_y-inset/2-center),(corner_x-inset/2,shoulder_end-inset-center),(neck_x,shoulder_end-center)])
    underside = s3d.extrude("underside", under_outline, h=lower*2)
    slab = s3d.join(slab, underside)
    s3d.material(slab, "wood" if False else "oak", color="#875c33")
    return s3d.group("paddle_board", slab)
