# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Inspire Bath1780" by aggrzejnikidesign, https://sketchfab.com/3d-models/18d3cbeabad34cfd887f47ddd0461bf6, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-18d3cbeabad34cfd887f47ddd0461bf6   sand3d 1.5.0
# Family: home appliance   source: objaverse   joints: 0   f-score: 1.0
# Entry function: radiator()

import sand3d as s3d


def radiator():
    panel = s3d.at(bar_panel(), x=3, y=-77.04, z=-0.4)
    supports = s3d.at(upright_supports(), x=3.5, y=-77, z=9.6)
    return s3d.assembly("radiator", panel, supports)


def bar_panel(w=50, d=500.6, h=1780, bar_h=30, pitch=50, count=36, lean=-0.76):
    bar = s3d.extrude("rounded_bar", s3d.slot(l=w, d=bar_h), h=d)
    frames = s3d.grid(nx=1, ny=count, py=pitch, on=s3d.Frame(origin=(0, d/2, h/2), normal=(0,-1,0), up=(0,0,1)))
    bars = s3d.at(bar, on=frames)
    bars = s3d.transform(bars, rz=lean)
    s3d.material(bars, "painted_metal", color="#b5b5b5")
    return s3d.group("bar_panel", bars)


def upright_supports(w=30, d=393, h=1760, pipe_d=25, skew=5):
    pipe = s3d.at(s3d.cylinder("header", d=pipe_d, h=h), x=-skew/2, y=-(d-pipe_d)/2)
    other = s3d.at(s3d.copy(pipe), x=skew/2, y=(d-pipe_d)/2)
    s3d.material(pipe, "painted_metal", color="#b5b5b5")
    s3d.material(other, "painted_metal", color="#b5b5b5")
    mounting_standoffs_placed = s3d.at(mounting_standoffs(), x=-45.5, z=42.9)
    return s3d.group("upright_supports", pipe, other, mounting_standoffs_placed)


def mounting_standoffs(w=64.2, d=394, h=1675, stem_d=25):
    stem = s3d.cylinder("mount", d=stem_d, h=w)
    frames = s3d.grid(nx=2, ny=2, px=d-stem_d, py=h-stem_d, on=s3d.Frame(origin=(-w/2,0,h/2), normal=(1,0,0), up=(0,0,1)))
    stems = s3d.at(stem, on=frames)
    s3d.material(stems, "painted_metal", color="#b5b5b5")
    return s3d.group("mounting_standoffs", stems)
