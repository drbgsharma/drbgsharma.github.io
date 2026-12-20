"""Sitemap बनाता है: sitemap.xml मुख्य सूची है, और हर semester की अपनी सूची sitemaps/ में।

    sitemap.xml                  -> नीचे की सभी सूचियों के पते
    sitemaps/pages.xml           -> website के पन्ने
    sitemaps/<semester>.xml      -> उस semester की सभी PDF (notes/<semester>/ से)

नया semester folder जुड़े तो उसकी सूची अपने आप बनती है। इसे tools/update_site.py चलाता है।
lastmod: file के अंतिम commit की तारीख; नई या बदली हुई file पर आज की तारीख।
"""
import datetime
import subprocess
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://drbgsharma.github.io/"
NS = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'


def git(*args):
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=ROOT, capture_output=True,
                          encoding="utf-8", check=True).stdout


def last_dates():
    dates, day = {}, None
    for line in git("log", "--format=@%cs", "--name-only").splitlines():
        if line.startswith("@"):
            day = line[1:]
        elif line:
            dates.setdefault(line, day)
    for changed in git("diff", "--name-only", "HEAD").splitlines():
        dates.pop(changed, None)
    return dates


def write(path, tag, item, rows):
    body = "\n".join(f"  <{item}><loc>{loc}</loc><lastmod>{day}</lastmod></{item}>" for loc, day in rows)
    path.write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<{tag} {NS}>\n{body}\n</{tag}>\n', encoding="utf-8", newline="\n")


def main():
    dates, today = last_dates(), datetime.date.today().isoformat()
    groups = {"pages": ["index.html"] + sorted(p.name for p in ROOT.glob("*.html") if p.name != "index.html" and not p.name.startswith("google"))}
    for sem in sorted(p for p in (ROOT / "notes").iterdir() if p.is_dir()):
        groups[sem.name] = sorted(p.relative_to(ROOT).as_posix() for p in sem.rglob("*.pdf"))
    out = ROOT / "sitemaps"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.xml"):
        if old.stem not in groups:
            old.unlink()
    index = []
    for name, files in groups.items():
        if not files:
            continue
        rows = [(BASE + ("" if f == "index.html" else quote(f)), dates.get(f, today)) for f in files]
        write(out / f"{name}.xml", "urlset", "url", rows)
        index.append((f"{BASE}sitemaps/{name}.xml", max(day for _, day in rows)))
        print(f"{name}: {len(rows)}")
    write(ROOT / "sitemap.xml", "sitemapindex", "sitemap", index)
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
