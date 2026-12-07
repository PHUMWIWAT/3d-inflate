# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-755b8c4f25c44b950eef   sand3d 1.7.0
# Domain / family / style: trees / dead-and-ancient-trees / low-poly
# Triangles: 1646   semantic score: 1.0
# Entry function: charred_stump_cluster()
# Prompt: Charred stump cluster, dead and broken, low-poly and sharply faceted, with irregular sizes and orientations. Could a little patch of ground show scattered tufts of grass and soil between them? Keep it to the stumps.

import sand3d as s3d
import random
import numpy as np

def charred_stump_cluster(seed=0):
    s3d.facets(6, smooth=False)
    soil = soil_patch(seed=seed + 1)
    tall = s3d.at(tall_stump(seed=seed + 10), x=-220, y=145, z=32, rz=-12)
    medium = s3d.at(medium_stump(seed=seed + 20), x=260, y=160, z=32, rz=32)
    short = s3d.at(short_stump(seed=seed + 30), x=-30, y=-265, z=32, rz=195)
    grass = scattered_grass_tufts(soil, [tall, medium, short], seed=seed + 40)
    return s3d.assembly('charred_stump_cluster', soil, tall, medium, short, grass)

def soil_patch(seed=0, width=1400, depth=1150, thickness=34):
    outline = s3d.ring(11, width / 2).jitter(x=width * 0.045, y=depth * 0.035, seed=seed + 1)
    points = [(f.origin.x, f.origin.y * depth / width) for f in outline]
    soil = s3d.extrude('irregular_earth', s3d.poly(points), thickness)
    s3d.material(soil, 'soil', color='#49392b', roughness=1)
    return soil

def tall_stump(seed=0):
    return stump_body('tall_stump', height=910, diameter=275, drift=-72, seed=seed, branches_count=2)

def stump_body(name, height, diameter, drift, seed, branches_count):
    rng = random.Random(seed)
    shoulder = height * 0.73
    r = diameter / 2
    trunk = s3d.loft(name + '_trunk', s3d.station(0, diameter * 1.52, diameter * 1.4, n=2), s3d.station(height * 0.15, diameter * 1.08, diameter, x=drift * 0.12, n=2), s3d.station(height * 0.48, diameter * 0.91, diameter * 0.9, x=drift * 0.6, y=diameter * 0.035, n=2), s3d.station(shoulder, diameter * 0.82, diameter * 0.82, x=drift, n=2))
    s3d.material(trunk, 'bark', color=bark_colour(seed + 1), roughness=1)
    crown = s3d.at(broken_crowns(height=height - shoulder, radius=r * 0.82, seed=seed + 2), x=drift, z=shoulder)
    roots = root_flares(diameter=diameter, height=height * 0.16, seed=seed + 3)
    branches = []
    for k in range(branches_count):
        side = 1 if k == 0 else -1
        source = s3d.Frame((side * diameter * 2, 0, height * (0.48 + k * 0.18)))
        sites = s3d.snap(trunk, [source], direction='-X' if side == 1 else '+X')
        if sites:
            branch = s3d.at(snapped_branch_remnants(length=diameter * (0.88 - k * 0.16), diameter=diameter * (0.24 - k * 0.04), seed=seed + 10 + k), on=sites[0].turn(rz=180 if side == 1 else 0))
            branches.append(branch)
    return s3d.group(name, trunk, crown, roots, *branches)

def bark_colour(seed):

    def colour(x, y, z, n):
        patches = s3d.noise(x / 145, y / 145, z / 260, seed=seed)
        light = patches > 0.28
        dark = patches < -0.22
        return np.where(light[:, None], [0.24, 0.245, 0.23], np.where(dark[:, None], [0.055, 0.052, 0.048], [0.105, 0.1, 0.09]))
    return colour

