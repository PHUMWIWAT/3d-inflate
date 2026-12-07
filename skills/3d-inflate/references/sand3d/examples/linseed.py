# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-7dd51ed87e40f63866ff   sand3d 1.7.0
# Domain / family / style: produce-seeds / pods-and-seeds / low-poly
# Triangles: 106   semantic score: 1.0
# Entry function: linseed()
# Prompt: Linseed, I’d like a single low-poly subject with flat angular forms. Could its shapes stay crisp?

import sand3d as s3d
import numpy as np
import random


def linseed(seed=0):
    coat = linseed_body(seed=seed + 1)
    return s3d.assembly("linseed", coat)


def linseed_body(seed=1, length=5.8, width=3.0, thickness=1.2,
                 rim_gap=0.065, inset=0.67, outline_count=12,
                 tip_taper=0.38, asymmetry=0.025, unevenness=0.018,
                 shoulder=0.88, waist=0.46, resting_fraction=0.28):
    s3d.facets(6, smooth=False)
    rng = random.Random(seed)
    points = []
    # Compress the positive-X half of an ellipse into the seed's pointed nose.
    for frame in s3d.ring(outline_count, 1):
        u, v = frame.origin.x, frame.origin.y
        x = length * u / 2
        y = width * (v * (1 - tip_taper * u) / 2 + asymmetry * u)
        uneven = rng.uniform(-unevenness, unevenness)
        ridge_z = thickness * (waist + uneven)
        ridge_scale = 1 - rim_gap / width / 2
        points.append((x, y, ridge_z))
        points.append((x * ridge_scale, y * ridge_scale, ridge_z + rim_gap))
        points.append((x * inset, y * inset, thickness * (shoulder + uneven)))
        points.append((x * inset, y * inset, thickness * (1 - shoulder - uneven)))
    # A coplanar lower patch is intrinsic support, not an added base.
    for frame in s3d.grid(2, 2, length * resting_fraction, width * resting_fraction):
        points.append((frame.origin.x, frame.origin.y, 0))
    # An off-centre triangular crown avoids a mechanically rectangular top.
    crown = s3d.ring(3, 1).jitter(x=unevenness, y=unevenness, seed=seed + 1)
    for frame in crown:
        x = length * (resting_fraction * frame.origin.x / 2 - asymmetry)
        y = width * resting_fraction * frame.origin.y / 2
        points.append((x, y, thickness))
    coat = s3d.hull("linseed_body", points)
    s3d.material(coat, "glossy_plastic", color=coat_color, roughness=0.17, ior=1.6)
    s3d.smooth(coat, angle=0)
    return coat


def coat_color(x, y, z, n):
    upward = np.clip((n[2] - 0.55) / (1 - 0.55), 0, 1) ** 2
    variation = 0.01 * np.sin(x * 2 + y * 3 + z)
    # Authored coat palette: deep umber at the rim, amber on upward planes.
    umber = np.array([0.16, 0.05, 0.02])
    amber_shift = np.array([0.40, 0.24, 0.10])
    return np.clip(umber + upward[..., None] * amber_shift + variation[..., None], 0, 1)
