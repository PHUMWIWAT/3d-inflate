# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-c3e83c026d31c2dec51b   sand3d 1.7.0
# Domain / family / style: botanical-parts / cones-catkins-and-seed-heads / low-poly
# Triangles: 720   semantic score: 1.0
# Entry function: alien_helicopter_seed_cluster()
# Prompt: Helicopter seed cluster—small, varied in size and orientation, with flat, angular forms; low-poly, alien garden. Keep the arrangement compact.

import sand3d as s3d
import numpy as np


def alien_helicopter_seed_cluster(seed=0):
    s3d.facets(6, smooth=False)
    layout = [
        ((-5, -1, 0), 48, 1.0, -7.5),
        ((3, 2, 0), -72, 0.91, 12),
        ((-7, -5, 0), 149, 0.78, -7.5),
        ((7, -5, 0), -128, 0.84, 3),
        ((-7, 7, 0), 58, 0.67, 38),
    ]
    seeds = [s3d.at(helicopter_seed(seed=seed + 100 * (i + 1), wing_tilt=tilt), on=s3d.Frame(origin=position).turn(rz=turn), scale=size)
             for i, (position, turn, size, tilt) in enumerate(layout)]
    return s3d.assembly('alien_helicopter_seed_cluster', *seeds)


def helicopter_seed(seed=0, wing_tilt=0, shoulder_y=3.5, shoulder_z=4.0):
    body = seed_body(seed=seed + 1)
    wing_frame = s3d.Frame(origin=(0, shoulder_y, shoulder_z)).turn(rx=wing_tilt)
    wing = s3d.at(samara_wing(seed=seed + 2), on=wing_frame)
    ridge = s3d.at(attachment_ridge(seed=seed + 3), on=wing_frame)
    return s3d.group('helicopter_seed', body, wing, ridge)


def seed_body(seed=0, width=7.2, depth=9.5, height=7.0):
    drift = s3d.vary(0, 0.4, 1, seed=seed + 1)[0]
    body = s3d.loft('swollen_violet_seed',
        s3d.station(0, width * 0.43, depth * 0.46, y=-0.7),
        s3d.station(height * 0.22, width, depth, x=drift, y=-0.5),
        s3d.station(height * 0.64, width * 0.91, depth * 0.92, x=-drift),
        s3d.station(height, width * 0.37, depth * 0.44, y=1.5))
    s3d.material(body, 'leaf', color=seed_colour, roughness=0.87)
    return body


def seed_colour(x, y, z, n):
    shift = np.clip(0.5 + 0.5 * n[0], 0, 1)
    a = np.array([0.095, 0.035, 0.16])
    b = np.array([0.27, 0.085, 0.34])
    return a + shift[..., None] * (b - a)


def samara_wing(seed=0, length=30.0, width=10.5, thickness=0.65, fold=1.7):
    skew = s3d.vary(0, 0.65, 1, seed=seed + 1)[0]
    outline = [(-0.8, 0), (0.9, 0), (width * 0.39, length * 0.28),
               (width * 0.79, length * 0.77), (width * 0.74 + skew, length * 0.94),
               (width * 0.39, length), (-width * 0.17, length * 0.96),
               (-width * 0.21, length * 0.64)]
    points = [(x, y, z) for x, y in outline for z in (0, thickness)]
    points += [(width * 0.17, length * 0.47, thickness + fold),
               (width * 0.29, length * 0.80, thickness + fold * 0.7)]
    wing = s3d.hull('angular_turquoise_samara', points)
    s3d.material(wing, 'leaf', color=wing_colour, roughness=0.39)
    return wing


def wing_colour(x, y, z, n):
    shift = np.clip(0.50 + 2.4 * n[0] + 0.80 * n[1], 0, 1)
    violet = np.array([0.43, 0.12, 0.58])
    teal = np.array([0.025, 0.76, 0.66])
    return violet + shift[..., None] * (teal - violet)


def attachment_ridge(seed=0, length=12.5, width=1.5, height=1.15):
    ridge = s3d.wire('acid_lime_attachment_keel',
        [(0, -1.3, 0.6), (0.3, length * 0.33, height), (1.1, length * 0.75, height * 1.6), (1.7, length, height * 1.65)],
        d=[(0, width), (0.3, width * 0.9), (1, width * 0.14)])
    s3d.material(ridge, 'leaf', color='#c4ec3f', roughness=0.5)
    return ridge
