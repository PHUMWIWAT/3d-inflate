# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Imperial Cruiser Futuristic Trap Fbx" by silvinomc00, https://sketchfab.com/3d-models/a5a701c5ac284c789f138a7475c636f8, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-a5a701c5ac284c789f138a7475c636f8   sand3d 1.5.0
# Family: architectural element   source: objaverse   joints: 0   f-score: 1.0
# Entry function: panel()

import sand3d as s3d


def panel():
    """The whole panel: its base and the parts on it, in the world, in millimetres."""
    inset_panel_placed = s3d.at(inset_panel(), z=0.5)
    corner_pad_front_placed = s3d.at(corner_pad_front(), x=441, y=-441, z=0.3)
    corner_pad_front_image = s3d.transform(s3d.copy(corner_pad_front_placed), mirror="x")
    corner_pad_back_placed = s3d.at(corner_pad_back(), x=441, y=441, z=0.3)
    corner_pad_back_image = s3d.transform(s3d.copy(corner_pad_back_placed), mirror="x")
    return s3d.assembly("panel", inset_panel_placed, corner_pad_front_placed, corner_pad_front_image, corner_pad_back_placed, corner_pad_back_image)


def inset_panel(w=975, d=975, h=30):
    """A broad square panel with straight edges and a shallow inset upper face, lying flat in XY. Narrow raised perimeter bands run along all four edges and step down into the corner pads."""
    return s3d.group("inset_panel_group", s3d.box("inset_panel", w, d, h))


def corner_pad_front(w=118, d=118, h=34.6):
    """A low square pad at the negative-Y corner, projecting slightly beyond both adjoining panel edges. Its top stands slightly above the perimeter bands."""
    return s3d.group("corner_pad_front_group", s3d.box("corner_pad_front", w, d, h))


def corner_pad_back(w=118, d=118, h=34.6):
    """A matching low square pad at the positive-Y corner, aligned with the panel edges and projecting beyond them."""
    return s3d.group("corner_pad_back_group", s3d.box("corner_pad_back", w, d, h))
