# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-ceaab9c66db6ec60bd56   sand3d 1.7.0
# Domain / family / style: fungi / cap-mushrooms / low-poly
# Triangles: 1872   semantic score: 1.0
# Entry function: enoki_cluster()
# Prompt: Enoki cluster, could you make several in varied sizes and orientations, low-poly with flat, angular forms? Keep their silhouettes crisp.

import sand3d as s3d
import numpy as np
import random

def enoki_cluster(seed=0):
    s3d.facets(6, smooth=False)
    base = basal_tuft_part(seed=seed + 1)
    tall = tall_enoki_group(base, seed=seed + 10)
    middle = middle_enoki_group(base, seed=seed + 20)
    peripheral = peripheral_enoki_group(base, seed=seed + 30)
    return s3d.assembly('enoki_cluster', base, tall, middle, peripheral)

def basal_tuft_part(seed=1, width=34, depth=28, height=13, root_d=8, root_count=11):
    core = s3d.loft('fused_ivory_root_heart', s3d.station(0, width * 0.8, depth * 0.8, n=2), s3d.station(height * 0.35, width, depth, n=2), s3d.station(height, width * 0.64, depth * 0.64, x=1, n=2))
    s3d.material(core, 'matte' if False else 'plastic', color='#d4bd97', roughness=1)
    sites = s3d.ring(root_count, width * 0.32).jitter(x=1, y=1, seed=seed + 1)
    roots = s3d.cone('basal_stem_fibres', root_d, height, d2=root_d * 0.63)
    s3d.material(roots, 'plastic', color='#e5d5b6', roughness=1)
    roots = s3d.at(roots, on=sites, scale=s3d.vary(1, 0.18, len(sites), seed=seed + 2))
    return s3d.group('basal_tuft', core, roots)

def tall_enoki_group(base, seed=10):
    return rooted_enoki_group('tall_enoki', base, seed, count=5, radius=4, length=154, length_spread=19, cap_d=17, cap_spread=3, lean=5, lean_spread=4, phase=12)

def rooted_enoki_group(name, base, seed, count, radius, length, length_spread, cap_d, cap_spread, lean, lean_spread, phase, stem_d=3.6):
    sites = s3d.ring(count, radius, start=phase).jitter(rz=8, x=0.8, y=0.8, seed=seed + 1)
    lengths = s3d.vary(length, length_spread, count, seed=seed + 2)
    caps = s3d.vary(cap_d, cap_spread, count, seed=seed + 3)
    leans = s3d.vary(lean, lean_spread, count, seed=seed + 4)
    diameters = s3d.vary(stem_d, 0.45, count, seed=seed + 5)
    mushrooms = []
    for i, f in enumerate(sites):
        p = f.origin
        probes = [s3d.Frame((p.x, p.y, 30))]
        hit = s3d.snap(base, probes, direction='-Z')[0]
        root = s3d.Frame((p.x, p.y, hit.origin.z - 1)).turn(rz=phase + i * 360 / count, ry=leans[i])
        mushroom = enoki_part(seed=seed + 100 + i, length=lengths[i], stem_d=diameters[i], cap_d=caps[i])
        mushrooms.append(s3d.at(mushroom, on=root))
    return s3d.group(name, mushrooms)

def enoki_part(seed, length=145, stem_d=3.6, cap_d=18, drift=1.5):
    rng = random.Random(seed)
    sway = rng.uniform(-drift, drift)
    path = s3d.spline([(0, 0, 0), (sway, 0, length * 0.48), (drift, sway, length)])
    stem = s3d.wire('hexagonal_ivory_stem', path, d=[(0, stem_d), (0.5, stem_d * 0.88), (1, stem_d * 0.74)])
    s3d.material(stem, 'plastic', color=stem_colour, roughness=1)
    terminal = s3d.along(path, count=2)[-1]
    cap = s3d.at(enoki_cap_part(diameter=cap_d), on=terminal)
    return s3d.group('enoki', stem, cap)

def stem_colour(x, y, z):
    t = np.clip(z / 25, 0, 1)
    base = np.array([0.84, 0.76, 0.6])
    ivory = np.array([0.95, 0.91, 0.79])
    return base + t[..., None] * (ivory - base)

def enoki_cap_part(diameter=18, height_ratio=0.23, top_ratio=0.32, shoulder_ratio=0.78):
    r = diameter / 2
    h = diameter * height_ratio
    cap = s3d.revolve('shallow_hexagonal_cap', s3d.poly([(0, h * 0.22), (r * shoulder_ratio, 0), (r, h * 0.12), (r * shoulder_ratio, h * 0.64), (r * top_ratio, h), (0, h)]))

    def cap_colour(x, y, z):
        t = np.clip((z / h - 0.35) / 0.65, 0, 1)
        edge = np.array([0.95, 0.9, 0.77])
        centre = np.array([0.83, 0.72, 0.53])
        return edge + t[..., None] * (centre - edge)
    s3d.material(cap, 'plastic', color=cap_colour, roughness=1)
    return cap

def middle_enoki_group(base, seed=20):
    return rooted_enoki_group('middle_enoki', base, seed, count=7, radius=8, length=120, length_spread=20, cap_d=20, cap_spread=3, lean=12, lean_spread=6, phase=38)

def peripheral_enoki_group(base, seed=30):
    return rooted_enoki_group('peripheral_enoki', base, seed, count=5, radius=11, length=86, length_spread=17, cap_d=16, cap_spread=3, lean=22, lean_spread=8, phase=0)
