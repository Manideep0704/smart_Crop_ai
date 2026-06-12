
import streamlit as st
import joblib
import os
import pandas as pd
from database import SessionLocal, create_prediction, create_recommendation
from predict_image import predict_crop_disease
from recommendation_engine import get_ai_recommendation


DISEASE_COLORS = {
    "Healthy":        ("#10b981", "🟢"),
    "Rust":           ("#f97316", "🟫"),
    "Blight":         ("#6b7280", "⬛"),
    "Powdery Mildew": ("#94a3b8", "⬜"),
}

CONFIDENCE_STYLE = {
    "High":   ("rgba(16,185,129,0.15)", "#34d399", "rgba(52,211,153,0.4)", "✅"),
    "Medium": ("rgba(245,158,11,0.15)", "#fbbf24", "rgba(245,158,11,0.4)", "🟡"),
    "Low":    ("rgba(239,68,68,0.15)",  "#f87171", "rgba(239,68,68,0.4)",  "⚠️"),
}

PREDICTION_TRANSLATIONS = {
    "English": {
        "title": "🌿 Disease Diagnosis",
        "subtitle": "AI-powered crop health analysis · Upload a photo or enter environmental data",
        "tab_vision": "📸 Image Upload (Vision AI)",
        "tab_env": "🌡️ Environmental Data (ML Model)",
        "upload_title": "**Upload Crop Leaf Image**",
        "upload_desc": "Supported: JPG, JPEG, PNG · Take a clear, well-lit photo of the affected leaf.",
        "btn_vision": "🔍 Analyze with Vision AI",
        "tips_title": "📷 Photo Tips",
        "tips": [
            "Use natural daylight",
            "Focus on the most affected leaf",
            "Include both sides if possible",
            "Avoid blurry or dark photos"
        ],
        "env_title": "**Enter Local Environmental Conditions**",
        "env_desc": "The ML model uses temperature, humidity, and rainfall to predict disease risk.",
        "btn_env": "🔮 Predict Disease Risk",
        "col_temp": "🌡️ Temperature (°C)",
        "col_hum": "💧 Humidity (%)",
        "col_rain": "🌧️ Rainfall (mm)",
        "risk_high": "⚠️ High Risk",
        "risk_normal": "✅ Normal",
        "diag_result": "Diagnosis Result"
    },
    "Telugu": {
        "title": "🌿 పంట తెగులు నిర్ధారణ",
        "subtitle": "AI-ఆధారిత పంట ఆరోగ్య విశ్లేషణ · ఫోటో అప్‌లోడ్ చేయండి లేదా వాతావరణ డేటాను నమోదు చేయండి",
        "tab_vision": "📸 ఫోటో అప్‌లోడ్ (విజన్ AI)",
        "tab_env": "🌡️ వాతావరణ డేటా (ML మోడల్)",
        "upload_title": "**పంట ఆకు ఫోటోను అప్‌లోడ్ చేయండి**",
        "upload_desc": "మద్దతు గలవి: JPG, JPEG, PNG · ప్రభావిత ఆకు యొక్క స్పష్టమైన ఫోటో తీసుకోండి.",
        "btn_vision": "🔍 విజన్ AI ద్వారా విశ్లేషించు",
        "tips_title": "📷 ఫోటో చిట్కాలు",
        "tips": [
            "సహజ పగటి వెలుతురును ఉపయోగించండి",
            "ఎక్కువగా ప్రభావితమైన ఆకుపై దృష్టి పెట్టండి",
            "వీలైతే రెండు వైపులా ఫోటో తీయండి",
            "మసకగా ఉన్న ఫోటోలను నివారించండి"
        ],
        "env_title": "**స్థానిక వాతావరణ పరిస్థితులను నమోదు చేయండి**",
        "env_desc": "ఈ ML మోడల్ ఉష్ణోగ్రత, తేమ మరియు వర్షపాతం ఆధారంగా తెగులు ప్రమాదాన్ని అంచనా వేస్తుంది.",
        "btn_env": "🔮 తెగులు ప్రమాదాన్ని అంచనా వేయి",
        "col_temp": "🌡️ ఉష్ణోగ్రత (°C)",
        "col_hum": "💧 తేమ (%)",
        "col_rain": "🌧️ వర్షపాతం (mm)",
        "risk_high": "⚠️ అధిక రిస్క్",
        "risk_normal": "✅ సాధారణం",
        "diag_result": "నిర్ధారణ ఫలితం"
    },
    "Hindi": {
        "title": "🌿 फसल रोग निदान",
        "subtitle": "AI-संचालित फसल स्वास्थ्य विश्लेषण · फोटो अपलोड करें या मौसम का डेटा दर्ज करें",
        "tab_vision": "📸 फोटो अपलोड (विज़न AI)",
        "tab_env": "🌡️ मौसम डेटा (ML मॉडल)",
        "upload_title": "**फसल की पत्ती का फोटो अपलोड करें**",
        "upload_desc": "समर्थित प्रारूप: JPG, JPEG, PNG · प्रभावित पत्ती की स्पष्ट और अच्छी रोशनी वाली फोटो लें।",
        "btn_vision": "🔍 विज़न AI से विश्लेषण करें",
        "tips_title": "📷 फोटो के टिप्स",
        "tips": [
            "प्राकृतिक दिन के उजाले का उपयोग करें",
            "सबसे अधिक प्रभावित पत्ती पर ध्यान केंद्रित करें",
            "यदि संभव हो तो दोनों तरफ की फोटो लें",
            "धुंधली या अंधेरी तस्वीरों से बचें"
        ],
        "env_title": "**स्थानीय पर्यावरणीय स्थिति दर्ज करें**",
        "env_desc": "ML मॉडल रोग जोखिम का पूर्वानुमान लगाने के लिए तापमान, आर्द्रता और वर्षा का उपयोग करता है।",
        "btn_env": "🔮 रोग जोखिम का पूर्वानुमान लगाएं",
        "col_temp": "🌡️ तापमान (°C)",
        "col_hum": "💧 आर्द्रता (%)",
        "col_rain": "🌧️ वर्षा (mm)",
        "risk_high": "⚠️ उच्च जोखिम",
        "risk_normal": "✅ सामान्य",
        "diag_result": "निदान परिणाम"
    }
}


