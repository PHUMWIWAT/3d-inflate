# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-6958399b91a4a4b152cf   sand3d 1.7.0
# Domain / family / style: aquatic-wetland-plants / submerged-plants / low-poly
# Triangles: 2596   semantic score: 1.0
# Entry function: fantasy_swamp_broad_leaved_pondweed()
# Prompt: broad-leaved pondweed, a bounded arrangement on a generous patch of bare ground in a fantasy swamp. Its forms are flat and angular. Keep it low-poly.

import sand3d as s3d
import numpy as np
import random

def fantasy_swamp_broad_leaved_pondweed(seed=0):
    s3d.facets(4, smooth=False)
    ground = bare_earth_patch(seed=seed + 1)
    water = shallow_pool(seed=seed + 2)
    plants = jointed_stem_cluster(seed=seed + 3)
    rocks = sparse_angular_stones(seed=seed + 4)
    return s3d.assembly('fantasy_swamp_broad_leaved_pondweed', ground, water, plants, rocks)

def bare_earth_patch(seed=1, width=1200, depth=1000, rim=82, bottom=8, basin=27):
    rng = random.Random(seed)
    outer = s3d.ring(14, 1, start=6)
    inner = s3d.ring(14, 1, start=6)
    edge = [(f.origin.x * width / 2 * rng.uniform(0.88, 1), f.origin.y * depth / 2 * rng.uniform(0.88, 1), rim + rng.uniform(-9, 9)) for f in outer]
    lip = [(f.origin.x * width * 0.325, f.origin.y * depth * 0.31, rim + rng.uniform(-12, 2)) for f in inner]
    floor = [(p[0] * 0.79, p[1] * 0.77, basin + rng.uniform(-3, 3)) for p in lip]
    pieces = []
    for i in range(len(edge)):
        j = (i + 1) % len(edge)
        pts = [(edge[i][0], edge[i][1], bottom), (edge[j][0], edge[j][1], bottom), edge[i], edge[j], lip[i], lip[j], floor[i], floor[j]]
        p = s3d.hull('mud_bank', pts)
        shade = ['#3b2e2c', '#45312f', '#4b3631', '#362b2e'][rng.randrange(4)]
        s3d.material(p, 'soil', color=shade, roughness=0.94)
        pieces.append(p)
    bed = s3d.hull('depression_floor', [(p[0], p[1], bottom) for p in floor] + floor)
    s3d.material(bed, 'soil', color='#29252e', roughness=0.88)
    return s3d.group('bare_earth_patch', bed, *pieces)

def shallow_pool(seed=2, width=710, depth=560, level=61, floor=26, count=14):
    rng = random.Random(seed)
    sites = s3d.ring(count, 1, start=6)
    outline = [(f.origin.x * width / 2 * rng.uniform(0.93, 1), f.origin.y * depth / 2 * rng.uniform(0.94, 1)) for f in sites]
    water = s3d.extrude('still_violet_pool', s3d.poly(outline), level - floor)
    s3d.material(water, 'water', color='#35263f', roughness=0.26, transmission=0.12, metallic=0.08)
    return s3d.group('shallow_pool', s3d.at(water, z=floor))

def jointed_stem_cluster(seed=3, floor=27, level=61):
    rng = random.Random(seed)
    bases = [(-108, 20), (36, 78), (128, -44), (-26, -92), (-45, 135)]
    heights = [320, 355, 276, 237, 216]
    plants = []
    for i, ((x, y), h) in enumerate(zip(bases, heights)):
        lean = (rng.uniform(-34, 34), rng.uniform(-25, 25))
        nodes = [(0, 0, 0), (lean[0] * 0.2, lean[1] * 0.2, h * 0.35), (lean[0] * 0.6, lean[1] * 0.6, h * 0.59), (lean[0], lean[1], h)]
        stem = s3d.wire('jointed_amber_stem', nodes, d=5.8)
        s3d.material(stem, 'bark', color='#a38851', roughness=0.85)
        joints = []
        for pt in nodes[1:-1]:
            joint = s3d.at(s3d.sphere('stem_node', 8), x=pt[0], y=pt[1], z=pt[2] - 4)
            s3d.material(joint, 'bark', color='#c0a069', roughness=0.86)
            joints.append(joint)
        foliage = []
        angles = [i * 71 + 16, i * 71 + 167]
        for k, (nd, ang) in enumerate(zip(nodes[2:], angles)):
            length = 170 + rng.uniform(-15, 25)
            tilt = rng.uniform(-13, 13)
            foliage.append(s3d.at(branching_petioles(seed=seed + 30 + i * 5 + k, length=length, rise=18 if k else -12, leaf_kind='broad', tilt=tilt), on=s3d.Frame(nd).turn(rz=ang)))
        lower = nodes[1]
        foliage.append(s3d.at(branching_petioles(seed=seed + 100 + i, length=180, rise=6, leaf_kind='lance', tilt=24, petiole_length=58), on=s3d.Frame(lower).turn(rz=angles[0] + 100)))
        foliage.append(s3d.at(branching_petioles(seed=seed + 150 + i, length=142, rise=0, leaf_kind='lance', tilt=28, petiole_length=38), on=s3d.Frame(lower).turn(rz=angles[0] - 65)))
        plant = s3d.group('rooted_pondweed', stem, *joints, *foliage)
        plants.append(s3d.at(plant, x=x, y=y, z=floor))
    floats = [(-120, -48, 215), (88, 20, 20), (2, 95, 110), (80, -105, -50)]
    for i, (x, y, ang) in enumerate(floats):
        leaf = branching_petioles(seed=seed + 200 + i, length=173, rise=level - floor, leaf_kind='broad', tilt=0, petiole_length=35)
        plants.append(s3d.at(leaf, x=x, y=y, z=floor, rz=ang))
    return s3d.group('jointed_stem_cluster', *plants)

