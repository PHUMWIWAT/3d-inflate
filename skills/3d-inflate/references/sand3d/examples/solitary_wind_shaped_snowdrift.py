# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-0dd7dc21a72840cbe901   sand3d 1.7.0
# Domain / family / style: ice-snow / snow-forms / low-poly
# Triangles: 70   semantic score: 1.0
# Entry function: solitary_wind_shaped_snowdrift()
# Prompt: Snowdrift, low-poly and made of flat, angular forms. I’d love a single drift; could its outline feel gently wind-shaped?

import sand3d as s3d
import numpy as np


def solitary_wind_shaped_snowdrift(seed=0):
    drift = snowdrift_body(seed=seed + 1)
    return s3d.assembly("solitary_wind_shaped_snowdrift", drift)


def snowdrift_body(seed=1, length=4800, depth=2600, height=1050):
    s3d.facets(6, smooth=False)
    # Each section describes an unequal shoulder along the wind-bowed ridge.
    sections = [(-0.5, 0, 0, -0.05),
                (-0.38, 0.65, 0.40, -0.06),
                (-0.20, 0.94, 0.79, -0.03),
                (0, 1, 1, 0),
                (0.20, 0.88, 0.92, 0.04),
                (0.38, 0.56, 0.55, 0.07),
                (0.5, 0, 0, 0.09)]
    # From the long, shallow windward apron over the crest to the short lee.
    cross_section = [(-0.5, 0), (-0.33, 0.31), (-0.07, 0.78),
                     (0.25, 1), (0.37, 0.88), (0.47, 0.38), (0.5, 0)]
    points = [(length * x, depth * (shift + width * y), height * rise * z)
              for x, width, rise, shift in sections for y, z in cross_section]
    drift = s3d.hull("snowdrift_body", points)
    def snow_colour(x, y, z):
        altitude = np.clip(z / height, 0, 1)
        variation = s3d.noise(x / (length / 2), y / depth, z / height, seed=seed)
        low = np.array([0.43, 0.51, 0.59])
        high = np.array([0.68, 0.69, 0.67])
        t = np.clip(0.26 + 0.74 * altitude + 0.10 * variation, 0, 1)
        return low + t[:, None] * (high - low)
    s3d.material(drift, "snow", color=snow_colour, roughness=1, metallic=0, opacity=1, transmission=0)
    s3d.smooth(drift, angle=0)
    return drift
