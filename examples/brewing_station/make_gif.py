"""Join numbered PNG frames into a looping GIF (Pillow).

    python examples/brewing_station/make_gif.py FRAMES_DIR OUT.gif [--width 420] [--fps 15]
"""
import argparse
import os

from PIL import Image

p = argparse.ArgumentParser()
p.add_argument("frames")
p.add_argument("out")
p.add_argument("--width", type=int, default=420)
p.add_argument("--fps", type=int, default=15)
a = p.parse_args()
files = sorted(f for f in os.listdir(a.frames) if f.lower().endswith(".png"))
if not files:
    raise SystemExit(f"no PNG frames in {a.frames}")
imgs = []
for f in files:
    im = Image.open(os.path.join(a.frames, f)).convert("RGB")
    h = round(im.height * a.width / im.width)
    imgs.append(im.resize((a.width, h), Image.LANCZOS))
# one shared palette from a few frames keeps the colours from flickering between frames
probe = Image.new("RGB", (a.width, imgs[0].height * 3))
for i, k in enumerate((0, len(imgs) // 2, len(imgs) - 1)):
    probe.paste(imgs[k], (0, i * imgs[0].height))
pal = probe.quantize(colors=255, method=Image.MEDIANCUT)
frames = [im.quantize(palette=pal, dither=Image.FLOYDSTEINBERG) for im in imgs]
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
frames[0].save(a.out, save_all=True, append_images=frames[1:], duration=round(1000 / a.fps), loop=0,
               optimize=True)
print(f"wrote {a.out} ({len(frames)} frames, {os.path.getsize(a.out) / 1e6:.2f} MB)")
