
import streamlit as st
from groq import Groq
import os
import base64
from PIL import Image
import io
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Vision-capable model for image analysis
VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
# Text-only chat model
CHAT_MODEL  = "llama-3.3-70b-versatile"

TRANSLATIONS = {
    "English": {
        "title": "🤖 AI Farming Advisory Chat",
        "subtitle": "Ask me anything about crops, diseases, pests, soil, or farming practices.",
        "placeholder": "e.g. My tomato leaves are turning yellow. What should I do?",
        "img_placeholder": "Ask about the uploaded image or add more details...",
        "send": "Send",
        "upload_label": "📸 Upload Crop Photo (optional)",
        "upload_caption": "Upload a photo of your crop or leaf for visual AI analysis.",
        "warning": "⚠️ This AI provides general farming guidance only. For serious crop loss or unknown diseases, please consult a certified agricultural expert or your local Krishi Vigyan Kendra (KVK).",
        "thinking": "Analyzing...",
        "analyzing_img": "🔍 Analyzing your crop image...",
        "welcome": "Hello! I am your AI Crop Doctor 🌱\n\nI can help you with:\n- 🦠 **Crop disease** identification & treatment\n- 🐛 **Pest & insect** control tips\n- 🌱 **Soil health** and fertilizer advice\n- 🌧️ **Weather-based** farming guidance\n- 📸 **Upload a crop photo** for visual AI diagnosis\n\nAsk me anything or upload a photo to get started!",
        "clear": "🗑️ Clear Chat",
        "image_sent": "📸 *[Crop image uploaded for analysis]*",
    },
    "Telugu": {
        "title": "🤖 AI వ్యవసాయ సలహా చాట్",
        "subtitle": "పంటలు, వ్యాధులు, నేల లేదా వ్యవసాయ పద్ధతుల గురించి అడగండి.",
        "placeholder": "ఉదా: నా టమాటా ఆకులు పసుపు రంగులోకి మారుతున్నాయి. నేను ఏమి చేయాలి?",
        "img_placeholder": "చిత్రం గురించి అడగండి లేదా మరిన్ని వివరాలు జోడించండి...",
        "send": "పంపు",
        "upload_label": "📸 పంట ఫోటో అప్‌లోడ్ చేయండి (ఐచ్ఛికం)",
        "upload_caption": "దృశ్య AI విశ్లేషణ కోసం మీ పంట లేదా ఆకు యొక్క ఫోటోను అప్‌లోడ్ చేయండి.",
        "warning": "⚠️ ఈ AI సాధారణ వ్యవసాయ మార్గదర్శకత్వాన్ని మాత్రమే అందిస్తుంది. తీవ్రమైన పంట నష్టం కోసం నిపుణుడిని సంప్రదించండి.",
        "thinking": "విశ్లేషిస్తున్నాను...",
        "analyzing_img": "🔍 పంట చిత్రాన్ని విశ్లేషిస్తున్నాను...",
        "welcome": "నమస్కారం! నేను మీ AI పంట డాక్టర్ 🌱\nపంట వ్యాధులు, తెగులు నియంత్రణ లేదా ఫోటో అప్‌లోడ్ చేసి AI విశ్లేషణ పొందండి!",
        "clear": "🗑️ చాట్ క్లియర్ చేయండి",
        "image_sent": "📸 *[పంట చిత్రం విశ్లేషణ కోసం అప్‌లోడ్ చేయబడింది]*",
    },
    "Hindi": {
        "title": "🤖 AI कृषि सलाह चैट",
        "subtitle": "फसल, रोग, कीट, मिट्टी या खेती के बारे में कुछ भी पूछें।",
        "placeholder": "जैसे: मेरे टमाटर के पत्ते पीले हो रहे हैं। मुझे क्या करना चाहिए?",
        "img_placeholder": "छवि के बारे में पूछें या अधिक विवरण जोड़ें...",
        "send": "भेजें",
        "upload_label": "📸 फसल की फोटो अपलोड करें (वैकल्पिक)",
        "upload_caption": "दृश्य AI विश्लेषण के लिए अपनी फसल या पत्ती की फोटो अपलोड करें।",
        "warning": "⚠️ यह AI केवल सामान्य कृषि मार्गदर्शन प्रदान करता है। गंभीर फसल हानि के लिए प्रमाणित विशेषज्ञ से परामर्श करें।",
        "thinking": "विश्लेषण हो रहा है...",
        "analyzing_img": "🔍 फसल की छवि का विश्लेषण हो रहा है...",
        "welcome": "नमस्ते! मैं आपका AI फसल डॉक्टर हूं 🌱\nफसल रोग, कीट नियंत्रण के बारे में पूछें या फोटो अपलोड करें!",
        "clear": "🗑️ चैट साफ़ करें",
        "image_sent": "📸 *[फसल छवि विश्लेषण के लिए अपलोड की गई]*",
    }
}


def image_to_base64(image_bytes: bytes) -> str:
    """Convert image bytes to base64 string."""
    return base64.b64encode(image_bytes).decode("utf-8")


