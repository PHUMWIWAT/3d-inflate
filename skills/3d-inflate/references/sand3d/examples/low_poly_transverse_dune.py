# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-40a4f2de19da84dc92a2   sand3d 1.7.0
# Domain / family / style: landforms-terrain / dunes-and-sand-forms / low-poly
# Triangles: 770   semantic score: 1.0
# Entry function: low_poly_transverse_dune()
# Prompt: Transverse dune, with a ridged, angular form and shaped terrain with relief. Keep it low-poly.

import sand3d as s3d
import numpy as np


def low_poly_transverse_dune(seed=0):
    terrain = sandy_terrain(seed=seed + 1)
    terrain = transverse_dune_relief(terrain, seed=seed + 2)
    terrain = wind_carved_troughs(terrain, seed=seed + 3)
    terrain = sand_finish(terrain, seed=seed + 4)
    return s3d.assembly("low_poly_transverse_dune", terrain)


def sandy_terrain(seed=1, width=64000, depth=50000, base=1100, mesh=3200, bend=2200):
    s3d.facets(4, smooth=False)
    ground = s3d.box("continuous_sandy_ground", width, depth, base)
    def crest_warp(x, y, z):
        wave = np.interp(x, np.linspace(-width/2, width/2, 9), [0, -.6, .5, -.3, .9, .2, -.8, .6, 0])
        envelope = np.maximum(0, 1 - (y / (depth/2))**2)
        return wave * envelope
    ground = s3d.displace(ground, bend, 1000, noise=crest_warp, direction="+Y", faces="top", step=mesh)
    def low_relief(x, y, z):
        broad = s3d.noise(x / 11500, y / 10000, z*0, seed=seed)
        return .45 + .4*broad
    ground = s3d.displace(ground, 950, 1000, noise=low_relief, direction="+Z", faces="top", step=0)
    return ground


def transverse_dune_relief(ground, seed=2, width=64000, depth=50000, bend=2200, height=10700, wind_run=30000, lee_run=15800):
    def dune_height(x, y, z):
        knots = np.linspace(-width/2, width/2, 9)
        wave = np.interp(x, knots, [0, -.6, .5, -.3, .9, .2, -.8, .6, 0])
        # The construction grid's centre row bends with the crest itself.
        q = y - bend*wave
        peaks = np.interp(x, knots, [0, .63, .88, .98, .86, 1, .91, .68, 0])
        windward = np.clip(1 + q / wind_run, 0, 1)
        lee = np.clip(1 - q / lee_run, 0, 1)
        profile = np.where(q <= 0, windward**1.25, lee)
        return np.clip(peaks * profile, 0, 1)
    return s3d.displace(ground, height, 1000, noise=dune_height, direction="+Z", faces="top", step=0)


def wind_carved_troughs(ground, seed=3, depth=700, spacing=12500, width=2000):
    def erosion(x, y, z):
        # Shallow angular channels diverge beyond the slip-face toe.
        course = x + .24*(y-15000) + 700*s3d.noise(x/15000, y/14000, z*0, seed=seed)
        distance = np.abs((course + spacing/2) % spacing - spacing/2)
        notch = np.maximum(0, 1-distance/width)
        lee_mask = np.clip((y-10000)/6500, 0, 1)
        edge_mask = np.clip((np.abs(x)-22000)/8000, 0, 1)
        basins = np.maximum(0, 1-np.abs(y-19000)/6500)
        return -np.clip(notch * np.maximum(lee_mask, edge_mask) * basins, 0, 1)
    return s3d.displace(ground, depth, 1000, noise=erosion, direction="+Z", faces="top", step=0)


def sand_finish(ground, seed=4, width=64000, bend=2200):
    def sand_color(x, y, z):
        wave = np.interp(x, np.linspace(-width/2, width/2, 9), [0, -.6, .5, -.3, .9, .2, -.8, .6, 0])
        q = y-bend*wave
        lee = (q>0) & (z>2600)
        variation = .035*s3d.noise(x/6800, y/5100, z/4000, seed=seed)
        light_sand = np.array([.77, .57, .31])
        amber_sand = np.array([.65, .40, .17])
        palette = np.where(lee[...,None], amber_sand, light_sand)
        pale = np.clip((z-8000)/6000, 0, .35)
        palette = palette + pale[...,None]*np.array([.21, .24, .25])
        palette = palette + variation[...,None]
        edge = z<1000
        return np.clip(np.where(edge[...,None], palette*np.array([.87,.83,.76]), palette), 0, 1)
    s3d.material(ground, "sand", color=sand_color, roughness=1)
    s3d.smooth(ground, 0)
    return ground