def branching_petioles(seed=30, length=180, rise=10, leaf_kind='broad', tilt=0, petiole_length=48):
    attach = (0, petiole_length, rise)
    pet = s3d.wire('leaf_petiole', [(0, 0, 0), (0, petiole_length * 0.55, rise * 0.62), attach], d=3.4)
    s3d.material(pet, 'bark', color='#ab935c', roughness=0.86)
    blade = broad_oval_leaf_blades(seed=seed + 1, length=length) if leaf_kind == 'broad' else lower_lance_leaf_blades(seed=seed + 1, length=length)
    blade = s3d.at(blade, on=s3d.Frame(attach).turn(rx=tilt))
    return s3d.group('branching_petioles', pet, blade)

def broad_oval_leaf_blades(seed=31, length=180, width=112, thickness=2, fold=5):
    rng = random.Random(seed)
    outline = [(0, 0), (-width * 0.27, -length * 0.035), (-width * 0.46, length * 0.1), (-width * 0.52, length * 0.35), (-width * 0.43, length * 0.66), (-width * 0.28, length * 0.88), (-width * 0.13, length * 0.98), (width * 0.12, length), (width * 0.29, length * 0.91), (width * 0.46, length * 0.7), (width * 0.51, length * 0.38), (width * 0.43, length * 0.12), (width * 0.25, -length * 0.025)]
    ridge = (0, length * 0.48, fold)
    sections = []
    shades = ['#28735f', '#34816b', '#3c8a70', '#2c7864']
    for i, p in enumerate(outline):
        q = outline[(i + 1) % len(outline)]
        part = s3d.hull('angular_oval_leaf_panel', [(p[0], p[1], 0), (q[0], q[1], 0), ridge, (ridge[0], ridge[1], -thickness)])
        s3d.material(part, 'leaf', color=shades[rng.randrange(len(shades))], roughness=0.9)
        sections.append(part)
    vein = central_leaf_veins(seed=seed + 1, length=length, fold=fold, width=2.8)
    return s3d.group('broad_oval_leaf_blades', *sections, vein)

def central_leaf_veins(seed=33, length=180, fold=5, width=2.8):
    vein = s3d.wire('turquoise_midrib', [(0, 0, 0.8), (0, length * 0.48, fold + 0.8), (0, length, 0.8)], d=width)
    s3d.material(vein, 'leaf', color='#61b7a1', roughness=0.88)
    return vein

def lower_lance_leaf_blades(seed=32, length=126, width=52, fold=3, thickness=1.4):
    rng = random.Random(seed)
    outline = [(0, 0), (-width * 0.43, length * 0.23), (-width * 0.5, length * 0.48), (-width * 0.28, length * 0.76), (0, length), (width * 0.3, length * 0.72), (width * 0.5, length * 0.4), (width * 0.28, length * 0.15)]
    ridge = (0, length * 0.46, fold)
    panels = []
    for i, p in enumerate(outline):
        q = outline[(i + 1) % len(outline)]
        panel = s3d.hull('lance_leaf_panel', [(p[0], p[1], 0), (q[0], q[1], 0), ridge, (0, length * 0.46, -thickness)])
        s3d.material(panel, 'leaf', color=rng.choice(['#306b56', '#377b62', '#40846c']), roughness=0.92)
        panels.append(panel)
    midrib = central_leaf_veins(seed=seed + 1, length=length, fold=fold, width=1.6)
    return s3d.group('lower_lance_leaf_blades', *panels, midrib)

def sparse_angular_stones(seed=4):
    rng = random.Random(seed)
    sites = [(-437, -132, 52, 75), (-346, 262, 67, 62), (377, 205, 69, 85), (438, -190, 62, 55), (-230, -365, 70, 43), (264, 348, 68, 48)]
    stones = []
    for i, (x, y, z, size) in enumerate(sites):
        frames = s3d.ring(5, size / 2, start=i * 17)
        pts = [(f.origin.x, f.origin.y, 0) for f in frames]
        pts += [(f.origin.x * 0.73, f.origin.y * 0.73, size * rng.uniform(0.43, 0.77)) for f in frames]
        stone = s3d.hull('angular_bank_stone', pts)
        s3d.material(stone, 'rock', color=rng.choice(['#5d5365', '#655967', '#4e505a']), roughness=0.96)
        stones.append(s3d.at(stone, x=x, y=y, z=z))
    return s3d.group('sparse_angular_stones', *stones)
