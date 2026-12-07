# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-7557b45ee6afc3dc4521   sand3d 1.7.0
# Domain / family / style: water-features / streams / low-poly
# Triangles: 776   semantic score: 1.0
# Entry function: angular_sand_bed_stream()
# Prompt: Sand-bed stream, flat and angular, winding through shaped terrain with relief. Give it a low-poly look.

import sand3d as s3d
import random
import numpy as np


def angular_sand_bed_stream(seed=0):
    s3d.facets(4, smooth=False)
    rows = channel_layout(seed=seed + 1)
    banks = shaped_sandy_terrain(rows, seed=seed + 2)
    bed = recessed_sandy_channel(rows, seed=seed + 3)
    water = continuous_shallow_water(banks, bed, rows, seed=seed + 4)
    return s3d.assembly("angular_sand_bed_stream", banks, bed, water)


def channel_layout(seed=1, width=16000, length=22000, height=1400,
                   shelf=1450, bed_half=620, lip_gap=650, bench_gap=1450,
                   ridge_inset=1650, water_floor=230, shelf_height=435):
    rng = random.Random(seed)
    # Survey-like offsets describe the deliberately unequal angular meanders.
    bends = [-900, -1800, -1000, 1500, 2150, 300, -2100, -1850, 500, 1500, 800]
    rows = []
    count = len(bends)
    for i, bend in enumerate(bends):
        y = -length / 2 + length * i / (count - 1)
        c = bend + rng.uniform(-180, 180)
        lsh = shelf * rng.uniform(.8, 1.18)
        rsh = shelf * rng.uniform(.8, 1.18)
        left_lip = c - lsh - lip_gap * rng.uniform(.6, 1.6)
        right_lip = c + rsh + lip_gap * rng.uniform(.6, 1.6)
        left_edge = -width / 2 + rng.uniform(0, 550)
        right_edge = width / 2 - rng.uniform(0, 550)
        left_ridge = min(left_edge + ridge_inset, left_lip - bench_gap - 400)
        right_ridge = max(right_edge - ridge_inset, right_lip + bench_gap + 400)
        xs = [left_edge, left_ridge, left_lip - bench_gap, left_lip,
              c - lsh, c - bed_half, c + bed_half, c + rsh,
              right_lip, right_lip + bench_gap, right_ridge, right_edge]
        zs = [rng.uniform(620, 850), height * rng.uniform(.72, 1),
              rng.uniform(660, 780), rng.uniform(570, 760),
              shelf_height + rng.uniform(-85, 85), water_floor + rng.uniform(0, 65),
              water_floor + rng.uniform(0, 65), shelf_height + rng.uniform(-85, 85),
              rng.uniform(570, 800), rng.uniform(660, 780),
              height * rng.uniform(.65, 1), rng.uniform(620, 850)]
        row = []
        for j, (x, z) in enumerate(zip(xs, zs)):
            dy = rng.uniform(-360, 360) if i not in (0, count - 1) and j not in (4, 5, 6, 7) else 0
            row.append((x, y + dy, z))
        rows.append(row)
    return rows


def shaped_sandy_terrain(rows, seed=2):
    left = triangulated_ground("left_sandy_bank", rows, 0, 4)
    right = triangulated_ground("right_sandy_bank", rows, 7, 11)
    banks = s3d.join(left, right)
    s3d.material(banks, "sand", color=sand_colour(seed), roughness=0.94)
    return banks


def triangulated_ground(name, rows, first, last):
    pieces = []
    for i in range(len(rows) - 1):
        for j in range(first, last):
            a, b = rows[i][j], rows[i][j + 1]
            d, c = rows[i + 1][j], rows[i + 1][j + 1]
            triangles = [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
            for k, triangle in enumerate(triangles):
                points = list(triangle) + [(p[0], p[1], 0) for p in triangle]
                pieces.append(s3d.hull(name + "_facet_" + str(i) + "_" + str(j) + "_" + str(k), points))
    return s3d.join(pieces[0], pieces[1:])


def sand_colour(seed, top_colour=(.75, .64, .465), side_colour=(.59, .47, .31), variation=.05):
    def colour(x, y, z, n):
        broad = s3d.noise(x / 2700, y / 2700, z / 2700, seed=seed)
        # Warm matte sand above, darker exposed sediment on the cut perimeter.
        top = np.asarray(top_colour) + variation * broad[:, None]
        cut = np.asarray(side_colour) + variation * broad[:, None]
        return np.where((n[2] > .2)[:, None], top, cut)
    return colour


def recessed_sandy_channel(rows, seed=3):
    bed = triangulated_ground("recessed_sandy_channel", rows, 4, 7)
    # Uniform pale beige mineral sand remains readable through the clear shallows.
    pale_beige = np.array((.88, .81, .66))
    tint = s3d.vary(1, .005, 1, seed=seed)[0]
    s3d.material(bed, "sand", color=tuple(pale_beige * tint), roughness=0.92)
    return bed


def continuous_shallow_water(banks, bed, rows, seed=4, level=470):
    outline = [(row[3][0], row[3][1]) for row in rows]
    outline += [(row[8][0], row[8][1]) for row in reversed(rows)]
    water = s3d.extrude("continuous_shallow_water", s3d.poly(outline), level)
    # Trim against the actual relief; the end cuts let the stream continue off the tile.
    # Tiny overlap avoids coincident sand and refractive bottom surfaces.
    bank_tool = s3d.transform(s3d.copy(banks), z=-1)
    bed_tool = s3d.transform(s3d.copy(bed), z=-1)
    water = s3d.cut(water, bank_tool, bed_tool)
    gloss = s3d.vary(.05, .01, 1, seed=seed)[0]
    s3d.material(water, "water", color="#e5f7fc", roughness=gloss,
                 transmission=1, absorb="#62b6c2", absorb_distance=650)
    return water
