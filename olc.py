import json, re
from pathlib import Path

for surum in ["v1_zero_shot", "v2_rol_fewshot", "v4_rag_k10"]:
    kelime, cumle = [], []
    for dosya in Path("sonuclar").glob(f"{surum}_??__gemini-3.5-flash-lite.json"):
        for m in json.loads(dosya.read_text(encoding="utf-8"))["maddeler"]:
            metin = m["aciklama"].strip()
            kelime.append(len(metin.split()))
            cumle.append(len([c for c in re.split(r"[.!?]+\s+", metin) if c]))
    n = len(kelime)
    print(f"{surum}: {n} madde, ortalama {sum(kelime)/n:.1f} kelime, "
          f"2 cümleyi aşan {sum(c > 2 for c in cumle)}")