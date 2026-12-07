"""Generate the inflate test images (Pillow only).

    python tests/make_test_images.py            # writes tests/images/*.png

Each image targets one case from references/inflate-workflow.md (holes, islands, thin parts,
no alpha, several pieces, text, tiny and large inputs, back image).
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")


def canvas(w=512, h=512, bg=(0, 0, 0, 0)):
    im = Image.new("RGBA", (w, h), bg)
    return im, ImageDraw.Draw(im)


def gradient_fill(im, mask, c0, c1):
    w, h = im.size
    grad = Image.new("RGBA", (w, h))
    px = grad.load()
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3)) + (255,)
        for x in range(w):
            px[x, y] = c
    im.paste(grad, (0, 0), mask)


def star(cx, cy, r0, r1, n=5):
    pts = []
    for i in range(2 * n):
        r = r1 if i % 2 == 0 else r0
        a = math.pi / n * i - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def font(size):
    for name in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def main():
    os.makedirs(OUT, exist_ok=True)
    made = []

    def save(im, name):
        im.save(os.path.join(OUT, name))
        made.append(name)

    # 01 circle: plush/food basics
    im, d = canvas()
    d.ellipse((56, 56, 456, 456), fill=(230, 120, 40, 255))
    d.ellipse((150, 160, 210, 220), fill=(40, 30, 20, 255))
    d.ellipse((300, 160, 360, 220), fill=(40, 30, 20, 255))
    d.arc((160, 220, 350, 380), 20, 160, fill=(40, 30, 20, 255), width=14)
    save(im, "01_circle_face.png")

    # 02 star: sharp concave corners
    im, d = canvas()
    d.polygon(star(256, 270, 95, 230), fill=(250, 210, 40, 255))
    save(im, "02_star.png")

    # 03 ring: one hole
    im, d = canvas()
    d.ellipse((40, 40, 472, 472), fill=(200, 60, 60, 255))
    d.ellipse((170, 170, 342, 342), fill=(0, 0, 0, 0))
    save(im, "03_ring_hole.png")

    # 04 donut with a dot inside the hole: island in a hole
    im, d = canvas()
    d.ellipse((30, 30, 482, 482), fill=(160, 90, 200, 255))
    d.ellipse((140, 140, 372, 372), fill=(0, 0, 0, 0))
    d.ellipse((220, 220, 292, 292), fill=(60, 200, 120, 255))
    save(im, "04_island_in_hole.png")

    # 05 text logo: many pieces and holes
    im, d = canvas(1024, 384)
    d.rounded_rectangle((8, 8, 1016, 376), 60, fill=(20, 40, 90, 255))
    d.text((512, 192), "FIVEM 3D", font=font(170), fill=(255, 255, 255, 255), anchor="mm")
    save(im, "05_text_sign.png")

    # 06 text only (letters are separate outlines, A/R/O have holes)
    im, d = canvas(1024, 320)
    d.text((512, 160), "ROAD", font=font(240), fill=(240, 70, 40, 255), anchor="mm")
    save(im, "06_text_only.png")

    # 07 heart on white background, no alpha
    im = Image.new("RGB", (512, 512), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.ellipse((70, 90, 270, 290), fill=(220, 30, 60))
    d.ellipse((242, 90, 442, 290), fill=(220, 30, 60))
    d.polygon([(82, 220), (430, 220), (256, 450)], fill=(220, 30, 60))
    save(im, "07_heart_no_alpha.png")

    # 08 tree: thin trunk and wide crown (thin parts)
    im, d = canvas(512, 768)
    d.rectangle((236, 430, 276, 760), fill=(110, 70, 40, 255))
    d.ellipse((60, 40, 452, 480), fill=(50, 150, 60, 255))
    save(im, "08_tree_thin_trunk.png")

    # 09 stick figure: very thin limbs
    im, d = canvas(512, 768)
    c = (30, 30, 30, 255)
    d.ellipse((196, 30, 316, 150), fill=c)
    d.line((256, 150, 256, 470), fill=c, width=26)
    d.line((256, 230, 120, 360), fill=c, width=22)
    d.line((256, 230, 392, 360), fill=c, width=22)
    d.line((256, 470, 150, 740), fill=c, width=24)
    d.line((256, 470, 362, 740), fill=c, width=24)
    save(im, "09_stick_figure.png")

    # 10 three separate pieces (bubbles)
    im, d = canvas(768, 512)
    d.ellipse((30, 200, 250, 420), fill=(80, 170, 240, 255))
    d.ellipse((290, 60, 560, 330), fill=(240, 120, 200, 255))
    d.ellipse((590, 300, 730, 440), fill=(250, 220, 80, 255))
    save(im, "10_three_pieces.png")

    # 11 pillow: rounded square with a gradient
    im, d = canvas()
    m = Image.new("L", (512, 512), 0)
    ImageDraw.Draw(m).rounded_rectangle((40, 80, 472, 432), 70, fill=255)
    gradient_fill(im, m, (250, 230, 200), (200, 140, 110))
    save(im, "11_pillow_gradient.png")

    # 12 leaf with a soft (anti-aliased) edge
    big, d = canvas(1024, 1024)
    d.ellipse((200, 80, 824, 940), fill=(70, 160, 50, 255))
    d.line((512, 120, 512, 1010), fill=(40, 100, 30, 255), width=16)
    save(big.resize((512, 512), Image.LANCZOS), "12_leaf_antialiased.png")

    # 13 tiny input
    im, d = canvas(32, 32)
    d.ellipse((3, 3, 28, 28), fill=(255, 60, 60, 255))
    save(im, "13_tiny_32px.png")

    # 14 large input (2048) with noise specks that should be dropped
    im, d = canvas(2048, 2048)
    d.polygon(star(1024, 1080, 420, 960, 6), fill=(90, 200, 220, 255))
    for i in range(30):
        x, y = (i * 263) % 2000 + 20, (i * 677) % 2000 + 20
        d.ellipse((x, y, x + 3, y + 3), fill=(255, 0, 0, 255))
    save(im, "14_large_2048_specks.png")

    # 15 photo-like card: full image, no alpha, used with --bg none
    im = Image.new("RGB", (640, 400))
    gradient_fill(im, Image.new("L", (640, 400), 255), (40, 90, 160), (230, 200, 120))
    ImageDraw.Draw(im).text((320, 200), "POSTER", font=font(110), fill=(255, 255, 255), anchor="mm")
    save(im, "15_poster_card.png")

    # 16 a shape touching the image edge
    im, d = canvas(400, 400)
    d.rectangle((0, 100, 399, 300), fill=(120, 120, 220, 255))
    save(im, "16_touches_edge.png")

    # 17 front + 18 back of a character (back image test)
    im, d = canvas()
    d.ellipse((120, 40, 392, 300), fill=(200, 150, 100, 255))   # head
    d.ellipse((100, 40, 180, 120), fill=(150, 100, 60, 255))     # ear left
    d.ellipse((332, 40, 412, 120), fill=(150, 100, 60, 255))     # ear right
    d.ellipse((150, 250, 362, 500), fill=(200, 150, 100, 255))  # body
    d.ellipse((190, 140, 225, 175), fill=(20, 20, 20, 255))
    d.ellipse((287, 140, 322, 175), fill=(20, 20, 20, 255))
    d.ellipse((235, 200, 277, 230), fill=(90, 50, 30, 255))
    save(im, "17_bear_front.png")
    im, d = canvas()
    d.ellipse((120, 40, 392, 300), fill=(170, 125, 85, 255))
    d.ellipse((100, 40, 180, 120), fill=(150, 100, 60, 255))
    d.ellipse((332, 40, 412, 120), fill=(150, 100, 60, 255))
    d.ellipse((150, 250, 362, 500), fill=(170, 125, 85, 255))
    d.ellipse((236, 420, 276, 460), fill=(240, 230, 220, 255))   # tail
    save(im, "18_bear_back.png")

    # 19 burger: stacked colour layers in one outline (food)
    im, d = canvas()
    d.chord((70, 90, 442, 330), 180, 360, fill=(220, 150, 60, 255))          # top bun
    for x, y in ((170, 150), (240, 125), (310, 150), (210, 185), (290, 180)):
        d.ellipse((x, y, x + 14, y + 8), fill=(250, 235, 190, 255))           # sesame
    d.rounded_rectangle((60, 205, 452, 235), 14, fill=(90, 190, 60, 255))     # lettuce
    d.rounded_rectangle((66, 232, 446, 262), 10, fill=(230, 60, 40, 255))     # tomato
    d.polygon([(70, 262), (442, 262), (420, 285), (256, 300), (92, 285)], fill=(250, 200, 40, 255))  # cheese
    d.rounded_rectangle((72, 280, 440, 330), 22, fill=(110, 60, 35, 255))     # patty
    d.rounded_rectangle((80, 330, 432, 400), 30, fill=(220, 150, 60, 255))    # bottom bun
    save(im, "19_burger.png")

    # 20 police badge: star with a ring hole and text in the middle (sticker)
    im, d = canvas()
    d.polygon(star(256, 262, 150, 240, 7), fill=(230, 190, 60, 255))
    d.ellipse((136, 142, 376, 382), fill=(30, 50, 110, 255))
    d.ellipse((176, 182, 336, 342), fill=(0, 0, 0, 0))
    d.text((256, 262), "LS", font=font(70), fill=(230, 190, 60, 255), anchor="mm")
    save(im, "20_police_badge.png")

    # 21 cat plush: ears, tail curl and paws (plush, several thin parts)
    im, d = canvas(512, 640)
    fur, dark = (240, 160, 70, 255), (60, 40, 30, 255)
    d.polygon([(140, 60), (200, 150), (120, 170)], fill=fur)                  # ear left
    d.polygon([(372, 60), (312, 150), (392, 170)], fill=fur)                  # ear right
    d.ellipse((110, 90, 402, 330), fill=fur)                                   # head
    d.ellipse((140, 280, 372, 590), fill=fur)                                  # body
    d.arc((300, 380, 480, 600), 270, 90, fill=fur, width=34)                  # tail
    d.ellipse((150, 550, 230, 610), fill=fur)                                  # paw left
    d.ellipse((282, 550, 362, 610), fill=fur)                                  # paw right
    d.ellipse((185, 190, 215, 225), fill=dark)
    d.ellipse((297, 190, 327, 225), fill=dark)
    d.polygon([(244, 245), (268, 245), (256, 260)], fill=(230, 100, 120, 255))
    save(im, "21_cat_plush.png")

    # 22 cactus in a pot: thin arms, two colours, flat pot base
    im, d = canvas(512, 768)
    g = (70, 160, 80, 255)
    d.rounded_rectangle((206, 80, 306, 560), 50, fill=g)                      # trunk
    d.rounded_rectangle((90, 300, 220, 360), 30, fill=g)                      # arm left (horizontal)
    d.rounded_rectangle((90, 190, 150, 360), 30, fill=g)                      # arm left (up)
    d.rounded_rectangle((292, 360, 420, 420), 30, fill=g)                     # arm right
    d.rounded_rectangle((362, 250, 420, 420), 29, fill=g)
    d.polygon([(140, 540), (372, 540), (340, 740), (172, 740)], fill=(200, 90, 50, 255))  # pot
    d.rectangle((126, 520, 386, 560), fill=(220, 110, 60, 255))               # pot rim
    save(im, "22_cactus_pot.png")

    # 23 shop sign: rounded board with a cut-out hanging ring and text (sign)
    im, d = canvas(1024, 600)
    d.ellipse((462, 10, 562, 110), fill=(80, 80, 90, 255))
    d.ellipse((487, 35, 537, 85), fill=(0, 0, 0, 0))                          # ring hole
    d.rectangle((502, 100, 522, 160), fill=(80, 80, 90, 255))                 # chain
    d.rounded_rectangle((60, 150, 964, 580), 50, fill=(120, 70, 40, 255))
    d.rounded_rectangle((90, 180, 934, 550), 36, fill=(160, 100, 55, 255))
    d.text((512, 365), "24/7 SHOP", font=font(130), fill=(255, 240, 200, 255), anchor="mm")
    save(im, "23_shop_sign.png")

    print("\n".join(made))
    print(f"wrote {len(made)} images to {OUT}")


if __name__ == "__main__":
    main()
