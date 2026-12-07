# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-dec7c66ceec75feeda0a   sand3d 1.7.0
# Domain / family / style: landforms-terrain / ridges-and-peaks / low-poly
# Triangles: 3168   semantic score: 1.0
# Entry function: young_faceted_hill()
# Prompt: A young hill with flat angular forms, low-poly and gently rounded in outline, rising from shaped terrain with relief and channels.

import sand3d as s3d
import numpy as np
import random

def young_faceted_hill(seed=0):
    folds = asymmetric_slope_folds(seed=seed + 1)
    channels = branching_drainage_channels(seed=seed + 2)
    terrain = continuous_hill_terrain(folds, channels, seed=seed + 3)
    return s3d.assembly('young_faceted_hill', terrain)

def asymmetric_slope_folds(seed=0, amplitude=2500, scale=17500, offset=18000):
    rng = random.Random(seed)
    drift = rng.uniform(-0.15, 0.15) * scale

    def folds(x, y):
        west = np.exp(-(((x + offset) / scale) ** 2 + ((y + drift) / (scale * 1.65)) ** 2))
        east = np.exp(-(((x - offset * 0.9) / (scale * 0.65)) ** 2 + ((y - offset * 0.65) / scale) ** 2))
        undulation = s3d.noise(x / scale, y / scale, x * 0, seed=seed + 1)
        return amplitude * (west + east * 0.7 + undulation * 0.55)
    return folds

def branching_drainage_channels(seed=0, depth=1550, width=1900, start=10000, reach=49000):
    rng = random.Random(seed)
    sway = rng.uniform(-1, 1) * width
    paths = [[(4000, -start), (8500 + sway, -20000), (12000, -30000), (20000, -reach)], [(-10000, -17000), (-4500, -23000), (12000, -30000)], [(23000, -13000), (19000, -23000), (12000, -30000)], [(-14000, 6000), (-24000, 3000), (-34000, -5000), (-reach, -14000)], [(-22000, 19000), (-27000, 11000), (-34000, -5000)], [(13000, 17000), (21000, 26000), (29000, 32000), (40000, 38000)], [(3000, 28000), (13000, 30000), (29000, 32000)]]

    def channels(x, y):
        strength = np.zeros_like(x, dtype=float)
        for index, path in enumerate(paths):
            distance = np.full_like(x, np.inf, dtype=float)
            progress = np.zeros_like(x, dtype=float)
            for a, b in zip(path[:-1], path[1:]):
                ax, ay = a
                dx, dy = (b[0] - ax, b[1] - ay)
                t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
                d = np.sqrt((x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2)
                distance = np.minimum(distance, d)
            sx, sy = path[0]
            fade = np.clip(np.sqrt((x - sx) ** 2 + (y - sy) ** 2) / (width * 2), 0, 1)
            groove = np.exp(-(distance / (width * (1 if index % 2 == 0 else 0.8))) ** 2) * fade
            strength = np.maximum(strength, groove)
        return (depth * strength, strength)
    return channels

def continuous_hill_terrain(folds, channels, seed=0, width=112000, depth=96000, height=20500, edge=180, spacing=2700, rim=4300, count=30):
    s3d.facets(4, smooth=False)
    sites = s3d.ring(count, 1).jitter(x=0.045, y=0.045, seed=seed + 1)
    outline = [(f.origin.x * width / 2, f.origin.y * depth / 2) for f in sites]
    terrain = s3d.extrude('continuous_angular_ground', s3d.poly(outline), edge)

    def elevation(x, y, z):
        radius = np.sqrt(((x + width * 0.035) / (width * 0.48)) ** 2 + ((y - depth * 0.045) / (depth * 0.49)) ** 2)
        dome = height * np.maximum(0, 1 - radius ** 2) ** 2
        relief = folds(x, y) * np.clip(1 - radius, 0, 1)
        incisions, wetness = channels(x, y)
        return np.clip((dome + relief - incisions) / height, 0, 1)
    terrain = s3d.displace(terrain, height, rim, noise=elevation, direction='+Z', faces='top', step=spacing)

    def earth_colour(x, y, z, n):
        incision, channel = channels(x, y)
        patch = s3d.noise(x / 15000, y / 15000, z * 0, seed=seed + 2)
        green = np.clip((z - 1700) / 6500 + patch * 0.36, 0, 1)
        ochre = np.array([0.57, 0.445, 0.295])
        sage = np.array([0.455, 0.515, 0.355])
        colour = ochre[None, :] * (1 - green[:, None]) + sage[None, :] * green[:, None]
        exposed = np.clip(channel * 1.4 - 0.2, 0, 1)
        dark = np.array([0.345, 0.285, 0.205])
        colour = colour * (1 - exposed[:, None]) + dark[None, :] * exposed[:, None]
        colour += patch[:, None] * 0.027
        side = n[2] < 0.1
        return np.clip(np.where(side[:, None], ochre[None, :] * 0.83, colour), 0, 1)
    s3d.material(terrain, 'soil', color=earth_colour, roughness=1)
    return terrain
