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
    # masks / The Scream mood
    ("Edvard Munch The Scream", "painting", 4),
    ("James Ensor masks painting", "painting", 6),
    ("Venetian carnival mask painting", "painting", 5),
    ("Pietro Longhi masked", "painting", 5),
    ("Noh mask", "photo", 8),
    # men in suits / dandies / Bateman mood
    ("J. C. Leyendecker Arrow Collar man", "illustration", 10),
    ("J. C. Leyendecker illustration", "illustration", 8),
    ("Giovanni Boldini portrait man", "painting", 6),
    ("John Singer Sargent portrait gentleman", "painting", 6),
    ("Gustave Caillebotte Paris Street Rainy Day", "painting", 3),
    ("Harris & Ewing man suit portrait", "photo", 6),
    ("1940s businessmen street photograph", "photo", 6),
    ("Edward Hopper office night", "painting", 4),
    # seduction / femme fatale
    ("John Singer Sargent Madame X", "painting", 3),
    ("Waterhouse La Belle Dame sans Merci", "painting", 4),
    ("Dante Gabriel Rossetti painting woman", "painting", 6),
    ("Klimt Judith", "painting", 3),
    ("Fernand Khnopff painting", "painting", 4),
    ("art nouveau poster woman", "illustration", 8),
    ("Toulouse-Lautrec poster", "illustration", 6),
    ("Gibson girl illustration", "illustration", 6),
    ("1920s fashion illustration couple", "illustration", 6),
    ("pulp detective magazine cover", "illustration", 8),
    ("Kodachrome 1940s woman portrait", "photo-color", 6),
    # Japanese
    ("Utagawa Kuniyoshi warrior print", "japanese", 10),
    ("Tsukioka Yoshitoshi print", "japanese", 10),
    ("Kawase Hasui woodblock", "japanese", 8),
    ("Hiroshi Yoshida woodblock", "japanese", 6),
    ("Kitagawa Utamaro bijin", "japanese", 6),
    ("Toyohara Chikanobu print", "japanese", 6),
    ("Kobayashi Kiyochika night print", "japanese", 6),
    ("Ohara Koson print", "japanese", 6),
    ("kabuki actor print Kunisada", "japanese", 8),
    ("Hokusai Thirty-six Views", "japanese", 6),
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
