# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_tackle_box_with_simple_hinged_lid_cb863772e1894999b38c7c8254e4c8a9, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_tackle_box_with_simple_hinged_lid_cb863772e1894999b38c7c8254e4c8a9   sand3d 1.5.0
# Family: tackle_box_with_simple_hinged_lid   source: articraft   joints: 1   f-score: 1.0
# Entry function: tackle_box()

import sand3d as s3d


def tackle_box():
    base = base_part()
    lid_obj = lid()
    f = s3d.local(base, 0, 100, 100)
    lid_obj = s3d.at(lid_obj, on=f)
    s3d.joint("lid_hinge", lid_obj, f, kind="revolute", axis="-X", range=(0, 114.59))
    return s3d.assembly("tackle_box", base, lid_obj)


def base_part(w=350, d=200, h=100, t=5):
    shell = s3d.box("base_shell", w, d, h)
    shell = s3d.shell(shell, t, open="top")
    d1 = s3d.at(s3d.box("divider1", w - 10, 5, h - 5), z=0)
    d2 = s3d.at(s3d.box("divider2", 5, d - 10, h - 5), x=-80, z=0)
    d3 = s3d.at(s3d.box("divider3", 5, d - 10, h - 5), x=80, z=0)
    shell = s3d.join(shell, d1, d2, d3)
    shell = s3d.material(shell, "plastic", color="#b2b2b2")
    return s3d.group("base", shell)


def lid(w=350, d=200, h=20, t=5):
    shell = s3d.box("lid_shell", w, d, h)
    shell = s3d.shell(shell, t, open="bottom")
    shell = s3d.at(shell, y=-d / 2, z=0)
    shell = s3d.material(shell, "plastic", color="#b2b2b2")
    return s3d.group("lid", shell)
