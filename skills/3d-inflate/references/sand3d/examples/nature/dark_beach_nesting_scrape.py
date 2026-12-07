# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-aa6449d4b6a65ec2b467   sand3d 1.7.0
# Domain / family / style: inert-animal-products / nests-and-eggs / low-poly
# Triangles: 886   semantic score: 1.0
# Entry function: dark_beach_nesting_scrape()
# Prompt: Ground-nesting bird scrape, could you arrange it as a bounded dark beach vignette in low-poly, flat angular forms? Keep it on a little patch of bare soil, earth, or rock.

import sand3d as s3d
import numpy as np
import random


def dark_beach_nesting_scrape(seed=0):
    s3d.facets(6, smooth=False)
    sand = sculpted_sand_patch(seed=seed + 1)
    pebbles = embedded_rim_pebbles(sand, seed=seed + 2)
    shells = weathered_shell_fragments(sand, seed=seed + 3)
    return s3d.assembly("dark_beach_nesting_scrape", sand, pebbles, shells)


def sculpted_sand_patch(seed=1, width=660, depth=520, sectors=18, edge_h=22, rim_h=55, floor_h=18):
    rng = random.Random(seed)
    directions = s3d.ring(sectors, 1, start=10)
    outlines = []
    # A convex ground mass, shallowly crowned before the scrape is pressed into it.
    courses = [(1, edge_h, 8), (.77, edge_h + 14, 5), (.59, rim_h, 7)]
    perimeter = [rng.uniform(.90, 1) for f in directions]
    for course, (radius, height, uneven) in enumerate(courses):
        for i, f in enumerate(directions):
            p = f.origin
            r = perimeter[i] if course == 0 else rng.uniform(.96, 1.04)
            outlines.append((p.x * width / 2 * radius * r, p.y * depth / 2 * radius * r, height + rng.uniform(-uneven, uneven)))
    for i, f in enumerate(directions):
        p = f.origin
        outlines.append((p.x * width / 2 * perimeter[i], p.y * depth / 2 * perimeter[i], 0))
    ground = s3d.hull("continuous_sand_ground", outlines)
    tool_points = []
    # A broad, flat bottom and a shallow splayed wall; this is subtracted, not added as a bowl.
    hollow_courses = [(180, 110, floor_h), (350, 250, rim_h - 3), (500, 400, rim_h + 65)]
    for w, d, z in hollow_courses:
        for f in directions:
            p = f.origin
            tool_points.append((p.x * w / 2 - 8, p.y * d / 2 + 4, z))
    press = s3d.hull("scrape_press", tool_points)
    ground = s3d.cut(ground, press)
    def charcoal(x, y, z):
        patch = s3d.noise(x / 135, y / 135, z / 135, seed=seed + 10)
        a = np.where(patch > .12, .025, np.where(patch < -.16, -.018, 0))
        return np.stack((x * 0 + .185 + a, x * 0 + .197 + a, x * 0 + .205 + a), axis=-1)
    s3d.material(ground, "sand", color=charcoal, roughness=1)
    return ground


def embedded_rim_pebbles(ground, seed=2, count=13, size=29):
    samples = s3d.scatter(count * 30, ground, seed=seed + 10)
    sites = [f for f in samples if f.normal.z > .65 and 1.05 < (f.origin.x / 192) ** 2 + (f.origin.y / 148) ** 2 < 1.95]
    sites = sites[:count]
    sizes = s3d.vary(size, size / 3, len(sites), seed=seed + 11)
    stones = [s3d.at(angular_pebble(diameter=d, seed=seed * 100 + i), on=f.offset(-d / 5), anchor="-Z") for i, (f, d) in enumerate(zip(sites, sizes))]
    return s3d.group("embedded_rim_pebbles", stones)


def angular_pebble(seed=10, diameter=29):
    sites = s3d.scatter(11, (diameter, diameter * .76, diameter * .60), surface=True, seed=seed)
    stone = s3d.hull("slate_pebble", [tuple(f.origin) for f in sites])
    rng = random.Random(seed + 1)
    shade = rng.choice(["#50595f", "#60686c", "#454e54", "#687073"])
    s3d.material(stone, "rock", color=shade, roughness=.96)
    return stone


def weathered_shell_fragments(ground, seed=3, count=5, width=26):
    samples = s3d.scatter(count * 45, ground, seed=seed + 20)
    sites = [f for f in samples if f.normal.z > .7 and 1.15 < (f.origin.x / 190) ** 2 + (f.origin.y / 145) ** 2 < 2.0]
    sites = sites[:count]
    sizes = s3d.vary(width, width / 4, len(sites), seed=seed + 21)
    fragments = [s3d.at(shell_fragment(seed=seed * 100 + i, width=w), on=f.offset(-1), rz=turn) for i, (f, w, turn) in enumerate(zip(sites, sizes, s3d.vary(0, 180, len(sites), seed=seed + 22)))]
    return s3d.group("weathered_shell_fragments", fragments)


def shell_fragment(seed=30, width=26, length_ratio=1.2, wall=1.6, curve=38):
    length = width * length_ratio
    outline = s3d.poly([(-width / 2, -length / 2), (width * .24, -length / 2), (width / 2, -length * .12), (width * .31, length * .30), (-width * .10, length / 2), (-width * .41, length * .22)])
    shard = s3d.extrude("broken_shell", outline, wall)
    shard = s3d.bend(shard, curve, axis="+Y", toward="+Z", step=length / 3)
    rng = random.Random(seed)
    s3d.material(shard, "ceramic", color=rng.choice(["#93948e", "#a7a69c", "#828781"]), roughness=.94)
    return shard
