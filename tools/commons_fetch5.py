# Pull public-domain / CC0 images from Wikimedia Commons by mood-driven searches.
# Usage: python3 commons_fetch.py <outdir>   -> <outdir>/img/*.jpg and <outdir>/sources.csv
import csv, json, os, re, sys, time, urllib.parse, urllib.request

OUT = sys.argv[1]
SKIP = "/home/claude/detachedandrising-assets/library/frames"
os.makedirs(f"{OUT}/img", exist_ok=True)
UA = {"User-Agent": "detachedandrising-library/1.0 (personal project; contact via github mfs841)"}
API = "https://commons.wikimedia.org/w/api.php?"
OK = re.compile(r"^(public domain|pd|cc0)", re.I)

# (search, look, max images)
QUERIES = [
    ("Kawanabe Kyosai Hell Courtesan", "japanese", 6),
    ("Jigoku Dayu", "japanese", 4),
    ("Edvard Munch Vampire", "painting", 4),
    ("Edvard Munch The Kiss", "painting", 3),
    ("Felicien Rops La Mort au bal", "painting", 2),
    ("Death and the Maiden painting", "painting", 8),
    ("Death and the lovers painting", "painting", 4),
    ("Death and the Lady", "illustration", 4),
    ("Totentanz Frau Tod", "illustration", 4),
    ("vintage Halloween postcard", "illustration", 12),
    ("Krampus postcard", "illustration", 8),
    ("devil woman poster 1900", "illustration", 6),
    ("Mephistopheles poster", "illustration", 6),
    ("Faust opera poster", "illustration", 4),
    ("Weird Tales cover", "illustration", 8),
    ("pulp horror magazine cover", "illustration", 8),
    ("yurei ghost woodblock print", "japanese", 8),
    ("Tsukioka Yoshitoshi ghost", "japanese", 6),
    ("skull X-ray photograph vintage", "photo", 3),
    ("La Belle Dame sans Merci illustration", "illustration", 4),
    ("Salome painting", "painting", 6),
    ("femme fatale painting", "painting", 6),
    ("Mona Lisa", "painting", 2),
    ("Girl with a Pearl Earring", "painting", 2),
    ("Leonardo da Vinci Lady with an Ermine", "painting", 1),
    ("Botticelli Venus face detail", "painting", 2),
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
        if title in seen or os.path.exists(f"{SKIP}/commons_" + re.sub(r"[^a-z0-9]+", "-", title[5:].rsplit(".", 1)[0].lower())[:60].strip("-") + ".jpg"): continue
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
