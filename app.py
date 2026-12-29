import streamlit as st
from pathlib import Path
from pydantic import BaseModel
from typing import Literal
from pypdf import PdfReader
from rag import client, baglam, MADDELER

MODEL = "gemini-3.5-flash-lite"

class Madde(BaseModel):
    no: int
    karar: Literal["riskli", "uygun"]
    kanun_maddesi: int
    aciklama: str

class Analiz(BaseModel):
    maddeler: list[Madde]

class Oneri(BaseModel):
    no: int
    yeni_metin: str

class Oneriler(BaseModel):
    oneriler: list[Oneri]

def sor(sistem, girdi, sema):
    cevap = client.interactions.create(
        model=MODEL, system_instruction=sistem, input=girdi,
        response_format={"type": "text", "mime_type": "application/json",
                         "schema": sema.model_json_schema()},
    )
    return sema.model_validate_json(cevap.output_text)

def incele(sozlesme):
    kanun = baglam(sozlesme)
    # Zincir 1: maddeleri değerlendir
    analiz = sor(Path("promptlar/v4_rag_k10.txt").read_text(encoding="utf-8"),
                 f"<kanun>\n{kanun}\n</kanun>\n<sozlesme>\n{sozlesme}\n</sozlesme>", Analiz)
    # Zincir 2: yalnızca riskli maddeler için yeni metin öner
    riskliler = [m for m in analiz.maddeler if m.karar == "riskli"]
    oneriler = {}
    if riskliler:
        liste = "\n".join(f"Madde {m.no}: {m.aciklama} (TBK {m.kanun_maddesi})" for m in riskliler)
        sonuc = sor(Path("promptlar/zincir2_oneri.txt").read_text(encoding="utf-8"),
                    f"<kanun>\n{kanun}\n</kanun>\n<sozlesme>\n{sozlesme}\n</sozlesme>\n<riskler>\n{liste}\n</riskler>",
                    Oneriler)
        oneriler = {o.no: o.yeni_metin for o in sonuc.oneriler}
    return analiz.maddeler, oneriler

st.set_page_config(page_title="Kira Sözleşmesi Asistanı", page_icon="🏠")
st.title("🏠 Kira Sözleşmesi Asistanı")
st.caption("Konut kira sözleşmenizdeki riskli maddeleri bulur. Hukuki danışmanlık değildir.")
st.warning("Metinde gerçek ad, TC kimlik numarası veya adres bırakmayın. "
           "Ücretsiz API'ye gönderilen içerik Google tarafından ürün geliştirmede kullanılabilir.")

dosya = st.file_uploader("PDF veya TXT yükleyin (isteğe bağlı)", type=["pdf", "txt"])
ilk = ""
if dosya:
    if dosya.name.lower().endswith(".pdf"):
        ilk = "\n".join(s.extract_text() for s in PdfReader(dosya).pages)
    else:
        ilk = dosya.getvalue().decode("utf-8", errors="replace")
metin = st.text_area("Sözleşme metni (her madde yeni satırda 'Madde 1 - ...' şeklinde)", value=ilk, height=250)

if st.button("İncele", type="primary"):
    if not any(s.startswith("Madde ") for s in metin.splitlines()):
        st.error("'Madde 1 - ...' biçiminde madde bulunamadı.")
    else:
        try:
            with st.spinner("İnceleniyor..."):
                st.session_state.sonuc = incele(metin)
        except Exception as hata:
            st.session_state.pop("sonuc", None)
            st.error(f"İnceleme yapılamadı: {hata}")

if "sonuc" in st.session_state:
    maddeler, oneriler = st.session_state.sonuc
    sayi = sum(m.karar == "riskli" for m in maddeler)
    st.subheader(f"{len(maddeler)} maddeden {sayi} tanesi riskli")
    for m in maddeler:
        simge = "🔴" if m.karar == "riskli" else "🟢"
        with st.expander(f"{simge} Madde {m.no}: {m.karar}", expanded=m.karar == "riskli"):
            st.write(m.aciklama)
            if m.no in oneriler:
                st.markdown("**Önerilen metin:**")
                st.info(oneriler[m.no])
            kanun_metni = MADDELER.get(str(m.kanun_maddesi))
            if kanun_metni and st.checkbox(f"TBK {m.kanun_maddesi} metnini göster", key=f"k{m.no}"):
                st.caption(kanun_metni)

st.divider()
st.subheader("🧮 Hesaplama asistanı")
soru = st.text_input("Örnek: Kiram 20.000 TL, ev sahibi 100.000 TL depozito istiyor. Uygun mu?")
if st.button("Sor") and soru:
    from arac import hesap_sor
    try:
        yanit, kullanilan = hesap_sor(soru)
        st.write(yanit)
        for k in kullanilan:
            st.caption(f"🔧 {k}")
    except Exception as hata:
        st.error(f"Cevap alınamadı: {hata}")