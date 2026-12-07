# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-6aa4e2dce4a5bc4e253b   sand3d 1.7.0
# Domain / family / style: outdoor-props / wells-pumps-and-fountains / low-poly
# Triangles: 1918   semantic score: 1.0
# Entry function: broken_dry_garden_fountain()
# Prompt: Garden fountain, dead and broken, with flat angular forms and scattered tufts of grass over generous soil. Low-poly, please.

import sand3d as s3d
import numpy as np

def broken_dry_garden_fountain(seed=0):
    s3d.facets(4, smooth=False)
    ground = soil_clearing(seed=seed + 1)
    foot = s3d.at(convex_stone_foot(seed=seed + 2), on=s3d.bbox(ground, '+Z'))
    pedestal = s3d.at(upright_pedestal(seed=seed + 3), on=s3d.bbox(foot, '+Z'))
    basin = s3d.at(damaged_raised_basin(seed=seed + 4), on=s3d.bbox(pedestal, '+Z').offset(-20))
    debris = fallen_rim_fragments(ground, seed=seed + 6)
    grass = scattered_grass_tufts(ground, seed=seed + 7)
    return s3d.assembly('broken_dry_garden_fountain', ground, foot, pedestal, basin, debris, grass)

def soil_clearing(seed=1, diameter=3000, thickness=70, sides=11, irregularity=85):
    rim = s3d.ring(sides, diameter / 2).jitter(x=irregularity, y=irregularity, seed=seed)
    outline = [(f.origin.x, f.origin.y) for f in rim]
    ground = s3d.extrude('broad_exposed_soil', s3d.poly(outline), thickness)
    s3d.material(ground, 'soil', color=lambda x, y, z: np.stack((0.25 + 0.025 * s3d.noise(x / 420, y / 420, z / 420, seed=seed + 1), 0.166 + 0.018 * s3d.noise(x / 420, y / 420, z / 420, seed=seed + 1), 0.105 + 0.012 * s3d.noise(x / 420, y / 420, z / 420, seed=seed + 1)), axis=-1), roughness=1)
    return ground

def convex_stone_foot(seed=2, radius=440, height=230, sides=7, irregularity=30):
    bottom = s3d.ring(sides, radius).jitter(x=irregularity, y=irregularity, seed=seed)
    shoulder = s3d.ring(sides, radius * 0.91, start=8).jitter(x=irregularity, y=irregularity, seed=seed + 1)
    top = s3d.ring(sides, radius * 0.67, start=-4)
    points = [(f.origin.x, f.origin.y, 0) for f in bottom]
    points += [(f.origin.x, f.origin.y, height * 0.67) for f in shoulder]
    points += [(f.origin.x, f.origin.y, height) for f in top]
    foot = s3d.hull('chunky_convex_hewn_foot', points)
    return weathered_stone(foot, seed)

def weathered_stone(ob, seed=0):

    def stone_colour(x, y, z):
        mottling = s3d.noise(x / 220, y / 220, z / 290, seed=seed)
        stain = np.clip((s3d.noise(x / 180, y / 180, z / 440, seed=seed + 100) + 0.08) * 3.6, 0, 1)
        base = np.stack((x * 0 + 0.49, y * 0 + 0.5, z * 0 + 0.49), axis=-1)
        brown = np.array([0.3, 0.22, 0.14])
        return np.clip(base * (1 - stain[:, None] * 0.8) + brown * stain[:, None] * 0.8 + mottling[:, None] * 0.04, 0, 1)
    s3d.material(ob, 'rock', color=stone_colour, roughness=1)
    return ob

def upright_pedestal(seed=3, height=720, plinth=365, shaft=265, collar_h=65, corner=22, taper=2):
    base = s3d.extrude('pedestal_lower_collar', s3d.rect(plinth, plinth, chamfer=corner), collar_h)
    stem = s3d.at(s3d.extrude('upright_tapered_shaft', s3d.rect(shaft, shaft, chamfer=corner), height - 2 * collar_h, taper=taper), z=collar_h)
    crown = s3d.at(s3d.extrude('basin_support_cap', s3d.rect(plinth, plinth, chamfer=corner), collar_h), z=height - collar_h)
    front = s3d.Frame((0, -shaft / 2, collar_h), (0, -1, np.tan(np.deg2rad(taper))))
    stone = s3d.join(base, stem, crown)
    chip = s3d.hull('chipped_cap_corner', [(plinth / 2, -plinth / 2, height - collar_h), (plinth / 2, -plinth / 2, height + corner), (plinth / 2 - collar_h, -plinth / 2, height + corner), (plinth / 2, -plinth / 2 + collar_h, height + corner)])
    stone = s3d.cut(stone, chip)
    stone = weathered_stone(stone, seed)
    crack = s3d.poly([(-42, 160), (-26, 283), (-43, 336), (-12, 415), (9, 510), (0, 413), (-33, 334), (-17, 282), (-33, 160)])
    return recessed_fractures(stone, crack, front, depth=18)

