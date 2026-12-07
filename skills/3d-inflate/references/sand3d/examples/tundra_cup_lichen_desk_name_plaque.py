# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-00bfdb9ae124f677b915   sand3d 1.7.0
# Domain / family / style: manufactured / office-and-signage / low-poly
# Triangles: 4734   semantic score: 1.0
# Entry function: tundra_cup_lichen_desk_name_plaque()
# Prompt: Desk name plaque, low-poly with flat angular forms, reclaimed by cup lichen in a tundra dark style. I'd like the plaque to remain clearly identifiable.

import sand3d as s3d
import numpy as np
import random

def tundra_cup_lichen_desk_name_plaque(seed=0):
    s3d.facets(6, smooth=False)
    body = wedge_plaque_body(seed=seed + 1)
    seams = tarnished_seams(body, seed=seed + 2)
    crust = lichen_crust_patches(body, seed=seed + 3)
    left = left_cup_lichen_colony(crust, seed=seed + 4)
    right = right_cup_lichen_colony(crust, seed=seed + 5)
    grooves = groove_and_seam_lichen(body, seed=seed + 6)
    return s3d.transform(s3d.assembly('tundra_name_plaque', body, seams, crust, left, right, grooves), rz=180)

def wedge_plaque_body(seed=0, width=300, depth=90, height=108, base_h=8, ledge=11, crown=14, bevel=1.8, recess=2):
    base = s3d.box('integrated_flat_foot', width, depth, base_h)
    rise = height - base_h
    front_y = -depth / 2 + ledge
    top_y = -crown / 2
    section = s3d.poly([(front_y, base_h - 1), (depth / 2 - ledge, base_h - 1), (crown / 2, height), (top_y, height)])
    wedge = s3d.extrude('inclined_wedge', section, width - 2 * bevel, both=True, on=s3d.Frame(normal=(1, 0, 0), up=(0, 0, 1)))
    metal = s3d.join(base, wedge)
    metal = s3d.chamfer(metal, bevel)
    s3d.material(metal, 'brushed_steel', color='#414a50', metallic=0.82, roughness=0.28)
    slope = top_y - front_y
    front = s3d.Frame(origin=(0, (front_y + top_y) / 2, (base_h + height) / 2), normal=(0, -rise, slope), up=(0, slope, rise))
    metal = recessed_name_panel(metal, front, width=width - 30, height=80, depth=recess)
    engraved = angular_name_engraving(metal, front.offset(-recess), seed=seed + 1)
    return s3d.assembly('wedge_plaque_body', engraved, front=front, panel=front.offset(-recess), left_base=s3d.Frame((-width * 0.39, -depth / 2 + ledge / 2, base_h)), right_base=s3d.Frame((width * 0.4, -depth / 2 + ledge / 2, base_h)))

def recessed_name_panel(metal, front, width=270, height=80, depth=2):
    tool = s3d.extrude('beveled_panel_recess', s3d.rect(width - 2 * depth, height - 2 * depth, chamfer=2), depth + 0.2, taper=-45)
    tool = s3d.at(tool, on=front.offset(-depth))
    return s3d.cut(metal, tool)

def angular_name_engraving(metal, panel, seed=0, size=36, depth=1.4, stretch=1.35):
    lettering = s3d.extrude('NORTH_engraving_tool', s3d.text('NORTH', size=size), depth + 0.2)
    lettering = s3d.scale(lettering, (stretch, 1, 1))
    lettering = s3d.at(lettering, on=panel.offset(-depth))
    metal = s3d.cut(metal, lettering)
    floor = s3d.extrude('dark_recessed_letter_floors', s3d.text('NORTH', size=size), 0.12)
    floor = s3d.scale(floor, (stretch, 1, 1))
    s3d.material(floor, 'painted_metal', color='#101a1f', metallic=0.55, roughness=0.65)
    floor = s3d.at(floor, on=panel.offset(-depth + 0.02))
    return s3d.group('engraved_metal', metal, floor)

def tarnished_seams(body, seed=0):
    patches = []
    layout = [(-102, -39, 30, 2.4), (-48, -39, 23, 1.6), (90, -39, 42, 2), (132, -22, 2, 17)]
    for k, (x, y, w, d) in enumerate(layout):
        flake = crust_island(width=w, depth=d, thickness=0.16, seed=seed + k + 1, color='#535c59', scabs=0)
        patches.append(s3d.at(flake, on=body.panel.move(x=x, y=y).offset(0.02)))
    return s3d.group('tarnished_seams', *patches)

def crust_island(width=30, depth=15, thickness=0.8, seed=0, color='#92978b', scabs=5):
    outline = s3d.ring(9, 1).jitter(x=0.25, y=0.25, seed=seed + 1)
    points = [(f.origin.x * width / 2, f.origin.y * depth / 2) for f in outline]
    plate = s3d.extrude('irregular_lichen_crust', s3d.poly(points), thickness)
    s3d.material(plate, 'moss', color=color, roughness=0.96)
    if not scabs:
        return plate
    sites = s3d.scatter(scabs * 3, plate, seed=seed + 2)
    top = [f for f in sites if f.origin.z > thickness * 0.8][:scabs]
    scales = []
    rng = random.Random(seed + 3)
    for f in top:
        flake = s3d.extrude('chalky_crust_scale', s3d.polygon(5, rng.uniform(3, 6)), rng.uniform(0.35, 0.8))
        s3d.material(flake, 'moss', color='#a0a597', roughness=1)
        scales.append(s3d.at(flake, on=s3d.Frame(tuple(f.origin))))
    return s3d.group('crust_island', plate, *scales)

