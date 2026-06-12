# 🌱 Smart Crop Doctor – AI Agriculture Intelligence Platform

Smart Crop Doctor is an AI-powered agriculture intelligence application designed to assist Indian farmers in diagnosing crop diseases, receiving AI-generated treatment recommendations in their local language, interacting with an AI advisor, and providing feedback to improve prediction accuracy. 

This platform features a premium dark theme, glassmorphic card overlays, responsive layouts, and automatic database seeding from crop data to present visual insights instantly.

---

## 🌟 Features

*   **🌐 Multilingual User Interface:** Complete localized translations for landing page details, metrics, and guides in **English**, **Telugu (తెలుగు)**, and **Hindi (हिंदी)**.
*   **📸 Image-Based Crop Disease Diagnosis (Vision AI):** Upload a leaf photo to get diagnostic predictions with confidence levels using Vision AI.
*   **🌡️ Environmental Disease Risk Prediction:** Input local temperature, humidity, and rainfall to predict active fungal or bacterial disease risks using a trained Random Forest model.
*   **🤖 AI Advisory Chatbot:** Interactive chat window powered by Groq Llama models supporting simple conversational advice on soil health, pest control, irrigation, and diseases.
*   **📋 Structured recommendations:** Leverages Groq API (`llama-3.3-70b-versatile`) to generate simple, practical, and empathetic farmer guidelines (Cause → Symptoms → Treatment → Prevention → General Advice).
*   **📊 Analytics Dashboard:** Interactive Plotly charts showing disease prevalence across temperature/humidity, monthly distribution, and record shares. Emojis and colors (`DISEASE_COLOR_MAP`) are visually unified.
*   **💬 Farmer Feedback Loop:** Submit feedback on predictions to record correctness and ratings. Already-reviewed items display read-only summary badges.
*   **☁️ Weather Risk Indicators:** Local weather widget in the sidebar showing temp, humidity, risk alerts, and suggestions.
*   **⚡ Zero-Config Database Seeding:** Automatically parses the `crop_data.csv` dataset on startup to seed SQLite tables with 6 users, 150 predictions, and 86 feedback entries to populate charts immediately.

---

## 🛠️ Folder Structure

```
smart_crop_doctor/
├── app.py                     # Main application entry point
├── database.py                # Database models and CSV seeding logic
├── requirements.txt           # Python library requirements
├── predict_image.py           # Image analysis prediction engine
├── recommendation_engine.py   # Groq recommendations compiler
├── weather_module.py          # Weather APIs & disease risk rules
├── .streamlit/
│   └── config.toml            # Streamlit configurations (sidebar layout controls)
├── models/
│   ├── disease_model.pkl      # Trained Random Forest classifier
│   └── train_model.py         # Environmental model training script
├── data/
│   └── crop_data.csv          # Field crop records dataset
├── pages/
│   ├── dashboard.py           # Analytics charts and summaries
│   ├── disease_prediction.py  # Image upload & ML diagnostic forms
│   ├── advisory_chat.py       # AI farming advisory chatbot
│   └── feedback.py            # Farmer prediction feedback list
└── assets/
    └── styles.css             # Premium custom stylesheets and animations
```

---

## 🚀 Setup and Installation

### 1. Clone the repository
```bash
git clone https://github.com/Manideep0704/smart_Crop_ai.git
cd smart_crop_doctor
```

### 2. Create a virtual environment
```bash
python -m venv venv
# On Linux/macOS:
source venv/bin/activate  
# On Windows:
.\venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory:
```
GROQ_API_KEY="YOUR_GROQ_API_KEY"
OPENWEATHER_API_KEY="YOUR_OPENWEATHER_API_KEY" # Optional
```

### 5. Running the Application
To run the Streamlit server, execute:
```bash
streamlit run app.py
```
The application will open in your web browser at `http://localhost:8501`.

---

## 🔮 Model Training
The environmental prediction tab utilizes a trained Random Forest model. If you want to regenerate the model or dataset, run:
```bash
python models/train_model.py
```

---

## 🚀 Deployment to Streamlit Cloud
1. Push changes to your GitHub repository:
   ```bash
   git add .
   git commit -m "Configure production setup"
   git push origin main
   ```
2. Link your repository in [Streamlit Cloud](https://share.streamlit.io/).
3. Add your `GROQ_API_KEY` under the app settings' **Secrets** panel.
