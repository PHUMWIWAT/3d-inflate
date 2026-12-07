# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-8048bad7a0ab6601f728   sand3d 1.7.0
# Domain / family / style: botanical-parts / branches-and-twigs / low-poly
# Triangles: 1824   semantic score: 1.0
# Entry function: bare_forked_branch_cluster()
# Prompt: Forked branch, low-poly and flat-angular, in a small cluster of irregular sizes and orientations. Could the little ground patch be bare soil?

import sand3d as s3d
import numpy as np

def bare_forked_branch_cluster(seed=0):
    s3d.facets(6, smooth=False)
    ground = bare_soil_patch(seed=seed + 1)
    sites = s3d.snap(ground, [s3d.Frame((-280, 160, 400)), s3d.Frame((330, 110, 400)), s3d.Frame((-10, -290, 400))], direction='-Z')
    tall = s3d.at(forked_branch_tall(seed=seed + 11), on=sites[0].turn(ry=-14, rz=18).offset(-22))
    medium = s3d.at(forked_branch_medium(seed=seed + 23), on=sites[1].turn(ry=22, rz=-24).offset(-22))
    short = s3d.at(forked_branch_short(seed=seed + 37), on=sites[2].turn(rx=24, ry=-8, rz=-40).offset(-22))
    return s3d.assembly('bare_forked_branch_cluster', ground, tall, medium, short)

def bare_soil_patch(seed=1, width=1550, depth=1160, height=115):
    outline = s3d.ring(11, 1).jitter(rz=8, seed=seed)
    radii = s3d.vary(1, 0.17, len(outline), seed=seed + 1)
    pts = [(f.origin.x * width * r / 2, f.origin.y * depth * r / 2, height * 0.22) for f, r in zip(outline, radii)]
    pts += [(x * 0.87, y * 0.87, 0) for x, y, z in pts]
    crown = s3d.ring(7, 1, start=20).jitter(rz=10, seed=seed + 2)
    rises = s3d.vary(height * 0.77, height * 0.2, len(crown), seed=seed + 3)
    pts += [(f.origin.x * width * 0.31, f.origin.y * depth * 0.31, h) for f, h in zip(crown, rises)]
    pts += [(0, 0, height)]
    soil = s3d.hull('bare_earth', pts)

    def soil_colour(x, y, z):
        v = s3d.noise(x / 290, y / 290, z / 290, seed=seed + 4)
        return np.stack((0.255 + 0.055 * v, 0.165 + 0.04 * v, 0.095 + 0.026 * v), axis=-1)
    s3d.material(soil, 'soil', color=soil_colour, roughness=1)
    return soil

def forked_branch_tall(seed=11):
    return forked_wood(seed=seed, length=1050, diameter=140, child_ratio=0.76, lean=40, droop=34, wander=25, children=2, levels=2)

def forked_wood(seed, length, diameter, child_ratio, lean, droop, wander, children, levels):
    axes = s3d.branches(length=length, d=diameter, levels=levels, children=children, attach=(0.64, 0.88), angle=lean, azimuth=151, length_ratio=child_ratio, diameter_ratio=0.57, tip_ratio=0.025, jitter=0.24, seed=seed, wander=wander, droop=droop, step=length / 7)
    pieces = []

    def bark_colour(x, y, z):
        broad = s3d.noise(x / 170, y / 170, z / 270, seed=seed + 1)
        return np.stack((0.3 + 0.092 * broad, 0.176 + 0.057 * broad, 0.087 + 0.031 * broad), axis=-1)
    for axis in axes:
        branch = s3d.wire(axis.name, axis.path, axis.d, tip='sharp')
        s3d.material(branch, 'bark', color=bark_colour, roughness=0.96)
        pieces.append(branch)
    return s3d.group('forked_wood', *pieces)

def forked_branch_medium(seed=23):
    return forked_wood(seed=seed, length=760, diameter=112, child_ratio=0.78, lean=45, droop=43, wander=30, children=2, levels=2)

def forked_branch_short(seed=37):
    return forked_wood(seed=seed, length=510, diameter=100, child_ratio=0.76, lean=49, droop=45, wander=28, children=2, levels=1)
