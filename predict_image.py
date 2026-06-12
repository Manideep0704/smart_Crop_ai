
import numpy as np
from PIL import Image
import io

# No TensorFlow needed — simulated predictions only
# In a real production app, you'd uncomment and load a real model:
# import tensorflow as tf
# model = tf.keras.models.load_model('models/crop_disease_cnn.h5')

DISEASES = ["Healthy", "Rust", "Blight", "Powdery Mildew", "Leaf Spot", "Mosaic Virus"]

def predict_crop_disease(image_bytes):
    """
    Simulate prediction from a crop leaf image.
    In a real scenario, this would use a trained CNN model like:
        processed = preprocess_image(image_bytes)
        predictions = model.predict(processed)
        idx = np.argmax(predictions[0])
        confidence = float(predictions[0][idx])
    """
    # Preprocess image just to verify it's a valid image
    img = Image.open(io.BytesIO(image_bytes)).convert('RGB').resize((224, 224))
    img_array = np.array(img) / 255.0

    # Simulated prediction (replace with real model in production)
    idx = np.random.randint(0, len(DISEASES))
    confidence = np.random.uniform(0.85, 0.99)

    return DISEASES[idx], confidence
