# Source: Sand3D Objaverse dataset by Sandflow, CC BY 4.0 — https://huggingface.co/datasets/Sandflow/sand3d-objaverse
# Original object: "Animated Boat Propeller" by AlexanderHogstedt, https://sketchfab.com/3d-models/c1a4058298f84242a222410a210ed3fd, CC-BY-4.0; modified: rewritten as a sand3d program
# Original licence: CC-BY-4.0
# Asset id: objaverse-c1a4058298f84242a222410a210ed3fd   sand3d 1.5.0
# Family: watercraft   source: objaverse   joints: 0   f-score: 1.0
# Entry function: impeller()

import sand3d as s3d


def impeller():
    base = s3d.at(block(), x=1, y=322, z=-35)
    rod = s3d.at(shaft(), y=84, z=-12)
    return s3d.assembly('impeller', base, rod)


def block(w=76, d=149, h=71):
    solid = s3d.box('block', w=w, d=d, h=h)
    s3d.material(solid, 'plastic', color='#818181')
    return s3d.group('block', solid)


def shaft(d=23, length=172):
    solid = s3d.at(s3d.cylinder('shaft', d=d, h=length), y=0, z=d/2, rx=-90)
    s3d.material(solid, 'painted_metal', color='#272626')
    head = s3d.at(hub(), y=-84, z=d/2-39)
    return s3d.group('shaft', solid, head)


def hub(d=78, nose=103, rear=89):
    solid = s3d.revolve('hub', s3d.poly([(0,-nose),(16,-75),(28,-48),(34,-27),(d/2,0),(37,24),(32,48),(24,67),(11.5,rear),(0,rear)]))
    solid = s3d.at(solid, rx=-90, z=d/2)
    s3d.material(solid, 'painted_metal', color='#272626')
    vanes = s3d.at(blades(), z=d/2-135.65)
    return s3d.group('hub', solid, vanes)


def blades(radius=135.65, t=1.8):
    blade = s3d.group('radial_blade', s3d.at(blade_skin(radius=radius, t=t), ry=90))
    copies = [blade]
    for angle in (90,180,270):
        copies.append(s3d.transform(s3d.copy(blade), ry=angle))
    whole = s3d.at(s3d.group('radial_set', *copies), z=radius)
    return s3d.group('blades', whole)

def blade_skin(radius, t):
    sections = []
    for r,chord,y,z,pitch in [(25,60,0,-4,18),(49,63,0,-6,8),(81,58,0,-2,-14),(119,46,6,5,-40),(radius,2,11,9,-51)]:
        sections.append(s3d.at(s3d.rect(w=chord, d=t), x=-z, y=y, z=r, rz=pitch))
    solid = s3d.loft('blade', *sections)
    s3d.material(solid, 'painted_metal', color='#272626')
    return solid
