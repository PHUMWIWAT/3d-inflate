# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-16519c506bd0095d442d   sand3d 1.7.0
# Domain / family / style: herbaceous-flowers / woodland-flowers / low-poly
# Triangles: 2208   semantic score: 1.0
# Entry function: bunchberry()
# Prompt: Bunchberry—single, low-poly and flat angular, above a generous area under a thick blanket of snow. Keep it simple.

import sand3d as s3d
import numpy as np


def bunchberry(seed=0, stem_h=94, leaf_drop=27):
    s3d.facets(4, smooth=False)
    snow = snow_blanket(seed=seed + 1)
    root_site = s3d.snap(snow, [(0, 0, 200)], direction="-Z")[0]
    stem = s3d.at(upright_stem(seed=seed + 2, h=stem_h), on=s3d.Frame(root_site.origin).offset(-3))
    leaves = s3d.at(leaf_whorl(seed=seed + 3), on=s3d.local(stem, z=stem_h-leaf_drop))
    bracts = s3d.at(white_bracts(seed=seed + 4), on=s3d.local(stem, z=stem_h))
    florets = s3d.at(floret_cluster(seed=seed + 5), on=s3d.local(stem, z=stem_h+1))
    return s3d.assembly("bunchberry_in_snow", snow, stem, leaves, bracts, florets)


def snow_blanket(seed=1, w=360, d=330, h=29, mound=14, step=29):
    outline = s3d.poly([(-w/2,-d*.35),(-w*.40,-d/2),(w*.30,-d/2),(w/2,-d*.37),(w/2,d*.31),(w*.39,d/2),(-w*.34,d/2),(-w/2,d*.33)])
    snow = s3d.extrude("thick_snow", outline, h)
    def drift(x, y, z):
        return np.clip(.78*np.exp(-((x/57)**2+(y/53)**2)) + .16 + .15*s3d.noise(x/110, y/110, z*0, seed=seed), 0, 1)
    snow = s3d.displace(snow, mound, 48, noise=drift, direction="+Z", faces="top", step=step)
    s3d.material(snow, "snow", color="#a7bacb", roughness=1)
    return snow


def upright_stem(seed=2, h=94, d=2.6, lean=1.2):
    drift = s3d.vary(0, lean, 2, seed=seed)
    stem = s3d.wire("slender_green_stem", [(0,0,0),(drift[0],drift[1],h/2),(0,0,h)], d=[(0,d),(1,d*.72)])
    s3d.material(stem, "leaf", color="#355c30", roughness=.9)
    return stem


def leaf_whorl(seed=3, count=6):
    sites = s3d.Frames([s3d.Frame().turn(rz=a).turn(rx=-12) for a in range(0,360,360//count)])
    sites = sites.jitter(rx=7, ry=6, rz=9, seed=seed)
    sizes = s3d.vary(1, .16, len(sites), seed=seed + 1)
    leaves = s3d.at(leaf_part(seed=seed + 2), on=sites, scale=sizes)
    return s3d.group("leaf_whorl", leaves)


def leaf_part(seed=6, length=61, width=33, fold=3, petiole=3):
    blade = leaf_blade(seed=seed + 1, length=length, width=width, fold=fold, petiole=petiole)
    veins = leaf_vein_ridges(blade=blade, seed=seed + 2, length=length, width=width, petiole=petiole)
    stalk = s3d.wire("short_leaf_petiole", [(0,0,0),(0,petiole,0)], d=.95)
    s3d.material(stalk, "leaf", color="#355f32", roughness=1)
    return s3d.group("veined_oval_leaf", blade, veins, stalk)


def leaf_blade(seed=7, length=55, width=29, fold=3, petiole=3, thickness=.65):
    length = s3d.vary(length, length*.025, 1, seed=seed)[0]
    rows = [(petiole, .035, 0), (length*.25, .34, 1.4), (length*.49, .5, 2.5), (length*.73, .37, 2), (length, 0, 0)]
    points = []
    for y, breadth, z in rows:
        points.extend([(-width*breadth,y,z),(width*breadth,y,z),(0,y,z+fold),(0,y,z-thickness)])
    blade = s3d.hull("folded_pointed_leaf", points)
    s3d.material(blade, "leaf", color="#205335", roughness=.95)
    return blade


def leaf_vein_ridges(blade, seed=8, length=55, width=29, petiole=3, vein_d=.45):
    vein_d = s3d.vary(vein_d, vein_d*.07, 1, seed=seed)[0]
    paths = [[(0,petiole),(0,length*.25),(0,length*.49),(0,length*.73),(0,length*.98)]]
    for fraction in (.24,.43,.61):
        for sign in (-1,1):
            paths.append([(0,length*fraction),(sign*width*.21,length*(fraction+.13)),(sign*width*.30,length*(fraction+.24)),(sign*width*.25,length*(fraction+.32))])
    veins = []
    for i, path in enumerate(paths):
        sites = s3d.snap(blade, [(x,y,length) for x,y in path], direction="-Z")
        if len(sites) > 1:
            points = [f.move(z=vein_d*.25).origin for f in sites]
            veins.append(s3d.wire("curved_vein_%d" % i, points, d=vein_d if i else vein_d*1.5))
    result = s3d.group("leaf_vein_ridges", veins)
    s3d.material(result, "leaf", color="#52804a", roughness=1)
    return result


def white_bracts(seed=4, count=4):
    sites = s3d.Frames([s3d.Frame().turn(rz=a) for a in range(0,360,360//count)])
    sites = sites.jitter(rx=2, ry=2, rz=2, seed=seed)
    bracts = s3d.at(bract_part(seed=seed + 1), on=sites, scale=s3d.vary(1,.065,len(sites),seed=seed + 2))
    return s3d.group("four_white_bracts", bracts)


def bract_part(seed=5, length=42, width=29, fold=1.6, thickness=.7):
    length = s3d.vary(length, length*.025, 1, seed=seed)[0]
    rows = [(0,.07,0),(length*.32,.45,0),(length*.62,.5,.2),(length*.84,.29,1),(length,0,1.7)]
    points = []
    for y, breadth, z in rows:
        points.extend([(-width*breadth,y,z),(width*breadth,y,z),(0,y,z+fold),(0,y,z-thickness)])
    bract = s3d.hull("broad_pointed_white_bract", points)
    s3d.material(bract, "plastic", color="#bfc3b8", roughness=1)
    return bract


def floret_cluster(seed=5, d=13, h=2.8):
    cushion = s3d.dome("yellow_green_receptacle", d=d, h=h)
    s3d.material(cushion, "leaf", color="#718639", roughness=1)
    outer = s3d.at(floret_part(seed=seed + 1), on=s3d.ring(10,d*.35,start=18), z=h*.56)
    inner = s3d.at(floret_part(seed=seed + 2), on=s3d.ring(5,d*.16,start=45), z=h*.83)
    middle = s3d.at(floret_part(seed=seed + 3), z=h)
    return s3d.group("tight_yellow_green_florets", cushion, outer, inner, middle)


def floret_part(seed=9, d=2.1, h=2):
    h = s3d.vary(h, h*.1, 1, seed=seed)[0]
    bud = s3d.cone("tiny_angular_floret", d=d*.65, h=h, d2=d)
    s3d.material(bud, "leaf", color="#b9bf43", roughness=1)
    tip = s3d.at(s3d.dome("floret_tip", d=d*.7, h=h*.3), z=h)
    s3d.material(tip, "plastic", color="#d9d369", roughness=1)
    return s3d.group("individual_floret", bud, tip)