def lichen_crust_patches(body, seed=0):
    base_left = s3d.at(crust_island(width=53, depth=13, seed=seed + 1), on=body.left_base)
    base_right = s3d.at(crust_island(width=41, depth=13, seed=seed + 2, color='#8b9186'), on=body.right_base)
    patches = [base_left, base_right]
    layout = [(-124, -33, 39, 30), (-103, -39, 22, 15), (129, -34, 31, 24), (44, -44, 22, 6), (-23, -44, 14, 6)]
    for k, (x, y, w, d) in enumerate(layout):
        island = crust_island(width=w, depth=d, seed=seed + 10 + k, color='#858c7e')
        patches.append(s3d.at(island, on=body.front.move(x=x, y=y).offset(0.12)))
    return s3d.group('lichen_crust_patches', *patches)

def left_cup_lichen_colony(crust, seed=0):
    return cup_colony(crust, side=-1, count=19, height=27, spread=14, seed=seed)

def cup_colony(crust, side=-1, count=20, height=24, spread=10, seed=0):
    sites = s3d.scatter(190, crust, seed=seed + 1)
    kept = [f for f in sites if f.origin.x * side > 94 and f.origin.z < 44]
    kept = kept[:count]
    probes = [s3d.Frame((f.origin.x, f.origin.y, f.origin.z + 3)) for f in kept]
    roots = s3d.snap(crust, probes, direction='-Z')
    heights = s3d.vary(height, spread, len(roots), seed=seed + 2)
    widths = s3d.vary(12, 3.5, len(roots), seed=seed + 3)
    tilts = s3d.Frames([s3d.Frame(tuple(f.origin)) for f in roots]).jitter(rx=9, ry=11, rz=30, seed=seed + 4)
    cups = [s3d.at(cup_lichen(height=h, rim_d=w, seed=seed + 100 + k), on=f) for k, (f, h, w) in enumerate(zip(tilts, heights, widths))]
    return s3d.group('left_cup_lichen_colony' if side < 0 else 'right_cup_lichen_colony', *cups)

def cup_lichen(height=26, rim_d=11, stalk_d=2.3, wall=0.8, seed=0):
    rng = random.Random(seed + 1)
    flare = height * rng.uniform(0.48, 0.62)
    r = rim_d / 2
    section = s3d.poly([(0, 0), (stalk_d / 2, 0), (stalk_d * 0.56, flare * 0.83), (r * 0.51, flare), (r, height), (r - wall, height), (max(stalk_d * 0.38, r * 0.51 - wall), flare), (stalk_d * 0.28, flare * 0.88), (0, flare * 0.88)])
    cup = s3d.revolve('hollow_jagged_cup_lichen', section)
    phase = rng.uniform(-3, 3)

    def jagged(x, y, z):
        a = np.arctan2(y, x)
        return np.clip((z - flare) / (height - flare), 0, 1) * (0.62 * np.cos(3 * a + phase) + 0.26 * np.sin(2 * a - phase))
    cup = s3d.displace(cup, rim_d * 0.13, rim_d, noise=jagged, direction='+Z', step=0)
    tint = rng.uniform(-0.025, 0.025)
    outer = np.array([0.46, 0.51, 0.43]) + tint
    inner = np.array([0.19, 0.235, 0.2]) + tint
    stalk = np.array([0.49, 0.52, 0.47]) + tint

    def lichen_color(x, y, z, n):
        interior = (x * n[0] + y * n[1] < -0.03) | (n[2] > 0.5) & (z < flare)
        return np.where(interior[:, None], inner, np.where((z < flare * 0.75)[:, None], stalk, outer))
    s3d.material(cup, 'moss', color=lichen_color, roughness=0.94)
    return cup

def right_cup_lichen_colony(crust, seed=0):
    return cup_colony(crust, side=1, count=11, height=22, spread=11, seed=seed)

def groove_and_seam_lichen(body, seed=0):
    parts = []
    layout = [(-76, -11, 6, 2.5), (-30, -11, 8, 2.3), (21, -11, 5, 2), (77, -11, 6, 2.6), (-123, 31, 12, 8)]
    for k, (x, y, w, d) in enumerate(layout):
        crust = crust_island(width=w, depth=d, thickness=0.45, seed=seed + k + 1, scabs=0)
        crust = s3d.at(crust, on=body.panel.move(x=x, y=y).offset(0.03))
        parts.append(crust)
    sites = s3d.scatter(18, parts[-1], seed=seed + 20)
    probes = [s3d.Frame((f.origin.x, f.origin.y - 3, f.origin.z + 5)) for f in sites[:3]]
    hits = s3d.snap(parts[-1], probes, direction='-Z')
    for k, f in enumerate(hits):
        parts.append(s3d.at(cup_lichen(height=11 + k * 2, rim_d=5.5, stalk_d=1.4, wall=0.55, seed=seed + 30 + k), on=s3d.Frame(tuple(f.origin))))
    return s3d.group('groove_and_seam_lichen', *parts)
