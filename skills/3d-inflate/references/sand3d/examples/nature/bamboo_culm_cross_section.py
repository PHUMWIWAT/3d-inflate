# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-506170561ec9140249c8   sand3d 1.7.0
# Domain / family / style: grasses-reeds-cereals / bamboo-plants / low-poly
# Triangles: 3604   semantic score: 1.0
# Entry function: bamboo_culm_cross_section()
# Prompt: Bamboo culm cross-section, with flat, angular forms and a little patch of ground scattered with fallen leaves, carrying forest and overgrown character. Keep it low-poly in style.

import sand3d as s3d
import numpy as np

def bamboo_culm_cross_section(seed=0):
    s3d.facets(6, smooth=False)
    ground = forest_soil_patch(seed=seed + 1)
    contact = s3d.snap(ground, [(0, 0, 30)], direction='-Z')[0]
    base = s3d.Frame((contact.origin.x, contact.origin.y, contact.origin.z - 3))
    outer = s3d.at(bamboo_outer_wall(seed=seed + 2), on=base)
    inner = s3d.at(hollow_inner_wall(seed=seed + 3), on=base)
    rim = s3d.at(pale_cut_rim(seed=seed + 4), on=s3d.local(outer, z=134))
    node = s3d.at(raised_node_band(seed=seed + 5), on=s3d.local(outer, z=105))
    weather = culm_weathering(seed=seed + 6, host=outer)
    moss = creeping_moss(seed=seed + 7, ground=ground, host=outer)
    leaves = fallen_leaf_scatter(seed=seed + 8, ground=ground)
    return s3d.assembly('bamboo_culm_cross_section', ground, outer, inner, rim, node, weather, moss, leaves)

def forest_soil_patch(seed=1, radius=103, depth=12, squash=0.88, uneven=9, relief=2.6):
    sites = s3d.ring(11, radius).jitter(x=uneven, y=uneven, seed=seed)
    outline = s3d.poly([(f.origin.x, f.origin.y * squash) for f in sites])
    earth = s3d.extrude('irregular_forest_soil', outline, depth)
    s3d.displace(earth, relief, 55, seed=seed + 1, direction='+Z', faces='top', step=27)

    def soil_colour(x, y, z):
        t = 0.5 + 0.5 * s3d.noise(x / 31, y / 31, z / 20, seed=seed + 2)
        return np.stack((0.145 + 0.055 * t, 0.103 + 0.04 * t, 0.072 + 0.025 * t), axis=-1)
    s3d.material(earth, 'soil', color=soil_colour, roughness=1)
    return earth

def bamboo_outer_wall(seed=2, radius=44, bore=32.5, height=134):
    wall = s3d.tube('hexagonal_jade_skin', radius * 2, bore * 2, height)

    def jade(x, y, z):
        t = 0.5 + 0.5 * s3d.noise(x / 28, y / 28, z / 70, seed=seed)
        return np.stack((0.255 + 0.07 * t, 0.393 + 0.08 * t, 0.31 + 0.065 * t), axis=-1)
    s3d.material(wall, 'leaf', color=jade, roughness=0.83)
    return wall

def hollow_inner_wall(seed=3, outer_r=32.5, top_r=31, height=134, waist=1.5):
    profile = s3d.poly([(outer_r, 0), (outer_r, height), (top_r, height), (top_r - waist / 2, height * 0.78), (top_r - waist, height * 0.32), (top_r, 0)])
    inner = s3d.revolve('empty_ochre_inner_wall', profile)

    def ochre(x, y, z):
        t = np.clip(z / height, 0, 1) ** 1.6
        return np.stack((0.19 + 0.45 * t, 0.115 + 0.36 * t, 0.06 + 0.2 * t), axis=-1)
    s3d.material(inner, 'bark', color=ochre, roughness=0.96)
    return inner

