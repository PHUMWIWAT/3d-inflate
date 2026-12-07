# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-e22c962f09619f9df1b7   sand3d 1.7.0
# Domain / family / style: manufactured / toys-and-games / low-poly
# Triangles: 3760   semantic score: 1.0
# Entry function: moss_overtaken_memory_tile()
# Prompt: Hexagonal memory game piece, identifiable and overtaken by Sheet moss, on a generous area of bare soil, with a flat, angular form in low-poly style.

import sand3d as s3d
import numpy as np


def moss_overtaken_memory_tile(seed=0):
    s3d.facets(6, smooth=False)
    diameter, wood_h, paint_h = 76, 5, 1
    ground = bare_soil_ground(seed=seed + 1)
    contact = s3d.snap(ground, [s3d.Frame((0, 0, 15))], direction='-Z')[0]
    core = s3d.at(hexagonal_wood_core(d=diameter, h=wood_h, seed=seed + 2), on=contact)
    face = s3d.at(ivory_painted_face(d=diameter - 1, h=paint_h, seed=seed + 3), on=core.face('+Z'))
    symbol = s3d.at(blue_matching_symbol(seed=seed + 4), on=face.face('+Z').move(x=7, y=-8))
    moss = s3d.at(spreading_sheet_moss(d=diameter, seed=seed + 5), on=face.face('+Z'))
    creep = s3d.at(moss_edge_creep(d=diameter, depth=wood_h * .7, seed=seed + 6), on=face.face('+Z'))
    debris = soil_clods_and_rock_chips(ground=ground, seed=seed + 7)
    return s3d.assembly('moss_overtaken_memory_tile', ground, core, face, symbol, moss, creep, debris)


def bare_soil_ground(w=190, d=170, h=6, relief=1.4, seed=0):
    # Normalized surveyed outline of a broad, angular patch of earth.
    outline = [(-.5,-.31),(-.42,-.48),(-.12,-.5),(.22,-.48),(.45,-.37),(.5,-.08),(.47,.28),(.30,.48),(-.08,.5),(-.39,.42),(-.5,.16)]
    ground = s3d.extrude('bare_brown_earth', s3d.poly([(x*w,y*d) for x,y in outline]), h)
    def terrain(x,y,z):
        margin = np.clip((np.sqrt(x*x+y*y)-43)/22, 0, 1)
        return margin*s3d.noise(x/29,y/29,z/29,seed=seed)
    ground = s3d.displace(ground, relief, 30, noise=terrain, direction='+Z', faces='top', step=17)
    def earth_color(x,y,z):
        t = np.clip(.5+.5*s3d.noise(x/24,y/24,z/24,seed=seed+1),0,1)
        return np.array([.235,.145,.086])[None,:] + t[:,None]*np.array([.105,.083,.055])[None,:]
    s3d.material(ground, 'soil', color=earth_color, roughness=1)
    return ground


def hexagonal_wood_core(d=76, h=5, bevel=.65, seed=0):
    core = s3d.extrude('exposed_tan_wood_edge', s3d.polygon(6,d), h)
    core = s3d.chamfer(core, bevel, edges='top bottom')
    s3d.material(core, 'birch', color='#b68b54', roughness=.8)
    return core


def ivory_painted_face(d=75, h=1, bevel=.25, seed=0):
    paint = s3d.extrude('warm_ivory_painted_face', s3d.polygon(6,d), h)
    paint = s3d.chamfer(paint, bevel, edges='top')
    s3d.material(paint, 'painted_metal', color='#e5d7b5', metallic=0, roughness=.78)
    return paint


def blue_matching_symbol(d=27, line=4.5, h=.16, seed=0):
    symbol = s3d.extrude('blue_diamond_matching_mark', s3d.polygon(4,d), h)
    tool = s3d.extrude('open_diamond_centre', s3d.polygon(4,d-2*line), h*2)
    symbol = s3d.cut(symbol,tool)
    s3d.material(symbol, 'plastic', color='#326d98', roughness=.83)
    return symbol


def spreading_sheet_moss(d=76, thickness=.85, relief=.28, seed=0):
    outline = moss_outline(d/2, seed=seed+3)
    mat = s3d.extrude('close_fitting_sheet_moss', s3d.poly(outline), thickness)
    mat = s3d.displace(mat, relief, 4, seed=seed, faces='top', direction='+Z', step=2.8)
    def moss_color(x,y,z):
        v = s3d.noise(x/7,y/7,z/7,seed=seed+1)
        lo = np.array([.17,.235,.079])
        hi = np.array([.39,.43,.15])
        t = np.clip(.48+v*.85,0,1)
        return lo[None,:]*(1-t[:,None])+hi[None,:]*t[:,None]
    s3d.material(mat,'moss',color=moss_color,roughness=1)
    patches = layered_moss_patches(mat=mat, outline=outline, seed=seed+2)
    return s3d.group('spreading_sheet_moss', mat, patches)


