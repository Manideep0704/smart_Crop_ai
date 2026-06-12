# 🌱 Smart Crop Doctor – AI Agriculture Intelligence Platform

## Project Goal

Smart Crop Doctor is an AI-powered agriculture intelligence application designed to assist farmers in predicting crop diseases, analyzing crop health, receiving AI-generated treatment recommendations, visualizing agricultural analytics, and providing feedback to improve the system. Administrators can also monitor key insights through a dedicated panel. This application is built to be professional, modern, responsive, and suitable for AI competitions.

## Features

*   **AI Crop Disease Prediction:** Utilizes machine learning models to predict diseases based on environmental factors (temperature, humidity, rainfall).
*   **Image-Based Crop Disease Detection:** Allows users to upload crop leaf images for AI-powered disease detection and confidence scoring.
*   **AI Recommendation Engine:** Provides detailed causes, symptoms, treatments, prevention methods, and expert farmer advice using the Google Gemini API.
*   **Data Analytics Dashboard:** Interactive dashboards with KPI cards and Plotly charts to visualize disease distribution, monthly trends, crop-wise analysis, and prediction accuracy.
*   **Weather Impact Analysis:** Integrates with the OpenWeather API to display real-time weather data and generate disease risk scores with alerts for farmers.
*   **Feedback Loop System:** Enables farmers to provide feedback on predictions, rate recommendations, and submit comments, creating a retraining-ready dataset.
*   **Admin Dashboard:** A comprehensive panel for administrators to monitor total users, predictions, feedback, accuracy trends, and export reports.
*   **Modern UI Design:** Professional, responsive interface with a modern agriculture theme, glassmorphism cards, gradient headers, and animated metrics.

## Tech Stack

*   **Frontend:** Streamlit
*   **Backend:** Python
*   **Database:** PostgreSQL (primary), SQLite (fallback for local development)
*   **Machine Learning:** Scikit-learn, TensorFlow/Keras (for image processing)
*   **Data Analysis:** Pandas, NumPy
*   **Visualization:** Plotly
*   **AI:** Google Gemini API
*   **Deployment:** Streamlit Cloud

## Folder Structure

```
smart_crop_doctor/
├── app.py
├── database.py
├── feedback_db.py
├── requirements.txt
├── .streamlit/
│   └── config.toml
├── models/
│   ├── disease_model.pkl
│   └── train_model.py
├── data/
│   ├── crop_data.csv
│   └── feedback_data.csv
├── pages/
│   ├── dashboard.py
│   ├── disease_prediction.py
│   ├── recommendations.py
│   ├── feedback.py
│   └── admin.py
├── assets/
│   ├── logo.png
│   └── styles.css
├── preprocessing.py
├── predict_image.py
├── recommendation_engine.py
├── weather_module.py
```

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/smart_crop_doctor.git
    cd smart_crop_doctor
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: .\venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Environment Variables:**
    Create a `.env` file in the root directory and add your API keys:
    ```
    GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
    OPENWEATHER_API_KEY="YOUR_OPENWEATHER_API_KEY"
    DATABASE_URL="postgresql://user:password@host:port/dbname" # Optional, defaults to SQLite
    ```

5.  **Initialize Database:**
    The application will automatically initialize an SQLite database if `DATABASE_URL` is not set. For PostgreSQL, ensure your database is running and accessible.

6.  **Train ML Model:**
    Run the training script to generate a synthetic dataset and train the initial disease prediction model:
    ```bash
    python models/train_model.py
    ```

## Running the Application

To run the Streamlit application, execute:

```bash
streamlit run app.py
```

The application will open in your web browser.

## Usage

*   **Home:** Overview of the platform.
*   **Disease Prediction:** Use image upload or environmental data to get disease diagnoses and AI recommendations.
*   **Analytics Dashboard:** View key performance indicators and interactive charts.
*   **Farmer Feedback:** Provide feedback on predictions to help improve the AI model.
*   **Admin Panel:** (For administrators) Manage users, view detailed analytics, and export data.

## Deployment to Streamlit Cloud

1.  **Push to GitHub:** Ensure your project is pushed to a GitHub repository.
2.  **Streamlit Cloud:** Go to [Streamlit Cloud](https://share.streamlit.io/) and log in.
3.  **New App:** Click on "New app" and select your repository, branch, and `app.py` as the main file.
4.  **Advanced Settings:** Add your `GEMINI_API_KEY`, `OPENWEATHER_API_KEY`, and `DATABASE_URL` (if using PostgreSQL) as secrets.
5.  **Deploy!** Click "Deploy!" to launch your application.

## Contributing

We welcome contributions! Please feel free to fork the repository, create a new branch, and submit a pull request.

## License

This project is licensed under the MIT License.

## Contact

For any inquiries, please contact [your-email@example.com].
