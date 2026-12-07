# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-25f42c3e387b7442ec66   sand3d 1.7.0
# Domain / family / style: produce-seeds / tropical-fruits / low-poly
# Triangles: 202   semantic score: 1.0
# Entry function: mature_low_poly_genip()
# Prompt: Genip, could you give this mature fruit flat, angular forms? Keep it low-poly.

import sand3d as s3d
import numpy as np


def mature_low_poly_genip(seed=0):
    rind = genip_rind(seed=seed + 1)
    seat = s3d.snap(rind, [s3d.Frame((0, 0, 36))], direction="-Z")[0]
    stem = s3d.at(dry_stem_nub(seed=seed + 2), on=s3d.Frame(seat.origin), z=-0.35)
    return s3d.assembly("mature_low_poly_genip", rind, stem)


def genip_rind(seed=1, width=32, depth=31, height=31, sides=10, seat_d=7, seat_depth=1.2):
    s3d.facets(4, smooth=False)
    # Measured silhouette tiers: fractional height, fractional radius, alternating angular offset.
    # Offset latitude rings give large, irregular triangular planes, not a smooth skin.
    tiers = [(0, 0.24, 0), (0.14, 0.71, 18), (0.39, 0.98, 0), (0.64, 1, 18), (0.86, 0.78, 0), (0.98, 0.37, 18), (1, 0.17, 0)]
    points = []
    for i, (level, radius, turn) in enumerate(tiers):
        sites = s3d.ring(sides, width * radius / 2, start=turn).jitter(x=0.22, y=0.22, seed=seed + i)
        points.extend([(f.origin.x, f.origin.y * depth / width, height * level) for f in sites])
    fruit = s3d.hull("angular_yellow_green_rind", points)
    recess = s3d.at(s3d.cone("shallow_stem_seat", d=seat_d / 2, d2=seat_d * 1.5, h=seat_depth * 2), z=height - seat_depth)
    fruit = s3d.cut(fruit, recess)
    def rind_colour(x, y, z):
        variation = s3d.noise(x / 4, y / 4, z / 4, seed=seed + 21)
        patch = s3d.noise(x / 9, y / 9, z / 9, seed=seed + 22)
        olive = np.clip((patch - 0.12) * 2, 0, 0.65)
        # Yellow-green rind reflectance with restrained olive mottling, not baked lighting.
        base = np.array([0.60, 0.66, 0.26])
        return np.clip(base + variation[..., None] * np.array([0.055, 0.045, 0.025]) - olive[..., None] * np.array([0.17, 0.17, 0.065]), 0, 1)
    s3d.material(fruit, "leaf", color=rind_colour, roughness=0.65)
    return fruit


def dry_stem_nub(seed=2, diameter=2.4, height=3.8, taper=0.7):
    s3d.facets(4, smooth=False)
    stem = s3d.cone("short_dry_brown_stem", d=diameter, d2=diameter * taper, h=height)
    def stem_colour(x, y, z, n):
        variation = s3d.noise(x, y, z, seed=seed)
        top = np.maximum(n[2], 0)
        base = np.array([0.29, 0.18, 0.085])
        return np.clip(base + top[..., None] * np.array([0.12, 0.09, 0.045]) + variation[..., None] * 0.025, 0, 1)
    s3d.material(stem, "bark", color=stem_colour, roughness=0.88)
    return stem
