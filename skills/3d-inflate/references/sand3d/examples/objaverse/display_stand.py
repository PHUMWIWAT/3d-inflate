# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Electronic Kiosk" by rokey.kachhua, https://sketchfab.com/3d-models/d9e4a076aeea4634b162946e27ab367b, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-d9e4a076aeea4634b162946e27ab367b   sand3d 1.5.0
# Family: electronics   source: objaverse   joints: 0   f-score: 1.0
# Entry function: display_stand()

import sand3d as s3d
import math

def display_stand():
    base = s3d.at(foot(), y=-38, z=-15)
    support = s3d.at(bent_support(), x=0, y=0, z=-1)
    return s3d.assembly("display_stand", base, support)

def foot(w=442, d=375, h=15, top_w=300, r=20):
    outline = s3d.poly([(-w/2,-d/2),(w/2,-d/2),(top_w/2,d/2),(-top_w/2,d/2)], fillet=r)
    solid = s3d.extrude("foot", outline, h=h)
    s3d.material(solid, "painted_metal", color="#a3a3a3")
    return s3d.group("foot_group", solid)

def bent_support(w=225, h=1198, front=80, knee=-288, inner=-66, knee_z=601, upper_y=-37, upper_z=1116, hole_r=24):
    outline = s3d.poly([(-2,0),(front,0),(inner,knee_z),(front,h),(upper_y,upper_z),(knee,knee_z)])
    solid = s3d.extrude("support", outline, h=w, both=True)
    opening = s3d.poly([(-8,995),(-111,knee_z),(-8,208),(-75,230),(-242,knee_z),(-75,978)], fillet=hole_r)
    tool = s3d.extrude("opening", opening, h=w*2, both=True)
    solid = s3d.cut(solid, tool)
    solid = s3d.at(solid, rx=90, rz=90)
    s3d.material(solid, "painted_metal", color="#a3a3a3")
    panel = s3d.at(tilted_panel(), y=-0.8436, z=892)
    return s3d.group("bent_support_group", solid, panel)

def tilted_panel(w=1500, d=975, t=19, angle=32):
    solid = s3d.extrude("panel", s3d.rect(w=w, d=d), h=t, both=True)
    solid = s3d.at(solid, rx=angle, z=(d*math.sin(math.radians(angle))+t*math.cos(math.radians(angle)))/2)
    s3d.material(solid, "painted_metal", color="#a3a3a3")
    return s3d.group("tilted_panel_group", solid)
