# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-a4bdab7efc55b82359f8   sand3d 1.7.0
# Domain / family / style: other-plants / epiphytes-and-air-plants / low-poly
# Triangles: 4524   semantic score: 1.0
# Entry function: angular_air_plant_cluster()
# Prompt: Air plant clustered in several irregular sizes and orientations, its form flat and angular in low-poly style.

import sand3d as s3d
import numpy as np


def angular_air_plant_cluster(seed=0):
    s3d.facets(4, smooth=False)
    large = s3d.at(rosette_part(seed=seed + 101, size=1.0, lean=12), x=-5, y=15, rz=15)
    medium = s3d.at(rosette_part(seed=seed + 202, size=0.69, lean=-18), x=-70, y=-30, rz=148)
    small = s3d.at(rosette_part(seed=seed + 303, size=0.53, lean=22), x=75, y=-28, rz=-37)
    return s3d.assembly('angular_sage_air_plant_cluster', large, medium, small)


def rosette_part(seed=0, size=1, lean=12, basal_radius=7):
    heart = basal_heart()
    # Count, root height, outward reach, rise, tip height, strap width, azimuth.
    tiers = [(8, 4, 72, 24, -4, 12, 8),
             (10, 7, 95, 65, 12, 13, 23),
             (9, 10, 76, 108, 65, 11, 4),
             (7, 13, 37, 151, 133, 9, 31)]
    leaves = []
    for tier, (count, root_z, reach, rise, tip_z, width, turn) in enumerate(tiers):
        sites = s3d.ring(count, basal_radius, start=turn).jitter(rz=11, seed=seed + tier * 10 + 1)
        lengths = s3d.vary(1, 0.16, count, seed=seed + tier * 10 + 2)
        widths = s3d.vary(width, width * 0.16, count, seed=seed + tier * 10 + 3)
        spreads = s3d.vary(1, 0.18, count, seed=seed + tier * 10 + 4)
        for k, (site, length, blade_width, spread) in enumerate(zip(sites, lengths, widths, spreads)):
            tip = tip_z if tier == 0 else tip_z * length
            leaf = strap_leaf(reach=reach * spread, rise=rise * length, tip_z=tip,
                              width=blade_width, lean=lean, seed=seed + 100 + tier * 20 + k,
                              glowing=(k % 4 == 1 and tier != 0))
            leaves.append(s3d.at(leaf, on=site.move(z=root_z)))
    plant = s3d.group('rosette', heart, leaves)
    return s3d.scale(plant, size)


def basal_heart(diameter=22, height=22):
    core = s3d.loft('overlapping_basal_heart',
                     s3d.station(0, diameter * 0.55, diameter * 0.65),
                     s3d.station(height * 0.4, diameter, diameter * 0.9),
                     s3d.station(height, diameter * 0.5, diameter * 0.5))
    s3d.material(core, 'leaf', color='#526c60', roughness=0.95)
    return core


def strap_leaf(reach=90, rise=100, tip_z=50, width=11, thickness=1.1, lean=12, seed=0, glowing=False):
    # Horizontal diamond sections form a thin, keeled strap, not a round stem.
    ratios = [(0, 0, 0.44), (0.10, 0.30, 1), (0.32, 0.68, 0.92),
              (0.60, 0.94, 0.64), (0.83, 1, 0.34), (1, 0, 0)]
    stations = []
    ridge = []
    for i, (outward, upward, breadth) in enumerate(ratios):
        z = tip_z if i == len(ratios) - 1 else upward * rise
        x = reach * outward + lean * z / 160
        y = reach * 0.06 * outward * outward
        stations.append(s3d.station(z, thickness * breadth, width * breadth, x=x, y=y))
        ridge.append((x + thickness * breadth / 2 + 0.12, y, z))
    blade = s3d.loft('angular_tapered_strap', *stations, tip='sharp')
    tint = s3d.vary(0, 0.035, 1, seed=seed + 1)[0]
    def frosted_colour(x, y, z, n, u):
        base = np.array([0.32, 0.46, 0.42])
        sage = np.array([0.58, 0.67, 0.60]) + tint
        tip = np.array([0.77, 0.82, 0.72]) + tint / 2
        lower = np.clip(u / 0.48, 0, 1)[..., None]
        upper = np.clip((u - 0.58) / 0.42, 0, 1)[..., None]
        body = base * (1 - lower) + sage * lower
        return body * (1 - upper) + tip * upper
    s3d.material(blade, 'leaf', color=frosted_colour, roughness=0.92)
    if not glowing:
        return s3d.group('strap_leaf', blade)
    vein = s3d.wire('restrained_mint_vein', ridge[1:-1], d=0.38)
    s3d.material(vein, 'plastic', color='#a0f2d2', roughness=0.7, emission=0.55)
    return s3d.group('strap_leaf_with_vein', blade, vein)
