# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-8d2eed9d3c25adccfc86   sand3d 1.7.0
# Domain / family / style: fungi / cup-and-jelly-fungi / low-poly
# Triangles: 3638   semantic score: 1.0
# Entry function: rufous_rubber_cup()
# Prompt: Rufous rubber cup, with flat, angular forms on a little patch of bare ground. Keep the look low-poly.

import sand3d as s3d
import numpy as np


def rufous_rubber_cup(seed=0):
    s3d.facets(4, smooth=False)
    earth = bare_soil_patch(seed=seed + 1)
    seat = s3d.snap(earth, [s3d.Frame((0, 0, 20))], direction='-Z')[0]
    base = s3d.at(short_stout_base(seed=seed + 2), on=seat.offset(-0.7))
    cup = s3d.at(asymmetric_cup_shell(seed=seed + 3), on=s3d.bbox(base, '+Z').offset(-3))
    return s3d.assembly('rufous_rubber_cup', earth, base, cup)


def bare_soil_patch(seed=1, radius=62, depth=4, sides=11):
    bottom = s3d.ring(sides, radius).jitter(x=4, y=3, seed=seed + 1)
    shoulder = s3d.ring(sides, radius - 9, start=8).offset(depth - 1).jitter(x=3, y=2, z=0.5, seed=seed + 2)
    center = s3d.ring(sides, radius / 2).offset(depth)
    soil = s3d.hull('bare_angular_earth', list(bottom) + list(shoulder) + list(center))
    def earth_color(x, y, z):
        q = s3d.noise(x / 13, y / 13, z / 13, seed=seed + 3)
        # Subdued earth RGB palette and small mineral colour variation.
        return np.stack((0.27 + q * 0.03, 0.21 + q * 0.02, 0.15 + q * 0.01), axis=-1)
    s3d.material(soil, 'soil', color=earth_color, roughness=1)
    return soil


def short_stout_base(seed=2, h=12, lower_r=10, upper_r=15, sides=9):
    foot = s3d.ring(sides, lower_r).jitter(x=1, y=1, seed=seed + 1)
    waist = s3d.ring(sides, lower_r + 1, start=5).offset(h / 2).jitter(x=1, y=1, seed=seed + 2)
    top = s3d.ring(sides, upper_r).offset(h).jitter(x=1, y=1, seed=seed + 3)
    stalk = s3d.hull('stout_rubbery_base', list(foot) + list(waist) + list(top))
    s3d.material(stalk, 'rubber', color='#41291f', roughness=0.94)
    return stalk


def asymmetric_cup_shell(seed=3, opening_x=5, opening_y=-2, grain_count=720):
    outer = cup_envelope(seed=seed + 1)
    sites = s3d.scatter(grain_count, outer, seed=seed + 2)
    side_sites = []
    for f in sites:
        p = f.origin
        tip = f.point(z=1)
        nz = tip.z - p.z
        radial = (tip.x - p.x) * p.x + (tip.y - p.y) * p.y
        if nz < 0.55 and radial > 0 and p.z > 3:
            side_sites.append(f.offset(-0.08))
    cavity = s3d.at(cup_cavity(seed=seed + 3), x=opening_x, y=opening_y)
    wall = s3d.cut(outer, cavity)
    def cup_color(x, y, z, n):
        inward = n[0] * (x - opening_x) + n[1] * (y - opening_y) < 0
        lining = inward | (n[2] > 0.7)
        q = s3d.noise(x / 14, y / 14, z / 14, seed=seed + 4)
        # Rufous lining and chocolate exterior RGB palettes, not baked lighting.
        warm = np.stack((0.54 + q * 0.03, 0.25 + q * 0.02, 0.13 + q * 0.01), axis=-1)
        dark = np.stack((0.24 + q * 0.02, 0.13 + q * 0.01, 0.09 + q * 0.01), axis=-1)
        return np.where(lining[:, None], warm, dark)
    s3d.material(wall, 'rubber', color=cup_color, roughness=0.96)
    grains = s3d.at(rubbery_granule(), on=s3d.Frames(side_sites), scale=s3d.vary(1, 0.4, len(side_sites), seed=seed + 5))
    return s3d.group('asymmetric_cup_shell', wall, grains)


def cup_envelope(seed=4, sides=11, rim_wander=5, rim_tilt=0.1):
    # Sculpted outer stations: height, X radius, Y radius, and lateral drift.
    sections = [(0, 11, 10, 0, 0), (5, 25, 22, -2, 1), (17, 37, 33, -2, 0), (30, 43, 38, 0, 0), (36, 42, 36, 1, 1)]
    points = []
    for k, (z, rx, ry, dx, dy) in enumerate(sections):
        is_rim = k == len(sections) - 1
        frames = s3d.ring(sides, rx).offset(z).jitter(x=4 if is_rim else 2, y=2, z=rim_wander if is_rim else (2 if k else 0), seed=seed + k + 1)
        points += [(f.origin.x + dx, f.origin.y * ry / rx + dy, f.origin.z + (rim_tilt * f.origin.x if is_rim else 0)) for f in frames]
    return s3d.hull('dark_outer_cup', points)


def cup_cavity(seed=5, sides=11):
    # Cavity stations round down to a substantial floor, then flare to an empty mouth.
    sections = [(8, 7, 6), (12, 21, 18), (21, 30, 26), (33, 34, 30), (55, 37, 33)]
    points = []
    for k, (z, rx, ry) in enumerate(sections):
        frames = s3d.ring(sides, rx, start=5).offset(z).jitter(x=0.7, y=0.7, z=0.5, seed=seed + k + 1)
        points += [(f.origin.x, f.origin.y * ry / rx, f.origin.z) for f in frames]
    return s3d.hull('recessed_bowl_tool', points)


def rubbery_granule(width=1.15, height=0.34):
    grain = s3d.dome('fine_rubbery_grain', d=width, h=height)
    s3d.material(grain, 'rubber', color='#4b2d20', roughness=1)
    return grain
