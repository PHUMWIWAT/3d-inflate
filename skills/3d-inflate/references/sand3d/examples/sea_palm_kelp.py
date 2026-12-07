# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-4145310b7b9ad66d97a6   sand3d 1.7.0
# Domain / family / style: algae-seaweed-corals / kelps-and-brown-seaweeds / low-poly
# Triangles: 1352   semantic score: 1.0
# Entry function: sea_palm_kelp()
# Prompt: Sea palm, low-poly with flat, angular forms. I'd like its fronds to fan out clearly.

import sand3d as s3d
import random


def sea_palm_kelp(seed=0, holdfast_h=36, stipe_h=406, crown_h=24, lean=12):
    s3d.facets(4, smooth=False)
    holdfast = holdfast_part(seed=seed + 1, height=holdfast_h)
    stipe = s3d.at(stipe_part(seed=seed + 2, h=stipe_h, lean=lean), on=s3d.local(holdfast, z=holdfast_h))
    crown = s3d.at(crown_part(seed=seed + 3, h=crown_h), on=s3d.local(stipe, x=lean, z=stipe_h))
    fan = s3d.at(frond_fan_part(seed=seed + 4), on=s3d.local(crown, z=crown_h))
    return s3d.assembly('sea_palm_kelp', holdfast, stipe, crown, fan)


def holdfast_part(seed, height, spread=174, core_d=42, fingers=9):
    core = s3d.loft('holdfast_core', s3d.station(0, core_d, core_d), s3d.station(height/2, core_d, core_d), s3d.station(height, core_d/2, core_d/2))
    s3d.material(core, 'bark', color='#4b301b', roughness=.6)
    sites = s3d.ring(fingers, core_d/5).jitter(rz=12, seed=seed + 1)
    lengths = s3d.vary(spread/2, spread/8, fingers, seed=seed + 2)
    roots = [s3d.at(holdfast_finger_part(seed=seed + 10 + k, length=length, height=height), on=f) for k, (f, length) in enumerate(zip(sites, lengths))]
    return s3d.assembly('holdfast', core, roots, collar=s3d.local(core, z=height))


def holdfast_finger_part(seed, length, height, width=15, fork_ratio=.37):
    rng = random.Random(seed)
    drift = rng.uniform(-width, width)
    root = s3d.loft('splayed_holdfast_finger', s3d.station(0, height, width, x=0, n=4), s3d.station(length*.4, height*.6, width*.8, x=height*.2, y=drift, n=4), s3d.station(length, height*.12, width*.16, x=height*.44, y=drift*.5, n=4))
    root = s3d.at(root, ry=90, z=height/2)
    s3d.material(root, 'bark', color='#52351d', roughness=.65)
    fork = s3d.wire('holdfast_side_branch', [(length*.45, drift*.7, height*.3), (length*.7, drift+width, width*.25), (length*(1-fork_ratio/2), drift+width*1.7, width*.1)], d=[(0,width*.55),(1,width*.12)], tip='sharp')
    s3d.material(fork, 'bark', color='#604020', roughness=.65)
    return s3d.group('root_finger', root, fork)


def stipe_part(seed, h, lean, base_w=33, top_w=16, sway=5):
    rng = random.Random(seed)
    drift = rng.uniform(-sway, sway)
    stipe = s3d.loft('upright_tapering_stipe', s3d.station(0, base_w, base_w*.9), s3d.station(h*.28, base_w*.78, base_w*.72, x=-sway, y=drift), s3d.station(h*.65, base_w*.59, base_w*.55, x=sway, y=drift), s3d.station(h, top_w, top_w*.9, x=lean, y=0))
    s3d.material(stipe, 'leaf', color='#806326', roughness=.46)
    return s3d.assembly('stipe', stipe, tip=s3d.local(stipe, x=lean, z=h))


def crown_part(seed, h, width=28):
    rng = random.Random(seed)
    width = width * rng.uniform(.94,1.06)
    crown = s3d.loft('kelp_crown', s3d.station(0, width*.55, width*.5), s3d.station(h*.7, width, width*.85), s3d.station(h, width*.7, width*.6))
    s3d.material(crown, 'leaf', color='#746323', roughness=.46)
    return s3d.assembly('crown', crown, rim=s3d.local(crown, z=h))


def frond_fan_part(seed, count=11, radius=7, reach=305, width=36):
    sites = s3d.ring(count, radius, start=9).jitter(rx=8, ry=11, rz=29, seed=seed + 1)
    reaches = s3d.vary(reach, 95, count, seed=seed + 2)
    widths = s3d.vary(width, 9, count, seed=seed + 3)
    fronds = [s3d.at(frond_part(seed=seed + 20 + k, reach=length, width=w), on=f) for k, (f,length,w) in enumerate(zip(sites,reaches,widths))]
    return s3d.group('open_frond_fan', fronds)


def frond_part(seed, reach=305, width=31, rise=167, drop=85, thickness=3):
    rng = random.Random(seed)
    rise = rise * rng.uniform(.7,1.3)
    drop = drop * rng.uniform(.5,1.5)
    drift = width * rng.uniform(-1,1)
    twist = rng.uniform(-42,42)
    crest = rng.uniform(.42,.65)
    path = s3d.spline([(0,0,0), (reach*.08,0,rise*.42), (reach*crest*.5,drift*.4,rise*.88), (reach*crest,drift,rise), (reach*.8,drift*.7,rise*.63), (reach*.96,drift*.5,rise*.12), (reach,drift,-drop)])
    ribbon = s3d.sweep('leathery_ribbon_frond', s3d.ellipse(width, thickness), path, scale=[(0,.18),(.16,.82),(.38,1),(.69,.83),(.88,.51),(1,.035)], twist=twist, tip='sharp')
    palette = ['#69702a','#7b782b','#8a762c','#596124','#96803a']
    s3d.material(ribbon, 'leaf', color=palette[rng.randrange(len(palette))], roughness=.48)
    return ribbon
