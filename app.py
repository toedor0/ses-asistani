import streamlit as st
from groq import Groq
from streamlit_mic_recorder import mic_recorder
import io

# --- AYARLAR ---
st.set_page_config(page_title="Global Ses Asistanı", page_icon="🌍", layout="wide")

# --- TASARIM (CSS) ---
st.markdown("""
    <style>
    .stApp {background-color: #0E1117;} /* Koyu tema uyumlu */
    .main-header {font-size: 36px; color: #FF5722; text-align: center; font-weight: bold; margin-bottom: 20px;}
    .stButton>button {width: 100%; border-radius: 8px; height: 45px; font-weight: bold;}
    .stSelectbox {margin-bottom: 10px;}
    </style>
    """, unsafe_allow_html=True)

# --- API ANAHTARI AYARLARI ---
# Bu kısım hem bilgisayarında (Local) hem de internette (Cloud) sorunsuz çalışmasını sağlar.
try:
    # Önce Streamlit Cloud'daki gizli anahtarı arar (Deploy edince burası çalışır)
    api_key = st.secrets["GROQ_API_KEY"]
except:
    # Bulamazsa senin bilgisayarındaki bu anahtarı kullanır (Localde burası çalışır)
    # NOT: GitHub'a yüklerken bu satırı silmek güvenlik açısından daha iyidir, ama şimdilik kalsın.
    api_key = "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"

# Groq İstemcisini Başlat
client = Groq(api_key=api_key)

# --- BAŞLIK ---
st.markdown('<div class="main-header">🌍 AI Ses Asistanı (Final)</div>', unsafe_allow_html=True)

# Ekranı ikiye böl
col1, col2 = st.columns([1, 2])

# --- SOL KOLON: GİRİŞ ---
with col1:
    st.info("👇 Kaynak Seçimi")
    tab_upload, tab_mic = st.tabs(["📂 Dosya Yükle", "🎤 Mikrofon"])
    
    audio_data = None
    
    # SEKME 1: Dosya Yükleme
    with tab_upload:
        uploaded_file = st.file_uploader("Ses dosyası seç", type=['mp3', 'wav', 'm4a'])
        if uploaded_file:
            audio_data = uploaded_file.read()
            st.audio(audio_data)

    # SEKME 2: Mikrofon
    with tab_mic:
        st.write("Konuşmaya başla:")
        audio_recorder_output = mic_recorder(
            start_prompt="🔴 Kaydı Başlat",
            stop_prompt="⏹️ Durdur",
            key='recorder'
        )
        if audio_recorder_output:
            audio_data = audio_recorder_output['bytes']
            st.audio(audio_data)
            uploaded_file = io.BytesIO(audio_data)
            uploaded_file.name = "mikrofon.wav"

# --- SAĞ KOLON: İŞLEM ---
with col2:
    st.info("⚙️ İşlem ve Analiz")
    
    # 1. DEŞİFRE BUTONU (Whisper V3)
    if audio_data is not None:
        if st.button("🚀 Sesi Yazıya Dök (Deşifre Et)", type="primary"):
            with st.spinner("Ses işleniyor (Whisper V3)..."):
                try:
                    file_name = "audio.wav"
                    if hasattr(uploaded_file, 'name'):
                        file_name = uploaded_file.name
                        
                    transcription = client.audio.transcriptions.create(
                        file=(file_name, audio_data),
                        model="whisper-large-v3",
                        response_format="json"
                    )
                    st.session_state['text_result'] = transcription.text
                    st.success("İşlem Başarılı!")
                except Exception as e:
                    st.error(f"Hata: {e}")

    # 2. SONUÇ VE ANALİZLER (Llama 3.3)
    if 'text_result' in st.session_state:
        text_result = st.session_state['text_result']
        st.text_area("📝 Deşifre Edilen Metin:", value=text_result, height=200)
        
        st.markdown("---")
        
        # --- GELİŞMİŞ AI MENÜSÜ ---
        analiz_col, cevir_col = st.columns(2)
        
        action = None
        
        # Sol Taraf: Standart İşlemler
        with analiz_col:
            st.subheader("📊 Analizler")
            if st.button("📄 Özet Çıkar"):
                action = "Bana bu metnin kısa ve net bir özetini çıkar. Önemli noktaları vurgula."
            if st.button("✅ Yapılacaklar Listesi"):
                action = "Bu metindeki görevleri, tarihleri ve yapılacakları madde madde listele."
            if st.button("📧 E-Posta Taslağı Yaz"):
                action = "Bu metindeki konuyu temel alarak profesyonel bir e-posta taslağı hazırla."

        # Sağ Taraf: Çeviri Merkezi
        with cevir_col:
            st.subheader("🌐 Çeviri Merkezi")
            
            # Dil Seçim Listesi
            target_lang = st.selectbox(
                "Hangi dile çevrilsin?",
                ["İngilizce", "Almanca", "Fransızca", "İspanyolca", "Rusça", "Japonca", "Arapça", "Çince", "İtalyanca", "Portekizce", "Türkçe"]
            )
            
            # Çevir Butonu
            if st.button(f"➡️ {target_lang} Diline Çevir"):
                action = f"Bu metni profesyonelce ve doğal bir dille {target_lang} diline çevir. Sadece çeviriyi ver, ek açıklama yapma."

        # --- AI CEVABI ---
        if action:
            st.markdown("---")
            with st.spinner("Yapay zeka (Llama 3.3) çalışıyor..."):
                try:
                    completion = client.chat.completions.create(
                        # EN YENİ MODEL: Llama 3.3
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "system", "content": "Sen çok yetenekli ve yardımsever bir asistansın."},
                            {"role": "user", "content": f"{action}\n\nKAYNAK METİN:\n{text_result}"}
                        ],
                        temperature=0.3
                    )
                    ai_response = completion.choices[0].message.content
                    
                    st.success("Sonuç Hazır:")
                    st.info(ai_response)
                except Exception as e:
                    st.error(f"Bir hata oluştu: {e}")