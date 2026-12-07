# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-138532848fcd620a65c6   sand3d 1.7.0
# Domain / family / style: shrubs-hedges / hedges / low-poly
# Triangles: 1348   semantic score: 1.0
# Entry function: hedge_crescent()
# Prompt: Hedge crescent, sharply angular and faceted, in a natural garden. Low-poly style.

import sand3d as s3d
import numpy as np

def hedge_crescent(seed=0):
    s3d.facets(4, smooth=False)
    crown = root_crown(seed=seed + 1)
    leaders = woody_leaders(seed=seed + 2)
    foliage = s3d.at(crescent_foliage(seed=seed + 3), z=340)
    return s3d.assembly('hedge_crescent', crown, leaders, foliage)

def root_crown(seed=1, width=760, depth=500, height=230, root_d=90):
    sites = s3d.scatter(17, (width, depth, height), surface=True, seed=seed, on=s3d.Frame((0, 180, height / 2)))
    stool = s3d.hull('angular_root_stool', sites)
    s3d.material(stool, 'bark', color='#443323', roughness=1)
    roots = []
    paths = [[(0, 180, 150), (-260, 240, 70), (-570, 310, 0)], [(100, 180, 140), (330, 90, 55), (560, -40, 0)], [(-60, 150, 140), (-210, -70, 40), (-300, -180, 0)], [(0, 230, 130), (160, 410, 50), (290, 520, 0)]]
    for path in paths:
        root = s3d.wire('buttress_root', path, d=[(0, root_d), (1, 0)], tip='sharp')
        s3d.material(root, 'bark', color='#52402b', roughness=1)
        roots.append(root)
    return s3d.group('root_crown', stool, *roots)

def woody_leaders(seed=2, spread=760, stem_h=590, base_y=180, diameter=92):
    paths = [[(-spread * 0.22, base_y, 100), (-spread * 0.45, base_y + 70, 280), (-spread, base_y + 20, stem_h)], [(spread * 0.1, base_y, 90), (spread * 0.18, base_y + 140, 320), (spread * 0.48, base_y + 240, stem_h + 100)], [(spread * 0.27, base_y, 110), (spread * 0.65, base_y - 100, 330), (spread, base_y - 230, stem_h - 80)], [(-spread * 0.1, base_y, 100), (-spread * 0.28, base_y + 230, 390), (-spread * 0.35, base_y + 350, stem_h + 100)]]
    stems = []
    for i, path in enumerate(paths):
        trunk = s3d.wire('woody_leader', path, d=[(0, diameter), (1, diameter * 0.46)])
        s3d.material(trunk, 'bark', color='#4b3827' if i % 2 else '#5b4830', roughness=1)
        stems.append(trunk)
    return s3d.group('woody_leaders', *stems)

def crescent_foliage(seed=3, width=2300, depth=1400, height=1370, relief=48):
    outline = [(1, -0.5), (0.98, -0.15), (0.83, 0.18), (0.55, 0.43), (0.2, 0.5), (-0.2, 0.49), (-0.57, 0.38), (-0.86, 0.12), (-1, -0.2), (-0.96, -0.5), (-0.76, -0.28), (-0.5, -0.08), (-0.23, 0.04), (0.1, 0.075), (0.42, -0.015), (0.7, -0.22), (0.9, -0.46)]
    profile = s3d.poly([(x * width / 2, y * depth) for x, y in outline])
    hedge = s3d.extrude('continuous_clipped_foliage', profile, height)

    def clipped_height(x, y, z):
        tip = np.clip((depth / 2 - y) / depth, 0, 1)
        return np.clip(0.12 * z / height - (0.22 + 0.78 * z / height) * tip ** 1.7, -1, 1)
    hedge = s3d.displace(hedge, 650, 400, noise=clipped_height, direction='+Z', step=215)
    hedge = s3d.displace(hedge, relief, 330, seed=seed, step=0)

    def leaf_palette(x, y, z):
        radial = np.sqrt((x / (width / 2)) ** 2 + ((y + depth * 0.46) / (depth * 0.85)) ** 2)
        inner = np.clip((0.96 - radial) * 3, 0, 1)
        fleck = np.mod(np.sin(x * 0.041 + y * 0.063 + z * 0.027) * 43758.5453, 1)
        greens = np.where((fleck < 0.24)[:, None], np.array([0.3, 0.37, 0.115]), np.where((fleck > 0.72)[:, None], np.array([0.17, 0.29, 0.075]), np.array([0.105, 0.235, 0.075])))
        return greens * (1 - 0.34 * inner[:, None])
    s3d.material(hedge, 'leaf', color=leaf_palette, roughness=0.96)
    return hedge
