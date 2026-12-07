# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-ccf4c5c2190e5fbf69a1   sand3d 1.7.0
# Domain / family / style: deadwood-litter / stumps / low-poly
# Triangles: 1320   semantic score: 1.0
# Entry function: lightning_split_stump()
# Prompt: Lightning-split stump, please, low-poly with flat angular forms. Could the split run clearly down its middle?

import sand3d as s3d
import random

def lightning_split_stump(seed=0):
    s3d.facets(6, smooth=False)
    crown = root_crown(seed=seed + 1)
    roots = root_buttresses(crown, seed=seed + 2)
    seat = s3d.bbox(crown, '+Z').move(z=-65)
    left = s3d.transform(s3d.at(left_broken_trunk(seed=seed + 3), on=seat.move(x=35)), mirror='x')
    right = s3d.at(right_broken_trunk(seed=seed + 4), on=seat.move(x=35))
    return s3d.assembly('lightning_split_stump', crown, roots, left, right)

def root_crown(seed=0, w=780, d=690, h=215):
    core = s3d.loft('root_crown', s3d.station(0, w, d, n=2), s3d.station(h * 0.48, w * 0.94, d * 0.95, x=-18, n=2), s3d.station(h, w * 0.78, d * 0.8, x=12, n=2))
    s3d.material(core, 'bark', color='#39312b')
    return core

def root_buttresses(parent, seed=0, count=7, spread=215, length=465, width=240):
    sites = s3d.ring(count, spread, start=13).jitter(x=28, y=25, rz=9, seed=seed + 1)
    lengths = s3d.vary(length, 110, count, seed=seed + 2)
    widths = s3d.vary(width, 55, count, seed=seed + 3)
    heights = s3d.vary(s3d.bbox(parent, '+Z').origin.z * 1.55, 65, count, seed=seed + 4)
    roots = []
    for i, (site, l, w, h) in enumerate(zip(sites, lengths, widths, heights)):
        p = site.origin
        f = s3d.Frame((p.x, p.y, 0), normal=(0, 0, 1), up=(-p.y, p.x, 0))
        roots.append(s3d.at(root_buttress(l, w, h, seed + i + 10), on=f))
    return s3d.group('asymmetric_root_buttresses', roots)

def root_buttress(length=465, width=240, height=325, seed=0):
    rng = random.Random(seed)
    bend = width * rng.uniform(-0.24, 0.24)
    pts = [(0, -width / 2, 0), (0, width / 2, 0), (0, 0, height), (length * 0.43, bend - width * 0.31, 0), (length * 0.43, bend + width * 0.34, 0), (length * 0.38, bend, height * 0.36), (length, bend - width * 0.13, 0), (length, bend + width * 0.12, 0), (length * 0.95, bend, 26)]
    root = s3d.hull('tapered_root', pts)
    s3d.material(root, 'bark', color=rng.choice(['#453a30', '#3e342d', '#4b3c30', '#514033']))
    ridge = s3d.hull('root_crest', [(0, -width * 0.12, height * 0.72), (0, width * 0.12, height * 0.72), (0, 0, height * 1.05), (length * 0.69, bend - width * 0.08, 24), (length * 0.72, bend + width * 0.09, 18), (length * 0.59, bend, 62)])
    s3d.material(ridge, 'bark', color='#5a493a')
    return s3d.group('root_buttress', root, ridge)

def left_broken_trunk(seed=0):
    return broken_trunk_half(width=375, depth=640, height=910, lean=55, seed=seed)

def broken_trunk_half(width=375, depth=640, height=910, lean=14, seed=0):
    rng = random.Random(seed)
    outline = [(0, -0.43), (0.48, -0.5), (0.89, -0.31), (1, 0.04), (0.74, 0.4), (0.28, 0.48), (0, 0.39)]
    levels = [(0, 1, 0), (height * 0.45, 0.94, lean * 0.35), (height, 0.8, lean)]
    tops = [height * rng.uniform(0.84, 1.0) for p in outline]
    rings = []
    for j, (z, scale, shift) in enumerate(levels):
        ring = []
        for i, (x, y) in enumerate(outline):
            ring.append((x * width * scale + shift, y * depth * scale, tops[i] if j == 2 else z))
        rings.append(ring)
    wood = s3d.hull('fractured_heartwood_core', [p for ring in rings for p in ring])
    s3d.material(wood, 'oak', color='#bc9660')
    bark = longitudinal_bark_ridges(rings, seed=seed + 10)
    char = scorched_fracture_edges(rings, seed=seed + 20)
    shards = exposed_heartwood(rings, width, depth, height, seed=seed + 30)
    return s3d.group('broken_trunk_half', wood, bark, char, shards)

