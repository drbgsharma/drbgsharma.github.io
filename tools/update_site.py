"""नई या बदली PDF डालने के बाद बस यही एक command चलाइए:  python tools/update_site.py

क्रम से: notes.html की सूची, मुख्य पेज की सूची, और फिर Google के लिए sitemap। कोई कदम रुके, तो आगे नहीं बढ़ता।
"""
import os
import subprocess
import sys
from pathlib import Path

for script in ("make_notes.py", "make_index.py", "make_sitemap.py"):
    print("==", script, flush=True)
    subprocess.run([sys.executable, str(Path(__file__).parent / script)], check=True,
                   cwd=Path(__file__).resolve().parent.parent, env={**os.environ, "PYTHONUTF8": "1"})