def pale_cut_rim(seed=4, outer_r=44, inner_r=31, height=3, mark_d=0.42):
    rim = s3d.revolve('thick_straw_cut_annulus', s3d.poly([(outer_r, 0), (outer_r, height - 1), (outer_r - 1, height), (inner_r, height), (inner_r, 0)]))
    s3d.material(rim, 'birch', color='#cabc87', roughness=0.94)
    polygon = list(s3d.ring(6, outer_r - 1))
    marks = []
    lengths = s3d.vary(0.74, 0.18, 24, seed=seed)
    for i in range(6):
        a, b = (polygon[i].origin, polygon[(i + 1) % 6].origin)
        for j, u in enumerate((0.16, 0.38, 0.62, 0.84)):
            x, y = (a.x * (1 - u) + b.x * u, a.y * (1 - u) + b.y * u)
            ratio = inner_r / (outer_r - 1)
            end = ratio + (1 - ratio) * lengths[i * 4 + j]
            mark = s3d.wire('radial_cut_fibre', [(x * ratio, y * ratio, height + 0.06), (x * end, y * end, height + 0.06)], mark_d)
            s3d.material(mark, 'bark', color='#998451', roughness=1)
            marks.append(mark)
    return s3d.group('pale_cut_rim', rim, *marks)

def raised_node_band(seed=5, radius=44, rise=3, height=10):
    band = s3d.revolve('raised_hexagonal_node', s3d.poly([(radius, 0), (radius + rise, height * 0.25), (radius + rise, height * 0.64), (radius + rise * 0.5, height), (radius, height)]))
    s3d.material(band, 'leaf', color='#79845b', roughness=0.9)
    seam = s3d.revolve('dark_lower_node_seam', s3d.poly([(radius - 0.1, 0), (radius + 0.8, 0), (radius + 1.5, 1.4), (radius - 0.1, 1.4)]))
    s3d.material(seam, 'bark', color='#3c5039', roughness=1)
    return s3d.group('raised_node_band', band, seam)

def culm_weathering(seed=6, host=None, height=134, radius=44):
    marks = []
    frames = facet_frames(radius)
    widths = s3d.vary(2.2, 1.2, 18, seed=seed)
    heights = s3d.vary(65, 28, 18, seed=seed + 1)
    offsets = s3d.vary(12, 7, 18, seed=seed + 2)
    for i, f in enumerate(frames):
        world = s3d.Frame(s3d.local(host).point(*tuple(f.origin)), normal=tuple(f.normal), up=(0, 0, 1))
        for j, x in enumerate((-13, 0, 13)):
            k = i * 3 + j
            patch = weather_mark(seed=seed + 10 + k, width=widths[k], height=heights[k], color='#798153' if j % 2 else '#83916b')
            marks.append(s3d.at(patch, on=world.move(x=x, y=offsets[k], z=0.06)))
        scar = weather_mark(seed=seed + 40 + i, width=7, height=24, color='#626f42')
        marks.append(s3d.at(scar, on=world.move(x=-7, y=height * 0.43, z=0.09)))
    return s3d.group('culm_weathering', *marks)

def facet_frames(radius=44):
    vertices = list(s3d.ring(6, radius))
    result = []
    for i in range(6):
        a, b = (vertices[i].origin, vertices[(i + 1) % 6].origin)
        mid = ((a.x + b.x) / 2, (a.y + b.y) / 2, 0)
        result.append(s3d.Frame(mid, normal=(mid[0], mid[1], 0), up=(0, 0, 1)))
    return s3d.Frames(result)

def weather_mark(seed=1, width=2, height=60, color='#7a8053'):
    outline = s3d.poly([(-width * 0.4, 0), (-width * 0.5, height * 0.34), (-width * 0.22, height * 0.61), (-width * 0.3, height), (width * 0.35, height * 0.9), (width * 0.2, height * 0.49), (width * 0.5, height * 0.2)])
    patch = s3d.extrude('angular_longitudinal_weathering', outline, 0.12)
    s3d.material(patch, 'bark', color=color, roughness=1)
    return patch

