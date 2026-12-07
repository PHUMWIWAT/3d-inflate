# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_laptop_clamshell_0001, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_laptop_clamshell_0001   sand3d 1.5.0
# Family: laptop_clamshell   source: articraft   joints: 1   f-score: 1.0
# Entry function: refined_laptop()

import sand3d as s3d


def refined_laptop():
    base = base_part()
    lid = lid_part()
    f = s3d.local(base, 0, 106, 18.2)
    lid = s3d.at(lid, on=f)
    s3d.joint("base_to_lid", lid, f, kind="revolute", axis="-X", range=(0, 108.86))
    return s3d.assembly("refined_laptop", base, lid)


def base_part():
    shell = s3d.extrude("base_shell", s3d.rect(320, 225, r=10.5), 16, both=True)
    shell = s3d.at(shell, z=8)
    s3d.material(shell, "aluminium", color="#94969e")
    keyboard = s3d.extrude("keyboard", s3d.rect(250, 118), 0.7, both=True)
    keyboard = s3d.at(keyboard, y=28, z=14.55)
    s3d.material(keyboard, "plastic", color="#17171a")
    track = s3d.extrude("trackpad", s3d.rect(110, 75), 0.8, both=True)
    track = s3d.at(track, y=-46, z=15.45)
    s3d.material(track, "plastic", color="#404247")
    front = s3d.extrude("front_rubber", s3d.rect(96, 12), 1, both=True)
    front = s3d.at(front, y=-86, z=0.35)
    s3d.material(front, "rubber", color="#1a1a1c")
    rear = s3d.extrude("rear_rubber", s3d.rect(96, 12), 1, both=True)
    rear = s3d.at(rear, y=84, z=0.35)
    s3d.material(rear, "rubber", color="#1a1a1c")
    return s3d.group("base", shell, keyboard, track, front, rear)


def lid_part():
    outer = s3d.extrude("lid_outer", s3d.rect(320, 218, r=10.5), 6.5, both=True)
    outer = s3d.at(outer, y=-109, z=3.25)
    s3d.material(outer, "aluminium", color="#94969e")
    display_y = -103
    bezel = s3d.extrude("bezel", s3d.rect(304, 198), 1.8, both=True)
    bezel = s3d.at(bezel, y=display_y, z=1.3)
    screen_cut = s3d.extrude("bezel_opening", s3d.rect(286, 180), 3.2, both=True)
    screen_cut = s3d.at(screen_cut, y=display_y, z=1.6)
    bezel = s3d.cut(bezel, screen_cut)
    webcam = s3d.extrude("webcam_bar", s3d.rect(8, 2.4), 0.35, both=True)
    webcam = s3d.at(webcam, y=-12, z=2.05)
    bezel = s3d.join(bezel, webcam)
    s3d.material(bezel, "plastic", color="#0d0d0f")
    screen = s3d.extrude("screen", s3d.rect(286, 180), 0.8, both=True)
    screen = s3d.at(screen, y=display_y, z=1)
    s3d.material(screen, "glass", color="#080d0f")
    strip = s3d.extrude("polymer_strip", s3d.rect(212, 7.5), 0.25, both=True)
    strip = s3d.at(strip, y=-18, z=6.375)
    s3d.material(strip, "plastic", color="#2e3033")
    return s3d.group("lid", outer, bezel, screen, strip)
