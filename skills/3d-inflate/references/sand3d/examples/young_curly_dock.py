# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-2611f8875742bcbc7a08   sand3d 1.7.0
# Domain / family / style: other-plants / weeds-and-wayside-plants / low-poly
# Triangles: 3144   semantic score: 1.0
# Entry function: young_curly_dock()
# Prompt: Curly dock, young and low-poly, with sharply angular, flat forms. I’d love a generous patch of bare soil or rock; could its leaves feel fresh and tender?

import sand3d as s3d
import numpy as np
import random
import math

def young_curly_dock(seed=0):
    s3d.facets(4, smooth=False)
    soil = bare_soil_patch(seed=seed + 1)
    stones = scattered_stones(soil, seed=seed + 2)
    contact = s3d.snap(soil, [s3d.Frame((0, 0, 120))], direction='-Z')[0]
    crown = s3d.at(compact_crown(seed=seed + 3), x=contact.origin.x, y=contact.origin.y, z=contact.origin.z - 2)
    outer = s3d.at(outer_leaf_blades(seed=seed + 4), on=s3d.local(crown, z=7))
    inner = s3d.at(inner_leaf_blades(seed=seed + 5), on=s3d.local(crown, z=9))
    emerging = s3d.at(emerging_leaf_blades(seed=seed + 6), on=s3d.local(crown, z=11))
    return s3d.assembly('young_curly_dock', soil, stones, crown, outer, inner, emerging)

def bare_soil_patch(seed, width=1100, depth=950, thickness=40, corners=13):
    lower = s3d.ring(corners, width / 2, start=7).jitter(x=25, y=20, seed=seed)
    upper = s3d.ring(corners, width / 2, start=7).jitter(x=22, y=22, z=6, seed=seed + 1)
    pts = [(f.origin.x, f.origin.y * depth / width, 0) for f in lower]
    pts += [(f.origin.x, f.origin.y * depth / width, thickness + f.origin.z) for f in upper]
    pts += [(0, 0, thickness + 4)]
    soil = s3d.hull('bare_angular_earth', pts)

    def earth_color(x, y, z):
        v = s3d.noise(x / 135, y / 135, z / 135, seed=seed + 2)
        return np.stack((0.3 + 0.045 * v, 0.195 + 0.033 * v, 0.105 + 0.023 * v), axis=-1)
    s3d.material(soil, 'soil', color=earth_color, roughness=1)
    return soil

def scattered_stones(soil, seed, pitch=205):
    sites = s3d.grid(5, 4, pitch, pitch).jitter(x=55, y=60, seed=seed)
    hits = s3d.snap(soil, sites.move(z=120), direction='-Z')
    kept = [f for f in hits if f.origin.x ** 2 + f.origin.y ** 2 > 170 ** 2]
    rng = random.Random(seed + 1)
    stones = [s3d.at(stone_part(seed + 10 + i, rng.uniform(17, 43)), on=f) for i, f in enumerate(kept)]
    return s3d.group('scattered_stones', *stones)

def stone_part(seed, width, aspect=0.78, height_ratio=0.42):
    points = s3d.scatter(11, (width, width * aspect, width * height_ratio), surface=True, seed=seed, on=s3d.Frame((0, 0, width * height_ratio / 2)))
    rock = s3d.hull('angular_stone', points)
    rng = random.Random(seed + 1)
    tone = rng.uniform(0.3, 0.43)
    s3d.material(rock, 'rock', color=(tone, tone * 0.91, tone * 0.76), roughness=1)
    return rock

def compact_crown(seed, diameter=22, height=12):
    crown = s3d.cone('compact_green_crown', diameter, height, d2=diameter * 0.6)
    s3d.material(crown, 'leaf', color='#7c9941', roughness=0.88)
    return crown

