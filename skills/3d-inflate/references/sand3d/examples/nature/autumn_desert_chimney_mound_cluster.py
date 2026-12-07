# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-594d0d0c25a4870e9d17   sand3d 1.7.0
# Domain / family / style: inert-animal-products / mounds / low-poly
# Triangles: 1184   semantic score: 1.0
# Entry function: autumn_desert_chimney_mound_cluster()
# Prompt: Mound with a central shaft — a small autumn desert cluster, varied in size and orientation, with flat angular forms in low-poly style. Keep the silhouettes uneven.

import sand3d as s3d
import numpy as np
import random

def autumn_desert_chimney_mound_cluster(seed=0):
    rear = s3d.at(tall_rear_mound(seed=seed + 11), x=-250, y=500, rz=-8)
    left = s3d.at(short_left_mound(seed=seed + 23), x=-1150, y=-500, rz=17)
    right = s3d.at(medium_right_mound(seed=seed + 37), x=850, y=-450, rz=-24)
    return s3d.assembly('autumn_desert_chimney_mound_cluster', rear, left, right)

def tall_rear_mound(seed=0):
    return earthen_mound('tall_rear_mound', width=1550, depth=1400, height=2350, lean=(100, 110), tint=(0.68, 0.43, 0.22), seed=seed)

def earthen_mound(name, width, depth, height, lean, tint, seed=0):
    rng = random.Random(seed)
    levels = [(0, 0.87), (0.035, 1), (0.16, 0.84), (0.31, 0.53), (0.43, 0.33), (0.69, 0.245), (1, 0.27)]
    sections = []
    with s3d.facets(6, smooth=False):
        for u, bulk in levels:
            wobble = rng.uniform(-0.035, 0.035) * width if 0 < u < 1 else 0
            sections.append(s3d.station(z=u * height, w=width * bulk * rng.uniform(0.94, 1.06), d=depth * bulk * rng.uniform(0.94, 1.06), x=lean[0] * u + wobble, y=lean[1] * u - wobble / 2, n=2))
        earth = s3d.loft(name + '_continuous_earth', *sections, tip='sharp')
        bore = s3d.loft('deep_open_shaft', s3d.station(z=height * 0.51, w=width * 0.105, d=depth * 0.1, x=lean[0] * 0.51, y=lean[1] * 0.51), s3d.station(z=height * 0.73, w=width * 0.135, d=depth * 0.135, x=lean[0] * 0.73, y=lean[1] * 0.73), s3d.station(z=height * 1.12, w=width * 0.198, d=depth * 0.19, x=lean[0] * 1.12, y=lean[1] * 1.12), tip='sharp')
        earth = s3d.cut(earth, bore)
        rim_plane = s3d.Frame((lean[0], lean[1], height * 0.977), normal=(0.2, -0.13, 1))
        earth = s3d.split(earth, rim_plane, keep='below')
        chip = rim_chip(width * 0.075, height * 0.13)
        chip = s3d.at(chip, x=lean[0], y=lean[1] - depth * 0.12, z=height * 0.92, rz=22)
        earth = s3d.cut(earth, chip)
        s3d.material(earth, 'soil', color=clay_colours(tint, width, height, lean, seed + 1), roughness=1)
        probes = [s3d.Frame((-width * 0.22, -depth, height * 0.14)), s3d.Frame((width * 0.17, -depth, height * 0.28)), s3d.Frame((lean[0] * 0.72, -depth, height * 0.72))]
        hits = s3d.snap(earth, probes, direction='+Y')
        insets = []
        for i, hit in enumerate(hits):
            length = width * (0.13 if i < 2 else 0.1)
            groove = s3d.at(fissure(length=length, width=width * 0.009, depth=width * 0.014), on=hit.turn(rz=-18 if i % 2 else 24).offset(-width * 0.011))
            earth = s3d.cut(earth, groove)
            inset = s3d.at(fissure(length=length, width=width * 0.006, depth=width * 0.001), on=hit.turn(rz=-18 if i % 2 else 24).offset(-width * 0.009))
            s3d.material(inset, 'soil', color='#583a2b', roughness=1)
            insets.append(inset)
    return s3d.group(name, earth, insets)

def rim_chip(width, height):
    return s3d.hull('chipped_rim_tool', [(-width, -width, height), (width, -width, height), (width, width, height), (-width, width, height), (-width / 2, -width, 0), (width / 2, -width, 0), (0, width, height / 2)])

def clay_colours(tint, width, height, lean, seed):

    def colour(x, y, z, n):
        patch = s3d.noise(x / (width * 0.4), y / (width * 0.4), z / (height * 0.32), seed=seed)
        variation = np.clip(0.92 + patch * 0.3, 0.66, 1.14)
        rgb = np.asarray(tint)[None, :] * variation[:, None]
        radial = n[0] * (x - lean[0] * z / height) + n[1] * (y - lean[1] * z / height)
        interior = (radial < -width * 0.025) & (z > height * 0.48)
        deep = np.clip((z / height - 0.5) * 0.35, 0, 0.16)
        dark = np.stack((0.16 + deep * 0.6, 0.105 + deep * 0.4, 0.073 + deep * 0.3), axis=-1)
        return np.where(interior[:, None], dark, np.clip(rgb, 0, 1))
    return colour

def fissure(length, width, depth):
    outline = s3d.poly([(-width / 2, -length / 2), (width / 2, -length / 2), (width * 2, -length * 0.14), (0, length * 0.12), (width, length * 0.32), (0, length / 2), (-width, length * 0.3), (-width * 1.5, length * 0.1), (width / 2, -length * 0.14)])
    return s3d.extrude('shallow_angular_fissure', outline, depth)

def short_left_mound(seed=0):
    return earthen_mound('short_left_mound', width=1200, depth=1100, height=1450, lean=(-155, -30), tint=(0.64, 0.32, 0.18), seed=seed)

def medium_right_mound(seed=0):
    return earthen_mound('medium_right_mound', width=1350, depth=1250, height=1800, lean=(165, -105), tint=(0.64, 0.36, 0.22), seed=seed)
