# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-f609de21d2e628ed0844   sand3d 1.7.0
# Domain / family / style: deadwood-litter / forest-floor-litter / low-poly
# Triangles: 1972   semantic score: 1.0
# Entry function: snow_covered_twig_litter()
# Prompt: Twig litter — a snow-covered cluster of varied sizes and orientations, low-poly with flat, angular forms. A little patch of bare soil would suit it.

import sand3d as s3d
import numpy as np
import random


def snow_covered_twig_litter(seed=0):
    s3d.facets(6, smooth=False)
    soil = bare_earth_patch(seed=seed + 1)
    long = long_forked_twig(soil, seed=seed + 11)
    crossing = crossing_forked_twig([soil, long], seed=seed + 21)
    rear = rear_slender_twig(soil, seed=seed + 31)
    front = front_short_twig(soil, seed=seed + 41)
    right = right_small_twig([soil, long], seed=seed + 51)
    return s3d.assembly('snow_covered_twig_litter', soil, long, crossing, rear, front, right)


def bare_earth_patch(seed=0, width=600, depth=470, h=13, relief=5, edge_count=15, rim_variation=.06, relief_size=120, facet_size=45, color_size=68):
    rng = random.Random(seed)
    outline = [(f.origin.x * width / 2 * rng.uniform(1-rim_variation, 1+rim_variation), f.origin.y * depth / 2 * rng.uniform(1-rim_variation, 1+rim_variation)) for f in s3d.ring(edge_count, 1)]
    earth = s3d.extrude('bare_earth_patch', s3d.poly(outline), h)
    earth = s3d.displace(earth, relief, relief_size, seed=seed + 1, direction='+Z', faces='top', step=facet_size)
    # Restrained earth variation belongs to the existing broad soil facets.
    def earth_color(x, y, z):
        t = s3d.noise(x / color_size, y / color_size, z / color_size, seed=seed + 2)
        return np.stack((.23 + .03*t, .18 + .03*t, .14 + .02*t), axis=-1)
    s3d.material(earth, 'soil', color=earth_color, roughness=1)
    return earth


def long_forked_twig(support, seed=0):
    frame = s3d.Frame((-20, 5, 0)).turn(rz=15)
    return s3d.at(twig_part('long_forked_twig', support, frame, length=430, diameter=24, fork=(3, 98, 95), seed=seed), on=frame)


def twig_part(name, support, frame, length=300, diameter=15, fork=None, seed=0, samples=17, bends=7, wander=4, taper=.48):
    rng = random.Random(seed)
    ys = [0] + list(s3d.vary(0, wander, bends-1, seed=seed + 1))
    xs = np.linspace(-length/2, length/2, bends)
    us = np.linspace(0, 1, samples)
    probes = [frame.point(-length/2 + u*length, float(np.interp(u, np.linspace(0,1,bends), ys)), length) for u in us]
    hits = s3d.snap(support, probes, direction='-Z')
    radii = diameter/2 * (1-(1-taper)*us)
    needed = np.array([f.origin.z for f in hits]) + radii * .87 - .35
    baseline = needed[0]*(1-us) + needed[-1]*us
    weights = 4*us*(1-us)
    arch = max(0, max((needed[1:-1]-baseline[1:-1])/weights[1:-1]))
    heights = baseline + arch*weights
    nodes = [(float(x), float(y), float(np.interp(i/(bends-1),us,heights))) for i,(x,y) in enumerate(zip(xs,ys))]
    ds = [diameter*(1-(1-taper)*i/(bends-1)) for i in range(bends)]
    shaft = s3d.wire(name + '_bark', nodes, [(0,diameter),(1,diameter*taper)])
    paths = [(nodes, ds)]
    tips = [(nodes[0], np.subtract(nodes[0],nodes[1]), ds[0]), (nodes[-1],np.subtract(nodes[-1],nodes[-2]),ds[-1])]
    if fork is not None:
        index, reach, spread = fork
        start = nodes[index]
        end_xy = (start[0]+reach, start[1]+spread)
        hit = s3d.snap(support, [frame.point(end_xy[0],end_xy[1],length)], direction='-Z')[0]
        branch_ds = [ds[index]*.85, ds[index]*.62, ds[index]*.4]
        end = (end_xy[0], end_xy[1], hit.origin.z + branch_ds[-1]*.43)
        mid = tuple((a+b)/2 for a,b in zip(start,end))
        branch_nodes = [start, (mid[0],mid[1]+wander,mid[2]+wander/2), end]
        branch = s3d.wire(name + '_fork', branch_nodes, [(0,branch_ds[0]),(.5,branch_ds[1]),(1,branch_ds[-1])])
        shaft = s3d.join(shaft, branch)
        paths.append((branch_nodes,branch_ds))
        tips.append((end,np.subtract(end,branch_nodes[-2]),branch_ds[-1]))
    # Broad bark patches, not grain painted by adding geometry.
    def bark_color(x,y,z):
        t = s3d.noise(x / 36, y / 8, z / 11, seed=seed + 2)
        return np.stack((.39+.06*t, .26+.04*t, .16+.03*t), axis=-1)
    s3d.material(shaft, 'bark', color=bark_color, roughness=.94)
    ends = broken_wood_tips(tips, seed=seed + 3)
    snow = uneven_twig_snow_caps(paths, seed=seed + 4)
    return s3d.group(name, shaft, ends, snow)


