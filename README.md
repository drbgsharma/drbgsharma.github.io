# Dr. B. G. Sharma — Physics Study Material

डॉ. बी. जी. शर्मा, प्राध्यापक एवं विभागाध्यक्ष, भौतिकी विभाग, शासकीय नागार्जुन स्नातकोत्तर विज्ञान महाविद्यालय, रायपुर

**Website:** https://drbgsharma.github.io/

| पन्ना | इसमें क्या है |
|---|---|
| [मुख्य पेज](https://drbgsharma.github.io/) | हर पाठ का वीडियो, Short, नोट्स और प्रश्न बैंक एक ही पंक्ति में, semester और Unit के क्रम में; खोज भी |
| [Notes (PDF)](https://drbgsharma.github.io/notes.html) | नोट्स और प्रश्न बैंक, semester और Unit के क्रम में |
| [Study Material](https://drbgsharma.github.io/study-material.html) | वीडियो, playlists और नोट्स |
| [Shorts](https://drbgsharma.github.io/shorts.html) | छोटे वीडियो, Unit के क्रम में |

## PDF कहाँ हैं

| फ़ोल्डर | कक्षा |
|---|---|
| [`notes/bsc-sem1`](notes/bsc-sem1) | B.Sc. Semester 1 — Mechanics |
| [`notes/bsc-sem2`](notes/bsc-sem2) | B.Sc. Semester 2 — Electricity and Magnetism |
| [`notes/bsc-sem4`](notes/bsc-sem4) | B.Sc. Semester 4 — Waves and Optics |
| [`notes/bsc-sem6`](notes/bsc-sem6) | B.Sc. Semester 6 — Solid State Physics and Devices |
| [`notes/msc-sem4`](notes/msc-sem4) | M.Sc. Semester 4 — Superconductivity |

हर semester के अंदर `unit1` से `unit4` तक फ़ोल्डर हैं। नोट्स का नाम "विषय (नोट्स)" है। जिस PDF में नोट्स और प्रश्न बैंक साथ हैं, उसका नाम "विषय (नोट्स व प्रश्न बैंक)" है। अलग प्रश्न बैंक का नाम "विषय - प्रश्न बैंक (कोड)" है। English PDF के नाम "विषय (Notes in English)" और "विषय - Question Bank (कोड)" हैं; वे अपने आप "English" कॉलम में जुड़ती हैं।

नई PDF जोड़ने के बाद `python tools/make_notes.py` चलाने से `notes.html` की सूची अपने आप बन जाती है।

इसके बाद `python tools/make_index.py` चलाने से मुख्य पेज की सूची भी बन जाती है। वह वीडियो `study-material.html` से और Shorts `shorts.html` से लेता है।

## वीडियो कहाँ हैं

अधिकांश वीडियो YouTube पर हैं। जो अभी YouTube पर नहीं हैं, वे [`videos`](videos) में हैं, नोट्स की तरह semester और Unit के फ़ोल्डरों में। ऐसा वीडियो YouTube पर चढ़ने के बाद `study-material.html` या `shorts.html` में उसका link बदलें और यहाँ से file हटा दें। GitHub पर एक file 100 MB से छोटी होनी चाहिए।

**एक ही command:** `python tools/update_site.py` चलाएँ। यह `notes.html`, मुख्य पेज और sitemap, तीनों को क्रम से बनाता है। Sitemap में हर semester की अलग सूची `sitemaps/` में है, और `sitemap.xml` उन सबको जोड़ता है।

`google214492023bd4c563.html` Google Search Console की पुष्टि वाली file है। इसे न हटाएँ।
