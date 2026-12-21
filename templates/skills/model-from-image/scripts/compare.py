"""Place corresponding images side by side and add a 50% overlay and difference."""
import argparse
from PIL import Image, ImageChops, ImageDraw

p = argparse.ArgumentParser()
p.add_argument("output")
p.add_argument("pairs", nargs="+")
a = p.parse_args()
if len(a.pairs) % 2:
    p.error("Provide alternating reference and render files")
for i in range(0, len(a.pairs), 2):
    ref, model = [Image.open(f).convert("RGB") for f in a.pairs[i:i+2]]
    if not i:
        w, h = ref.size
        sheet = Image.new("RGB", (4*w, (h+24)*(len(a.pairs)//2)), "#14202a")
        draw = ImageDraw.Draw(sheet)
    if ref.size != (w, h) or model.size != (w, h):
        p.error("Match camera resolution first")
    y = (i//2)*(h+24)
    for col, (title, img) in enumerate([
            ("Reference", ref), ("Blender", model),
            ("50% overlay", Image.blend(ref, model, .5)),
            ("Absolute RGB difference", ImageChops.difference(ref, model))]):
        draw.text((col*w+8, y+5), title)
        sheet.paste(img, (col*w, y+24))
with open(a.output, "xb") as output:
    sheet.save(output, "PNG")