def get_image_mime_type(uploaded_file) -> str:
    ext = uploaded_file.name.split(".")[-1].lower()
    return {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png"}.get(ext, "image/jpeg")


def get_vision_response(image_bytes: bytes, mime_type: str, user_message: str, language: str) -> str:
    """Send image + text to Groq vision model."""
    if not GROQ_API_KEY:
        return "⚠️ GROQ_API_KEY not found. Please add it to your .env file."

    lang_instruction = {
        "English": "Respond in simple English suitable for a farmer.",
        "Telugu": "Respond in Telugu (తెలుగు) in simple words for a farmer.",
        "Hindi": "Respond in Hindi (हिंदी) in simple words for a farmer.",
    }.get(language, "Respond in simple English.")

    system_prompt = f"""You are an expert AI Crop Doctor analyzing a farmer's crop photo.
{lang_instruction}

When analyzing the image:
1. Identify what crop or plant part is shown
2. Identify any visible disease, pest damage, nutrient deficiency, or stress symptoms
3. Provide: Disease/Issue Name, Cause, Visible Symptoms, Treatment, Prevention
4. State your confidence level (High/Medium/Low)
5. Add a clear warning if expert consultation is needed
Keep it simple and practical for a field farmer."""

    question = user_message if user_message.strip() else "Please analyze this crop image and identify any diseases, pests, or health issues."

    try:
        b64 = image_to_base64(image_bytes)
        client = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:{mime_type};base64,{b64}"}
                        },
                        {"type": "text", "text": question}
                    ]
                }
            ],
            temperature=0.5,
            max_tokens=1200,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Image analysis error: {str(e)}"


def get_chat_response(user_message: str, language: str, chat_history: list) -> str:
    """Text-only chat response."""
    if not GROQ_API_KEY:
        return "⚠️ GROQ_API_KEY not found. Please add it to your .env file."

    lang_instruction = {
        "English": "Respond in simple English suitable for a farmer.",
        "Telugu": "Respond in Telugu (తెలుగు) in simple words for a farmer.",
        "Hindi": "Respond in Hindi (हिंदी) in simple words for a farmer.",
    }.get(language, "Respond in simple English.")

    system_prompt = f"""You are an expert AI Crop Doctor and Agriculture Advisor.
Help farmers with crop diseases, pest control, soil health, weather-based farming, irrigation, and organic tips.
{lang_instruction}
Always provide: Cause → Solution → Prevention. Add expert warning when needed.
Be empathetic and use simple, practical language."""

    messages = [{"role": "system", "content": system_prompt}]
    for msg in chat_history[-6:]:
        if msg.get("role") in ("user", "assistant") and isinstance(msg.get("content"), str):
            messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": user_message})

    try:
        client = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            messages=messages,
            model=CHAT_MODEL,
            temperature=0.6,
            max_tokens=1024,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Error: {str(e)}"


def show_advisory_chat(language="English"):
    t = TRANSLATIONS.get(language, TRANSLATIONS["English"])

    st.markdown(f"""
    <div style='margin-bottom:20px;'>
        <h1 style='margin-bottom:4px;'>{t["title"]}</h1>
        <p style='color:#64748b; font-size:14px; margin:0;'>{t["subtitle"]}</p>
    </div>
    """, unsafe_allow_html=True)

    # Expert Warning Banner
    st.warning(t["warning"])
    st.markdown("---")

    # Initialize chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {"role": "assistant", "content": t["welcome"]}
        ]

    # ── Image Upload Panel ─────────────────────────────────────────────────
    with st.expander(t["upload_label"], expanded=False):
        st.caption(t["upload_caption"])
        uploaded_img = st.file_uploader(
            "Upload image",
            type=["jpg", "jpeg", "png"],
            key="chat_image_upload",
            label_visibility="collapsed"
        )

        if uploaded_img:
            col_img, col_info = st.columns([1, 2])
            with col_img:
                img = Image.open(uploaded_img)
                st.image(img, caption="Uploaded Crop Photo", use_column_width=True)
            with col_info:
                st.markdown("**Image loaded!** ✅")
                st.caption(f"File: {uploaded_img.name}")
                img_question = st.text_input(
                    "Ask about this image (optional):",
                    placeholder="e.g. What disease does this leaf have?",
                    key="img_question"
                )

            if st.button("🔍 Analyze Crop Image", key="analyze_img_btn"):
                uploaded_img.seek(0)
                image_bytes = uploaded_img.read()
                mime = get_image_mime_type(uploaded_img)

                # Show image in chat history
                img_display_msg = {"role": "user", "content": t["image_sent"], "is_image": True, "image_bytes": image_bytes}
                st.session_state.chat_history.append(img_display_msg)

                with st.spinner(t["analyzing_img"]):
                    response = get_vision_response(image_bytes, mime, img_question, language)

                st.session_state.chat_history.append({"role": "assistant", "content": response})
                st.rerun()

    st.markdown("---")

    # ── Display Chat Messages ──────────────────────────────────────────────
    for msg in st.session_state.chat_history:
        role = msg.get("role", "assistant")
        avatar = "🌱" if role == "assistant" else "👨‍🌾"

        with st.chat_message(role, avatar=avatar):
            # If message has an embedded image, show it
            if msg.get("is_image") and msg.get("image_bytes"):
                st.image(msg["image_bytes"], caption="Crop Photo", width=260)
            st.markdown(msg.get("content", ""))

    # ── Text Chat Input ────────────────────────────────────────────────────
    placeholder = t["img_placeholder"] if any(
        m.get("is_image") for m in st.session_state.chat_history
    ) else t["placeholder"]

    user_input = st.chat_input(placeholder)

    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.chat_message("user", avatar="👨‍🌾"):
            st.markdown(user_input)

        with st.chat_message("assistant", avatar="🌱"):
            with st.spinner(t["thinking"]):
                response = get_chat_response(user_input, language, st.session_state.chat_history[:-1])
            st.markdown(response)

        st.session_state.chat_history.append({"role": "assistant", "content": response})

    # Clear chat button
    if st.button(t["clear"]):
        st.session_state.chat_history = [{"role": "assistant", "content": t["welcome"]}]
        st.rerun()


if __name__ == "__main__":
    show_advisory_chat()