def creeping_moss(seed=7, ground=None, host=None, count=18, spread=77, inner=38):
    samples = s3d.scatter(count * 14, ground, seed=seed)
    sites = s3d.Frames([f for f in samples if f.normal.z > 0.8 and inner ** 2 < f.origin.x ** 2 + f.origin.y ** 2 < spread ** 2])[:count]
    widths = s3d.vary(23, 9, len(sites), seed=seed + 1)
    turns = s3d.vary(0, 180, len(sites), seed=seed + 2)
    clumps = [s3d.at(moss_clump(seed=seed + 100 + i, width=w, depth=w * 0.72, height=w * 0.24), on=f.offset(-1).turn(rz=t)) for i, (f, w, t) in enumerate(zip(sites, widths, turns))]
    frames = facet_frames()
    for i, f in enumerate(frames):
        world = s3d.Frame(s3d.local(host).point(*tuple(f.origin)), normal=tuple(f.normal), up=(0, 0, 1))
        tongue = weather_mark(seed=seed + 200 + i, width=13, height=15 + i % 3 * 5, color='#4f622c')
        clumps.append(s3d.at(tongue, on=world.move(x=-5, y=0, z=0.2)))
    return s3d.group('creeping_moss', *clumps)

def moss_clump(seed=1, width=24, depth=18, height=6):
    drift = s3d.vary(0, 2, 2, seed=seed)
    clump = s3d.loft('low_angular_moss_cushion', s3d.station(0, width * 0.8, depth * 0.8), s3d.station(height * 0.4, width, depth, x=drift[0]), s3d.station(height, width * 0.4, depth * 0.45, x=drift[1], y=1))

    def moss_colour(x, y, z):
        t = 0.5 + 0.5 * s3d.noise(x / 9, y / 9, z / 6, seed=seed + 1)
        return np.stack((0.2 + 0.095 * t, 0.275 + 0.105 * t, 0.075 + 0.045 * t), axis=-1)
    s3d.material(clump, 'moss', color=moss_colour, roughness=1)
    return clump

def fallen_leaf_scatter(seed=8, ground=None, count=9, exclusion=59, border=89):
    samples = s3d.scatter(count * 35, ground, seed=seed)
    sites = s3d.Frames([f for f in samples if f.normal.z > 0.85 and exclusion ** 2 < f.origin.x ** 2 + f.origin.y ** 2 < border ** 2])[:count]
    sizes = s3d.vary(28, 6, len(sites), seed=seed + 1)
    angles = s3d.vary(0, 180, len(sites), seed=seed + 2)
    colors = ('#96603a', '#b1a05e', '#74432c', '#a47d43')
    leaves = []
    for i, (f, size, angle) in enumerate(zip(sites, sizes, angles)):
        leaf = fallen_leaf(seed=seed + 100 + i, length=size, width=size * 0.43, curl=size * 0.18, color=colors[i % len(colors)])
        leaf = s3d.at(leaf, on=f.turn(rz=angle))
        s3d.lay(leaf, over=ground)
        leaves.append(leaf)
    return s3d.group('fallen_leaf_scatter', *leaves)

def fallen_leaf(seed=1, length=30, width=13, curl=6, color='#92613a'):
    leaf = s3d.body('folded_curled_fallen_leaf', plan=[(0, 0), (length * 0.24, width * 0.7), (length * 0.5, width), (length * 0.78, width * 0.58), (length, 0)], top=[(0, 1), (length * 0.24, 2), (length * 0.5, 3), (length * 0.78, curl * 0.65), (length, curl)], bottom=[(0, 1), (length * 0.24, 1), (length * 0.5, 1.6), (length * 0.78, curl * 0.65 - 0.7), (length, curl)], n=2)
    s3d.material(leaf, 'leaf', color=color, roughness=0.98)
    rib = s3d.wire('fallen_leaf_midrib', [(0, -length * 0.12, 1), (0, 0, 1), (0, length * 0.24, 2), (0, length * 0.5, 3), (0, length * 0.78, curl * 0.65), (0, length, curl)], 0.38)
    s3d.material(rib, 'bark', color='#b59a61', roughness=1)
    return s3d.group('fallen_leaf', leaf, rib)
