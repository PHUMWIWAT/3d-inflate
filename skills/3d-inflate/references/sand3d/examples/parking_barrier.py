# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-1db7c3018677c7865e3a   sand3d 1.7.0
# Domain / family / style: outdoor-props / street-and-park-fixtures / low-poly
# Triangles: 2866   semantic score: 1.0
# Entry function: parking_barrier()
# Prompt: parking barrier — a single low-poly object in flat, angular form, on a little patch covered in rippled sand. Keep it simple.

import sand3d as s3d
import numpy as np


def parking_barrier(seed=0, ground_x=-840, pedestal_x=-1040, embed=10, pivot_dx=60, pivot_clearance=100, arm_depth=70):
    s3d.facets(6, smooth=False)
    sand = s3d.at(rippled_sand_patch(seed=seed + 1), x=ground_x)
    hit = s3d.snap(sand, [(pedestal_x, 0, 200)], direction="-Z")[0]
    base = s3d.at(dark_pedestal_base(seed=seed + 2), on=s3d.Frame(hit.origin).offset(-embed))
    pedestal = s3d.at(yellow_pedestal(seed=seed + 3), on=s3d.bbox(base, "+Z"))
    pivot_site = s3d.bbox(pedestal, "-Y+Z").move(x=pivot_dx, y=-pivot_clearance)
    pivot = s3d.at(pivot_hub(seed=seed + 4), on=pivot_site)
    arm_site = s3d.local(pivot, z=arm_depth, rx=-90)
    arm = s3d.at(striped_horizontal_arm(seed=seed + 5), on=arm_site)
    return s3d.transform(s3d.assembly("parking_barrier", sand, base, pedestal, pivot, arm), mirror="y")


def rippled_sand_patch(seed=0, width=1260, depth=1000, height=44, irregularity=.055, wavelength=145, amplitude=10, sample_step=30):
    outline = s3d.ring(9, width / 2).jitter(x=width * irregularity, y=width * irregularity, seed=seed + 1)
    profile = s3d.poly([(f.origin.x, f.origin.y * depth / width) for f in outline])
    sand = s3d.extrude("irregular_sand_patch", profile, height)
    wave = s3d.waves(wavelength, direction=25, sharpness=.55, spread=12, seed=seed + 2)
    def ripples(x, y, z):
        warped_x = x + wavelength * .16 * np.sin(y / wavelength)
        envelope = .8 + .2 * s3d.noise(x / wavelength, y / wavelength, 0, seed=seed + 3)
        return wave(warped_x, y, z) * envelope
    sand = s3d.displace(sand, amplitude, wavelength, noise=ripples, faces="top", direction="+Z", step=sample_step)
    s3d.material(sand, "sand", color="#bdaa82", roughness=1)
    return sand


def dark_pedestal_base(seed=0, width=420, depth=390, height=70, bevel=8):
    base = s3d.box("dark_mounting_plinth", width, depth, height)
    base = s3d.chamfer(base, bevel)
    s3d.material(base, "painted_metal", color="#303638", roughness=.72)
    return base


def yellow_pedestal(seed=0, width=340, depth=320, height=960, bevel=10, panel_margin=36, panel_height=590, panel_bottom=110, seam=5, lock_d=17):
    cabinet = s3d.box("muted_yellow_cabinet", width, depth, height)
    cabinet = s3d.chamfer(cabinet, bevel)
    s3d.material(cabinet, "painted_metal", color="#ad9046", roughness=.7)
    panel_width = width - 2 * panel_margin
    gasket = s3d.at(s3d.box("service_panel_seam", panel_width, seam, panel_height), y=-depth/2, z=panel_bottom)
    s3d.material(gasket, "rubber", color="#454239")
    panel = s3d.at(s3d.box("yellow_access_panel", panel_width - 2 * seam, seam, panel_height - 2 * seam), y=-depth/2-seam/2, z=panel_bottom+seam)
    s3d.material(panel, "painted_metal", color="#a38743", roughness=.72)
    lock_site = s3d.Frame((panel_width/2-panel_margin, -depth/2-seam, panel_bottom+panel_height-panel_margin), normal=(0,-1,0))
    lock = s3d.at(s3d.cylinder("hex_service_lock", lock_d, seam), on=lock_site)
    s3d.material(lock, "steel", color="#555653", roughness=.65)
    return s3d.group("yellow_pedestal", cabinet, gasket, panel, lock)


def pivot_hub(seed=0, flange_d=166, flange_depth=20, axle_d=78, axle_length=84, cap_d=128, cap_depth=19, bolt_d=31):
    flange = s3d.cylinder("hexagonal_pivot_flange", flange_d, flange_depth)
    s3d.material(flange, "painted_metal", color="#393d3e", roughness=.65)
    shaft = s3d.at(s3d.cylinder("pivot_axle", axle_d, axle_length), z=flange_depth)
    s3d.material(shaft, "steel", color="#666863", roughness=.7)
    cap = s3d.at(s3d.cylinder("visible_six_sided_hub", cap_d, cap_depth), z=flange_depth+axle_length)
    s3d.material(cap, "painted_metal", color="#34393b", roughness=.62)
    bolt = s3d.at(s3d.cylinder("central_hex_bolt", bolt_d, cap_depth/2), z=flange_depth+axle_length+cap_depth)
    s3d.material(bolt, "steel", color="#92958f", roughness=.58)
    return s3d.group("pivot_hub", flange, shaft, cap, bolt)


def striped_horizontal_arm(seed=0, length=2440, depth=90, height=110, tail=60, band_count=5, band_width=175, pitch=435, first_band=300):
    boom = s3d.at(s3d.box("white_rectangular_boom", length, depth, height), x=length/2-tail, z=-height/2)
    sites = s3d.grid(band_count, 1, pitch, 0).move(x=first_band+(band_count-1)*pitch/2)
    cutters = s3d.at(s3d.box("red_band_region", band_width, depth*2, height*2), on=sites, z=-height)
    boom = s3d.cut(boom, cutters)
    s3d.material(boom, "painted_metal", color="#cdd1ce", roughness=.75)
    stripe = s3d.box("bold_red_band", band_width, depth, height)
    s3d.material(stripe, "painted_metal", color="#bc3032", roughness=.6)
    stripes = s3d.at(stripe, on=sites, z=-height/2)
    return s3d.group("striped_horizontal_arm", boom, stripes)