def broken_crowns(height=240, radius=112, seed=0):
    rng = random.Random(seed)
    lower = list(s3d.ring(6, radius))
    heights = [height * rng.uniform(0.68, 1.05) for f in lower]
    sectors = []
    for i, f in enumerate(lower):
        g = lower[(i + 1) % len(lower)]
        a = np.array([f.origin.x, f.origin.y])
        b = np.array([g.origin.x, g.origin.y])
        mid = (a + b) / 2
        peak = height * rng.uniform(1.02, 1.35) if i % 2 == 0 else (heights[i] + heights[(i + 1) % 6]) / 2
        pts = [(a[0], a[1], -height * 0.08), (b[0], b[1], -height * 0.08), (0, 0, -height * 0.08), (a[0] * 0.91, a[1] * 0.91, heights[i]), (b[0] * 0.91, b[1] * 0.91, heights[(i + 1) % 6]), (mid[0] * 0.98, mid[1] * 0.98, peak), (0, 0, height * 0.3)]
        sector = s3d.hull('jagged_crown_' + str(i), pts)
        s3d.material(sector, 'bark', color=fracture_colour(seed + i), roughness=1)
        sectors.append(sector)
    return s3d.group('broken_crowns', *sectors)

def fracture_colour(seed):

    def colour(x, y, z, n):
        patches = s3d.noise(x / 100, y / 100, z / 150, seed=seed)
        exposed = n[2] > 0.25
        wood = np.where((patches > 0.15)[:, None], [0.29, 0.235, 0.17], [0.19, 0.145, 0.105])
        char = np.where((patches > 0.28)[:, None], [0.24, 0.245, 0.23], [0.075, 0.07, 0.063])
        return np.where(exposed[:, None], wood, char)
    return colour

def root_flares(diameter=270, height=130, seed=0):
    rng = random.Random(seed)
    roots = []
    for i, f in enumerate(s3d.ring(5, diameter / 2, start=18)):
        ux, uy = (f.origin.x / (diameter / 2), f.origin.y / (diameter / 2))
        reach = diameter * rng.uniform(0.65, 0.9)
        w = diameter * rng.uniform(0.12, 0.22)
        inner = diameter * 0.3
        pts = [(ux * inner - uy * w, uy * inner + ux * w, 0), (ux * inner + uy * w, uy * inner - ux * w, 0), (ux * reach - uy * w * 0.3, uy * reach + ux * w * 0.3, 0), (ux * reach + uy * w * 0.3, uy * reach - ux * w * 0.3, 0), (ux * inner, uy * inner, height), (ux * reach * 0.83, uy * reach * 0.83, height * 0.12)]
        root = s3d.hull('charred_root_' + str(i), pts)
        s3d.material(root, 'bark', color=bark_colour(seed + i + 1), roughness=1)
        roots.append(root)
    return s3d.group('root_flares', *roots)

def snapped_branch_remnants(length=240, diameter=65, seed=0):
    axes = s3d.branches(length=length, d=diameter, levels=1, children=1, wander=32, droop=85, tip_ratio=0.3, seed=seed)
    axis = axes[0]
    branch = s3d.wire('curved_broken_branch', axis.path, axis.d, tip='flat')
    s3d.material(branch, 'bark', color=bark_colour(seed + 1), roughness=1)
    tip = s3d.along(axis.path, count=2)[-1]
    end = s3d.at(s3d.cylinder('exposed_snap', diameter * 0.3, diameter * 0.025), on=tip)
    s3d.material(end, 'bark', color='#493728', roughness=1)
    return s3d.group('snapped_branch_remnants', branch, end)

def medium_stump(seed=0):
    return stump_body('medium_stump', height=610, diameter=255, drift=83, seed=seed, branches_count=1)

def short_stump(seed=0):
    return stump_body('short_stump', height=360, diameter=245, drift=45, seed=seed, branches_count=0)

def scattered_grass_tufts(soil, stumps, seed=0, count=150):
    candidates = s3d.scatter(count * 2, soil, seed=seed + 1)
    sites = []
    for f in candidates:
        if f.normal.z < 0.85:
            continue
        probe = s3d.Frame((f.origin.x, f.origin.y, 1300))
        if not s3d.snap(stumps, [probe], direction='-Z'):
            sites.append(f)
    grass = s3d.tufts('scattered_grass', s3d.Frames(sites), height=55, width=12, blades=4, lean=30, seed=seed + 2)
    s3d.material(grass, 'grass', color=lambda x, y, z: np.where((s3d.noise(x / 160, y / 160, z / 160, seed=seed + 3) > 0.1)[:, None], [0.35, 0.34, 0.17], [0.22, 0.265, 0.115]), roughness=1)
    return grass