def longitudinal_bark_ridges(rings, seed=0, thickness=38, strips=3):
    rng = random.Random(seed)
    panels = []
    palette = ['#40362f', '#4d4035', '#554537', '#332e2b', '#63503e']
    cuts = [f.origin.x + 0.5 for f in s3d.grid(strips + 1, px=1 / strips)]
    for i, edge in enumerate(zip(rings[0][:-1], rings[0][1:])):
        for t0, t1 in zip(cuts[:-1], cuts[1:]):
            ridge = []
            for ring in rings:
                a, b = (ring[i], ring[i + 1])
                mid = (t0 + t1) / 2
                for t, extra in [(t0, 0), (mid, thickness * rng.uniform(0.65, 1.35)), (t1, 0)]:
                    x = a[0] + (b[0] - a[0]) * t
                    y = a[1] + (b[1] - a[1]) * t
                    norm = max((x * x + y * y) ** 0.5, 1)
                    ridge.append((x + extra * x / norm, y + extra * y / norm, a[2] + (b[2] - a[2]) * t))
                    ridge.append((x - thickness * x / norm, y - thickness * y / norm, a[2] + (b[2] - a[2]) * t - 8))
            panel = s3d.hull('longitudinal_bark_plate', ridge)
            s3d.material(panel, 'bark', color=rng.choice(palette))
            panels.append(panel)
    return s3d.group('longitudinal_bark_ridges', panels)

def scorched_fracture_edges(rings, seed=0, thickness=12):
    panels = []
    for i in range(len(rings) - 1):
        a, b = (rings[i][0], rings[i][-1])
        c, d = (rings[i + 1][0], rings[i + 1][-1])
        points = [a, b, c, d] + [(p[0] - thickness, p[1], p[2]) for p in (a, b, c, d)]
        strip = s3d.hull('blackened_inner_wall', points)
        s3d.material(strip, 'bark', color='#191817')
        panels.append(strip)
    return s3d.group('scorched_fracture_edges', panels)

def exposed_heartwood(rings, width=375, depth=640, height=910, seed=0, shard_count=4):
    rng = random.Random(seed)
    pieces = []
    top = rings[-1]
    for i in range(shard_count):
        t = (i + 0.5) / shard_count
        a, b = (top[0], top[-1])
        y = a[1] + (b[1] - a[1]) * t
        z = a[2] + (b[2] - a[2]) * t
        x = a[0]
        reach = width * rng.uniform(0.17, 0.33)
        rise = height * rng.uniform(0.06, 0.2)
        low = height * rng.uniform(0.23, 0.48)
        half = depth * rng.uniform(0.035, 0.065)
        shard = s3d.hull('torn_heartwood_shard', [(x - 5, y - half, z - low), (x + reach, y - half, z - low), (x + reach, y + half, z - low), (x - 5, y + half, z - low), (x + reach * 0.32, y - half * 0.2, z + rise), (x + reach * 0.65, y + half * 0.24, z + rise * 0.55)])
        s3d.material(shard, 'oak', color=rng.choice(['#d1b477', '#c2a36b', '#ddc38a', '#b99660']))
        pieces.append(shard)
    for i in range(1, len(top) - 2):
        a, b = (top[i], top[i + 1])
        inner = (top[0][0] + width * 0.2, (a[1] + b[1]) / 2, min(a[2], b[2]) - height * 0.07)
        cap = s3d.hull('broken_crown_wood', [a, b, inner, (a[0], a[1], a[2] - height * 0.15), (b[0], b[1], b[2] - height * 0.15)])
        s3d.material(cap, 'oak', color='#c7a66f')
        pieces.append(cap)
    return s3d.group('exposed_heartwood', pieces)

def right_broken_trunk(seed=0):
    return broken_trunk_half(width=355, depth=605, height=775, lean=70, seed=seed)
