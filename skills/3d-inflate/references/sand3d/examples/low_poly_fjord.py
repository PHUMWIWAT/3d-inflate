# Source: Sand3D Nature dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-nature
# Asset id: nature-0368ad8eb20d0ce88b22   sand3d 1.7.0
# Domain / family / style: water-features / shorelines-and-tide-pools / low-poly
# Triangles: 2542   semantic score: 1.0
# Entry function: low_poly_fjord()
# Prompt: Fjord, could you give it a low-poly look with flat, angular forms? Include a single fjord amid shaped terrain with relief and channels.

import sand3d as s3d
import numpy as np


def low_poly_fjord(seed=0):
    s3d.units("m")
    s3d.facets(6, smooth=False)
    land = terrain_landform(seed=seed + 11)
    sea = fjord_water(land, seed=seed + 23)
    return s3d.assembly("low_poly_fjord", land, sea)


def terrain_landform(seed=11, width=5200, length=8000, plinth=100, seabed=60, sea_level=180, relief=2100, mesh_step=220, jitter=70):
    course = fjord_course()
    def elevation(x,y,z):
        return np.clip(z/plinth,0,1)*(mountain_height(x,y,course,seed+3)-plinth)/relief
    land = s3d.box("continuous_mountain_mass", width, length, plinth)
    land = s3d.displace(land, jitter, 600, seed=seed+1, direction="+X", faces="top", step=mesh_step)
    land = s3d.displace(land, jitter, 600, seed=seed+2, direction="+Y", faces="top", step=0)
    land = s3d.displace(land, relief, mesh_step, noise=elevation, direction="+Z", step=0)
    left = [(c-w,y) for y,c,w in course]
    right = [(c+w,y) for y,c,w in course[-2::-1]]
    basin = s3d.at(s3d.extrude("single_winding_basin", s3d.poly(left+right), relief*2), z=seabed)
    land = s3d.cut(land, basin)
    s3d.material(land, "rock", color=stone_colour, roughness=1)
    return land


def fjord_course(stations=36, length=6900, head=2650, mouth=1120, throat=300, sway=620, recess=100):
    # Two broad bends and smaller rocky coves, all tapering to one closed head.
    t = np.linspace(0,1,stations)
    y = head-length*(1-t)
    centre = sway*(np.sin(3*np.pi*t-.6)+.18*np.sin(7*np.pi*t))
    halfwidth = (throat+(mouth-throat)*(1-t)**2+recess*np.sin(8*np.pi*t+.5))*np.minimum(1,(1-t)*12)
    return np.stack((y,centre,halfwidth),axis=-1)


def mountain_height(x,y,course,seed,shoulder=760,ridge_height=1290,gully_depth=290,gully_spacing=1230,gully_width=210,crest_wander=.18,outer_slope=1500):
    centre = np.interp(y,course[:,0],course[:,1])
    halfwidth = np.interp(y,course[:,0],course[:,2])
    side = np.where(x>centre,1.,-1.)
    distance = np.maximum(np.abs(x-centre)-halfwidth,(y-course[-1,0])*1.15)
    crest = shoulder*(1+crest_wander*np.sin(y/740+side))
    ridge = np.clip(np.where(distance<crest,distance/crest,1-(distance-crest)/outer_slope),0,1)
    variation = 1+.23*np.cos(y/570+side)+.18*s3d.noise(x/1100,y/900,0,seed=seed)
    height = 450+ridge_height*ridge*variation+110*np.cos(y/840-side)
    gully_axis = ((y+side*.42*distance+gully_spacing/2)%gully_spacing)-gully_spacing/2
    gullies = np.maximum(0,1-np.abs(gully_axis)/gully_width)
    height -= gully_depth*gullies*np.clip(distance/gully_width,0,1)*np.clip((1900-distance)/1000,0,1)
    return np.maximum(height,290)


def stone_colour(x,y,z,n):
    # Northerly exposures are moisture-darkened stone, not baked lighting.
    rock = np.stack((x*0+.39,x*0+.42,x*0+.43),axis=-1)
    earthy = np.stack((x*0+.40,x*0+.37,x*0+.31),axis=-1)
    bands = s3d.noise(x/850,y/1000,z/650,seed=51)
    rgb = np.where((bands>.16)[:,None],earthy,rock)
    damp = np.where(n[1]>.12,.70,1.0)
    rgb = rgb*damp[:,None]
    gentle = (n[2]>.83)&(z<1300)&(bands>0)
    rgb = np.where(gentle[:,None],np.array([.28,.34,.24]),rgb)
    rgb = np.where((z<190)[:,None],np.array([.19,.23,.25]),rgb)
    return rgb


def fjord_water(terrain,seed=23,width=5200,length=8000,sea_level=180,dam_thickness=20):
    # The temporary dam is deleted; the visible shore is inherited from the carved terrain.
    dam = s3d.at(s3d.box("temporary_mouth_closure",width,dam_thickness,sea_level+dam_thickness),y=-length/2+dam_thickness/2)
    container = s3d.join(s3d.copy(terrain),dam)
    water = s3d.fill("deep_blue_seawater",container,sea_level)
    s3d.delete(container)
    roughness = s3d.vary(.29,.01,1,seed=seed)[0]
    s3d.material(water,"water",color="#103e60",roughness=roughness,transmission=.12,absorb="#164968",absorb_distance=250,metallic=0)
    return water
