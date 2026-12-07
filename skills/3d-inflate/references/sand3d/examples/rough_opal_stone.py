# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-52b6ee4f0b4d2d836303   sand3d 1.7.0
# Domain / family / style: rocks-minerals-crystals / gemstones / low-poly
# Triangles: 48   semantic score: 1.0
# Entry function: rough_opal_stone()
# Prompt: Opal rough stone, low-poly with flat, angular forms—could its facets feel crisp and distinct? Keep it as a single stone.

import sand3d as s3d
import numpy as np
import itertools


def rough_opal_stone(seed=0):
    stone = opal_stone(seed=seed + 1)
    return s3d.assembly("rough_opal_stone", stone)


def opal_stone(seed=1, width=112, depth=86, height=92, plane_jitter=0.045):
    s3d.facets(6, smooth=False)
    rng = np.random.default_rng(seed)
    # Unequal fracture planes, not rings of a gemstone cut. The last plane is the foot.
    planes = np.array([
        [1, 0.14, 0.12, 1.0],
        [-1, -0.10, 0.18, 1.0],
        [0.12, 1, 0.06, 1.0],
        [-0.16, -1, 0.20, 1.0],
        [0.17, -0.13, 1, 1.0],
        [0.88, 0.65, 0.64, 1.49],
        [-0.79, 0.72, 0.52, 1.40],
        [0.74, -0.80, 0.65, 1.43],
        [-0.85, -0.64, 0.88, 1.43],
        [0.60, 0.95, -0.64, 1.46],
        [-0.88, 0.63, -0.70, 1.40],
        [0.94, -0.66, -0.54, 1.42],
        [-0.76, -0.90, -0.65, 1.47],
        [0.06, 0.16, 1, 0.96],
        [0, 0, -1, 0.87]
    ], dtype=float)
    planes[:-1, 3] += rng.uniform(-plane_jitter, plane_jitter, len(planes)-1)
    points = []
    for ids in itertools.combinations(range(len(planes)), 3):
        rows = planes[list(ids)]
        if abs(np.linalg.det(rows[:, :3])) < 1e-8:
            continue
        p = np.linalg.solve(rows[:, :3], rows[:, 3])
        if np.all(planes[:, :3] @ p <= planes[:, 3] + 1e-7):
            points.append(p)
    vertices = np.array(points)
    lo, hi = vertices.min(axis=0), vertices.max(axis=0)
    vertices = (vertices-lo)/(hi-lo)*np.array([width, depth, height])
    vertices[:, :2] -= np.array([width, depth])/2
    stone = s3d.hull("opal_fracture", [tuple(p) for p in vertices])
    s3d.material(stone, "plastic", color=opal_colours, roughness=0.36,
                 transmission=0, ior=1.46, metallic=0)
    return stone


def opal_colours(x, y, z, n):
    # Each fracture receives its own body colour; selected fractures show muted play-of-colour.
    ivory = (n[0] > 0.85) | ((n[2] > 0.8) & (n[0] > 0.1))
    base = np.where(ivory[:, None],
                    np.array([0.63, 0.60, 0.53]), np.array([0.51, 0.63, 0.70]))
    turquoise = (n[0] > 0.3) & (n[1] < -0.25) & (n[2] > 0.15)
    green = (n[0] > 0.3) & (n[1] < -0.25) & (n[2] < -0.15)
    violet = (n[0] > 0) & (n[0] < 0.1) & (n[2] > 0.8)
    base = np.where(turquoise[:, None], np.array([0.20, 0.57, 0.58]), base)
    base = np.where(green[:, None], np.array([0.46, 0.63, 0.48]), base)
    base = np.where(violet[:, None], np.array([0.64, 0.53, 0.61]), base)
    return base
