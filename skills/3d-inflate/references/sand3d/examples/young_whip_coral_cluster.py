# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-82b9580a06051116ce64   sand3d 1.7.0
# Domain / family / style: algae-seaweed-corals / branching-corals / low-poly
# Triangles: 618   semantic score: 1.0
# Entry function: young_whip_coral_cluster()
# Prompt: Whip coral, young, in smooth shapes, arranged in a few irregular sizes and orientations. Low-poly, with flat, angular forms.

import sand3d as s3d
import numpy as np
import random

def young_whip_coral_cluster(seed=0):
    s3d.facets(4, smooth=False)
    base = encrusting_base(seed=seed + 1)
    stalks = coral_growth(base, seed=seed + 2)
    return s3d.assembly('young_whip_coral_cluster', base, stalks)

def encrusting_base(seed=1, width=205, depth=155, height=48, lobes=11):
    rng = random.Random(seed)
    lower = s3d.ring(9, width / 2).jitter(x=6, y=6, seed=seed + 1)
    upper = s3d.ring(9, width * 0.39, start=18).jitter(x=9, y=8, seed=seed + 2)
    points = [(f.origin.x, f.origin.y * depth / width, 0) for f in lower]
    points += [(f.origin.x, f.origin.y * depth / width, height * rng.uniform(0.6, 0.88)) for f in upper]
    points += [(0, 0, height * 0.82)]
    core = s3d.hull('encrusting_crust', points)
    s3d.material(core, 'rock', color=crust_colour, roughness=1)
    sites = s3d.scatter(lobes, (width * 0.76, depth * 0.76, 1), seed=seed + 3)
    knobs = []
    for i, f in enumerate(sites):
        probe = s3d.Frame((f.origin.x, f.origin.y, height * 2))
        hit = s3d.snap(core, [probe], direction='-Z')
        if hit:
            knob = basal_knob(seed=seed + 100 + i)
            knobs.append(s3d.at(knob, on=s3d.Frame(hit[0].origin), z=hit[0].origin.z - height * 0.2))
    return s3d.group('encrusting_base', core, knobs)

def crust_colour(x, y, z):
    variation = 0.5 + 0.5 * s3d.noise(x / 38, y / 38, z / 38, seed=34)
    return np.stack((0.235 + 0.1 * variation, 0.119 + 0.065 * variation, 0.063 + 0.035 * variation), axis=-1)

def basal_knob(seed=100, width=42, depth=33, height=20):
    rng = random.Random(seed)
    lower = s3d.ring(5, width / 2).jitter(x=5, y=4, seed=seed + 1)
    upper = s3d.ring(5, width * 0.3, start=22).jitter(x=4, y=3, seed=seed + 2)
    points = [(f.origin.x, f.origin.y * depth / width, 0) for f in lower]
    points += [(f.origin.x, f.origin.y * depth / width, height * rng.uniform(0.65, 1)) for f in upper]
    knob = s3d.hull('basal_nodule', points)
    s3d.material(knob, 'rock', color=crust_colour, roughness=1)
    return knob

def coral_growth(base, seed=2):
    growth = [(-24, 13, 680, -32, 3, '#bb7a35'), (48, 17, 560, 117, 15, '#c67f53'), (-65, -8, 470, -108, -12, '#cb8f42'), (-24, -46, 400, -9, -72, '#c5774e'), (12, 48, 490, 48, 73, '#c69745'), (49, -34, 300, 35, -7, '#d28b62')]
    stalks = []
    for i, (x, y, length, drift_x, drift_y, colour) in enumerate(growth):
        hits = s3d.snap(base, [s3d.Frame((x, y, 100))], direction='-Z')
        if hits:
            stalk = whip_stalk(seed=seed + 100 + i, length=length, drift_x=drift_x, drift_y=drift_y, colour=colour)
            stalks.append(s3d.at(stalk, on=s3d.Frame(hits[0].origin)))
    return s3d.group('juvenile_whips', stalks)

def whip_stalk(seed=100, length=680, drift_x=-32, drift_y=3, diameter=13, tip_d=0.65, bend=24, colour='#bb7a35'):
    rng = random.Random(seed)
    sway = rng.uniform(-bend, bend)
    base_d = diameter * rng.uniform(0.83, 1.12) * (length / 680) ** 0.28
    levels = (0, 0.08, 0.2, 0.34, 0.49, 0.64, 0.78, 0.9, 1)
    sections = []
    for u in levels:
        w = tip_d + (base_d - tip_d) * (1 - u) ** 0.87
        x = drift_x * (u * u * (3 - 2 * u)) + sway * np.sin(u * np.pi * 2) * u
        y = drift_y * (u * u) + sway * 0.45 * np.sin(u * np.pi)
        sections.append(s3d.station(z=length * u, w=w, d=w * 0.9, x=x, y=y))
    stalk = s3d.loft('four_sided_whip', *sections, tip='sharp')
    s3d.material(stalk, 'plastic', color=colour, roughness=0.93)
    return stalk
