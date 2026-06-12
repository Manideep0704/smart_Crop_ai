
import streamlit as st
import os
from database import init_db, SessionLocal, User, create_user, Prediction, seed_database_from_csv
from pages.dashboard import show_dashboard
from pages.disease_prediction import show_prediction_page
from pages.feedback import show_feedback_page
from pages.advisory_chat import show_advisory_chat
from weather_module import get_weather_data

# ── Page Config ───────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Crop Doctor | AI Agriculture Platform",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "Smart Crop Doctor — AI-powered crop disease detection for Indian farmers."
    }
)

import base64

# ── Load CSS & Background ──────────────────────────────────────────────────
def get_base64_image(image_path):
    if os.path.exists(image_path):
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    return ""

def load_css(file_name):
    with open(file_name, encoding="utf-8") as f:
        css_content = f.read()
    
    bg_path = os.path.join(os.path.dirname(__file__), "assets", "background.jpg")
    bg_base64 = get_base64_image(bg_path)
    if bg_base64:
        css_content += f"""
        .stApp {{
            background: linear-gradient(rgba(8, 13, 20, 0.88), rgba(9, 21, 16, 0.94)), 
                        url("data:image/jpeg;base64,{bg_base64}") no-repeat center center fixed !important;
            background-size: cover !important;
        }}
        """
    st.markdown(f'<style>{css_content}</style>', unsafe_allow_html=True)

css_path = os.path.join(os.path.dirname(__file__), "assets", "styles.css")
if os.path.exists(css_path):
    load_css(css_path)

# ── Database Init & Seed ──────────────────────────────────────────────────
init_db()
db = SessionLocal()
if not db.query(User).filter(User.username == "farmer1").first():
    create_user(db, "farmer1", "farmer@example.com", "password123", is_admin=False)
if not db.query(User).filter(User.username == "admin").first():
    create_user(db, "admin", "admin@smartcrop.com", "admin123", is_admin=True)
# Seed database from crop_data.csv if empty
if db.query(Prediction).count() == 0:
    seed_database_from_csv(db)
db.close()

