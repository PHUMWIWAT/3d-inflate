# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Detail Scroll" by AntonioD, https://sketchfab.com/3d-models/2ea9dac5040e46f0841ee407296282b6, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-2ea9dac5040e46f0841ee407296282b6   sand3d 1.5.0
# Family: stationery   source: objaverse   joints: 0   f-score: 1.0
# Entry function: trough_panel()

import sand3d as s3d


def trough_panel():
    sheet = s3d.at(bowed_sheet(), x=5.8, y=0, z=-0.5)
    low = s3d.at(low_rolled_rim(), x=4, y=-234.5, z=-0.5)
    tall = s3d.at(tall_rolled_rim(), x=8, y=235, z=29.2)
    return s3d.assembly('trough_panel', sheet, low, tall)


def bowed_sheet(w=415, t=2.4):
    path = s3d.spline([(-234,35), (-181,18), (-164,13), (-120,9), (0,0.5), (150,1), (167,3), (193,11), (234,25)])
    sheet = s3d.extrude('sheet', s3d.stroke(path, t=t), h=w, on=s3d.Frame(origin=(-w/2,0,0), normal=(1,0,0), up=(0,0,1)))
    s3d.material(sheet, 'aluminium', color='#929594', roughness=0.65)
    return s3d.group('bowed_sheet', sheet)


def low_rolled_rim(w=415, d=34.6, h=35, t=2.2):
    profile = s3d.poly([(-d/2,27),(-d/2+2,21),(-10,6),(0,0),(12,3),(14,17),(6,26),(0,h)])
    rim = s3d.extrude('low_curl', profile, h=w)
    rim = s3d.shell(rim, t=t, open='top bottom')
    rim = s3d.at(rim, on=s3d.Frame(origin=(-w/2,0,0), normal=(1,0,0), up=(0,0,1)))
    s3d.material(rim, 'aluminium', color='#929594', roughness=0.65)
    return s3d.group('low_rolled_rim', rim)


def tall_rolled_rim(w=415, d=33.4, h=36.7, t=2.2):
    profile = s3d.poly([(-15,3),(-13,23),(-1,h),(7,h),(11,34),(15,15),(12,11),(3,0)])
    rim = s3d.extrude('tall_curl', profile, h=w)
    rim = s3d.shell(rim, t=t, open='top bottom')
    rim = s3d.at(rim, on=s3d.Frame(origin=(-w/2,0,0), normal=(1,0,0), up=(0,0,1)))
    s3d.material(rim, 'aluminium', color='#929594', roughness=0.65)
    return s3d.group('tall_rolled_rim', rim)
