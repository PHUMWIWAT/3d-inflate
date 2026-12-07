# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-2db278a8e6e2e926b13f   sand3d 1.7.0
# Domain / family / style: herbaceous-flowers / bell-and-trumpet-flowers / low-poly
# Triangles: 1010   semantic score: 1.0
# Entry function: solitary_snakes_head_fritillary()
# Prompt: Snake's-head fritillary. I'd like one low-poly flower in flat, angular form, rooted in a little patch of bare ground.

import sand3d as s3d
import numpy as np


def solitary_snakes_head_fritillary(seed=0):
    soil = bare_soil_patch(seed=seed + 1)
    stem = s3d.at(stem_and_hook(seed=seed + 2), x=-27, z=14)
    flower = s3d.at(checkered_bell_petals(seed=seed + 3), on=stem.bloom_attach)
    leaves = lance_shaped_leaves(stem.leaf_sites, seed=seed + 4)
    return s3d.assembly('solitary_snakes_head_fritillary', soil, stem, flower, leaves)


def bare_soil_patch(seed, radius=75, height=17, count=11):
    s3d.facets(6, smooth=False)
    rim = s3d.ring(count, radius).jitter(x=8, y=7, seed=seed)
    heights = s3d.vary(height * 0.42, 3, count, seed=seed + 1)
    points = [(f.origin.x, f.origin.y, 0) for f in rim]
    points += [(f.origin.x, f.origin.y, h) for f, h in zip(rim, heights)]
    crown = s3d.ring(5, radius * 0.5).jitter(x=9, y=6, z=3, seed=seed + 2).move(z=height * 0.8)
    points += [tuple(f.origin) for f in crown]
    points += [(0, 0, height)]
    soil = s3d.hull('bare_angular_earth', points)
    soil = s3d.scale(soil, (1.12, 0.94, 1))
    def earth_colour(x, y, z):
        v = s3d.noise(x / 23, y / 23, z / 14, seed=seed + 3)
        return np.stack((0.29 + 0.075*v, 0.175 + 0.05*v, 0.105 + 0.033*v), axis=-1)
    s3d.material(soil, 'soil', color=earth_colour, roughness=1)
    return soil


def stem_and_hook(seed, height=346, hook_reach=64, diameter=3.5):
    s3d.facets(6, smooth=False)
    path = s3d.spline([(0,0,0), (2,0,95), (5,2,215), (7,1,295), (14,0,332), (31,-1,height), (51,0,342), (62,0,326), (hook_reach,0,314)])
    stem = s3d.wire('slender_six_sided_hooked_stem', path, d=[(0,diameter), (0.72,diameter*0.78), (1,diameter*0.62)])
    s3d.material(stem, 'leaf', color='#47743b', roughness=0.86)
    tip = s3d.along(path, count=2)[-1]
    sites = s3d.along(path, count=4, span=(0.18,0.71))
    sites = sites.jitter(rz=5, seed=seed)
    return s3d.assembly('stem_and_hook', stem, bloom_attach=tip, leaf_sites=sites)


def checkered_bell_petals(seed, count=6):
    s3d.facets(6, smooth=False)
    frames = s3d.Frames([s3d.Frame().turn(rz=i*360/count) for i in range(count)])
    frames = frames.jitter(rx=1.4, ry=1.4, rz=1.8, seed=seed)
    lengths = s3d.vary(76, 2.2, count, seed=seed + 1)
    petals = [s3d.at(checkered_tepal(seed=seed + 20 + i, length=length), on=frame) for i, (frame, length) in enumerate(zip(frames, lengths))]
    collar = flower_collar()
    return s3d.group('checkered_nodding_bell', petals, collar)


def checkered_tepal(seed, length=76, width=35, thickness=0.85):
    s3d.facets(6, smooth=False)
    levels = np.array([0, 8, 17, 26, 35, 44, 53, 62, 70, 76], dtype=float) / 76 * length
    breadth = np.array([6, 16, 26, 33, 35, 35, 33, 29, 20, 0], dtype=float) / 35 * width
    radii = [2, 10, 20, 27, 30, 31, 30, 29, 31, 34]
    sections = [s3d.station(z=float(z), w=float(w), d=thickness if w else 0, y=r) for z, w, r in zip(levels, breadth, radii)]
    petal = s3d.loft('angular_checkered_tepal', *sections, tip='sharp')
    def checker_colour(x, y, z):
        w = np.maximum(np.interp(z, levels, breadth), 1)
        column = np.clip(np.floor((x / w + 0.5) * 3), 0, 2).astype(int)
        row = np.clip(np.searchsorted(levels, z, side='right') - 1, 0, len(levels)-2)
        checker = ((column + row) % 2) == 0
        plum = np.array([0.39, 0.105, 0.265])
        pink = np.array([0.79, 0.48, 0.63])
        variation = 1 + 0.035 * s3d.noise(x / 11, y / 13, z / 15, seed=seed)
        return np.where(checker[:,None], plum, pink) * variation[:,None]
    s3d.material(petal, 'leaf', color=checker_colour, roughness=0.95)
    return petal


def flower_collar(diameter=6, height=4):
    collar = s3d.cone('green_bloom_attachment', d=diameter*0.65, h=height, d2=diameter)
    s3d.material(collar, 'leaf', color='#5b7943', roughness=0.9)
    return collar


def lance_shaped_leaves(sites, seed, leaf_length=85):
    sizes = s3d.vary(leaf_length, 12, len(sites), seed=seed)
    leaves = [s3d.at(lance_leaf(length=length, seed=seed+10+i), on=frame.turn(rz=180+i*137.508).turn(ry=57)) for i, (frame, length) in enumerate(zip(sites, sizes))]
    return s3d.group('sparse_attached_lance_leaves', leaves)


def lance_leaf(seed, length=85, width=9.5, thickness=0.6, arch=10):
    s3d.facets(6, smooth=False)
    blade = s3d.loft('folded_pointed_leaf',
        s3d.station(0, 1, thickness),
        s3d.station(length*0.23, width*0.82, thickness, y=arch*0.4),
        s3d.station(length*0.50, width, thickness, y=arch),
        s3d.station(length*0.78, width*0.56, thickness*0.65, y=arch*1.1),
        s3d.station(length, 0, 0, y=arch*0.65), tip='sharp')
    def leaf_colour(x,y,z):
        v = s3d.noise(x/8, y/8, z/22, seed=seed)
        return np.stack((0.25 + v*0.025, 0.43 + v*0.04, 0.20 + v*0.02), axis=-1)
    s3d.material(blade, 'leaf', color=leaf_colour, roughness=0.9)
    return blade
