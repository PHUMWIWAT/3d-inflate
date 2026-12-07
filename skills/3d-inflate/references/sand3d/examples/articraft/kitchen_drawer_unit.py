# Source: Sand3D Articraft dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-articraft
# Original object: Articraft Data, Matt Zhou et al., record rec_drawer_cabinet_with_sliding_drawers_6cc57e89799c4777b1b051b6235cd0ba, CC BY 4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: articraft-rec_drawer_cabinet_with_sliding_drawers_6cc57e89799c4777b1b051b6235cd0ba   sand3d 1.5.0
# Family: drawer_cabinet_with_sliding_drawers   source: articraft   joints: 3   f-score: 1.0
# Entry function: kitchen_drawer_unit()

import sand3d as s3d


def kitchen_drawer_unit():
    cabinet = cabinet_part()
    children = [cabinet]
    for i, z in enumerate((102, 352, 602)):
        drawer = drawer_part(i)
        f = s3d.local(cabinet, 0, 0, z)
        drawer = s3d.at(drawer, on=f)
        s3d.joint(f"slide_{i}", drawer, f, kind="prismatic", axis="-Y", range=(0, 450))
        children.append(drawer)
    return s3d.assembly("kitchen_drawer_unit", *children)


def slab(name, x, y, z):
    return s3d.extrude(name, s3d.rect(x, y), z, both=True)


def dress(ob):
    return s3d.material(ob, "painted_metal", color="#b2b2b2")


def cabinet_part(width=350, depth=580, height=850, thickness=20, plinth_h=100):
    inside_w = width - 2 * thickness
    inside_d = depth - thickness
    inside_h = height - plinth_h - 2 * thickness
    shell = s3d.at(slab("cabinet_shell", width, depth, height), y=depth / 2, z=height / 2)
    cavity = s3d.at(
        slab("cavity", inside_w, inside_d, inside_h),
        y=(depth - thickness) / 2,
        z=plinth_h + thickness + inside_h / 2,
    )
    s3d.cut(shell, cavity)
    recess = s3d.at(slab("recess", width, 50, plinth_h), y=25, z=plinth_h / 2)
    s3d.cut(shell, recess)
    under_d = depth - 50 - thickness
    lower = s3d.at(slab("under", inside_w, under_d, plinth_h), y=50 + under_d / 2, z=plinth_h / 2)
    s3d.cut(shell, lower)
    pieces = [dress(shell)]
    for i, zoff in enumerate((102, 352, 602)):
        pair = s3d.at(slab(f"cabinet_rails_{i}", 10, 500, 40), y=270, z=zoff + 50)
        left = s3d.at(s3d.copy(pair), x=-152)
        right = s3d.at(s3d.copy(pair), x=152)
        s3d.join(left, right)
        pieces.append(dress(left))
    return s3d.group("cabinet", *pieces)


def drawer_part(i):
    width = 350
    height = 850
    plinth_h = 100
    fw = width - 4
    fh = (height - plinth_h) / 3 - 4
    front = s3d.at(slab(f"drawer_{i}_front", fw, 20, fh), y=-10, z=fh / 2)
    op = s3d.at(slab("opening", fw - 80, 12, 25), y=-14, z=fh - 60)
    s3d.cut(front, op)
    under = s3d.at(slab("undercut", fw - 80, 8, 15), y=-18, z=fh - 40)
    s3d.cut(front, under)
    box = s3d.at(slab(f"drawer_{i}_box", 270, 500, 180), y=250, z=110)
    inside = s3d.at(slab("drawer_cavity", 240, 470, 165), y=250, z=117.5)
    s3d.cut(box, inside)
    rails = s3d.at(slab(f"drawer_{i}_rails", 14, 500, 30), y=250, z=50)
    l = s3d.at(s3d.copy(rails), x=-141)
    r = s3d.at(s3d.copy(rails), x=141)
    s3d.join(l, r)
    return s3d.group(f"drawer_{i}", dress(front), dress(box), dress(l))