def recessed_fractures(host, profile, frame, depth=12):
    host = s3d.pocket(host, profile, depth=depth, on=frame)
    dark = s3d.extrude('dark_recessed_crack', profile, 1, on=frame.offset(-depth + 1))
    s3d.material(dark, 'soil', color='#29251f', roughness=1)
    return s3d.group('fractured_stone', host, dark)

def damaged_raised_basin(seed=4, base_d=640, height=360, wall=62, flare=43, sides=8):
    outer = s3d.extrude('octagonal_flared_basin', s3d.polygon(sides, base_d), height, taper=-flare)
    bowl = s3d.shell(outer, wall, open='top')
    loss = s3d.hull('large_jagged_missing_rim', [(65, -900, 185), (850, -900, 155), (900, -60, 310), (455, -140, 280), (95, -465, 245), (65, -900, 560), (850, -900, 560), (900, -60, 560), (455, -140, 560), (95, -465, 560)])
    bowl = s3d.cut(bowl, loss)
    nick = s3d.hull('small_rim_break', [(-650, -310, height - 48), (-490, -510, height - 82), (-450, -400, height + 90), (-760, -400, height + 90)])
    bowl = s3d.cut(bowl, nick)
    bowl = weathered_stone(bowl, seed)
    crack = s3d.poly([(-115, -130), (-72, -35), (-92, 23), (-24, 120), (35, 200), (48, 206), (-14, 115), (-80, 22), (-59, -37), (-103, -131)])
    bowl = recessed_fractures(bowl, crack, s3d.Frame((0, 0, wall)), depth=9)
    stump = s3d.at(broken_spout_stump(seed=seed + 1), z=wall)
    return s3d.group('damaged_raised_basin', bowl, stump)

def broken_spout_stump(seed=5, width=145, height=205):
    base = s3d.extrude('dry_outlet_collar', s3d.polygon(6, width * 1.55), 30)
    shaft = s3d.hull('snapped_stone_outlet', [(-width / 2, -width / 2, 20), (width / 2, -width / 2, 20), (width / 2, width / 2, 20), (-width / 2, width / 2, 20), (-width * 0.36, -width * 0.34, height - 32), (width * 0.38, -width * 0.34, height), (width * 0.38, width * 0.34, height - 48), (-width * 0.36, width * 0.34, height - 18)])
    stump = s3d.join(base, shaft)
    stump = s3d.hole(stump, 26, on=s3d.Frame((0, 0, height)), depth=height)
    return weathered_stone(stump, seed)

def fallen_rim_fragments(ground, seed=6):
    placements = [(620, -700, 24, 1.0), (960, -280, -31, 0.72), (-380, -760, 65, 0.54)]
    parts = []
    for k, (x, y, turn, size) in enumerate(placements):
        fragment = fallen_rim_piece(seed=seed + 10 + k)
        sites = s3d.snap(ground, [s3d.Frame((x, y, 500))], direction='-Z')
        fragment = s3d.at(fragment, on=sites[0].turn(rz=turn), scale=size)
        parts.append(fragment)
    return s3d.group('fallen_basin_rim_fragments', parts)

def fallen_rim_piece(seed=16, length=375, width=155, height=155):
    stone = s3d.hull('broken_rim_masonry', [(-length / 2, -width / 2, 0), (length / 2, -width / 2, 0), (length * 0.45, width / 2, 0), (-length * 0.4, width / 2, 0), (-length * 0.44, -width * 0.4, height * 0.55), (length * 0.36, -width * 0.4, height), (length * 0.43, width * 0.4, height * 0.7), (-length * 0.36, width * 0.4, height * 0.8)])
    return weathered_stone(stone, seed)

def scattered_grass_tufts(ground, seed=7, count=400, height=105, width=16):
    sampled = s3d.scatter(count, ground, seed=seed)
    kept = s3d.Frames((f for f in sampled if f.normal.z > 0.9 and f.origin.x ** 2 + f.origin.y ** 2 > 520 ** 2 and (not (-220 < f.origin.x < 1120 and -950 < f.origin.y < -100))))
    grass = s3d.tufts('scattered_dull_green_grass', kept, height=lambda x, y, z, n: height * (0.8 + 0.4 * s3d.noise(x / 190, y / 190, z / 190, seed=seed + 1)), width=width, blades=5, lean=29, seed=seed + 2)
    s3d.material(grass, 'grass', color=lambda x, y, z: np.stack((0.26 + 0.025 * s3d.noise(x / 150, y / 150, z / 150, seed=seed + 3), 0.31 + 0.04 * s3d.noise(x / 150, y / 150, z / 150, seed=seed + 3), 0.14 + 0.02 * s3d.noise(x / 150, y / 150, z / 150, seed=seed + 3)), axis=-1), roughness=1)
    return grass
