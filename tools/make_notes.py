"""notes/ फ़ोल्डर की PDF देखकर notes.html बनाता है।  चलाना: python tools/make_notes.py
फ़ाइल का नाम:  "04 विषय (नोट्स).pdf"  या  "04 विषय (नोट्स व प्रश्न बैंक).pdf"  या  "04 विषय - प्रश्न बैंक (कोड).pdf"
English:       "04 विषय (Notes in English).pdf"  और  "04 विषय - Question Bank (कोड).pdf"  -> अलग "English" कॉलम में
"""
import re, html, collections
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SEM = [
 ("bsc-sem1", "B.Sc. Semester 1 — Mechanics (PHSC-01T)", {1: "Unit 1"}),
 ("bsc-sem2", "B.Sc. Semester 2 — Electricity &amp; Magnetism (PHSC-02T)", {
   1: "Unit 1: Vector Analysis और Electrostatics", 2: "Unit 2: Potential, Dielectrics और Current",
   3: "Unit 3: Magnetism", 4: "Unit 4: Induction और Maxwell's Equations"}),
 ("bsc-sem4", "B.Sc. Semester 4 — Waves and Optics (PHSC-04T)", {
   1: "Unit 1: तरंगें (Waves)", 2: "Unit 2: व्यतिकरण (Interference)",
   3: "Unit 3: विवर्तन (Diffraction)", 4: "Unit 4: ध्रुवण (Polarization)"}),
 ("bsc-sem6", "B.Sc. Semester 6 — Solid State Physics and Devices (PHSC-06T) · Sem 5 DSE Solid State के लिए भी", {
   1: "Unit 1: क्रिस्टल संरचना (Crystal Structure)", 2: "Unit 2: अर्धचालक (Semiconductors)",
   3: "Unit 3: अर्धचालक युक्तियाँ (Semiconductor Devices)", 4: "Unit 4: ट्रांजिस्टर, प्रवर्धक और दोलित्र"}),
 ("msc-sem4", "M.Sc. Semester 4 (PHY-403)", {1: "Unit 1: अतिचालकता (Superconductivity)"}),
]
NOTE, BANK, BOTH = "नोट्स", "प्रश्न बैंक", "नोट्स व प्रश्न बैंक"
NOTE_EN, BANK_EN = "Notes", "Question Bank"
ORDER = {"U1-05": "00C"}      # make_index.py वाली ही सूची: syllabus वाला नाम किस क्रम पर दिखे


def parse(stem):
    """फ़ाइल के नाम से (विषय, प्रकार)"""
    m = re.match(r"^(.*) \((नोट्स|नोट्स व प्रश्न बैंक)\)$", stem)
    if m:
        return m.group(1), m.group(2)
    m = re.match(r"^(.*) \(Notes in English\)$", stem)
    if m:
        return m.group(1), NOTE_EN
    m = re.match(r"^(.*) - Question Bank \([^()]*\)$", stem)
    if m:
        return m.group(1), BANK_EN
    m = re.match(r"^(.*) - प्रश्न बैंक \([^()]*\)$", stem)
    if not m:
        raise SystemExit("नाम समझ नहीं आया: " + stem)
    return m.group(1), BANK


def link(rel, text):
    return f'<a href="./{quote(rel)}" target="_blank" rel="noopener">{html.escape(text)}</a>'


