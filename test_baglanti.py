from dotenv import load_dotenv
from google import genai

load_dotenv()              # .env dosyasındaki anahtarı okur
client = genai.Client()    # Gemini'ye bağlanır

interaction = client.interactions.create(
    model="gemini-4-hydrogen",
    input="Merhaba! Tek cümleyle kendini tanıt.",
)

print(interaction.output_text)