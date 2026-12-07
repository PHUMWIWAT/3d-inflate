# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-4a5ca5994624923fc4c2   sand3d 1.7.0
# Domain / family / style: aquatic-wetland-plants / floating-plants / low-poly
# Triangles: 4182   semantic score: 1.0
# Entry function: young_water_clover_swamp_patch()
# Prompt: water clover, young plants in irregular sizes and orientations, on a little patch with sparse tufts of grass and soil showing between them; give the flat, angular cluster a low-poly swamp natural look.

import sand3d as s3d
import numpy as np
import random


def young_water_clover_swamp_patch(seed=0):
    s3d.facets(4, smooth=False)
    soil = swamp_soil_patch(seed=seed + 1)
    specifications = [(-25,18,119,27,8,16),(-66,-27,80,23,-8,-23),(42,35,99,25,10,44),(27,-42,59,20,-5,9),(77,-7,41,16,5,61)]
    rng = random.Random(seed + 2)
    plants = []
    roots = []
    for i, (x,y,height,leaf,lean,turn) in enumerate(specifications):
        hits = s3d.snap(soil, [(x+rng.uniform(-3,3),y+rng.uniform(-3,3),180)], direction='-Z')
        if hits:
            root = s3d.Frame(hits[0].origin).offset(-0.5)
            roots.append(root)
            plant = water_clover_plant(height=height, leaf_length=leaf, lean=lean, seed=seed + 100 + i)
            plants.append(s3d.at(plant, on=root, rz=turn+rng.uniform(-8,8)))
    young = emerging_clover_leaves(soil, roots, seed=seed + 200)
    grass = sparse_grass_tufts(soil, roots, seed=seed + 300)
    return s3d.assembly('young_water_clover_swamp_patch', soil, plants, young, grass)


def swamp_soil_patch(seed=1, width=240, depth=200, height=16, corners=13):
    rng = random.Random(seed)
    rim = s3d.ring(corners, 1, start=8)
    points = []
    for f in rim:
        radial = rng.uniform(0.88,1)
        x, y = f.origin.x * width/2 * radial, f.origin.y * depth/2 * radial
        points.extend([(x,y,height*rng.uniform(0.5,0.76)),(x*0.91,y*0.91,0)])
    points.extend([(-width/5,0,height),(width/6,depth/7,height*0.94),(0,-depth/5,height*0.91)])
    mud = s3d.hull('angular_damp_soil', points)
    def mud_color(x,y,z,n):
        patch = s3d.noise(x/62,y/62,z/62,seed=seed+1)
        top = np.clip(n[2],0,1)
        return np.stack((0.135+0.065*top+0.026*patch,0.089+0.047*top+0.021*patch,0.053+0.025*top+0.012*patch),axis=-1)
    s3d.material(mud, 'soil', color=mud_color, roughness=0.84)
    return mud


def water_clover_plant(height=100, leaf_length=25, lean=7, seed=10, stalk_d=1.7):
    rng = random.Random(seed)
    drift = rng.uniform(-4,4)
    path = [(0,0,0),(lean*0.35,drift*0.4,height*0.52),(lean,drift,height)]
    stalk = s3d.wire('slender_green_stalk', path, d=[(0,stalk_d),(1,stalk_d*0.68)])
    s3d.material(stalk,'leaf',color='#477742',roughness=0.88)
    tip = s3d.along(path,count=2)[-1]
    fan = s3d.at(clover_fan(length=leaf_length,seed=seed+1),on=tip,rz=rng.uniform(-14,14))
    return s3d.group('young_water_clover',stalk,fan)


def clover_fan(length=25, seed=20):
    frames = s3d.ring(4,0.10,start=45)
    frames = frames.jitter(rx=5,ry=7,rz=3,seed=seed+1)
    sizes = s3d.vary(1,0.10,len(frames),seed=seed+2)
    leaflets = s3d.at(clover_leaflet(length=length,seed=seed+3),on=frames,scale=sizes)
    return s3d.group('four_notched_leaflet_fan',leaflets)


def clover_leaflet(length=25, seed=30, width_ratio=0.93, thickness=0.55, fold=17, curl=25):
    width = length*width_ratio
    outline = [(0,0),(width*0.33,length*0.22),(width*0.5,length*0.62),(width*0.46,length*0.85),(width*0.24,length),(0,length*0.92)]
    half = s3d.extrude('leaflet_half',s3d.poly(outline),thickness)
    half = s3d.at(half,ry=fold)
    twin = s3d.transform(s3d.copy(half),mirror='x')
    blade = s3d.group('folded_wedge_leaflet',half,twin)
    blade = s3d.bend(blade,angle=curl,axis='+Y',toward='+Z',step=length/2)
    def leaf_color(x,y,z,n):
        up = np.clip((n[2]-0.72)/0.28,0,1)
        fresh = 0.02*s3d.noise(x/length,y/length,z/length,seed=seed)
        return np.stack((0.10+0.38*up+fresh,0.30+0.32*up+fresh,0.16-0.015*up+fresh*0.5),axis=-1)
    s3d.material(blade,'leaf',color=leaf_color,roughness=0.9)
    return blade


def emerging_clover_leaves(soil, roots, seed=200):
    rng = random.Random(seed)
    plants = []
    for i, root in enumerate(roots[:3]):
        hits = s3d.snap(soil,[(root.origin.x+rng.uniform(9,16),root.origin.y-rng.uniform(5,12),100)],direction='-Z')
        if hits:
            f = s3d.Frame(hits[0].origin).offset(-0.5)
            plant = water_clover_plant(height=rng.uniform(14,25),leaf_length=rng.uniform(8,11),lean=rng.uniform(-3,3),stalk_d=1.1,seed=seed+10+i)
            plants.append(s3d.at(plant,on=f,rz=rng.uniform(0,360)))
    return s3d.group('small_emerging_clover',plants)


def sparse_grass_tufts(soil, roots, seed=300, count=16, height=22, width=2.4):
    samples = s3d.scatter(count*16,soil,seed=seed+1)
    sites = s3d.Frames([f for f in samples if f.normal.z>0.85 and all((f.origin.x-r.origin.x)**2+(f.origin.y-r.origin.y)**2>13**2 for r in roots)])[:count]
    grass = s3d.tufts('sparse_pointed_olive_grass',sites,height=lambda x,y,z,n: height*(0.75+0.3*s3d.noise(x/35,y/35,z/35,seed=seed+2)),width=width,blades=4,lean=27,shape='blade',seed=seed+3)
    def grass_color(x,y,z,n):
        patch = s3d.noise(x/38,y/38,z/38,seed=seed+4)
        return np.stack((0.31+patch*0.05,0.38+patch*0.06,0.13+patch*0.025),axis=-1)
    s3d.material(grass,'grass',color=grass_color,roughness=1)
    return grass
