# Contact sheet of library frames whose filename starts with a prefix, each labeled with a short index.
# Usage: python3 sheet.py <keepdir> <prefix> <out.jpg>   (writes <out>.idx.txt mapping index -> file)
import os, sys
from PIL import Image, ImageDraw

keep, prefix, out = sys.argv[1:4]
files = sorted(f for f in os.listdir(keep) if f.startswith(prefix))
cols, tw, th = 10, 200, 150
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (tw + 4), rows * (th + 4)), "#222")
d = ImageDraw.Draw(sheet)
with open(out + ".idx.txt", "w") as idx:
    for i, f in enumerate(files):
        im = Image.open(os.path.join(keep, f)).convert("RGB")
        im.thumbnail((tw, th))
        x, y = (i % cols) * (tw + 4), (i // cols) * (th + 4)
        sheet.paste(im, (x, y))
        d.rectangle((x, y, x + 26, y + 16), fill="#000")
        d.text((x + 3, y + 2), str(i), fill="#ff0")
        idx.write(f"{i}\t{f}\n")
sheet.save(out, quality=85)
print(len(files))
