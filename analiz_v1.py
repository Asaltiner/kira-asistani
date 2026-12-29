from pathlib import Path
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()
MODEL = "gemini-4-hydrogen"

prompt = Path("promptlar/v1_zero_shot.txt").read_text(encoding="utf-8")
sozlesme = Path("testler/sozlesme_01.txt").read_text(encoding="utf-8")

print("İnceleniyor, biraz bekle...", flush=True)
cevap = client.interactions.create(model=MODEL, input=prompt + "\n\n" + sozlesme)

Path("sonuclar").mkdir(exist_ok=True)
Path("sonuclar/v1_sozlesme_01.txt").write_text(cevap.output_text, encoding="utf-8")
print(cevap.output_text)