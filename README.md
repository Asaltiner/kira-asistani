# Kira Sözleşmesi Asistanı

Konut kira sözleşmesindeki riskli maddeleri bulan, sade dille açıklayan ve yeni madde metni öneren yapay zeka destekli web uygulaması. Hukuki danışmanlık değildir.

## Problem
Pek çok kiracı, imzaladığı sözleşmedeki bazı maddelerin Türk Borçlar Kanunu'na (TBK) aykırı olabileceğini bilmiyor.

## Özellikler
- Sözleşmeyi metin, TXT veya PDF olarak alma
- Her maddeyi "riskli" veya "uygun" olarak değerlendirme
- İlgili TBK maddesinin metnini gösterme
- Riskli maddeler için yeni metin önerme
- Depozito sınırı ve kira artışı hesaplama

## Model
Gemini 3.5 Flash-Lite (ücretsiz katman). Kanun araması için gemini-embedding-001.

## Prompt Engineering teknikleri
| Teknik | Nerede |
|---|---|
| Zero-shot (başlangıç) | `promptlar/v1_zero_shot.txt` |
| Role prompting, few-shot | `promptlar/v2_rol_fewshot.txt` |
| Structured output (JSON şeması) | `degerlendir.py`, `app.py` |
| RAG | `rag.py`, `promptlar/v4_rag_k10.txt` |
| Prompt chaining | `app.py`, `promptlar/zincir2_oneri.txt` |
| Tool calling | `arac.py` |

## Kurulum
```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```
Ana klasörde `.env` dosyası oluşturup `GEMINI_API_KEY=anahtariniz` yazın.

## Çalıştırma
```
.venv\Scripts\python -m streamlit run app.py
.venv\Scripts\python degerlendir.py v2_rol_fewshot
```

## Dosya yapısı
- `promptlar/`: tüm prompt sürümleri
- `testler/`: uydurma test sözleşmeleri ve cevap anahtarları
- `sonuclar/`: model çıktıları
- `kanun_hazirla.py`: `tbk.pdf` dosyasından `kanun.json` üretir

## Test sonuçları (02-05 sözleşmeleri)
| Sürüm | Teknik | Karar | Kanun maddesi |
|---|---|---|---|
| v1 | Zero-shot | 28/30 | 16/17 |
| v2 | Rol + few-shot | 29/30 | 17/17 |
| v4 (10 madde) | v2 + RAG | 29/30 | 16/17 |

Ara denemeler (02-04 sözleşmeleri):
- v3 (karşılaştırma kuralı): 21/22 karar, 9/12 kanun maddesi
- v4 (aramada 5 madde): 22/22 karar, 8/12 kanun maddesi

Uygulamada, dayandığı kanun metnini gösterebildiği için RAG'lı sürüm kullanılır.

## Sınırlılıklar
- Test seti küçüktür ve her sürüm bir kez denenmiştir; farklar kesin üstünlük göstermez.
- Cevap anahtarları bir hukukçu tarafından doğrulanmamıştır.
- Arama ilgili kanun maddesini kaçırabilir veya model yanlış madde gösterebilir.