def show_disease_badge(disease: str, label_text="Diagnosis Result"):
    color, emoji = DISEASE_COLORS.get(disease, ("#94a3b8", "🔬"))
    st.markdown(f"""
    <div style='background:rgba(255,255,255,0.02); border:1px solid {color}40;
                border-left: 5px solid {color}; border-radius:14px; padding:18px 24px; margin:16px 0;
                box-shadow: 0 4px 20px rgba(0,0,0,0.15); display: flex; align-items: center; gap: 16px;'>
        <div style='font-size:38px;'>{emoji}</div>
        <div>
            <div style='color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:1px; font-weight:600;'>{label_text}</div>
            <div style='color:{color}; font-size:24px; font-weight:700; font-family:Outfit,sans-serif;'>{disease}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def show_recommendations(recs: dict):
    conf = recs.get("confidence", "Medium").strip()
    bg, fg, border, icon = CONFIDENCE_STYLE.get(conf, CONFIDENCE_STYLE["Medium"])

    # Confidence Badge
    st.markdown(f"""
    <div style='display:inline-flex; align-items:center; gap:8px;
                background:{bg}; border:1px solid {border};
                border-radius:10px; padding:8px 18px; margin:12px 0;'>
        <span style='font-size:18px;'>{icon}</span>
        <span style='color:{fg}; font-weight:600; font-size:14px;'>AI Confidence: {conf}</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Recommendation Cards
    col_a, col_b = st.columns(2)
    fields = [
        ("🔬 Cause",         recs.get("cause", "N/A"),         col_a),
        ("👁️ Symptoms",      recs.get("symptoms", "N/A"),      col_b),
        ("💊 Treatment",     recs.get("treatment", "N/A"),     col_a),
        ("🛡️ Prevention",    recs.get("prevention", "N/A"),    col_b),
        ("🧑‍🌾 Farmer Advice", recs.get("farmer_advice", "N/A"), col_a),
    ]
    for label, value, col in fields:
        with col:
            st.markdown(f"""
            <div style='background:rgba(255,255,255,0.03); border:1px solid rgba(52,211,153,0.12);
                        border-radius:12px; padding:16px 18px; margin-bottom:12px; height: 100%;'>
                <div style='color:#34d399; font-weight:600; font-size:13px; margin-bottom:6px;'>{label}</div>
                <div style='color:#cbd5e1; font-size:14px; line-height:1.6;'>{value}</div>
            </div>
            """, unsafe_allow_html=True)

    # Limitations
    if recs.get("limitations"):
        st.info(f"ℹ️ **Limitations:** {recs['limitations']}")

    # Expert Warning (always prominent)
    warning_text = recs.get("expert_warning") or "This AI provides general guidance only. Always consult a certified agricultural expert or your local Krishi Vigyan Kendra (KVK) for serious crop issues."
    st.error(f"⚠️ **Expert Consultation Required:** {warning_text}")


def show_prediction_page(language="English"):
    ht = PREDICTION_TRANSLATIONS.get(language, PREDICTION_TRANSLATIONS["English"])

    # Page Header
    st.markdown(f"""
    <div style='margin-bottom:20px;'>
        <h1 style='margin-bottom:4px;'>{ht["title"]}</h1>
        <p style='color:#64748b; font-size:14px; margin:0;'>
            {ht["subtitle"]}
        </p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2 = st.tabs([ht["tab_vision"], ht["tab_env"]])

    # ── Tab 1: Image Upload ────────────────────────────────────────────────
    with tab1:
        col_upload, col_guide = st.columns([3, 2])
        with col_upload:
            st.markdown(ht["upload_title"])
            st.caption(ht["upload_desc"])
            uploaded_file = st.file_uploader("Choose image", type=["jpg","jpeg","png"],
                                              label_visibility="collapsed")

        with col_guide:
            tips_list_html = "".join([f"<li>{tip}</li>" for tip in ht["tips"]])
            st.markdown(f"""
            <div style='background:rgba(16,185,129,0.05); border:1px solid rgba(52,211,153,0.2);
                        border-radius:14px; padding:18px; margin-top:24px;'>
                <div style='font-weight:600; color:#a7f3d0; margin-bottom:10px; font-size:13px;'>{ht["tips_title"]}</div>
                <ul style='color:#64748b; font-size:12px; margin:0; padding-left:16px; line-height:1.8;'>
                    {tips_list_html}
                </ul>
            </div>
            """, unsafe_allow_html=True)

        if uploaded_file is not None:
            col_img, col_result = st.columns([1, 2])
            with col_img:
                st.image(uploaded_file, caption="Uploaded Leaf", use_column_width=True)

            with col_result:
                if st.button(ht["btn_vision"], key="analyze_img", use_container_width=True):
                    with st.spinner("🤖 Analyzing..."):
                        image_bytes = uploaded_file.read()
                        disease, confidence_score = predict_crop_disease(image_bytes)

                    show_disease_badge(disease, ht["diag_result"])
                    st.progress(confidence_score,
                                text=f"Detection confidence: {confidence_score*100:.1f}%")

                    # Save to DB
                    db = SessionLocal()
                    from database import User
                    farmer = db.query(User).filter(User.is_admin == False).first()
                    farmer_id = farmer.id if farmer else 1
                    pred = create_prediction(db, owner_id=farmer_id, crop_type="General",
                                             disease_predicted=disease, confidence_score=confidence_score)

                    with st.spinner("📋 Generating recommendations..."):
                        recs = get_ai_recommendation(disease, language=language)

                    create_recommendation(db, pred.id, **{k: recs.get(k, "") for k in
                        ["cause","symptoms","treatment","prevention","farmer_advice"]})
                    db.close()

                    show_recommendations(recs)

    # ── Tab 2: Environmental Data ──────────────────────────────────────────
    with tab2:
        st.markdown(ht["env_title"])
        st.caption(ht["env_desc"])

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""<div style='color:#64748b; font-size:12px; margin-bottom:4px;'>{ht["col_temp"]}</div>""", unsafe_allow_html=True)
            temp = st.number_input("temp", 15.0, 45.0, 25.0, label_visibility="collapsed", step=0.5)
        with col2:
            st.markdown(f"""<div style='color:#64748b; font-size:12px; margin-bottom:4px;'>{ht["col_hum"]}</div>""", unsafe_allow_html=True)
            hum = st.number_input("hum", 20.0, 100.0, 60.0, label_visibility="collapsed", step=1.0)
        with col3:
            st.markdown(f"""<div style='color:#64748b; font-size:12px; margin-bottom:4px;'>{ht["col_rain"]}</div>""", unsafe_allow_html=True)
            rain = st.number_input("rain", 0.0, 500.0, 100.0, label_visibility="collapsed", step=5.0)

        # Risk indicators
        r1, r2, r3 = st.columns(3)
        r1.metric("Temperature", f"{temp}°C",
                  ht["risk_high"] if temp > 32 else ht["risk_normal"])
        r2.metric("Humidity",    f"{hum}%",
                  ht["risk_high"] if hum > 75 else ht["risk_normal"])
        r3.metric("Rainfall",    f"{rain}mm",
                  ht["risk_high"] if rain > 200 else ht["risk_normal"])

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(ht["btn_env"], key="predict_env", use_container_width=True):
            model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'disease_model.pkl')
            if os.path.exists(model_path):
                with st.spinner("🤖 Predict..."):
                    model    = joblib.load(model_path)
                    features = pd.DataFrame([[temp, hum, rain]],
                                            columns=['temperature','humidity','rainfall'])
                    prediction = model.predict(features)[0]

                show_disease_badge(prediction, ht["diag_result"])

                # Save to DB
                db = SessionLocal()
                from database import User
                farmer = db.query(User).filter(User.is_admin == False).first()
                farmer_id = farmer.id if farmer else 1
                pred = create_prediction(db, owner_id=farmer_id, crop_type="General",
                                         disease_predicted=prediction, confidence_score=1.0,
                                         temperature=temp, humidity=hum, rainfall=rain)

                with st.spinner("📋 Recommendations..."):
                    recs = get_ai_recommendation(prediction, language=language)

                create_recommendation(db, pred.id, **{k: recs.get(k, "") for k in
                    ["cause","symptoms","treatment","prevention","farmer_advice"]})
                db.close()

                show_recommendations(recs)

            else:
                st.error("🚫 ML Model not found. Run: `python models/train_model.py` to train.")


if __name__ == "__main__":
    show_prediction_page()
