import json, re
from pathlib import Path
from pypdf import PdfReader

metin = "\n".join(sayfa.extract_text() for sayfa in PdfReader("tbk.pdf").pages)

parcalar = re.split(r"(?=MADDE\s+\d+\s*[-–])", metin)
maddeler = {}
for parca in parcalar:
    eslesme = re.match(r"MADDE\s+(\d+)", parca)
    if eslesme and 299 <= int(eslesme.group(1)) <= 356:   # kira hükümleri
        maddeler[eslesme.group(1)] = " ".join(parca.split())

Path("kanun.json").write_text(json.dumps(maddeler, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(maddeler), "madde kaydedildi")
print(maddeler.get("342", "342 bulunamadı")[:400])