def moss_outline(r=38, fringe=.035, seed=0):
    # Normalized anchors describe the broad sheet: perimeter above, ragged invasion front below.
    anchors = [(-1,0),(-.5,.85),(.48,.85),(.78,.25),(.59,.15),(.38,.02),(.10,-.22),(-.10,-.27),(-.22,-.55),(-.48,-.81),(-.8,-.3)]
    rng = np.random.default_rng(seed)
    points=[]
    for a,b in zip(anchors,anchors[1:]+anchors[:1]):
        ax,ay=a
        bx,by=b
        dx,dy=bx-ax,by-ay
        length=(dx*dx+dy*dy)**.5
        jag=rng.uniform(-fringe,fringe)
        points.extend([(ax*r,ay*r),(((ax+bx)/2-dy*jag/length)*r,((ay+by)/2+dx*jag/length)*r)])
    return points


def layered_moss_patches(mat, outline, count=105, width=3.9, depth=2.6, h=.24, seed=0):
    sites = s3d.scatter(count*2, mat, seed=seed)
    def edge_distance(px,py):
        best = 1e9
        for (ax,ay),(bx,by) in zip(outline,outline[1:]+outline[:1]):
            dx,dy=bx-ax,by-ay
            t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
            best=min(best,((px-ax-t*dx)**2+(py-ay-t*dy)**2)**.5)
        return best
    kept = [f for f in sites if f.point(z=1).z-f.origin.z>.75 and edge_distance(f.origin.x,f.origin.y)>width/2][:count]
    frames = s3d.Frames(kept).jitter(rz=180,seed=seed+1)
    patch = s3d.loft('thin_angular_moss_scales',s3d.station(0,width,depth),s3d.station(h,width*.7,depth*.75,x=width*.08))
    s3d.material(patch,'moss',color='#6c7533',roughness=1)
    scales = s3d.at(patch,on=frames,scale=s3d.vary(1,.28,len(frames),seed=seed+2))
    return s3d.group('layered_moss_patches',scales)


def moss_edge_creep(d=76, depth=3.5, width=7, wall=.45, seed=0):
    r=d/2
    edge_y=r*np.sqrt(3)/2
    # The top overlaps the mat; lower stations follow the paint and wood bevels outward.
    rear = s3d.loft('bevel_hugging_moss_tongue',s3d.station(-depth,width*.45,wall,y=edge_y+wall/2),s3d.station(-wall*3,width*.9,wall,y=edge_y+wall/2),s3d.station(-wall,width*1.2,wall*2,y=edge_y-wall/2),s3d.station(wall,width*1.65,wall*4,y=edge_y-wall*2))
    s3d.material(rear,'moss',color='#475923',roughness=1)
    rear = s3d.at(rear,x=-r*.25+s3d.vary(0,wall,1,seed=seed)[0])
    left = s3d.transform(s3d.copy(rear),rz=360/6)
    return s3d.group('moss_edge_creep',rear,left)


def soil_clods_and_rock_chips(ground, seed=0, count=30):
    sites = s3d.scatter(count*4,ground,seed=seed)
    kept = [f for f in sites if f.point(z=1).z-f.origin.z>.8 and f.origin.x**2+f.origin.y**2>48**2 and f.origin.z>4][:count]
    frames=s3d.Frames(kept).jitter(rz=180,seed=seed+1)
    clod = angular_ground_fragment(seed=seed+2)
    clods=s3d.at(clod,on=s3d.Frames(list(frames)[:-5]),scale=s3d.vary(1,.45,len(frames)-5,seed=seed+3))
    chip = angular_ground_fragment(w=4.5,d=3,h=1.5,color='#807767',kind='rock',seed=seed+4)
    chips=s3d.at(chip,on=s3d.Frames(list(frames)[-5:]),scale=s3d.vary(1,.3,5,seed=seed+5))
    return s3d.group('soil_clods_and_rock_chips',clods,chips)


def angular_ground_fragment(w=6,d=4.5,h=2.6,color='#60432a',kind='soil',seed=0):
    points = s3d.ring(6,1).jitter(x=.16,y=.16,seed=seed)
    base=[(f.origin.x*w/2,f.origin.y*d/2,0) for f in points]
    top=[(-w*.18,d*.1,h),(w*.19,-d*.12,h*.77)]
    fragment=s3d.hull('angular_ground_fragment',base+top)
    s3d.material(fragment,kind,color=color,roughness=1)
    return fragment
