# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-32459810d34c71b859a1   sand3d 1.7.0
# Domain / family / style: trees / bonsai-and-dwarf-trees / low-poly
# Triangles: 2544   semantic score: 1.0
# Entry function: compact_raft_style_bonsai()
# Prompt: Raft-Style Bonsai, low-poly with flat angular forms, arranged as a bounded arrangement on a little patch of bare soil, earth or rock in a cosy garden. Could the arrangement stay compact?

import sand3d as s3d
import random

def compact_raft_style_bonsai(seed=0):
    s3d.facets(6, smooth=False)
    ground = bare_ground_patch(seed=seed + 1)
    raft = reclining_trunk(seed=seed + 2)
    roots = exposed_roots(raft, ground, seed=seed + 3)
    trunks, paths = upright_trunks(raft, seed=seed + 4)
    limbs, tips, tops = angular_branches(paths, seed=seed + 5)
    foliage = tiered_foliage_pads(tips, seed=seed + 6)
    crown = upper_crown_pads(tops, seed=seed + 7)
    stones = scattered_angular_stones(ground, seed=seed + 8)
    return s3d.assembly('compact_raft_style_bonsai', ground, raft, roots, trunks, limbs, foliage, crown, stones)

def bare_ground_patch(seed=1, width=650, depth=460, height=36, corners=11):
    sites = s3d.ring(corners, width / 2).jitter(x=16, y=14, seed=seed)
    outline = [(f.origin.x, f.origin.y * depth / width) for f in sites]
    ground = s3d.extrude('bounded_bare_earth', s3d.poly(outline), height)
    s3d.material(ground, 'soil', color='#65452f', roughness=1)
    return ground

def reclining_trunk(seed=2, length=440, diameter=66, level=58, crook=15):
    path = [(-length / 2, 7, level - 8), (-length / 3, -crook / 2, level), (0, 0, level + 5), (length / 3, crook, level - 3), (length / 2, crook / 2, level - 10)]
    raft = s3d.wire('shared_reclining_trunk', path, d=[(0, diameter * 0.55), (0.18, diameter), (0.52, diameter * 0.9), (0.8, diameter * 0.7), (1, diameter * 0.36)])

    def bark_color(x, y, z):
        noise = s3d.noise(x / 80, y / 45, z / 50, seed=seed)
        return (0.32 + noise * 0.075, 0.18 + noise * 0.045, 0.085 + noise * 0.025)
    s3d.material(raft, 'bark', color=bark_color, roughness=1)
    return raft

def exposed_roots(raft, ground, seed=3, count=9, reach=100, root_d=23, span=370):
    rng = random.Random(seed)
    roots = []
    for i in range(count):
        x = -span / 2 + i * span / (count - 1) + rng.uniform(-8, 8)
        side = -1 if i % 2 == 0 else 1
        probes = s3d.snap(raft, [s3d.Frame((x, 5, 200))], direction='-Z')
        start = probes[0].origin
        end_x = x + rng.uniform(-35, 35)
        end_y = side * rng.uniform(reach * 0.65, reach)
        hit = s3d.snap(ground, [s3d.Frame((end_x, end_y, 150))], direction='-Z')[0].origin
        path = [(start.x, start.y, start.z - root_d / 2), (x + side * 8, side * 45, start.z * 0.66), (end_x, end_y, hit.z - 3)]
        root = s3d.wire('gripping_root', path, d=[(0, root_d), (0.45, root_d * 0.65), (1, 3)])
        s3d.material(root, 'bark', color=rng.choice(['#704329', '#7e5030', '#623b24']))
        roots.append(root)
    return s3d.group('exposed_roots', *roots)

def upright_trunks(raft, seed=4, span=360):
    rng = random.Random(seed)
    table = [(-0.5, 235, -29), (-0.27, 340, -15), (-0.015, 390, 12), (0.23, 320, 19), (0.5, 255, 30)]
    parts, paths = ([], [])
    for i, (fraction, height, lean) in enumerate(table):
        x = fraction * span
        y = rng.uniform(-6, 6)
        base = s3d.snap(raft, [s3d.Frame((x, y, 200))], direction='-Z')[0].origin
        z = base.z - 10
        path = [(x, y, z), (x + lean * 0.15, y - 4, z + height * 0.34), (x + lean * 0.72, y + 7, z + height * 0.69), (x + lean, y + 4, z + height)]
        diameter = height * 0.103
        trunk = s3d.wire('upright_trunk', path, d=[(0, diameter), (0.34, diameter * 0.8), (0.69, diameter * 0.5), (1, diameter * 0.15)])
        s3d.material(trunk, 'bark', color=rng.choice(['#805131', '#70452a', '#895936']))
        parts.append(trunk)
        paths.append(path)
    return (s3d.group('upright_trunks', *parts), paths)

