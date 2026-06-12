
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

LANGUAGE_INSTRUCTIONS = {
    "English": "Respond in simple English suitable for a farmer.",
    "Telugu": "Respond in Telugu (తెలుగు) in simple words suitable for a farmer.",
    "Hindi": "Respond in Hindi (हिंदी) in simple words suitable for a farmer.",
}

def get_ai_recommendation(disease_name, crop_type="General", language="English"):
    """
    Get recommendations from Groq AI for a specific crop disease.
    Returns structured advice including confidence, limitations, and expert warning.
    """
    if not GROQ_API_KEY:
        return _fallback_recommendations()

    lang_instruction = LANGUAGE_INSTRUCTIONS.get(language, LANGUAGE_INSTRUCTIONS["English"])

    prompt = f"""Act as a Senior Agriculture Expert and Crop Doctor.
A farmer has a {crop_type} crop diagnosed with: {disease_name}.

{lang_instruction}

Provide a detailed analysis strictly in this format (keep each section on its own line starting with the label):

Cause: [What causes this disease]
Symptoms: [Visible signs on the plant]
Treatment: [Step-by-step cure with product names if possible]
Prevention: [How to prevent this in the future]
Farmer Advice: [Simple practical tip for the farmer]
Confidence: [High / Medium / Low — based on how clearly identifiable this disease is]
Limitations: [Any limitations of this AI advice — e.g. field inspection needed, lab test recommended]
Expert Warning: [When should the farmer urgently consult a local agriculture expert or KVK]

Keep all responses simple, practical, and empathetic."""

    try:
        client = Groq(api_key=GROQ_API_KEY)
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            temperature=0.5,
            max_tokens=1200,
        )
        text = chat_completion.choices[0].message.content
        return _parse_response(text)

    except Exception as e:
        print(f"Error calling Groq API: {e}")
        return _fallback_recommendations()


def _parse_response(text: str) -> dict:
    """Parse the structured Groq response into a dictionary."""
    keys = {
        "Cause:":           "cause",
        "Symptoms:":        "symptoms",
        "Treatment:":       "treatment",
        "Prevention:":      "prevention",
        "Farmer Advice:":   "farmer_advice",
        "Confidence:":      "confidence",
        "Limitations:":     "limitations",
        "Expert Warning:":  "expert_warning",
    }

    result = {v: "" for v in keys.values()}
    current_key = None

    for line in text.split('\n'):
        line = line.strip()
        if not line:
            continue
        matched = False
        for label, field in keys.items():
            if line.startswith(label):
                current_key = field
                result[current_key] = line[len(label):].strip()
                matched = True
                break
        if not matched and current_key:
            result[current_key] += " " + line

    return result


def _fallback_recommendations() -> dict:
    return {
        "cause": "Fungal infection favored by high humidity and warm temperatures.",
        "symptoms": "Yellowing leaves, dark spots, wilting, and reduced growth.",
        "treatment": "Apply appropriate fungicide (e.g., Mancozeb or Copper Oxychloride). Remove and destroy infected plant parts.",
        "prevention": "Ensure proper plant spacing, avoid overhead watering, and use disease-resistant varieties.",
        "farmer_advice": "Monitor your crops daily, especially during monsoon. Maintain soil drainage.",
        "confidence": "Medium",
        "limitations": "This is a general recommendation. Actual treatment may vary by region and crop variety.",
        "expert_warning": "If more than 30% of your crop shows symptoms, consult your local Krishi Vigyan Kendra (KVK) immediately.",
    }
