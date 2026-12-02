# Downloads public-domain films from archive.org, pulls frames, keeps the most cinematic ones.
# Usage: python3 build_library.py <workdir>
import csv, json, os, subprocess, sys, urllib.parse, urllib.request
import numpy as np
from PIL import Image

FILMS = [
    ("JaneEyre70", "JANE_EYRE_DVD-01.mp4", "Jane Eyre", 1970),
    ("silent-night-bloody-night-1972", "Silent Night, Bloody Night (1972).mp4", "Silent Night, Bloody Night", 1972),
    ("DrillerKiller1979AbelFerrera", "Driller Killer, The [1979, Abel Ferrara].mp4", "The Driller Killer", 1979),
    ("BlackCobra_133", "BlackCobra.mp4", "The Black Cobra", 1987),
    ("embryo-1976_202401", "Embryo (1976).mp4", "Embryo", 1976),
    ("Teddy1971", "Teddy1971.mp4", "Teddy (Prelinger)", 1971),
    ("AlcoholT1979", "AlcoholT1979.mp4", "Alcohol Trigger Films (Prelinger)", 1979),
]
KEEP = 70  # frames kept per film

work = sys.argv[1]
ONLY = int(sys.argv[2]) if len(sys.argv) > 2 else None
os.makedirs(f"{work}/frames", exist_ok=True)
os.makedirs(f"{work}/keep", exist_ok=True)
rows = []

def score(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im.resize((160, 120)), dtype=np.float32)
    lum = a @ [0.299, 0.587, 0.114]
    mean, std = lum.mean(), lum.std()
    gy, gx = np.gradient(lum)
    sharp = np.mean(np.hypot(gx, gy))
    sat = (a.max(2) - a.min(2)).mean()
    hist = np.histogram(lum, bins=16, range=(0, 255))[0] / lum.size
    if mean < 22 or mean > 175 or std < 28 or sharp < 4:
        return None, hist
    s = std * 1.0 + sharp * 2.0 + sat * 0.4 - abs(mean - 80) * 0.5  # moody, contrasty, detailed
    return s, hist

for k, (ident, fname, title, year) in enumerate(FILMS):
    if ONLY is not None and k != ONLY:
        continue
    slug = ident.lower()[:24].strip("-_.")
    if any(r["film"] == title for r in rows):
        continue
    url = f"https://archive.org/download/{ident}/{urllib.parse.quote(fname)}"
    vid = f"{work}/film{k}.mp4"
    print("downloading", title, flush=True)
    subprocess.run(["curl", "-sL", "--retry", "3", "-o", vid, url], check=True)
    fdir = f"{work}/frames/{slug}"
    os.makedirs(fdir, exist_ok=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid]).decode().strip() or 0)
    start, length = (90, max(dur - 240, 60)) if dur > 600 else (5, max(dur - 10, 10))
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(length), "-i", vid,
                    "-vf", "fps=1/3", "-q:v", "2", f"{fdir}/%05d.jpg"], check=True)
    os.remove(vid)
    scored, last = [], None
    for fn in sorted(os.listdir(fdir)):
        s, hist = score(f"{fdir}/{fn}")
        if s is None:
            continue
        if last is not None and np.abs(hist - last).sum() < 0.25:  # same shot as previous kept frame
            if scored and s > scored[-1][0]:
                scored[-1] = (s, fn, hist)
            last = hist
            continue
        scored.append((s, fn, hist)); last = hist
    scored.sort(reverse=True)
    for s, fn, _ in scored[:KEEP]:
        n = int(fn.split(".")[0])
        t = start + (n - 1) * 3
        out = f"{slug}_{t:05d}.jpg"
        os.replace(f"{fdir}/{fn}", f"{work}/keep/{out}")
        rows.append({"file": out, "film": title, "year": year, "timecode": f"{t//3600}:{t%3600//60:02d}:{t%60:02d}",
                     "source": f"https://archive.org/details/{ident}", "license": "Public domain (archive.org)"})
    subprocess.run(["rm", "-rf", fdir])
    print("  kept", min(KEEP, len(scored)), "of", len(scored), "candidates", flush=True)

with open(f"{work}/sources_{ONLY}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print("done", len(rows))
