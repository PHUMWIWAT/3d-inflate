# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-55383f4d3edfffaab06c   sand3d 1.7.0
# Domain / family / style: grasses-reeds-cereals / small-grain-cereals / low-poly
# Triangles: 282   semantic score: 0.9166666666666666
# Entry function: wet_wheat_grain()
# Prompt: Grain of wheat, wet and low-poly, in flat angular forms — keep its silhouette crisp.

import sand3d as s3d
import numpy as np


def wet_wheat_grain(seed=0):
    grain = s3d.at(wheat_kernel(seed=seed + 1), z=0, anchor="-Z")
    return s3d.assembly("wet_wheat_grain", grain)


def wheat_kernel(seed=1, length=7.0, width=3.3, height=2.7, groove_width=0.82, groove_depth=1.05):
    s3d.facets(6, smooth=False)
    half = length / 2
    grain = s3d.body("wheat_kernel", plan=[(-half, width * 0.12), (-half * 0.78, width * 0.69), (-half * 0.38, width * 0.97), (half * 0.18, width), (half * 0.66, width * 0.76), (half * 0.94, width * 0.28), (half, width * 0.09)], top=[(-half, height * 0.32), (-half * 0.78, height * 0.74), (-half * 0.38, height * 0.98), (half * 0.18, height), (half * 0.66, height * 0.79), (half * 0.94, height * 0.38), (half, height * 0.27)], bottom=[(-half, height * 0.25), (-half * 0.78, height * 0.07), (-half * 0.38, 0), (half * 0.18, 0), (half * 0.66, height * 0.04), (half * 0.94, height * 0.22), (half, height * 0.24)], n=2.6)
    tool = crease_cutter(length=length, width=groove_width, top=height, depth=groove_depth)
    grain = s3d.cut(grain, tool)
    grain = s3d.chamfer(grain, 0.035)
    s3d.material(grain, "glossy_plastic", color=kernel_colour, roughness=0.11, metallic=0, ior=1.9)
    beads = surface_water(grain, seed=seed + 1)
    return s3d.group("wet_kernel", grain, beads)


def crease_cutter(length=7.0, width=0.82, top=2.7, depth=1.05):
    reach = length * 0.46
    rim = top + depth
    stations = [(-reach, -width * 0.12, top * 0.81), (-reach * 0.4, width * 0.06, top - depth), (reach * 0.45, -width * 0.07, top - depth * 0.94), (reach, width * 0.12, top * 0.74)]
    points = []
    for y, drift, floor in stations:
        points.extend([(drift, y, floor), (drift - width, y, rim), (drift + width, y, rim)])
    return s3d.hull("longitudinal_crease_tool", points)


def kernel_colour(x, y, z):
    inner = np.clip(1 - np.abs(x) / 0.55, 0, 1) * np.clip((z - 1.2) / 0.45, 0, 1)
    base = np.array([0.70, 0.39, 0.10])
    amber = np.array([0.40, 0.18, 0.035])
    return base + inner[..., None] * (amber - base)


def surface_water(kernel, seed=2, diameter=0.3, height=0.11):
    probes = s3d.Frames([s3d.Frame((-0.82, -1.15, 4)), s3d.Frame((0.9, 0.25, 4)), s3d.Frame((0.58, 1.55, 4))])
    sites = s3d.snap(kernel, probes, direction="-Z")
    bead = s3d.dome("adhering_clear_water", diameter, height)
    s3d.material(bead, "water", color="#ffffff", roughness=0.035, ior=1.333)
    beads = s3d.at(bead, on=sites, scale=s3d.vary(1, 0.25, len(sites), seed=seed))
    return s3d.group("surface_moisture", beads)
