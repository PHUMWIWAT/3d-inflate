# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Kartografická síť na kouli" by voracova.sarka, https://sketchfab.com/3d-models/67b4079986a3438e9c1ab3797cdb75c1, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-67b4079986a3438e9c1ab3797cdb75c1   sand3d 1.5.0
# Family: measuring instrument   source: objaverse   joints: 0   f-score: 1.0
# Entry function: spherical_cage()

import sand3d as s3d
import math


def spherical_cage():
    bands = s3d.at(meridian_bands(), z=-149)
    return s3d.assembly("spherical_cage", bands)


def meridian_bands(radius=137, band=24, count=6, height=298):
    hoop = band_hoop(radius=radius, band=band)
    hoop = s3d.at(hoop, ry=90)
    frames = s3d.ring(n=count, r=0, angle=150, on=s3d.Frame(normal=(1,0,0)))
    hoops = s3d.at(hoop, on=frames)
    hoops = s3d.transform(hoops, z=height/2)
    cross = s3d.at(transverse_bands(), z=0)
    return s3d.group("meridian_bands", hoops, cross)


def band_hoop(radius=137, band=24):
    profile = s3d.revolve("hoop", s3d.poly([(radius+band/2,0),(radius+band/math.sqrt(8),band/math.sqrt(8)),(radius,band/2),(radius-band/math.sqrt(8),band/math.sqrt(8)),(radius-band/2,0),(radius-band/math.sqrt(8),-band/math.sqrt(8)),(radius,-band/2),(radius+band/math.sqrt(8),-band/math.sqrt(8))]))
    return s3d.material(profile, kind="plastic", color="#e6e6e6")


def transverse_bands(radius=137, band=24, height=298):
    middle=s3d.at(band_hoop(radius=radius, band=band), z=height/2, ry=90)
    shoulder=s3d.at(band_hoop(radius=radius*math.sqrt(3)/2, band=band), x=radius/2, z=height/2, ry=90)
    shoulder_image=s3d.transform(s3d.copy(shoulder), mirror="x")
    polar=s3d.at(band_hoop(radius=radius/2, band=band), x=radius*math.sqrt(3)/2, z=height/2, ry=90)
    polar_image=s3d.transform(s3d.copy(polar), mirror="x")
    return s3d.group("transverse_bands", middle, shoulder, shoulder_image, polar, polar_image)
