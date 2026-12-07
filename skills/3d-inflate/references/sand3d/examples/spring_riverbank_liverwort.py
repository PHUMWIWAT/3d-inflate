# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-6915f7629f1695c3dd5f   sand3d 1.7.0
# Domain / family / style: ferns-mosses-lichens / mosses-and-liverworts / low-poly
# Triangles: 1796   semantic score: 1.0
# Entry function: spring_riverbank_liverwort()
# Prompt: Fan-shaped liverwort, low-poly and sharply angular, arranged as a bounded form for a spring river, with scattered tufts of grass across a generous ground area and soil showing between them. Could the fans spread outward?

import sand3d as s3d
import numpy as np
import random


def spring_riverbank_liverwort(seed=0):
    s3d.facets(6, smooth=False)
    bank = earthen_bank(seed=seed + 1)
    patch_site = s3d.snap(bank, [s3d.Frame((-8, -22, 45))], direction='-Z')[0]
    patch = s3d.at(liverwort_rosette(seed=seed + 2), on=patch_site)
    grass = scattered_grass_tufts(bank, seed=seed + 3)
    river = shallow_river_strip(seed=seed + 4)
    return s3d.assembly('spring_riverbank_liverwort', bank, patch, grass, river)


def earthen_bank(seed=1, width=280, depth=190, height=17, bevel=5):
    # Eleven normalized perimeter stations define a clipped earth slab and an uneven river-facing edge.
    outline = [(-.5,-.35),(-.44,-.49),(-.18,-.5),(.31,-.49),(.48,-.34),(.5,0),(.47,.42),(.16,.45),(0,.5),(-.32,.45),(-.49,.38)]
    edge = [(x*width, y*depth-20) for x,y in outline]
    soil = s3d.extrude('earthen_bank', s3d.poly(edge), height)
    soil = s3d.chamfer(soil, bevel, edges='top')
    soil = s3d.displace(soil, 1.2, 65, seed=seed, faces='top', direction='+Z', step=25)
    def earth_color(x,y,z,n):
        tone = s3d.noise(x/55, y/55, z/55, seed=seed+1)
        light = np.where((tone > .08)[:,None], np.array([.29,.205,.13]), np.array([.22,.145,.09]))
        return np.where((n[2] < .45)[:,None], np.array([.18,.115,.072]), light)
    s3d.material(soil, 'soil', color=earth_color, roughness=1)
    return soil


def liverwort_rosette(seed=2, radius=8, outer_length=48, outer_width=58, inner_length=31, inner_width=39):
    parts = []
    stages = [(6,radius,outer_length,outer_width,0,0),(4,radius/2,inner_length,inner_width,23,1.2)]
    for tier, (count,r,length,width,turn,rise) in enumerate(stages):
        frames = s3d.ring(count, r, start=turn).turn(rz=-90).jitter(rz=11, seed=seed+10*tier)
        lengths = s3d.vary(length, length*.17, count, seed=seed+10*tier+1)
        widths = s3d.vary(width, width*.18, count, seed=seed+10*tier+2)
        folds = s3d.vary(4.0, 1.5, count, seed=seed+10*tier+3)
        for i,(f,ln,wd,fold) in enumerate(zip(frames,lengths,widths,folds)):
            thallus = fan_thallus(seed=seed+100+20*tier+i, length=ln, width=wd, fold=fold)
            parts.append(s3d.at(thallus, on=f.move(z=rise)))
    return s3d.group('liverwort_rosette', *parts)


def fan_thallus(seed=0, length=56, width=43, fold=4, thickness=.85, base=3.2):
    rng = random.Random(seed)
    third, sixth = width/3, width/6
    shoulder, lip, notch = length*.68, length*.94, length*.78
    low, high = fold*.35, fold
    outline = [(-base/2,0,0),(-third,shoulder,low),(-width/2,lip,high),(-third,length,low),(-sixth,notch,low),(-sixth,length,high),(0,length*1.06,high),(sixth,length,low),(sixth,notch,low),(third,length,high),(width/2,lip,low),(third,shoulder,low),(base/2,0,0)]
    hub = (0, length*.12, thickness*.3)
    palette = ['#508a35','#639e40','#548b36','#6ca443']
    wedges = []
    for i,a in enumerate(outline):
        b = outline[(i+1)%len(outline)]
        top = [hub,a,b]
        bottom = [(x,y,z-thickness) for x,y,z in top]
        wedge = s3d.hull('thallus_facet', top+bottom)
        shade = '#2b602e' if i in (3,7) else palette[rng.randrange(len(palette))]
        s3d.material(wedge, 'leaf', color=shade, roughness=.93)
        wedges.append(wedge)
    return s3d.group('notched_fan_thallus', *wedges)


def scattered_grass_tufts(bank, seed=3, count=210, height=13, width=2):
    sites = s3d.scatter(count, bank, seed=seed)
    kept = [f for f in sites if f.normal.z > .88 and ((f.origin.x+8)/83)**2 + ((f.origin.y+22)/74)**2 > 1 and abs(f.origin.x)<128 and f.origin.y < 65]
    blades = s3d.tufts('scattered_grass_tufts', s3d.Frames(kept), height=lambda x,y,z,n: height*(.8+.3*s3d.noise(x/32,y/32,z/32,seed=seed+1)), width=width, blades=4, lean=32, shape='blade', seed=seed+2)
    s3d.material(blades, 'grass', color=lambda x,y,z: np.stack((.29+.045*s3d.noise(x/28,y/28,z/28,seed=seed+3), x*0+.43, y*0+.17),axis=-1), roughness=1)
    return blades


def shallow_river_strip(seed=4, width=280, front=49, back=115, level=10):
    half=width/2
    shoreline=[(-half,front),(-90,front+12),(-50,front+3),(0,front+15),(45,front+7),(90,front+12),(half,front)]
    outline=shoreline+[(half,back-12),(half-17,back),(-half+17,back),(-half,back-12)]
    water=s3d.extrude('shallow_river_strip', s3d.poly(outline), level)
    def river_color(x,y,z):
        patch=s3d.noise(x/70,y/40,z/40,seed=seed)
        return np.where((patch>.05)[:,None], np.array([.22,.43,.43]), np.array([.18,.36,.38]))
    s3d.material(water,'water',color=river_color,roughness=.62,transmission=0,metallic=0)
    water=s3d.displace(water,.32,55,seed=seed+1,direction='+Z',faces='top',step=33)
    return water