# ── Sidebar ───────────────────────────────────────────────────────────────
with st.sidebar:
    # Branding
    st.markdown("""
    <div style='display:flex; align-items:center; gap:12px; padding:8px 0 4px;'>
        <span style='font-size:36px;'>🌱</span>
        <div>
            <div style='font-size:17px; font-weight:700; color:#34d399; font-family:Outfit,sans-serif;'>
                Smart Crop Doctor
            </div>
            <div style='font-size:11px; color:#475569; letter-spacing:0.5px;'>
                AI AGRICULTURE PLATFORM
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr style='margin:12px 0; border-color:rgba(52,211,153,0.15);'>", unsafe_allow_html=True)

    # Language Selector
    st.markdown("<p style='color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:6px;'>🌐 Language</p>", unsafe_allow_html=True)
    language = st.selectbox(
        "Language",
        ["English", "Telugu / తెలుగు", "Hindi / हिंदी"],
        label_visibility="collapsed",
        key="lang_selector"
    )
    # Normalize language key
    lang_key = "Telugu" if "Telugu" in language else ("Hindi" if "Hindi" in language else "English")

    st.markdown("<hr style='margin:12px 0; border-color:rgba(52,211,153,0.15);'>", unsafe_allow_html=True)

    # Navigation
    st.markdown("<p style='color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:6px;'>📍 Navigation</p>", unsafe_allow_html=True)

    NAV_ITEMS = {
        "🏠 Home":                 "home",
        "🌿 Disease Prediction":   "predict",
        "🤖 Advisory Chat":        "chat",
        "📊 Analytics Dashboard":  "dashboard",
        "💬 Farmer Feedback":      "feedback",
    }

    choice = st.radio("Navigation", list(NAV_ITEMS.keys()), label_visibility="collapsed")

    st.markdown("<hr style='margin:12px 0; border-color:rgba(52,211,153,0.15);'>", unsafe_allow_html=True)

    # Weather Widget
    st.markdown("<p style='color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:6px;'>☁️ Local Weather</p>", unsafe_allow_html=True)
    city = st.text_input("City", "Hyderabad", label_visibility="collapsed", placeholder="Enter city name")
    weather = get_weather_data(city)

    if weather:
        risk_color = "#ef4444" if "High" in weather['risk_score'] else "#10b981"
        st.markdown(f"""
        <div style='background:rgba(255,255,255,0.03); border:1px solid rgba(52,211,153,0.15);
                    border-radius:12px; padding:14px; margin-top:6px;'>
            <div style='display:flex; justify-content:space-between; margin-bottom:8px;'>
                <span style='color:#94a3b8; font-size:12px;'>🌡️ Temp</span>
                <span style='color:#e2e8f0; font-size:13px; font-weight:600;'>{weather['temp']}°C</span>
            </div>
            <div style='display:flex; justify-content:space-between; margin-bottom:8px;'>
                <span style='color:#94a3b8; font-size:12px;'>💧 Humidity</span>
                <span style='color:#e2e8f0; font-size:13px; font-weight:600;'>{weather['humidity']}%</span>
            </div>
            <div style='display:flex; justify-content:space-between; margin-bottom:10px;'>
                <span style='color:#94a3b8; font-size:12px;'>🌤️ Condition</span>
                <span style='color:#e2e8f0; font-size:12px;'>{weather['condition']}</span>
            </div>
            <div style='background:rgba({("239,68,68" if "High" in weather["risk_score"] else "16,185,129")},0.1);
                        border:1px solid rgba({("239,68,68" if "High" in weather["risk_score"] else "16,185,129")},0.3);
                        border-radius:8px; padding:8px; text-align:center;'>
                <span style='color:{risk_color}; font-size:12px; font-weight:600;'>
                    ⚠️ {weather['risk_score']}
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div style='margin-top:24px; padding-top:16px; border-top:1px solid rgba(52,211,153,0.1);'>
        <p style='color:#334155; font-size:11px; text-align:center; margin:0;'>
            Smart Crop Doctor © 2026<br>Built for Social Impact 🇮🇳
        </p>
    </div>
    """, unsafe_allow_html=True)


# ── Page Routing ──────────────────────────────────────────────────────────
# ── Home Translations ──────────────────────────────────────────────────────
HOME_TRANSLATIONS = {
    "English": {
        "title": "Smart Crop Doctor",
        "subtitle": "AI-powered crop disease detection & advisory platform built for Indian farmers. Fast, multilingual, offline-ready.",
        "kpi_crops": "🌾 Crops in Dataset",
        "kpi_accuracy": "🎯 Model Accuracy",
        "kpi_farmers": "👨‍🌾 Farmers Empowered",
        "kpi_diseases": "🔬 Diseases Detected",
        "features_title": "🌟 Core Capabilities",
        "feature_1_title": "📸 Image Diagnosis",
        "feature_1_desc": "Upload a leaf photo and get instant AI diagnosis with treatment recommendations in your language.",
        "feature_2_title": "🤖 AI Advisory Chat",
        "feature_2_desc": "Ask farming questions in English, Telugu, or Hindi. Get expert-level advice instantly.",
        "feature_3_title": "🌡️ Weather Risk Alerts",
        "feature_3_desc": "Real-time weather-based disease risk assessment for your local area.",
        "how_it_works": "🚀 How It Works",
        "step_1_title": "Upload / Enter Data",
        "step_1_desc": "Take a leaf photo or enter weather data",
        "step_2_title": "AI Analysis",
        "step_2_desc": "Groq AI analyzes symptoms & patterns",
        "step_3_title": "Get Diagnosis",
        "step_3_desc": "Receive disease name, cause & treatment",
        "step_4_title": "Take Action",
        "step_4_desc": "Follow step-by-step treatment plan",
        "diseases_covered": "🦠 Diseases Covered",
        "disclaimer": "⚠️ **Disclaimer:** Smart Crop Doctor AI provides general agricultural guidance only. For serious crop loss, unknown disease outbreaks, or large-scale infestations, always consult a certified agricultural expert or your nearest **Krishi Vigyan Kendra (KVK)**."
    },
    "Telugu": {
        "title": "స్మార్ట్ క్రాప్ డాక్టర్",
        "subtitle": "భారతీయ రైతుల కోసం రూపొందించబడిన AI-ఆధారిత పంట వ్యాధి గుర్తింపు మరియు సలహా వేదిక. వేగవంతమైనది, బహుభాషా మద్దతు గలది.",
        "kpi_crops": "🌾 డేటాసెట్‌లో పంటలు",
        "kpi_accuracy": "🎯 మోడల్ ఖచ్చితత్వం",
        "kpi_farmers": "👨‍🌾 సాధికారత పొందిన రైతులు",
        "kpi_diseases": "🔬 గుర్తించిన వ్యాధులు",
        "features_title": "🌟 ప్రధాన సామర్థ్యాలు",
        "feature_1_title": "📸 ఫోటో విశ్లేషణ",
        "feature_1_desc": "ఆకు ఫోటోను అప్‌లోడ్ చేసి, మీ స్వంత భాషలో చికిత్స సిఫార్సులతో తక్షణ AI నిర్ధారణను పొందండి.",
        "feature_2_title": "🤖 AI సలహా చాట్",
        "feature_2_desc": "ఇంగ్లీష్, తెలుగు లేదా హిందీలో వ్యవసాయ ప్రశ్నలను అడగండి. తక్షణమే నిపుణుల సలహా పొందండి.",
        "feature_3_title": "🌡️ వాతావరణ రిస్క్ అలర్ట్‌లు",
        "feature_3_desc": "మీ స్థానిక ప్రాంతం కోసం నిజ-సమయ వాతావరణ ఆధారిత వ్యాధి ప్రమాద అంచనా.",
        "how_it_works": "🚀 ఇది ఎలా పనిచేస్తుంది",
        "step_1_title": "అప్‌లోడ్ / డేటా నమోదు",
        "step_1_desc": "ఆకు ఫోటో తీయండి లేదా వాతావరణ డేటాన్ని నమోదు చేయండి",
        "step_2_title": "AI విశ్లేషణ",
        "step_2_desc": "గ్రోక్ AI లక్షణాలు మరియు నమూనాలను విశ్లేషిస్తుంది",
        "step_3_title": "నిర్ధారణ పొందండి",
        "step_3_desc": "వ్యాధి పేరు, కారణం మరియు చికిత్సను స్వీకరించండి",
        "step_4_title": "చర్య తీసుకోండి",
        "step_4_desc": "దశల వారీ చికిత్స ప్రణాళికను అనుసరించండి",
        "diseases_covered": "🦠 నివారించే వ్యాధులు",
        "disclaimer": "⚠️ **గమనిక:** స్మార్ట్ క్రాప్ డాక్టర్ AI సాధారణ వ్యవసాయ మార్గదర్శకాలను మాత్రమే అందిస్తుంది. తీవ్రమైన పంట నష్టం లేదా తెలియని వ్యాధుల కోసం మీ సమీప **కృషి విజ్ఞాన కేంద్రం (KVK)** ని సంప్రదించండి."
    },
    "Hindi": {
        "title": "स्मार्ट क्रॉप डॉक्टर",
        "subtitle": "भारतीय किसानों के लिए निर्मित AI-संचालित फसल रोग पहचान और सलाहकार मंच। त्वरित, बहुभाषी, ऑफ़लाइन-अनुकूल।",
        "kpi_crops": "🌾 डेटासेट में फसलें",
        "kpi_accuracy": "🎯 मॉडल सटीकता",
        "kpi_farmers": "👨‍🌾 सशक्त किसान",
        "kpi_diseases": "🔬 पहचाने गए रोग",
        "features_title": "🌟 मुख्य विशेषताएं",
        "feature_1_title": "📸 छवि निदान",
        "feature_1_desc": "एक पत्ती की फोटो अपलोड करें और अपनी भाषा में उपचार सिफारिशों के साथ त्वरित AI निदान प्राप्त करें।",
        "feature_2_title": "🤖 AI सलाहकार चैट",
        "feature_2_desc": "अंग्रेजी, तेलुगु या हिंदी में खेती के सवाल पूछें। तुरंत विशेषज्ञ स्तर की सलाह प्राप्त करें।",
        "feature_3_title": "🌡️ मौसम जोखिम अलर्ट",
        "feature_3_desc": "आपके स्थानीय क्षेत्र के लिए वास्तविक समय में मौसम आधारित रोग जोखिम मूल्यांकन।",
        "how_it_works": "🚀 यह कैसे काम करता है",
        "step_1_title": "अपलोड / डेटा दर्ज करें",
        "step_1_desc": "पत्ती की फोटो लें या मौसम का डेटा दर्ज करें",
        "step_2_title": "AI विश्लेषण",
        "step_2_desc": "ग्रोकृ AI लक्षणों और पैटर्न का विश्लेषण करता है",
        "step_3_title": "निदान प्राप्त करें",
        "step_3_desc": "रोग का नाम, कारण और उपचार प्राप्त करें",
        "step_4_title": "कार्रवाई करें",
        "step_4_desc": "चरण-दर-चरण उपचार योजना का पालन करें",
        "diseases_covered": "🦠 कवर की गई बीमारियां",
        "disclaimer": "⚠️ **अस्वीकरण:** स्मार्ट क्रॉप डॉक्टर AI केवल सामान्य कृषि मार्गदर्शन प्रदान करता है। गंभीर फसल नुकसान या अज्ञात बीमारी के लिए अपने नजदीकी **कृषि विज्ञान केंद्र (KVK)** से संपर्क करें."
    }
}

# ── Page Routing ──────────────────────────────────────────────────────────
if choice == "🏠 Home":
    ht = HOME_TRANSLATIONS.get(lang_key, HOME_TRANSLATIONS["English"])

    # Hero Section
    st.markdown(f"""
    <div style='text-align:center; padding: 40px 0 24px;'>
        <div style='font-size:72px; margin-bottom:16px;'>🌱</div>
        <h1 style='font-size:3.2rem !important; letter-spacing:-1.2px; margin-bottom:12px;'>{ht["title"]}</h1>
        <p style='color:#64748b; font-size:18px; max-width:650px; margin:0 auto 24px; line-height:1.5;'>
            {ht["subtitle"]}
        </p>
        <div style='display:flex; justify-content:center; gap:8px; flex-wrap:wrap;'>
            <span style='background:rgba(16,185,129,0.15); border:1px solid rgba(52,211,153,0.4);
                         color:#34d399; padding:6px 16px; border-radius:20px; font-size:13px; font-weight:500;'>
                🤖 Groq AI Powered
            </span>
            <span style='background:rgba(59,130,246,0.15); border:1px solid rgba(59,130,246,0.4);
                         color:#93c5fd; padding:6px 16px; border-radius:20px; font-size:13px; font-weight:500;'>
                🌐 Multilingual Support
            </span>
            <span style='background:rgba(245,158,11,0.15); border:1px solid rgba(245,158,11,0.4);
                         color:#fbbf24; padding:6px 16px; border-radius:20px; font-size:13px; font-weight:500;'>
                📸 Vision Diagnosis
            </span>
            <span style='background:rgba(139,92,246,0.15); border:1px solid rgba(139,92,246,0.4);
                         color:#c4b5fd; padding:6px 16px; border-radius:20px; font-size:13px; font-weight:500;'>
                🎯 94.5% ML Accuracy
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # KPI Strip
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(ht["kpi_crops"], "1,000+")
    c2.metric(ht["kpi_accuracy"], "94.5%")
    c3.metric(ht["kpi_farmers"], "500+")
    c4.metric(ht["kpi_diseases"], "4 Types")

    st.markdown("<br>", unsafe_allow_html=True)

    # Feature Cards
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div style='background:linear-gradient(145deg,rgba(16,185,129,0.08),rgba(5,150,105,0.03));
                    border:1px solid rgba(52,211,153,0.2); border-radius:18px; padding:28px;
                    height:100%; position:relative; overflow:hidden;'>
            <div style='position:absolute;top:0;left:0;right:0;height:3px;
                        background:linear-gradient(90deg,#10b981,#34d399);'></div>
            <div style='font-size:40px; margin-bottom:14px;'>📸</div>
            <h3 style='color:#a7f3d0 !important; -webkit-text-fill-color:#a7f3d0 !important; margin-bottom:10px;'>
                {ht["feature_1_title"]}
            </h3>
            <p style='color:#94a3b8; font-size:14px; line-height:1.6; margin:0;'>
                {ht["feature_1_desc"]}
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div style='background:linear-gradient(145deg,rgba(59,130,246,0.08),rgba(37,99,235,0.03));
                    border:1px solid rgba(59,130,246,0.2); border-radius:18px; padding:28px;
                    height:100%; position:relative; overflow:hidden;'>
            <div style='position:absolute;top:0;left:0;right:0;height:3px;
                        background:linear-gradient(90deg,#3b82f6,#60a5fa);'></div>
            <div style='font-size:40px; margin-bottom:14px;'>🤖</div>
            <h3 style='color:#93c5fd !important; -webkit-text-fill-color:#93c5fd !important; margin-bottom:10px;'>
                {ht["feature_2_title"]}
            </h3>
            <p style='color:#94a3b8; font-size:14px; line-height:1.6; margin:0;'>
                {ht["feature_2_desc"]}
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div style='background:linear-gradient(145deg,rgba(245,158,11,0.08),rgba(217,119,6,0.03));
                    border:1px solid rgba(245,158,11,0.2); border-radius:18px; padding:28px;
                    height:100%; position:relative; overflow:hidden;'>
            <div style='position:absolute;top:0;left:0;right:0;height:3px;
                        background:linear-gradient(90deg,#f59e0b,#fbbf24);'></div>
            <div style='font-size:40px; margin-bottom:14px;'>🌡️</div>
            <h3 style='color:#fcd34d !important; -webkit-text-fill-color:#fcd34d !important; margin-bottom:10px;'>
                {ht["feature_3_title"]}
            </h3>
            <p style='color:#94a3b8; font-size:14px; line-height:1.6; margin:0;'>
                {ht["feature_3_desc"]}
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # How It Works
    st.markdown(f"### {ht['how_it_works']}")
    s1, s2, s3, s4 = st.columns(4)
    for col, step, icon, title, desc in [
        (s1, "01", "📸", ht["step_1_title"], ht["step_1_desc"]),
        (s2, "02", "🤖", ht["step_2_title"], ht["step_2_desc"]),
        (s3, "03", "📋", ht["step_3_title"], ht["step_3_desc"]),
        (s4, "04", "💊", ht["step_4_title"], ht["step_4_desc"]),
    ]:
        col.markdown(f"""
        <div style='text-align:center; padding:22px 16px;
                    background:rgba(255,255,255,0.02); border-radius:14px;
                    border:1px solid rgba(255,255,255,0.06); height:100%;'>
            <div style='font-size:11px; color:#10b981; font-weight:700; letter-spacing:1px; margin-bottom:6px;'>
                STEP {step}
            </div>
            <div style='font-size:32px; margin-bottom:10px;'>{icon}</div>
            <div style='font-weight:600; color:#e2e8f0; font-size:14px; margin-bottom:6px;'>{title}</div>
            <div style='color:#94a3b8; font-size:12px; line-height:1.5;'>{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Diseases Covered
    st.markdown(f"### {ht['diseases_covered']}")
    d1, d2, d3, d4 = st.columns(4)
    for col, name, icon, color, desc in [
        (d1, "Rust",          "🟫", "#f97316", "Fungal disease affecting wheat, causing rust-colored spores."),
        (d2, "Blight",        "⬛", "#6b7280", "Destroys leaves and stems rapidly in warm humid conditions."),
        (d3, "Powdery Mildew","⬜", "#94a3b8", "White powdery coating on leaves reducing photosynthesis."),
        (d4, "Healthy",       "🟢", "#10b981", "No disease detected — crop is in optimal condition."),
    ]:
        col.markdown(f"""
        <div style='background:rgba(255,255,255,0.02); border:1px solid rgba(255,255,255,0.07);
                    border-radius:14px; padding:20px; text-align:center; height:100%;'>
            <div style='font-size:34px; margin-bottom:8px;'>{icon}</div>
            <div style='font-weight:600; color:{color}; font-size:15px; margin-bottom:6px;'>{name}</div>
            <div style='color:#94a3b8; font-size:12px; line-height:1.5;'>{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    # Disclaimer
    st.markdown("<br>", unsafe_allow_html=True)
    st.warning(ht["disclaimer"])

elif choice == "🌿 Disease Prediction":
    show_prediction_page(language=lang_key)

elif choice == "🤖 Advisory Chat":
    show_advisory_chat(language=lang_key)

elif choice == "📊 Analytics Dashboard":
    show_dashboard()

elif choice == "💬 Farmer Feedback":
    show_feedback_page()

# ── Footer ────────────────────────────────────────────────────────────────
st.markdown("""
<div style='text-align:center; padding:32px 0 16px; margin-top:32px;
            border-top:1px solid rgba(52,211,153,0.08);'>
    <span style='color:#1e293b; font-size:13px;'>
        Smart Crop Doctor © 2026 &nbsp;·&nbsp; AI Agriculture Intelligence &nbsp;·&nbsp; 
        Built for Social Impact 🇮🇳 &nbsp;·&nbsp; Powered by Groq AI
    </span>
</div>
""", unsafe_allow_html=True)
