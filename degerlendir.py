import json, sys, time
from pathlib import Path
from typing import Literal
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai

from rag import baglam

load_dotenv()
client = genai.Client()
MODEL = sys.argv[2] if len(sys.argv) > 2 else "gemini-3.5-flash-lite"

class Madde(BaseModel):
    no: int
    karar: Literal["riskli", "uygun"]
    kanun_maddesi: int      # ilgili TBK maddesi
    aciklama: str

class Analiz(BaseModel):
    maddeler: list[Madde]

def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


surum = sys.argv[1]
prompt = oku(f"promptlar/{surum}.txt")
Path("sonuclar").mkdir(exist_ok=True)

dogru = toplam = kanun_dogru = riskli = 0
toplam_sure = 0

for no in ["02", "03", "04", "05"]:
    print(f"Sözleşme {no} inceleniyor...", flush=True)
    sozlesme = oku(f"testler/sozlesme_{no}.txt")

    if surum.startswith("v1"):
        istek = {"input": prompt + "\n\n" + sozlesme}
    elif surum.startswith("v4"):
        istek = {"system_instruction": prompt,
                "input": f"<kanun>\n{baglam(sozlesme)}\n</kanun>\n<sozlesme>\n{sozlesme}\n</sozlesme>"}
    else:
        istek = {"system_instruction": prompt,
                "input": f"<sozlesme>\n{sozlesme}\n</sozlesme>"}

    basla = time.time()
    cevap = client.interactions.create(
        model=MODEL,
        response_format={"type": "text", "mime_type": "application/json",
                         "schema": Analiz.model_json_schema()},
        **istek,
    )
    sure = time.time() - basla
    toplam_sure += sure
    Path(f"sonuclar/{surum}_{no}__{MODEL}.json").write_text(cevap.output_text, encoding="utf-8")

    tahmin = {str(m["no"]): m for m in json.loads(cevap.output_text)["maddeler"]}
    anahtar = json.loads(oku(f"testler/anahtar_{no}.json"))

    for k, beklenen in anahtar.items():
        t = tahmin.get(k, {})
        toplam += 1
        if t.get("karar") == beklenen["karar"]:
            dogru += 1
        else:
            print(f"  Madde {k}: karar yanlış (beklenen: {beklenen['karar']})")
        if beklenen["karar"] == "riskli":
            riskli += 1
            if t.get("kanun_maddesi") in beklenen["madde"]:
                kanun_dogru += 1
            else:
                print(f"  Madde {k}: kanun maddesi {t.get('kanun_maddesi')}, beklenen {beklenen['madde']}")
    print(f"  Süre: {sure:.0f} sn")

ozet = f"{surum} [{MODEL}]: karar {dogru}/{toplam}, kanun maddesi {kanun_dogru}/{riskli}, toplam süre {toplam_sure:.0f} sn"
print(ozet)
with open("sonuclar/ozet.txt", "a", encoding="utf-8") as f:
    f.write(ozet + "\n")