body, toc, total = [], [], 0
for sem, h2, units in SEM:
    toc.append(f'<a class="sem" href="#{sem}">{h2.split(" — ")[0].split(" (")[0]}</a>')
    body.append(f'    <section class="card" id="{sem}">\n      <h2>{h2}</h2>')
    for un, h3 in units.items():
        rows = collections.defaultdict(dict)
        files = sorted((ROOT / "notes" / sem / f"unit{un}").glob("*.pdf"))
        for f in files:
            topic, kind = parse(f.stem)
            assert kind not in rows[topic], f
            rows[topic][kind] = f.relative_to(ROOT).as_posix()
        total += len(files)
        body.append(f'      <h3 id="{sem}-u{un}">{h3} <span class="cnt">({len(files)} PDF)</span></h3>')
        body.append('      <table class="notes"><thead><tr><th>विषय</th><th>नोट्स</th><th>प्रश्न बैंक</th><th>English</th></tr></thead><tbody>')
        for topic in sorted(rows, key=lambda t: (lambda k: (not k[0].isdigit(), k))(ORDER.get(t.split(" ")[0], t))):
            r = rows[topic]
            if BOTH in r and BANK in r:      # नया अलग प्रश्न बैंक बन गया है; नोट्स वाली पुरानी फ़ाइल वही है
                cells = f'<td>{link(r[BOTH], NOTE)}</td><td>{link(r[BANK], BANK)}</td>'
            elif BOTH in r:
                cells = f'<td colspan="2">{link(r[BOTH], BOTH)}</td>'
            else:
                cells = "".join(f'<td>{link(r[k], k) if k in r else "—"}</td>' for k in (NOTE, BANK))
            en = "<br>".join(link(r[k], k) for k in (NOTE_EN, BANK_EN) if k in r) or "—"
            cells += f'<td lang="en">{en}</td>'
            body.append(f'        <tr><td>{html.escape(topic)}</td>{cells}</tr>')
        body.append('      </tbody></table>')
    body.append('    </section>')

nl = "\n"
page = f'''<!DOCTYPE html>
<html lang="hi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Notes (PDF) | Dr. B. G. Sharma, Physics</title>
  <meta name="description" content="भौतिकी के नोट्स और प्रश्न बैंक — PDF, semester और Unit के क्रम में — Dr. B. G. Sharma, GNSCR Raipur.">
  <link rel="stylesheet" href="./style.css">
  <style>
    .sem-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; }}
    .sem {{ display: block; padding: 10px 12px; border: 1px solid var(--border); border-radius: 8px; background: #fafcff; font-weight: 600; }}
    table.notes {{ width: 100%; border-collapse: collapse; margin: 0 0 14px; }}
    table.notes th {{ padding: 6px 8px; text-align: left; background: var(--accent-soft); font-size: 0.95rem; }}
    table.notes td {{ padding: 6px 8px; border-bottom: 1px solid var(--border); vertical-align: top; }}
    table.notes td:first-child {{ width: 52%; }}
    .cnt {{ color: var(--muted); font-weight: 400; font-size: 0.9rem; }}
  </style>
</head>
<body>
  <nav class="nav" aria-label="Primary">
    <div class="nav-inner">
      <a href="./index.html" class="brand">Dr. B. G. Sharma</a>
      <div class="nav-links">
        <a href="./index.html">Home</a>
        <a href="./study-material.html">Study Material</a>
        <a href="./notes.html"><strong>Notes (PDF)</strong></a>
        <a href="./shorts.html">Shorts</a>
      </div>
    </div>
  </nav>

  <main class="wrap">
    <header class="hero">
      <div class="hero-body">
        <h1>Notes (PDF)</h1>
        <p class="role">नोट्स और प्रश्न बैंक — semester और Unit के क्रम में</p>
        <p class="affiliation">कुल {total} PDF। किसी भी नाम पर दबाएँ, PDF खुल जाएगी; वहीं से download भी कर सकते हैं।</p>
        <div class="hero-actions">
          <a href="./study-material.html" class="btn">वीडियो और Study Material</a>
          <a href="./shorts.html" class="btn btn-outline">Shorts</a>
        </div>
      </div>
    </header>

    <section class="card">
      <h2>कक्षा चुनें</h2>
      <div class="sem-grid">
        {(nl + "        ").join(toc)}
      </div>
    </section>

{nl.join(body)}
  </main>

  <footer>
    <div>डॉ. बी. जी. शर्मा, प्राध्यापक एवं विभागाध्यक्ष, भौतिकी विभाग, शासकीय नागार्जुन स्नातकोत्तर विज्ञान महाविद्यालय, रायपुर</div>
    <div><a href="./index.html">Home</a></div>
  </footer>
</body>
</html>
'''
(ROOT / "notes.html").write_text(page, encoding="utf-8", newline="\n")
print("notes.html:", total, "PDF")