def angular_branches(paths, seed=5, spread=64, branch_d=12):
    rng = random.Random(seed)
    limbs, tips, tops = ([], [], [])
    for i, path in enumerate(paths):
        for j, (index, t) in enumerate([(1, 0.25), (1, 0.85), (2, 0.35)]):
            a, b = (path[index], path[index + 1])
            start = tuple((a[k] + t * (b[k] - a[k]) for k in range(3)))
            side = -1 if (i + j) % 2 == 0 else 1
            dx = side * spread * rng.uniform(0.7, 1.15)
            dy = (-1 if j % 2 == 0 else 1) * spread * rng.uniform(0.45, 0.8)
            end = (start[0] + dx, start[1] + dy, start[2] + rng.uniform(22, 36))
            elbow = (start[0] + dx * 0.52, start[1] + dy * 0.4, start[2] + 10)
            branch = s3d.wire('angular_branch', [start, elbow, end], d=[(0, branch_d), (0.5, branch_d * 0.7), (1, 3)])
            s3d.material(branch, 'bark', color='#795033')
            limbs.append(branch)
            tips.append((end, i, j))
        tops.append(path[-1])
    return (s3d.group('angular_branches', *limbs), tips, tops)

def tiered_foliage_pads(tips, seed=6, width=140, depth=104):
    rng = random.Random(seed)
    pads = []
    palette = ['#596b3c', '#4e6034', '#657442', '#46592f', '#707b47']
    for i, (point, trunk, tier) in enumerate(tips):
        w = width * rng.uniform(0.8, 1.1)
        pad = foliage_pad(seed=seed + 100 + i, width=w, depth=depth * rng.uniform(0.85, 1.1), height=w * 0.38, color=palette[(trunk + tier) % len(palette)])
        pads.append(s3d.at(pad, x=point[0], y=point[1], z=point[2], rz=rng.uniform(-20, 20)))
    return s3d.group('tiered_foliage_pads', *pads)

def foliage_pad(seed=0, width=135, depth=98, height=57, color='#556339'):
    rng = random.Random(seed)
    ring = s3d.ring(7, width / 2).jitter(x=width * 0.09, y=width * 0.07, seed=seed)
    points = []
    for f in ring:
        x, y = (f.origin.x, f.origin.y * depth / width)
        points.extend([(x * 0.74, y * 0.74, -height * 0.16), (x, y, height * 0.18 + rng.uniform(-4, 4)), (x * 0.5 + width * 0.04, y * 0.5, height * 0.67 + rng.uniform(-4, 4))])
    points.append((width * 0.03, 0, height * 0.8))
    pad = s3d.hull('faceted_foliage_pad', points)
    s3d.material(pad, 'leaf', color=color, roughness=1)
    return pad

def upper_crown_pads(tops, seed=7, width=147, depth=125, height=62):
    palette = ['#657743', '#697d48', '#73854c', '#5c713d', '#60743e']
    pads = []
    for i, point in enumerate(tops):
        pad = foliage_pad(seed=seed + 100 + i, width=width, depth=depth, height=height, color=palette[i % len(palette)])
        pads.append(s3d.at(pad, x=point[0], y=point[1], z=point[2] - height * 0.22, rz=i * 19))
    return s3d.group('upper_crown_pads', *pads)

def scattered_angular_stones(ground, seed=8, count=13):
    sites = s3d.scatter(count * 3, ground, seed=seed)
    kept = [f for f in sites if f.origin.z > 30 and abs(f.origin.y) > 85]
    rng = random.Random(seed + 1)
    stones = []
    for i, f in enumerate(kept[:count]):
        stone = stone_part(seed=seed + 100 + i, diameter=rng.uniform(17, 42))
        stones.append(s3d.at(stone, x=f.origin.x, y=f.origin.y, z=f.origin.z - 4, rz=rng.uniform(0, 180)))
    return s3d.group('scattered_angular_stones', *stones)

def stone_part(seed=0, diameter=30):
    sites = s3d.ring(5, diameter / 2).jitter(x=diameter * 0.1, y=diameter * 0.08, seed=seed)
    points = [(f.origin.x, f.origin.y, 0) for f in sites]
    points += [(f.origin.x * 0.65, f.origin.y * 0.65, diameter * 0.4) for f in sites]
    points.append((0, 0, diameter * 0.66))
    stone = s3d.hull('angular_stone', points)
    s3d.material(stone, 'rock', color=random.Random(seed).choice(['#978672', '#847665', '#ab9577', '#756e60']))
    return stone
