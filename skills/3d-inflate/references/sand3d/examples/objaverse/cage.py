# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "cage" by ReDa.KaSri, https://sketchfab.com/3d-models/f0e121178ea5441c9aeee0b4ba84a400, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-f0e121178ea5441c9aeee0b4ba84a400   sand3d 1.5.0
# Family: animal gear   source: objaverse   joints: 0   f-score: 1.0
# Entry function: cage()

import sand3d as s3d


def cage():
    frame = s3d.at(grid_frame(), z=-750)
    return s3d.assembly("cage", frame)


def grid_frame(w=1500, d=1500, h=1500, bar=40, nx=6, ny=7, nz=7):
    sx = w-bar
    sy = d-bar
    sz = h-bar
    vertical = s3d.extrude("upright", s3d.polygon(n=4, d=bar), h=sz)
    posts = s3d.at(vertical, on=s3d.grid(nx=nx+1, ny=2, px=sx/nx, py=sy), z=bar/2)
    side_posts = s3d.at(s3d.extrude("side_upright", s3d.polygon(n=4, d=bar), h=sz), on=s3d.grid(nx=2, ny=ny-1, px=sx, py=sy/ny), z=bar/2)
    xrail = s3d.extrude("x_rail", s3d.polygon(n=4, d=bar), h=sx)
    xrails = s3d.at(xrail, on=s3d.grid(nx=2, ny=nz+1, px=sy, py=sz/nz, on=s3d.Frame(origin=(-sx/2, 0, h/2), normal=(1, 0, 0), up=(0, 0, 1))))
    roof_x = s3d.extrude("cap_x_rail", s3d.polygon(n=4, d=bar), h=sx)
    caps_x = s3d.at(roof_x, on=s3d.grid(nx=ny-1, ny=2, px=sy/ny, py=sz, on=s3d.Frame(origin=(-sx/2, 0, h/2), normal=(1, 0, 0), up=(0, 0, 1))))
    yrail = s3d.extrude("y_rail", s3d.polygon(n=4, d=bar), h=sy)
    yrails = s3d.at(yrail, on=s3d.grid(nx=2, ny=nz-1, px=sx, py=sz/nz, on=s3d.Frame(origin=(0, -sy/2, h/2), normal=(0, 1, 0), up=(0, 0, 1))))
    roof_y = s3d.extrude("cap_y_rail", s3d.polygon(n=4, d=bar), h=sy)
    caps_y = s3d.at(roof_y, on=s3d.grid(nx=nx+1, ny=2, px=sx/nx, py=sz, on=s3d.Frame(origin=(0, -sy/2, h/2), normal=(0, 1, 0), up=(0, 0, 1))))
    frame = s3d.join(posts[0], posts[1:], side_posts, xrails, caps_x, yrails, caps_y)
    s3d.material(frame, "steel", color="#e6e6e6")
    return s3d.group("grid_frame", frame)
