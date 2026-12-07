# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-d7e985f58bf77de4e9dc   sand3d 1.7.0
# Domain / family / style: ferns-mosses-lichens / lichens / low-poly
# Triangles: 3328   semantic score: 1.0
# Entry function: snow_covered_crustose_lichen()
# Prompt: Crustose lichen with a snow-covered appearance and flat, angular forms. Low-poly style, please.

import sand3d as s3d
import numpy as np
import random


def snow_covered_crustose_lichen(seed=0):
    s3d.facets(6, smooth=False)
    rock = angular_rock_support(seed=seed + 1)
    cells = colony_cells(seed=seed + 2)
    crust = crustose_mosaic(rock, cells, seed=seed + 3)
    snow = faceted_snow_caps(crust, cells, seed=seed + 4)
    recesses = sheltered_snow(rock, cells, seed=seed + 5)
    return s3d.assembly('snow_covered_crustose_lichen', rock, crust, snow, recesses)


def angular_rock_support(seed=1, width=180, depth=145, height=55, count=9):
    rng = random.Random(seed)
    points = []
    stages = [(0, .76), (.23, 1), (.73, .83)]
    for level, radius in stages:
        for f in s3d.ring(count, 1, start=12):
            jitter = rng.uniform(.92, 1.04)
            x = f.origin.x * width / 2 * radius * jitter
            y = f.origin.y * depth / 2 * radius * jitter
            z = height * level + (rng.uniform(-3, 3) if level else 0)
            points.append((x, y, z))
    # Three normalized crown landmarks form a deliberately skewed, nearly level ridge.
    crown_ridge = [(-width*.16, -depth*.12, height), (width*.18, depth*.12, height*.96), (-width*.13, depth*.22, height*.95)]
    points.extend(crown_ridge)
    rock = s3d.hull('angular_charcoal_rock', points)
    s3d.material(rock, 'rock', color=rock_colour, roughness=1)
    return rock


def rock_colour(x, y, z, n):
    up = np.clip(n[2], 0, 1)
    grain = s3d.noise(x/23, y/23, z/23, seed=27) * .025
    # Pale mineral dust on upward faces; exposed side minerals remain cool slate.
    return np.stack((.15 + .15*up + grain, .20 + .11*up + grain, .31 + .015*up + grain), axis=-1)


def colony_cells(seed=2, nx=14, ny=12, pitch=12, width=151, depth=113, gap=.65):
    rng = random.Random(seed)
    sites = s3d.grid(nx, ny, pitch, pitch).jitter(x=pitch*.29, y=pitch*.29, seed=seed+1)
    xy = [(f.origin.x, f.origin.y) for f in sites]
    cells = []
    for i, (x, y) in enumerate(xy):
        edge = (x/(width/2))**2 + (y/(depth/2))**2
        if edge > 1 + .13*s3d.noise(x/24, y/24, 0, seed=seed+2):
            continue
        polygon = [(-width,-depth), (width,-depth), (width,depth), (-width,depth)]
        for j, (qx, qy) in enumerate(xy):
            if i == j:
                continue
            a, b = qx-x, qy-y
            c = (qx*qx + qy*qy - x*x - y*y)/2
            polygon = clip_polygon(polygon, a, b, c)
            if len(polygon) < 3:
                break
        if len(polygon) < 3:
            continue
        inset = gap + rng.uniform(0, .5)
        shrink = 1 - inset/pitch
        polygon = [(x+(px-x)*shrink, y+(py-y)*shrink) for px,py in polygon]
        cells.append({'outline':polygon, 'center':(x,y), 'relief':rng.uniform(.85,1.85), 'edge':edge, 'tone':rng.random()})
    return cells


def clip_polygon(points, a, b, c):
    result = []
    if not points:
        return result
    px, py = points[-1]
    pv = a*px+b*py-c
    for x,y in points:
        v = a*x+b*y-c
        if (v <= 0) != (pv <= 0):
            t = pv/(pv-v)
            result.append((px+t*(x-px), py+t*(y-py)))
        if v <= 0:
            result.append((x,y))
        px,py,pv = x,y,v
    return result


