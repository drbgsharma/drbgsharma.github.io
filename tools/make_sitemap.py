"""sitemap.xml और robots.txt बनाता है: सभी पन्ने और notes/ की सभी PDF।

नई PDF जोड़ने और commit करने के बाद चलाइए:  python tools/make_sitemap.py
(lastmod हर file के अंतिम commit की तारीख है; बिना commit वाली file पर आज की तारीख।)
"""
import datetime
import subprocess
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://drbgsharma.github.io/"


def last_dates():
    out = subprocess.run(["git", "-c", "core.quotepath=off", "log", "--format=@%cs", "--name-only"],
                         cwd=ROOT, capture_output=True, encoding="utf-8", check=True).stdout
    dates, day = {}, None
    for line in out.splitlines():
        if line.startswith("@"):
            day = line[1:]
        elif line:
            dates.setdefault(line, day)
    return dates


def main():
    dates, today = last_dates(), datetime.date.today().isoformat()
    files = ["index.html"] + sorted(p.name for p in ROOT.glob("*.html") if p.name != "index.html")
    files += sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "notes").rglob("*.pdf"))
    rows = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for f in files:
        loc = BASE + ("" if f == "index.html" else quote(f))
        rows.append(f"  <url><loc>{escape(loc)}</loc><lastmod>{dates.get(f, today)}</lastmod></url>")
    rows.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8", newline="\n")
    print(len(files), "addresses")


if __name__ == "__main__":
    main()
