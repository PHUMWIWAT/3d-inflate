# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-9ebd1f5928f880743e0d   sand3d 1.7.0
# Domain / family / style: succulents-cacti / odd-succulents / low-poly
# Triangles: 1290   semantic score: 1.0
# Entry function: lithops_desert_colony()
# Prompt: Lithops arranged as a bounded group on a generous area of bare soil, earth, or rock, in the overgrown desert. Keep their forms flat and angular. Low-poly, please.

import sand3d as s3d
import random
import numpy as np


def lithops_desert_colony(seed=0):
    s3d.facets(6, smooth=False)
    ground = bare_desert_ground(seed=seed + 1)
    colony = lithops_colony(ground, seed=seed + 10)
    stones = scattered_desert_stones(ground, seed=seed + 500)
    return s3d.assembly('lithops_desert_colony', ground, colony, stones)


def bare_desert_ground(seed=1, width=145, depth=125, height=6, edge=8):
    rng = random.Random(seed)
    outline = [(-width/2+edge,-depth/2), (width/2-edge,-depth/2), (width/2,-depth/2+edge*2), (width/2,depth/2-edge), (width/2-edge*2,depth/2), (-width/2+edge,depth/2), (-width/2,depth/2-edge*2), (-width/2,-depth/2+edge)]
    points = [(x,y,0) for x,y in outline]
    points += [(x,y,height+rng.uniform(-0.5,0.5)) for x,y in outline]
    points += [(0,0,height+0.5)]
    earth = s3d.hull('bare_red_desert_earth', points)
    def earth_color(x,y,z):
        patches = s3d.noise(x/24,y/24,z/24,seed=seed + 1)
        return np.stack((0.49+patches*0.07,0.275+patches*0.045,0.18+patches*0.025),axis=-1)
    s3d.material(earth, 'soil', color=earth_color, roughness=1)
    return earth


def lithops_colony(ground, seed=10, burial=1.6):
    # x, y, width, depth, height, cleft rotation, palette
    plants = [(-10,-1,23,20,21,18,0), (13,1,21,19,18,71,1), (-29,-4,16,16,14,-24,2), (32,4,16,15,14,39,0), (-22,-21,19,17,16,104,2), (0,-22,21,18,18,-9,1), (21,-18,17,16,14,56,0), (-21,20,20,18,16,-42,1), (1,21,21,19,18,29,2), (23,22,16,15,12,88,0)]
    parts = []
    for i,(x,y,w,d,h,angle,palette) in enumerate(plants):
        site = s3d.snap(ground,[s3d.Frame((x,y,40))],direction='-Z')[0]
        plant = lithops_pair(seed=seed + i*11, width=w, depth=d, height=h, palette=palette)
        parts.append(s3d.at(plant,x=x,y=y,z=site.origin.z-burial,rz=angle))
    return s3d.group('crowded_lithops_colony',parts)


def lithops_pair(seed=10, width=23, depth=20, height=21, palette=0, cleft=0.9):
    rng = random.Random(seed)
    colors = ['#929B80','#A39A8C','#AE9669']
    base = s3d.loft('short_buried_shared_base',s3d.station(0,width*0.48,depth*0.58),s3d.station(height*0.3,width*0.73,depth*0.8))
    s3d.material(base,'leaf',color=colors[palette],roughness=0.95)
    lobe = lithops_lobe(seed=seed+1,width=width,depth=depth,height=height,cleft=cleft,palette=palette)
    twin = s3d.transform(s3d.copy(lobe),mirror='x')
    twin = s3d.scale(twin,(1,rng.uniform(0.94,1.02),rng.uniform(0.92,0.98)))
    return s3d.group('paired_cleft_lithops',base,lobe,twin)


def lithops_lobe(seed=11, width=23, depth=20, height=21, cleft=0.9, palette=0):
    rng = random.Random(seed)
    ring = [(cleft/2,-depth*0.34),(width*0.26,-depth*0.49),(width*0.48,-depth*0.24),(width*0.47,depth*0.25),(width*0.25,depth*0.49),(cleft/2,depth*0.34)]
    cx = width*0.22
    bottom = [(cx+(x-cx)*0.64,y*0.7,0) for x,y in ring]
    shoulder = [(x,y,height*0.61) for x,y in ring]
    crown = [(cx+(x-cx)*0.87,y*0.89,height+rng.uniform(-height*0.006,0)) for x,y in ring]
    crown.append((cx,0,height*1.015))
    solid = s3d.hull('six_sided_fleshy_lobe', bottom+shoulder+crown)
    palettes = [(0.57,0.61,0.49),(0.64,0.60,0.54),(0.68,0.58,0.40)]
    tint = np.array(palettes[palette])
    def skin_color(x,y,z,n):
        top = (n[2]>0.55) & (z>height*0.8)
        mottling = np.sin(x/width*31+y/depth*23+seed*1.7)
        factor = np.where(top & (mottling>0.35),0.48,np.where(top,1.01,0.91))
        return np.clip(factor[...,None]*tint,0,1)
    s3d.material(solid,'leaf',color=skin_color,roughness=1)
    return solid


def scattered_desert_stones(ground, seed=500, count=33, width=133, depth=113):
    sites = s3d.scatter(count,(width,depth,0.1),seed=seed+1)
    kept = [f for f in sites if (f.origin.x/43)**2+(f.origin.y/34)**2>1]
    rng = random.Random(seed+2)
    stones = []
    for i,f in enumerate(kept):
        x,y = f.origin.x,f.origin.y
        hit = s3d.snap(ground,[s3d.Frame((x,y,40))],direction='-Z')
        if hit:
            size = rng.uniform(3,8)
            stone = desert_stone(seed=seed + 10 + i, size=size)
            stones.append(s3d.at(stone,x=x,y=y,z=hit[0].origin.z-size*0.15,rz=rng.uniform(0,360)))
    return s3d.group('sparse_scattered_angular_stones',stones)


def desert_stone(seed=510, size=5):
    rng = random.Random(seed)
    frames = s3d.ring(6,size/2).jitter(x=size*0.1,y=size*0.1,seed=seed+1)
    points = [(f.origin.x,f.origin.y,0) for f in frames]
    points += [(f.origin.x*0.64,f.origin.y*0.64,size*rng.uniform(0.35,0.65)) for f in frames]
    rock = s3d.hull('angular_desert_stone',points)
    color = rng.choice(['#8B7057','#675747','#A38768','#6C554A'])
    s3d.material(rock,'rock',color=color,roughness=1)
    return rock