def crustose_mosaic(rock, cells, seed=3):
    plates = [crust_plate(rock, cell, seed=seed+100+i) for i,cell in enumerate(cells)]
    return s3d.group('crustose_mosaic', plates)


def crust_plate(rock, cell, seed=100, overlap=.2):
    rng = random.Random(seed)
    outline = cell['outline']
    cx,cy = cell['center']
    probes = [s3d.Frame((x,y,100)) for x,y in outline+[(cx,cy)]]
    hits = s3d.snap(rock, probes, direction='-Z')
    points = []
    relief = cell['relief']
    for h in hits[:-1]:
        p = h.origin
        points.extend([(p.x,p.y,p.z-overlap), (p.x,p.y,p.z+relief*rng.uniform(.65,1))])
    p = hits[-1].origin
    points.append((p.x,p.y,p.z+relief*1.2))
    plate = s3d.hull('crust_areole', points)
    tone = cell['tone']
    base = np.array([.59,.64,.47] if tone < .57 else ([.68,.55,.30] if tone < .79 else [.69,.70,.62]))
    def color(x,y,z,n):
        up = np.clip(n[2],0,1)**2
        side = 1-up
        # Chalk accumulates on flatter surfaces, exposing blue-grey mineral on steeper facets.
        return np.stack((base[0]*(.52+.48*up), base[1]*(.65+.35*up), base[2]*(.92+.08*up)+.11*side), axis=-1)
    s3d.material(plate, 'rock', color=color, roughness=1)
    return plate


def faceted_snow_caps(crust, cells, seed=4, coverage=.65):
    rng = random.Random(seed)
    caps = []
    for i,cell in enumerate(cells):
        if rng.random() > coverage - .12*cell['edge']:
            continue
        cx,cy = cell['center']
        hit = s3d.snap(crust, [s3d.Frame((cx,cy,100))], direction='-Z')
        if not hit or hit[0].normal.z < .68:
            continue
        shrink = rng.uniform(.74,.96)
        outline = [(cx+(x-cx)*shrink, cy+(y-cy)*shrink) for x,y in cell['outline']]
        caps.append(snow_patch(crust, outline, height=rng.uniform(1.1,2.5), seed=seed+100+i))
    return s3d.group('faceted_snow_caps', caps)


def snow_patch(support, outline, height=2, seed=200, overlap=.16):
    rng = random.Random(seed)
    cx = sum(p[0] for p in outline)/len(outline)
    cy = sum(p[1] for p in outline)/len(outline)
    hits = s3d.snap(support, [s3d.Frame((x,y,100)) for x,y in outline+[(cx,cy)]], direction='-Z')
    points=[]
    for h in hits[:-1]:
        p=h.origin
        points.extend([(p.x,p.y,p.z-overlap), (p.x,p.y,p.z+height*rng.uniform(.3,.65))])
    p=hits[-1].origin
    points.append((p.x,p.y,p.z+height))
    snow=s3d.hull('shallow_angular_snow',points)
    s3d.material(snow,'snow',color=snow_colour,roughness=1)
    return snow


def snow_colour(x,y,z,n):
    up=np.clip(n[2],0,1)
    return np.stack((.77+.21*up, .83+.16*up, .89+.11*up),axis=-1)


def sheltered_snow(rock, cells, seed=5, count=11, width=2.8):
    rng=random.Random(seed)
    selected=rng.sample(cells,min(count,len(cells)))
    pieces=[]
    for i,cell in enumerate(selected):
        x,y=rng.choice(cell['outline'])
        outline=[(x-width,y-width/2),(x+width,y-width/2),(x+width/2,y+width),(x-width/2,y+width/2)]
        pieces.append(snow_patch(rock,outline,height=.75,seed=seed+100+i))
    return s3d.group('sheltered_snow',pieces)
