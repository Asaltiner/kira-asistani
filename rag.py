import json, re
from pathlib import Path
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()
MADDELER = json.loads(Path("kanun.json").read_text(encoding="utf-8"))

def vektorle(metinler, gorev):
    sonuc = client.models.embed_content(
        model="gemini-embedding-001",
        contents=metinler,
        config={"task_type": gorev},
    )
    return [e.values for e in sonuc.embeddings]

def kanun_vektorleri():
    dosya = Path("kanun_vektor.json")
    if not dosya.exists():   # yalnızca ilk seferde hesaplanır
        vektorler = vektorle(list(MADDELER.values()), "RETRIEVAL_DOCUMENT")
        dosya.write_text(json.dumps(dict(zip(MADDELER, vektorler))), encoding="utf-8")
    return json.loads(dosya.read_text(encoding="utf-8"))

def benzerlik(a, b):
    carpim = sum(x * y for x, y in zip(a, b))
    return carpim / (sum(x * x for x in a) ** 0.5 * sum(y * y for y in b) ** 0.5)

def ilgili_maddeler(sozlesme, adet=10):
    satirlar = [s for s in sozlesme.splitlines() if re.match(r"Madde \d+", s)]
    sorgular = vektorle(satirlar, "RETRIEVAL_QUERY")
    kanun = kanun_vektorleri()
    sonuc = []
    for sorgu in sorgular:
        sirali = sorted(kanun, key=lambda no: benzerlik(sorgu, kanun[no]), reverse=True)
        sonuc.append(sirali[:adet])
    return sonuc

def baglam(sozlesme):
    secilen = sorted({no for liste in ilgili_maddeler(sozlesme) for no in liste}, key=int)
    return "\n\n".join(MADDELER[no] for no in secilen)

if __name__ == "__main__":
    ornek = Path("testler/sozlesme_02.txt").read_text(encoding="utf-8")
    for i, liste in enumerate(ilgili_maddeler(ornek), 1):
        print(f"Sözleşme maddesi {i}: TBK {', '.join(liste)}")