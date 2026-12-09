"""Hurricane lantern built with Sand3D from five components (Reservoir, Chimney, Support,
Wire Guard, Handle), in the component style of the Sand3D assembly guidelines.

Run with Python 3.13 or 3.11 and `pip install sand3d` (tested with sand3d 1.7.0):

    python examples/sand3d_lantern/build_lantern.py out/sand3d_lantern/lantern_raw.glb

Units are millimetres; the GLB is written in metres with the origin at the bottom centre.
Every part stays its own named mesh (no join / merge) so the Blender step can keep them apart.
"""

import sys

import sand3d as s3d

FACETS = 10  # segments per full turn: low and flat-shaded for the low-poly look


def reservoir(d=110, h=45, shoulder=12, collar_d=56):
    """Fuel tank: a flat drum with a sloped shoulder up to the burner collar."""
    r, rc = d / 2, collar_d / 2
    tank = s3d.revolve("reservoir", [(0, 0), (r, 0), (r, h - shoulder), (rc, h), (0, h)])
    s3d.material(tank, "painted_metal", color="#8c2f23", roughness=0.55)
    return tank


def burner(d=62, h=10, knob_d=12, knob_l=16):
    """Burner collar the chimney sits in, with the wick knob sticking out at the front."""
    collar = s3d.cylinder("burner_collar", d, h)
    knob = s3d.at(s3d.cylinder("wick_knob", knob_d, knob_l), y=-d / 2, z=h / 2, rx=90)
    s3d.material(collar, "brass", color="#b08a3e", roughness=0.4)
    s3d.material(knob, "brass", color="#b08a3e", roughness=0.4)
    return s3d.group("burner", collar, knob)


def chimney(d_base=54, d_belly=82, d_top=50, h=120):
    """Glass globe: narrow at both ends, bulging at the middle. It glows when the lantern is lit."""
    belly_z = h * 0.45
    glass = s3d.revolve("chimney_glass", [(0, 0), (d_base / 2, 0), (d_belly / 2, belly_z),
                                          (d_top / 2, h), (0, h)])
    s3d.material(glass, "glass", color="#ffc46b", roughness=0.1, transmission=0, emission=4)
    return glass


def support(d=108, h=14, vent_d=48, vent_h=18, posts=2, post_r=48, post_d=6, post_h=150):
    """Top cap (a wide brim with a vent) and the two side posts that hold it above the reservoir."""
    cap = s3d.revolve("top_cap", [(0, 0), (d / 2, 0), (vent_d / 2, h), (vent_d / 2, h + vent_h),
                                  (0, h + vent_h)])
    s3d.material(cap, "painted_metal", color="#8c2f23", roughness=0.55)
    rod = s3d.cylinder("support_post", post_d, post_h)
    s3d.material(rod, "steel", color="#3b3b3b", roughness=0.5)
    rods = s3d.at(rod, on=s3d.ring(posts, post_r))
    return s3d.group("support", *rods), cap


def wire_guard(n=6, r=30, h=110, bow=14, wire_d=3):
    """Protective cage: n bowed rods around the glass, each in its ring frame (X points outward)."""
    rod = s3d.wire("guard_rod", [(0, 0, 0), (bow, 0, h * 0.45), (0, 0, h)], wire_d, fillet=40)
    s3d.material(rod, "steel", color="#3b3b3b", roughness=0.5)
    rods = s3d.at(rod, on=s3d.ring(n, r, start=30))
    hoop = s3d.torus("guard_hoop", 2 * (r + bow), wire_d)
    s3d.material(hoop, "steel", color="#3b3b3b", roughness=0.5)
    return s3d.group("wire_guard", *rods, s3d.at(hoop, z=h * 0.45))


def handle(span=96, rise=70, wire_d=5):
    """Carry handle (bail): a bent wire across the top, ends hooked into the cap."""
    half = span / 2
    bail = s3d.wire("handle", [(-half, 0, 0), (-half, 0, rise * 0.5), (0, 0, rise),
                               (half, 0, rise * 0.5), (half, 0, 0)], wire_d, fillet=30)
    s3d.material(bail, "steel", color="#3b3b3b", roughness=0.5)
    return bail


def lantern(tank_h=45, burner_h=10, glass_h=120):
    """Head: builds no geometry, only places the five components and publishes anchors."""
    s3d.facets(FACETS, smooth=False)
    glass_z = tank_h + burner_h
    cap_z = glass_z + glass_h
    posts, cap = support(post_h=cap_z - tank_h + 2)
    return s3d.assembly(
        "lantern",
        reservoir(h=tank_h),
        s3d.at(burner(h=burner_h), z=tank_h),
        s3d.at(chimney(h=glass_h), z=glass_z),
        s3d.at(posts, z=tank_h - 2),
        s3d.at(cap, z=cap_z),
        s3d.at(wire_guard(h=glass_h - 10), z=glass_z + 5),
        s3d.at(handle(), z=cap_z + 2),
        top=s3d.Frame((0, 0, cap_z)),
    )


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out/sand3d_lantern/lantern_raw.glb"
    s3d.empty_scene()
    s3d.export(lantern(), out)
    print("wrote", out)
