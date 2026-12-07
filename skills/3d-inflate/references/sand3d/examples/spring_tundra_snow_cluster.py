# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-236e133a5a7b88e071b9   sand3d 1.7.0
# Domain / family / style: crafted-natural / snow-and-ice-builds / low-poly
# Triangles: 620   semantic score: 1.0
# Entry function: spring_tundra_snow_cluster()
# Prompt: Snow stage, please, as a small spring tundra cluster in varied sizes and orientations, with flat angular forms in a low-poly style. Could the different orientations be easy to distinguish?

import sand3d as s3d
import numpy as np

def spring_tundra_snow_cluster(seed=0):
    sites = cluster_sites(seed=seed + 1)
    sizes = s3d.vary(1, 0.14, 4, seed=seed + 2)
    tall = s3d.at(snow_formation_tall(seed=seed + 10), on=sites[0], scale=sizes[0])
    leaning = s3d.at(snow_formation_leaning(seed=seed + 20), on=sites[1], scale=sizes[1])
    low = s3d.at(snow_formation_low(seed=seed + 30), on=sites[2], scale=sizes[2])
    front = s3d.at(snow_formation_front(seed=seed + 40), on=sites[3], scale=sizes[3])
    return s3d.assembly('spring_tundra_snow_cluster', tall, leaning, low, front)

def cluster_sites(seed=0, spacing_x=3000, spacing_y=2350, stagger=900, jitter=120):
    offsets = s3d.scatter(4, (jitter * 2, jitter * 2, 1), seed=seed)
    layout = [(-spacing_x / 2, spacing_y / 2, 28), (spacing_x / 2, spacing_y / 2, -48), (-spacing_x / 2, -spacing_y / 2, 94), (spacing_x / 2 - stagger, -spacing_y / 2, 172)]
    frames = s3d.Frames([s3d.Frame((x + f.origin.x, y + f.origin.y, 0)).turn(rz=a) for (x, y, a), f in zip(layout, offsets)])
    return frames.jitter(x=jitter / 2, y=jitter / 2, rz=12, seed=seed + 1)

def snow_formation_tall(seed=0):
    return snow_wedge('tall_snow', w=2600, d=2000, h=2600, lean=0.22, crest_rise=0.69, seed=seed)

def snow_wedge(name, w, d, h, lean, crest_rise, seed=0, ice=False, apron=0.12, inset=0.82):
    outline = [(-0.5, -0.3), (-0.16, -0.5), (0.35, -0.45), (0.5, -0.05), (0.36, 0.4), (-0.12, 0.5), (-0.48, 0.19)]
    spread = s3d.vary(1, 0.08, len(outline), seed=seed + 1)
    rim_heights = s3d.vary(apron * h, apron * h / 2, len(outline), seed=seed + 2)
    ring = [(x * w * r, y * d * r) for (x, y), r in zip(outline, spread)]
    with s3d.facets(6, smooth=False):
        foot_points = [(x, y, 0) for x, y in ring]
        foot_points += [(x * inset, y * inset, z) for (x, y), z in zip(ring, rim_heights)]
        foot = s3d.hull(name + '_integrated_foot', foot_points)
        upper_points = [(x * inset, y * inset, apron * h / 2) for x, y in ring]
        upper_points += [(-0.34 * w, -0.09 * d, 0.4 * h), (0.35 * w, 0.02 * d, 0.59 * h), (-0.25 * w, lean * d, crest_rise * h), (0.24 * w, lean * d, h)]
        mass = s3d.hull(name + '_sloping_crest', upper_points)
        snow = s3d.join(foot, mass)
        snow = melt_edges(snow, w, d, h)
        pieces = []
        if ice:
            tool = s3d.at(s3d.box(name + '_ice_window', 0.4 * w, 0.4 * d, 0.32 * h), x=0.1 * w, y=-0.31 * d, z=0.15 * h, rz=-12)
            patch = s3d.intersect(s3d.copy(snow), s3d.copy(tool))
            snow = s3d.cut(snow, tool)
            s3d.material(patch, 'glass', color='#a1d2d2', roughness=0.34, transmission=0.38, ior=1.31, absorb='#8ebfc7', absorb_distance=900)
            pieces.append(patch)
        s3d.material(snow, 'rock', color=snow_palette(h, seed + 3), roughness=0.98, transmission=0, opacity=1)
        return s3d.group(name, snow, *pieces)

def melt_edges(snow, w, d, h, depth=0.16):
    notch = s3d.at(s3d.cone('broad_melt_notch', d=0.22 * w, d2=0.35 * w, h=depth * h), x=-0.18 * w, y=-0.46 * d, z=-0.01 * h, rz=18)
    side = s3d.at(s3d.cone('receding_side_edge', d=0.17 * d, d2=0.27 * d, h=depth * h / 2), x=0.43 * w, y=0.14 * d, z=-0.01 * h, rz=28)
    return s3d.cut(snow, notch, side)

def snow_palette(h, seed):

    def tint(x, y, z):
        patch = s3d.noise(x / 850, y / 850, z / 850, seed=seed)
        blue = (z < h * 0.18) | (patch < -0.23)
        return np.where(blue[:, None], np.array([0.53, 0.66, 0.73]), np.array([0.79, 0.8, 0.75]))
    return tint

def snow_formation_leaning(seed=0):
    return snow_wedge('leaning_snow', w=2300, d=1800, h=2100, lean=-0.27, crest_rise=0.55, ice=True, seed=seed)

def snow_formation_low(seed=0):
    return snow_wedge('low_snow', w=1900, d=1700, h=1400, lean=0.18, crest_rise=0.78, seed=seed)

def snow_formation_front(seed=0):
    return snow_wedge('front_snow', w=2000, d=1500, h=1150, lean=-0.18, crest_rise=0.48, ice=True, seed=seed)
