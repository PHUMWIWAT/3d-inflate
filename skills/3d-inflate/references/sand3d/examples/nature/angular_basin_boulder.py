# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-78f5c2ce0c84195568f5   sand3d 1.7.0
# Domain / family / style: rocks-minerals-crystals / boulders / low-poly
# Triangles: 110   semantic score: 1.0
# Entry function: angular_basin_boulder()
# Prompt: Boulder with a shallow basin, could it have flat, angular forms in a low-poly style? Keep the basin clearly visible.

import sand3d as s3d
import numpy as np


def angular_basin_boulder(seed=0):
    stone = recessed_stone(seed=seed + 1)
    return s3d.assembly("angular_basin_boulder", stone)


def recessed_stone(seed, width=2200, depth=1700, height=820, floor_ratio=0.72):
    s3d.facets(6, smooth=False)
    stone = boulder_body(seed=seed + 1, width=width, depth=depth, height=height)
    cutter = basin_recess_tool(stone, seed=seed + 2, width=width, depth=depth, floor_ratio=floor_ratio)
    floor_z = s3d.bbox(stone, "+Z").origin.z * floor_ratio
    stone = s3d.cut(stone, cutter)
    def stone_color(x, y, z, n):
        variation = s3d.noise(x / (width / 3), y / (depth / 3), z / (height / 3), seed=seed + 3)
        gray = 0.46 + 0.10 * variation
        warmth = np.clip(0.025 + 0.22 * s3d.noise(x / (width / 5), y / (depth / 5), z / (height / 3), seed=seed + 4), -0.015, 0.12)
        basin = (z > floor_z - 2) & ((x * n[0] + y * n[1] < -10) | (z < floor_z + 2))
        shade = np.where(basin, 0.71, 1.0)
        return np.stack(((gray + warmth) * shade, (gray + warmth / 2) * shade, (gray - warmth / 4) * shade), axis=-1)
    s3d.material(stone, "rock", color=stone_color, roughness=0.96)
    s3d.smooth(stone, angle=0)
    return stone


def boulder_body(seed, width=2200, depth=1700, height=820, corners=9, jitter=0.085, shoulder=0.40, crown_drop=60):
    points = []
    stages = [(0, 0.79, 0.80, 0), (height * shoulder, 1.0, 1.0, height * jitter), (height - crown_drop, 0.91, 0.91, crown_drop)]
    for index, (z, sx, sy, uneven) in enumerate(stages):
        outline = s3d.ring(corners, 1, start=15).jitter(x=jitter, y=jitter, seed=seed + 10 * index)
        heights = s3d.vary(z, uneven, corners, seed=seed + 10 * index + 1)
        points.extend((f.origin.x * width * sx / 2, f.origin.y * depth * sy / 2, elevation) for f, elevation in zip(outline, heights))
    return s3d.hull("boulder_body", points)


def basin_recess_tool(parent, seed, width=2200, depth=1700, floor_ratio=0.72, opening_w=0.67, opening_d=0.65, floor_scale=0.77, corners=8, irregularity=0.065):
    crown = s3d.bbox(parent, "+Z").origin.z
    floor_z = crown * floor_ratio
    cut_top = crown + (crown - floor_z)
    offset_x = -width * 0.025
    offset_y = depth * 0.02
    outline = s3d.ring(corners, 1, start=8).jitter(x=irregularity, y=irregularity, seed=seed)
    points = []
    for z, scale in [(floor_z, floor_scale), (cut_top, 2 - floor_scale)]:
        points.extend((offset_x + f.origin.x * width * opening_w * scale / 2, offset_y + f.origin.y * depth * opening_d * scale / 2, z) for f in outline)
    return s3d.hull("basin_recess_tool", points)