def outer_leaf_blades(seed, count=7, length=282, width=64, tilt=82):
    sites = s3d.ring(count, 7, start=13).jitter(rz=13, seed=seed)
    lengths = s3d.vary(length, 55, count, seed=seed + 1)
    widths = s3d.vary(width, 14, count, seed=seed + 2)
    tilts = s3d.vary(tilt, 7, count, seed=seed + 3)
    leaves = [s3d.at(leaf_bundle(seed + 100 + i, L, W, 28, 47, 27, '#4b882c', 9), on=f.turn(rx=T)) for i, (f, L, W, T) in enumerate(zip(sites, lengths, widths, tilts))]
    return s3d.group('outer_leaf_blades', *leaves)

def leaf_bundle(seed, length, width, petiole, arch, droop, color, curl, steps=12, rib_height=2.8):
    rng = random.Random(seed)
    phase = rng.uniform(0, math.tau)
    drift = rng.uniform(-width * 0.18, width * 0.18)
    blade_length = length - petiole
    sections = []
    spine = [(0, 0, 0), (0, 0, petiole)]
    for i in range(steps + 1):
        u = i / steps
        wave = math.sin(math.pi * u)
        w = width * (0.07 + 0.93 * wave ** 0.85) * (1 - 0.25 * u) * (1 + 0.09 * math.cos(i * math.pi + phase))
        if i == steps:
            w = 0
        x = drift * wave
        y = arch * wave - droop * u * u
        d = rib_height * (0.6 + 0.4 * wave) if i < steps else 0
        sections.append(s3d.station(petiole + blade_length * u, w, d, x=x, y=y))
        spine.append((x, y + d / 2, petiole + blade_length * u))
    blade = s3d.loft('thin_folded_lance_blade', *sections, tip='sharp')

    def crinkles(x, y, z):
        edge = np.clip(np.abs(x) / (width / 2), 0, 1) ** 1.3
        ripple = np.sin((z - petiole) / blade_length * math.tau * 4 + phase)
        return np.clip(edge * ripple, -1, 1)
    blade = s3d.displace(blade, curl, width, noise=crinkles, direction='+Y', step=0)
    s3d.material(blade, 'leaf', color=color, roughness=0.91)
    stem = short_petioles(petiole, seed=seed + 1)
    rib = leaf_midribs(spine[2:], seed=seed + 2)
    return s3d.group('individual_dock_leaf', blade, stem, rib)

def short_petioles(length, seed, diameter=2.8):
    stem = s3d.wire('short_tender_petiole', [(0, 0, 0), (0, 0, length + 1)], [(0, diameter), (1, diameter * 0.68)])
    s3d.material(stem, 'leaf', color='#a2b951', roughness=0.9)
    return stem

def leaf_midribs(points, seed, diameter=1.6):
    rib = s3d.wire('pale_central_midrib', points, [(0, diameter), (0.7, diameter * 0.48), (1, 0)], tip='sharp')
    s3d.material(rib, 'leaf', color='#b2ca60', roughness=0.9)
    return rib

def inner_leaf_blades(seed, count=4, length=235, width=53, tilt=46):
    sites = s3d.ring(count, 5, start=48).jitter(rz=18, seed=seed)
    lengths = s3d.vary(length, 30, count, seed=seed + 1)
    widths = s3d.vary(width, 9, count, seed=seed + 2)
    tilts = s3d.vary(tilt, 12, count, seed=seed + 3)
    leaves = [s3d.at(leaf_bundle(seed + 100 + i, L, W, 22, 28, 13, '#78a934', 7), on=f.turn(rx=T)) for i, (f, L, W, T) in enumerate(zip(sites, lengths, widths, tilts))]
    return s3d.group('inner_leaf_blades', *leaves)

def emerging_leaf_blades(seed, count=2, length=231, width=31, tilt=14):
    sites = s3d.ring(count, 3, start=107).jitter(rz=18, seed=seed)
    lengths = s3d.vary(length, 25, count, seed=seed + 1)
    tilts = s3d.vary(tilt, 9, count, seed=seed + 2)
    leaves = [s3d.at(leaf_bundle(seed + 100 + i, L, width, 16, 15, 4, '#b4cf4a', 5), on=f.turn(rx=T)) for i, (f, L, T) in enumerate(zip(sites, lengths, tilts))]
    return s3d.group('emerging_leaf_blades', *leaves)
