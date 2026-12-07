# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-5ff825eab356a30d793c   sand3d 1.7.0
# Domain / family / style: crafted-natural / handmade-wooden-tools / low-poly
# Triangles: 146   semantic score: 1.0
# Entry function: dark_beach_walking_stick()
# Prompt: Walking stick, I’d like a dark beach style, low-poly and sharply angular. Could its silhouette stay slender?

import sand3d as s3d
import numpy as np


def dark_beach_walking_stick(seed=0):
    wood = driftwood_body_part(seed=seed + 1)
    return s3d.assembly("dark_beach_walking_stick", wood)


def driftwood_body_part(seed=1):
    s3d.facets(4, smooth=False)
    shaft = s3d.at(weathered_shaft_part(seed=seed + 1), z=24)
    crook = s3d.at(angular_crook_part(seed=seed + 2), z=890)
    foot = flared_foot_part(seed=seed + 3)
    body = s3d.join(shaft, crook, foot)
    s3d.material(body, "bark", color=driftwood_color, roughness=0.96)
    return body


def weathered_shaft_part(seed=2, height=886, lower_w=19, upper_w=27):
    shaft = s3d.loft("weathered_shaft", 
        s3d.station(0, lower_w, lower_w-1, n=4),
        s3d.station(height*0.07, lower_w-2, lower_w-3, x=-1, n=4),
        s3d.station(height*0.27, lower_w+1, lower_w-1, x=-3, y=1, n=4),
        s3d.station(height*0.53, upper_w-4, upper_w-6, x=4, y=-1, n=4),
        s3d.station(height*0.79, upper_w-2, upper_w-4, x=-2, y=1, n=4),
        s3d.station(height, upper_w, upper_w-2, n=4))
    return shaft


def angular_crook_part(seed=3, rise=116, reach=125, diameter=27, terminal=49):
    path = [(0,0,0), (0,0,rise*0.52), (reach*0.22,0,rise*0.93),
            (reach*0.62,0,rise), (reach*0.94,0,rise*0.79),
            (reach,0,rise*0.79-terminal)]
    crook = s3d.wire("angular_crook", path, d=[(0,diameter),(0.7,diameter-2),(1,diameter-9)])
    return crook


def flared_foot_part(seed=4, width=48, depth=40, height=34, neck=19):
    foot = s3d.loft("flared_flat_cut_foot",
        s3d.station(0,width,depth,n=4),
        s3d.station(height*0.2,width-7,depth-5,n=4),
        s3d.station(height,neck,neck-1,n=4))
    return foot


def driftwood_color(x,y,z):
    noise = s3d.noise(x/8,y/9,z/71,seed=67)
    weather = np.clip(0.5 + 0.5*noise,0,1)
    charcoal = np.array([0.065,0.073,0.080])
    slate = np.array([0.245,0.252,0.247])
    return charcoal + weather[...,None]*(slate-charcoal)
