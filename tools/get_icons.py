"""Download the tab cloak icons listed in icons.json into ../icons/."""
import json, pathlib, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "icons"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"}

def kind(b):
    if b.startswith(b"\x89PNG"): return "png"
    if b.startswith(b"\x00\x00\x01\x00"): return "ico"
    if b.startswith(b"\xff\xd8"): return "jpg"
    if b.startswith(b"GIF8"): return "gif"
    if b[8:12] == b"WEBP": return "webp"
    head = b[:400].lstrip().lower()
    if head.startswith(b"<svg") or (head.startswith(b"<?xml") and b"<svg" in head): return "svg"
    return None

def candidates(url):
    yield url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    target = (q.get("domain") or q.get("domain_url") or [url])[0]
    host = urllib.parse.urlparse(target if "//" in target else "https://" + target).netloc
    yield f"https://icons.duckduckgo.com/ip3/{host}.ico"
    yield f"https://{host}/favicon.ico"

def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        data = r.read(1_000_000)
    ext = kind(data)
    if not ext: raise ValueError("not an image")
    return data, ext

OUT.mkdir(exist_ok=True)
report = []
for c in json.loads((ROOT / "tools" / "icons.json").read_text()):
    for url in candidates(c["url"]):
        try:
            data, ext = fetch(url)
        except Exception as e:
            print(f"  {c['id']}: {url} failed ({e})")
            continue
        (OUT / f"{c['id']}.{ext}").write_bytes(data)
        report.append(f"ok      {c['id']}.{ext}  {len(data)} bytes  {url}")
        break
    else:
        report.append(f"MISSING {c['id']}")
(OUT / "report.txt").write_text("\n".join(report) + "\n")
print("\n".join(report))
