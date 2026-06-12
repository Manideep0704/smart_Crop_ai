
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib
import os

def generate_synthetic_data(num_samples=1000):
    """
    Generate synthetic crop disease data for demonstration purposes.
    Features: Temperature, Humidity, Rainfall
    Labels: Healthy, Rust, Blight, Powdery Mildew
    """
    np.random.seed(42)
    
    # Generate random features
    temperature = np.random.uniform(15, 40, num_samples)
    humidity = np.random.uniform(30, 95, num_samples)
    rainfall = np.random.uniform(50, 300, num_samples)
    
    # Simple rule-based label generation for demonstration
    labels = []
    for t, h, r in zip(temperature, humidity, rainfall):
        if t > 30 and h > 80:
            labels.append("Rust")
        elif t < 20 and h > 70:
            labels.append("Blight")
        elif h > 85 and r > 200:
            labels.append("Powdery Mildew")
        else:
            labels.append("Healthy")
            
    df = pd.DataFrame({
        'temperature': temperature,
        'humidity': humidity,
        'rainfall': rainfall,
        'disease': labels
    })
    
    return df

def train_and_save_model():
    # Use absolute paths or relative to project root
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data')
    models_dir = os.path.join(base_dir, 'models')
    
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(models_dir, exist_ok=True)

    data_path = os.path.join(data_dir, 'crop_data.csv')
    
    if os.path.exists(data_path):
        df = pd.read_csv(data_path)
    else:
        df = generate_synthetic_data()
        df.to_csv(data_path, index=False)
        print(f"Generated synthetic data at {data_path}")

    # Features and target
    X = df[['temperature', 'humidity', 'rainfall']]
    y = df['disease']

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Initialize and train model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate model
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy * 100:.2f}%")

    # Save model
    model_path = os.path.join(models_dir, 'disease_model.pkl')
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train_and_save_model()
