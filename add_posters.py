# চালানোর নিয়ম:  python add_posters.py আপনার_TMDB_API_KEY
import json, re, sys, time, urllib.parse, urllib.request

KEY = sys.argv[1]
SRC, OUT = "playlist_india_hindi.json", "playlist_with_images.json"

try:
    data = json.load(open(OUT, encoding="utf-8"))   # আগের কাজ থেকে শুরু
except FileNotFoundError:
    data = json.load(open(SRC, encoding="utf-8"))

def save():
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

missing = []
for i, m in enumerate(data, 1):
    if m.get("image"):
        continue
    year = re.search(r"\((19\d\d|20\d\d)", m["title"])
    params = {"api_key": KEY, "query": re.split(r"\s*\((?:19|20)\d\d", m["title"])[0]}
    if year:
        params["year"] = year.group(1)
    url = "https://api.themoviedb.org/3/search/movie?" + urllib.parse.urlencode(params)
    try:
        res = json.load(urllib.request.urlopen(url, timeout=20))["results"]
    except Exception as e:
        print("Error:", m["title"], e)
        continue
    hits = [r for r in res if r.get("poster_path")]
    hits.sort(key=lambda r: r.get("original_language") != "hi")   # হিন্দি আগে
    if hits:
        m["image"] = "https://image.tmdb.org/t/p/w500" + hits[0]["poster_path"]
    else:
        missing.append(m["title"])
    if i % 50 == 0:
        save()
        print(i, "/", len(data))
    time.sleep(0.05)

save()
open("missing.txt", "w", encoding="utf-8").write("\n".join(missing))
print("শেষ। পোস্টার পাওয়া যায়নি:", len(missing))
