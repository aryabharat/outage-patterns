"""Build a list of public incident reports from danluu/post-mortems and fetch their text.

Usage: python3 -I scripts/fetch_reports.py README.md CORPUS_DIR data/sources.json
Report text is saved to CORPUS_DIR only (never committed). sources.json holds links and status.
"""
import concurrent.futures as cf, hashlib, html.parser, json, pathlib, re, sys, threading, time
import urllib.parse, urllib.request

readme, corpus, out = map(pathlib.Path, sys.argv[1:4])
MIN_WORDS = 400
SKIP = re.compile(r"\.(pdf|png|jpg|mp4)$|youtube\.com|twitter\.com|x\.com/", re.I)

class Text(html.parser.HTMLParser):
    DROP = {"script", "style", "noscript", "svg", "nav", "footer", "header", "form", "aside"}
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "br", "div", "tr", "pre"}
    def __init__(self):
        super().__init__(); self.drop = 0; self.parts = []
    def handle_starttag(self, t, a):
        if t in self.DROP: self.drop += 1
        elif t in self.BLOCK: self.parts.append("\n")
    def handle_endtag(self, t):
        if t in self.DROP and self.drop: self.drop -= 1
    def handle_data(self, d):
        if not self.drop: self.parts.append(d)

def entries():
    section, seen = None, set()
    for line in readme.read_text().splitlines():
        if line.startswith("## "): section = line[3:].strip()
        if section in (None, "Table of Contents", "Other lists of postmortems", "Analysis", "Contributors"): continue
        m = re.match(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", line)
        if m and m[2] not in seen:
            seen.add(m[2])
            yield {"id": hashlib.sha1(m[2].encode()).hexdigest()[:8], "company": m[1], "url": m[2], "list_section": section}

locks, guard = {}, threading.Lock()
def fetch(e):
    if SKIP.search(e["url"]): return {**e, "status": "skipped_format"}
    host = urllib.parse.urlsplit(e["url"]).netloc
    with guard: lock = locks.setdefault(host, threading.Lock())
    try:
        with lock:  # one request at a time per host
            time.sleep(1)
            req = urllib.request.Request(e["url"], headers={"User-Agent": "Mozilla/5.0 (compatible; outage-report-reader)"})
            with urllib.request.urlopen(req, timeout=40) as r:
                if "html" not in r.headers.get("Content-Type", ""): return {**e, "status": "not_html"}
                raw = r.read(5_000_000).decode(r.headers.get_content_charset() or "utf-8", "replace")
    except Exception as x:
        return {**e, "status": f"error:{getattr(x, 'code', type(x).__name__)}"}
    p = Text(); p.feed(raw)
    text = re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t\xa0]+", " ", "".join(p.parts))).strip()
    words = len(text.split())
    years = re.findall(r"\b(20[0-2]\d)\b", e["url"])
    if words < MIN_WORDS: return {**e, "status": "too_short", "words": words}
    (corpus / f"{e['id']}.txt").write_text(text)
    return {**e, "status": "ok", "words": words, "url_year": years[-1] if years else None}

es = list(entries())
with cf.ThreadPoolExecutor(16) as ex: rows = list(ex.map(fetch, es))
out.write_text(json.dumps(rows, indent=1))
from collections import Counter
print(len(es), Counter(r["status"] for r in rows).most_common())
ok = [r for r in rows if r["status"] == "ok"]
print("words", sum(r["words"] for r in ok), "median", sorted(r["words"] for r in ok)[len(ok)//2])
print(Counter(r["company"] for r in ok).most_common(15))
