# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-8f0dab389f0998060161   sand3d 1.7.0
# Domain / family / style: ice-snow / glacial-forms / low-poly
# Triangles: 30   semantic score: 1.0
# Entry function: young_ice_stalagmite()
# Prompt: Ice stalagmite, young, with a flat angular form. Keep it low-poly.

import sand3d as s3d
import numpy as np


def young_ice_stalagmite(seed=0):
    ice = ice_stalagmite_volume(seed=seed + 1)
    return s3d.assembly("young_ice_stalagmite", ice)


def ice_stalagmite_volume(seed=1, width=280, depth=240, height=480, count=5, shoulder=0.29, narrowing=0.68, tip_x=20, tip_y=-10):
    s3d.facets(4, smooth=False)
    foot = s3d.ring(count, 1, start=18).jitter(x=0.08, y=0.06, seed=seed + 1)
    upper = s3d.ring(count, 1, start=24).jitter(x=0.06, y=0.08, z=0.055, seed=seed + 2)
    points = [(f.origin.x * width / 2, f.origin.y * depth / 2, 0) for f in foot]
    points += [(f.origin.x * width * narrowing / 2 + tip_x * shoulder,
                f.origin.y * depth * narrowing / 2 + tip_y * shoulder,
                height * (shoulder + f.origin.z)) for f in upper]
    points += [(tip_x, tip_y, height)]
    ice = s3d.hull("angular_ice", points)
    def ice_colour(x, y, z):
        frost = np.clip(0.5 + 2 * s3d.noise(x / width * 2, y / depth * 2, z / height * 2, seed=seed + 3), 0, 1)
        return np.stack((0.48 + 0.40 * frost, 0.68 + 0.26 * frost, 0.83 + 0.14 * frost), axis=-1)
    s3d.material(ice, "glass", color=ice_colour, roughness=0.32, transmission=0.46, ior=1.31, absorb="#b5d8ee", absorb_distance=width)
    milk = s3d.at(milky_ice_patch(seed=seed + 4, width=width * 0.40, depth=depth * 0.43, height=height * 0.32), x=-tip_x / 2, z=height * 0.12)
    return s3d.group("ice_stalagmite_volume", ice, milk)


def milky_ice_patch(seed=5, width=112, depth=103.2, height=153.6, vertices=9):
    sites = s3d.scatter(vertices, (width, depth, height), surface=True, seed=seed)
    patch = s3d.hull("enclosed_milky_patch", [(f.origin.x, f.origin.y, f.origin.z + height / 2) for f in sites])
    s3d.material(patch, "glass", color="#dcecf3", roughness=0.65, transmission=0.12, ior=1.31)
    return patch
