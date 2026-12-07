# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-76ba7ef0035fb7fec1ef   sand3d 1.7.0
# Domain / family / style: succulents-cacti / globular-cacti / low-poly
# Triangles: 4748   semantic score: 1.0
# Entry function: euphorbia_obesa_cluster()
# Prompt: Euphorbia obesa, could you make a low-poly cluster of flat, angular forms in varied sizes and orientations? Keep it to the plants alone.

import sand3d as s3d
import math
import random
import numpy as np


def euphorbia_obesa_cluster(seed=0):
    large = s3d.at(ribbed_body(width=108, depth=103, height=108, lean=-5, seed=seed+11), x=-37, y=22, rz=8)
    medium = s3d.at(ribbed_body(width=88, depth=84, height=87, lean=4, seed=seed+23), x=49, y=27, rz=-13)
    front = s3d.at(ribbed_body(width=79, depth=75, height=74, lean=2, seed=seed+37), x=7, y=-43, rz=22)
    left = s3d.at(ribbed_body(width=49, depth=47, height=46, lean=-3, seed=seed+51), x=-68, y=-42, rz=-8)
    right = s3d.at(ribbed_body(width=52, depth=50, height=48, lean=3, seed=seed+67), x=69, y=-35, rz=31)
    return s3d.assembly('Euphorbia_obesa_cluster', large, medium, front, left, right)


def ribbed_body(width=108, depth=103, height=108, lean=-5, seed=0, ribs=8, valley=0.81):
    s3d.facets(4, smooth=False)
    rng = random.Random(seed)
    scales = s3d.vary(1,0.04,ribs,seed=seed+1)
    tone = rng.random()
    levels = [(0,0.43), (0.12,0.73), (0.35,0.96), (0.59,1), (0.79,0.90), (0.94,0.61), (1,0.25), (0.965,0.08)]
    outline = s3d.ring(ribs*4,1)
    rib_shape = [1,0.96,valley,0.96]
    sections = []
    for z, radius in levels:
        points = [(f.origin.x*width/2*radius*scales[i//4]*rib_shape[i%4], f.origin.y*depth/2*radius*scales[i//4]*rib_shape[i%4]) for i,f in enumerate(outline)]
        sections.append(s3d.at(s3d.poly(points),on=s3d.Frame((lean*z,0,height*z))))
    body = s3d.loft('ribbed_succulent', *sections, tip='sharp')
    s3d.material(body, 'leaf', color=lambda x,y,z: body_colour(x,y,z,width,depth,height,lean,tone,ribs), roughness=0.96)
    buds = rib_crest_buds(body,levels[2:6],width,depth,height,lean,scales,seed=seed+101)
    return s3d.group('obesa',body,buds)


def body_colour(x,y,z,width,depth,height,lean,tone,ribs):
    t=z/height
    angle = np.arctan2(y/depth,(x-lean*t)/width)
    stripe = (1-np.cos(angle*ribs))/2
    # Broad pigment belts at the lower and upper barrel, not fine surface texture.
    bands = np.exp(-((t-0.23)/0.06)**2)+np.exp(-((t-0.69)/0.06)**2)
    # Authored sRGB sage, olive and clay-red palette, with a blue shift between plants.
    sage = np.array([0.39,0.52,0.44])+tone*np.array([-0.06,-0.03,0.04])
    olive = np.array([0.33,0.40,0.25])
    rust = np.array([0.56,0.28,0.26])
    base = sage + stripe[...,None]*0.44*(olive-sage)
    return base + bands[...,None]*0.52*(rust-base)


def rib_crest_buds(body,rows,width,depth,height,lean,scales,seed=0,bud_d=1.5):
    rng = random.Random(seed)
    probes=[]
    for i,f in enumerate(s3d.ring(len(scales),1)):
        for z,r in rows:
            if rng.random()>0.15:
                probes.append(s3d.Frame((f.origin.x*width/2*r*scales[i]+lean*z, f.origin.y*depth/2*r*scales[i], height*z)))
    sites=s3d.snap(body,probes)
    bud=s3d.cone('muted_budding_point',bud_d,bud_d*0.38,d2=bud_d*0.6)
    s3d.material(bud,'bark',color='#80715a',roughness=1)
    buds=s3d.at(bud,on=sites)
    return s3d.group('rib_crest_buds',buds)
