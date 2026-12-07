# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "drag spoiler" by max_ar99, https://sketchfab.com/3d-models/d7a8d7d46c74435ea556c33afcecd9da, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-d7a8d7d46c74435ea556c33afcecd9da   sand3d 1.5.0
# Family: vehicle   source: objaverse   joints: 0   f-score: 1.0
# Entry function: platform()

import sand3d as s3d


def platform():
    panel = s3d.at(sheet(), x=-204, y=-752, z=874.5)
    bar = s3d.at(end_bar(), x=520, y=-702, z=770)
    other = s3d.at(opposite_bar(), x=-944, y=-728, z=770)
    return s3d.assembly('platform', panel, bar, other)


def sheet(w=1454, d=487, h=13, skew=25):
    outline = s3d.poly([(-w/2,-d/2-skew/2),(w/2,-d/2+skew/2),(w/2,d/2+skew/2),(-w/2,d/2-skew/2)])
    panel = s3d.extrude('sheet', outline, h=h)
    s3d.material(panel, 'painted_metal', color='#000000')
    return s3d.group('sheet', panel)


def end_bar(w=60, d=608, h=138, t=17):
    web = bar_web(d=d, h=h, t=t)
    web = s3d.at(web, x=w/2-t, rx=90, rz=90)
    lip = bar_return(d=d, w=w)
    lip = s3d.at(lip, x=-w/2, rx=90, rz=90)
    s3d.join(web, lip)
    s3d.material(web, 'painted_metal', color='#000000')
    return s3d.group('end_bar', web)


def bar_web(d, h, t):
    return s3d.extrude('web', s3d.poly([(-d/2,63),(-d/2+26,62),(-d/2+61,30),(-d/2+63,0),(d/2-8,h-16),(d/2,h),(-d/2+43,h-10),(-d/2,96)]), h=t)


def bar_return(d, w, t=4):
    return s3d.extrude('return', s3d.poly([(-d/2,63),(-d/2+26,62),(-d/2+61,30),(-d/2+63,0),(-d/2+63+t,0),(-d/2+61+t,32),(-d/2+26+t,62+t),(-d/2,63+t)]), h=w)


def opposite_bar(w=64, d=608, h=138, t=17):
    web = bar_web(d=d, h=h, t=t)
    web = s3d.at(web, x=-t/2, rx=90, rz=90)
    lip = bar_return(d=d, w=w)
    lip = s3d.at(lip, x=-t/2, rx=90, rz=90)
    s3d.join(web, lip)
    s3d.material(web, 'painted_metal', color='#000000')
    return s3d.group('opposite_bar', web)