def broken_wood_tips(tips, seed=0, inset=.78, depth=.65):
    parts = []
    rng = random.Random(seed)
    for origin, normal, diameter in tips:
        end = s3d.cylinder('exposed_broken_wood', diameter*inset, depth)
        tint = rng.uniform(.9,1)
        s3d.material(end, 'oak', color=(.72*tint,.59*tint,.41*tint), roughness=1)
        parts.append(s3d.at(end, on=s3d.Frame(origin, normal=tuple(normal))))
    return s3d.group('broken_wood_tips', parts)


def uneven_twig_snow_caps(paths, seed=0, snow_depth=7, cap_width=.86, seat=.26):
    rng = random.Random(seed)
    caps = []
    # Snow rolls across the top of a shaft; small end sections taper each patch.
    ring_shape = [(0,.3),(.2,.92),(.53,1),(.79,.86),(1,.28)]
    for k, (nodes, ds) in enumerate(paths):
        points = np.asarray(nodes)
        us = np.linspace(0,1,len(nodes))
        intervals = [(.06,.39),(.44,.91)] if k == 0 else [(.12,.87)]
        for lo,hi in intervals:
            stations = []
            depth = snow_depth * rng.uniform(.75,1.25)
            for fraction, width_factor in ring_shape:
                u = lo+(hi-lo)*fraction
                cx,cy,cz = [float(np.interp(u,us,points[:,j])) for j in range(3)]
                d = float(np.interp(u,us,ds))
                cap_h = depth * width_factor * rng.uniform(.9,1.1) + d/2
                stations.append(s3d.station(z=cx, w=d*cap_width*width_factor, d=cap_h, x=cy, y=cz+d*seat+cap_h/2, n=2))
            cap = s3d.loft('faceted_snow_cap', *stations)
            cap = s3d.at(cap, rx=90, rz=90)
            s3d.material(cap, 'snow', color='#edf1f2', roughness=.92)
            caps.append(cap)
    return s3d.group('uneven_twig_snow_caps', caps)


def crossing_forked_twig(support, seed=0):
    frame = s3d.Frame((0, -5, 0)).turn(rz=107)
    return s3d.at(twig_part('crossing_forked_twig', support, frame, length=315, diameter=18, fork=(2, 72, -93), seed=seed), on=frame)


def rear_slender_twig(support, seed=0):
    frame = s3d.Frame((-35, 117, 0)).turn(rz=-8)
    return s3d.at(twig_part('rear_slender_twig', support, frame, length=300, diameter=14, fork=(4, 26, 28), seed=seed), on=frame)


def front_short_twig(support, seed=0):
    frame = s3d.Frame((-92, -120, 0)).turn(rz=-13)
    return s3d.at(twig_part('front_short_twig', support, frame, length=235, diameter=18, seed=seed), on=frame)


def right_small_twig(support, seed=0):
    frame = s3d.Frame((169, -33, 0)).turn(rz=71)
    return s3d.at(twig_part('right_small_twig', support, frame, length=175, diameter=13, seed=seed), on=frame)
