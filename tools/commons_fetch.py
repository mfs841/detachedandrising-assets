# Pull public-domain / CC0 images from Wikimedia Commons by mood-driven searches.
# Usage: python3 commons_fetch.py <outdir>   -> <outdir>/img/*.jpg and <outdir>/sources.csv
import csv, json, os, re, sys, time, urllib.parse, urllib.request

OUT = sys.argv[1]
os.makedirs(f"{OUT}/img", exist_ok=True)
UA = {"User-Agent": "detachedandrising-library/1.0 (personal project; contact via github mfs841)"}
API = "https://commons.wikimedia.org/w/api.php?"
OK = re.compile(r"^(public domain|pd|cc0)", re.I)

# (search, look, max images)
QUERIES = [
    # painting: solitude, longing, men alone, couples, storms, resolve
    ("Caspar David Friedrich painting", "painting", 10),
    ("Vilhelm Hammershøi interior", "painting", 8),
    ("Gustave Caillebotte painting man", "painting", 8),
    ("Edvard Munch melancholy", "painting", 5),
    ("Edvard Munch separation jealousy", "painting", 5),
    ("Edward Hopper painting 1920s", "painting", 6),
    ("Atkinson Grimshaw night street", "painting", 8),
    ("Whistler nocturne", "painting", 6),
    ("Caravaggio painting", "painting", 8),
    ("Rembrandt self-portrait", "painting", 5),
    ("Joseph Wright of Derby candlelight", "painting", 5),
    ("Ivan Aivazovsky storm sea", "painting", 6),
    ("Arnold Böcklin Isle of the Dead", "painting", 3),
    ("George Bellows boxing", "painting", 4),
    ("John Singer Sargent portrait man", "painting", 6),
    ("Anders Zorn painting", "painting", 5),
    ("Jean-Léon Gérôme painting", "painting", 6),
    ("Gustav Klimt The Kiss", "painting", 2),
    ("John William Waterhouse painting", "painting", 6),
    ("Ilya Repin portrait", "painting", 4),
    ("Francisco Goya painting dark", "painting", 4),
    ("Théodore Géricault painting", "painting", 4),
    ("Romanticism painting lone figure cliff", "painting", 6),
    # illustration / print / poster
    ("Hiroshige night rain print", "illustration", 6),
    ("Hokusai print", "illustration", 6),
    ("ukiyo-e samurai print", "illustration", 6),
    ("Gustave Doré engraving", "illustration", 8),
    ("Aubrey Beardsley illustration", "illustration", 5),
    ("Alphonse Mucha poster", "illustration", 5),
    ("Art Deco poster 1920s", "illustration", 8),
    ("pulp magazine cover 1930s", "illustration", 8),
    ("1920s film poster", "illustration", 6),
    ("Harry Clarke illustration", "illustration", 4),
    # photo: vintage color, night city, boxing, space
    ("Kodachrome 1940s Office of War Information color photograph", "photo-color", 12),
    ("FSA color photograph 1940s woman", "photo-color", 6),
    ("1950s color photograph city night", "photo-color", 6),
    ("Times Square night 1940s", "photo", 5),
    ("vintage boxing photograph 1920s", "photo", 6),
    ("Apollo moon astronaut photograph", "photo-color", 6),
    ("Earthrise Apollo 8", "photo-color", 2),
]

def api(params):
    for attempt in range(4):
        try:
            req = urllib.request.Request(API + urllib.parse.urlencode(params), headers=UA)
            return json.load(urllib.request.urlopen(req, timeout=40))
        except Exception as e:
            time.sleep(3 + attempt * 3)
    return {}

rows, seen = [], set()
for q, look, n in QUERIES:
    d = api({"action": "query", "format": "json", "generator": "search", "gsrsearch": q + " filetype:bitmap",
             "gsrnamespace": 6, "gsrlimit": 40, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1600})
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    got = 0
    for pg in pages:
        if got >= n: break
        ii = (pg.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
        lic = re.sub("<[^>]+>", "", m.get("LicenseShortName", {}).get("value", ""))
        if not OK.match(lic.strip()) or ii.get("width", 0) < 900 or ii.get("height", 0) < 700:
            continue
        title = pg["title"]
        if title in seen: continue
        seen.add(title)
        url = (ii.get("thumburl") or ii.get("url")).replace("//thumb.wikimedia.org/", "//upload.wikimedia.org/")
        slug = re.sub(r"[^a-z0-9]+", "-", title[5:].rsplit(".", 1)[0].lower())[:60].strip("-")
        fn = f"commons_{slug}.jpg"
        try:
            req = urllib.request.Request(url, headers=UA)
            data = urllib.request.urlopen(req, timeout=60).read()
        except Exception:
            continue
        open(f"{OUT}/img/{fn}", "wb").write(data)
        artist = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", ""))[:80].strip()
        date = re.sub("<[^>]+>", "", m.get("DateTimeOriginal", {}).get("value", ""))[:40].strip()
        rows.append({"file": fn, "film": title[5:][:120], "year": date, "timecode": "", "source": ii.get("descriptionurl", ""),
                     "license": f"{lic} (Wikimedia Commons)", "look": look, "artist": artist, "query": q})
        got += 1
        time.sleep(0.3)
    print(f"{q}: {got}", flush=True)

with open(f"{OUT}/sources.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("done", len(rows))
