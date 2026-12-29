from rag import client

MODEL = "gemini-3.5-flash-lite"

def depozito_kontrol(aylik_kira: float, depozito: float):
    sinir = aylik_kira * 3
    return {"yasal_sinir": sinir, "fazla_tutar": max(0, depozito - sinir)}

def kira_artis_siniri(mevcut_kira: float, tufe_orani: float):
    return {"en_yuksek_yeni_kira": round(mevcut_kira * (1 + tufe_orani / 100), 2)}

FONKSIYONLAR = {"depozito_kontrol": depozito_kontrol, "kira_artis_siniri": kira_artis_siniri}

def tanim(ad, aciklama, alanlar):
    return {"type": "function", "name": ad, "description": aciklama,
            "parameters": {"type": "object", "required": list(alanlar),
                           "properties": {a: {"type": "number", "description": d} for a, d in alanlar.items()}}}

ARACLAR = [
    tanim("depozito_kontrol", "Depozitonun yasal sınırı (TBK 342) aşıp aşmadığını hesaplar.",
          {"aylik_kira": "Aylık kira, TL", "depozito": "İstenen depozito, TL"}),
    tanim("kira_artis_siniri", "Yenilemede yasal en yüksek kirayı (TBK 344) hesaplar.",
          {"mevcut_kira": "Şu anki aylık kira, TL",
           "tufe_orani": "Kullanıcının verdiği TÜFE 12 aylık ortalama oranı, yüzde"}),
]

SISTEM = ("Konut kirası hesaplarında yardımcı olursun. Hesabı kendin yapma, araçları kullan. "
          "TÜFE oranını asla tahmin etme; kullanıcı vermediyse TÜİK'in açıkladığı "
          "12 aylık ortalama oranını iste. Kısa ve sade cevap ver.")

def hesap_sor(soru):
    cevap = client.interactions.create(model=MODEL, system_instruction=SISTEM, input=soru, tools=ARACLAR)
    kullanilan = []
    for _ in range(3):
        cagrilar = [s for s in cevap.steps if s.type == "function_call"]
        if not cagrilar:
            break
        sonuclar = []
        for c in cagrilar:
            sonuc = FONKSIYONLAR[c.name](**c.arguments)
            kullanilan.append(f"{c.name}({c.arguments}) → {sonuc}")
            sonuclar.append({"type": "function_result", "name": c.name, "call_id": c.id,
                             "result": [{"type": "text", "text": str(sonuc)}]})
        cevap = client.interactions.create(model=MODEL, system_instruction=SISTEM, input=sonuclar,
                                           tools=ARACLAR, previous_interaction_id=cevap.id)
    return cevap.output_text, kullanilan