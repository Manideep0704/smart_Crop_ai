
import os
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Text, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

# Database configuration — uses local SQLite (no Docker/PostgreSQL needed)
DATABASE_URL = "sqlite:///./sql_app.db"

Base = declarative_base()

# Define Database Models
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)

    predictions = relationship("Prediction", back_populates="owner")
    feedbacks = relationship("Feedback", back_populates="owner")

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    crop_type = Column(String)
    disease_predicted = Column(String)
    confidence_score = Column(Float)
    prediction_date = Column(DateTime, default=datetime.now)
    image_path = Column(String, nullable=True)
    temperature = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    rainfall = Column(Float, nullable=True)

    owner = relationship("User", back_populates="predictions")
    recommendation = relationship("Recommendation", back_populates="prediction", uselist=False)

class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    prediction_id = Column(Integer, ForeignKey("predictions.id"), unique=True)
    cause = Column(Text)
    symptoms = Column(Text)
    treatment = Column(Text)
    prevention = Column(Text)
    farmer_advice = Column(Text)
    generated_at = Column(DateTime, default=datetime.now)

    prediction = relationship("Prediction", back_populates="recommendation")

class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    prediction_id = Column(Integer, ForeignKey("predictions.id"), nullable=True) # Link to a specific prediction
    is_correct = Column(Boolean, nullable=True)
    rating = Column(Integer, nullable=True)
    comment = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.now)

    owner = relationship("User", back_populates="feedbacks")

class Analytics(Base):
    __tablename__ = "analytics"

    id = Column(Integer, primary_key=True, index=True)
    metric_name = Column(String, index=True)
    metric_value = Column(Float)
    timestamp = Column(DateTime, default=datetime.now)

# Database Engine and Session
# SQLite requires check_same_thread=False for Streamlit's multi-threaded environment
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# CRUD Operations (Examples)
def create_user(db, username, email, hashed_password, is_admin=False):
    db_user = User(username=username, email=email, hashed_password=hashed_password, is_admin=is_admin)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_email(db, email):
    return db.query(User).filter(User.email == email).first()

def create_prediction(db, owner_id, crop_type, disease_predicted, confidence_score, image_path=None, temperature=None, humidity=None, rainfall=None):
    db_prediction = Prediction(owner_id=owner_id, crop_type=crop_type, disease_predicted=disease_predicted, confidence_score=confidence_score, image_path=image_path, temperature=temperature, humidity=humidity, rainfall=rainfall)
    db.add(db_prediction)
    db.commit()
    db.refresh(db_prediction)
    return db_prediction

def create_recommendation(db, prediction_id, cause, symptoms, treatment, prevention, farmer_advice):
    db_recommendation = Recommendation(prediction_id=prediction_id, cause=cause, symptoms=symptoms, treatment=treatment, prevention=prevention, farmer_advice=farmer_advice)
    db.add(db_recommendation)
    db.commit()
    db.refresh(db_recommendation)
    return db_recommendation

def record_analytic(db, metric_name, metric_value):
    db_analytic = Analytics(metric_name=metric_name, metric_value=metric_value)
    db.add(db_analytic)
    db.commit()
    db.refresh(db_analytic)
    return db_analytic

def create_feedback(db, owner_id, prediction_id=None, is_correct=None, rating=None, comment=None):
    db_feedback = Feedback(owner_id=owner_id, prediction_id=prediction_id, is_correct=is_correct, rating=rating, comment=comment)
    db.add(db_feedback)
    db.commit()
    db.refresh(db_feedback)
    return db_feedback


def seed_database_from_csv(db):
    import pandas as pd
    import random
    from datetime import datetime, timedelta

    # Check if we already have predictions
    if db.query(Prediction).count() > 0:
        return

    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'crop_data.csv')
    if not os.path.exists(csv_path):
        print(f"Dataset path {csv_path} does not exist.")
        return

    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error reading crop_data.csv: {e}")
        return

    # Create mock users
    usernames = ["farmer_ravi", "farmer_anil", "farmer_kumar", "farmer_lakshmi"]
    users = []
    for uname in usernames:
        existing = db.query(User).filter(User.username == uname).first()
        if not existing:
            u = User(
                username=uname,
                email=f"{uname}@smartcrop.com",
                hashed_password="password123",
                is_admin=False,
                created_at=datetime.now() - timedelta(days=90)
            )
            db.add(u)
            users.append(u)
        else:
            users.append(existing)
    db.commit()

    # If users list is empty for some reason, query database users
    if not users:
        users = db.query(User).filter(User.is_admin == False).all()

    if not users:
        return

    # Seed predictions and recommendations and feedback
    # We will sample 150 records from the csv
    sample_df = df.sample(n=min(150, len(df)), random_state=42).copy()

    crops = ["Rice", "Wheat", "Tomato", "Cotton", "Maize", "Groundnut"]
    
    mock_recs = {
        "Healthy": {
            "cause": "Optimal growth conditions and good crop management.",
            "symptoms": "Vibrant green leaves, strong stems, normal growth patterns, and no visible lesions, powdery patches, or rust spots.",
            "treatment": "No active chemical treatment required. Maintain current watering schedule and nutrient application.",
            "prevention": "Continue regular crop rotation, ensure clean irrigation water, and perform weekly field monitoring.",
            "farmer_advice": "Your crop is in prime health! Keep up the good work and maintain uniform field drainage."
        },
        "Rust": {
            "cause": "Fungal pathogen (Puccinia spp.) favored by moderate temperatures (15-25°C) and high leaf moisture or dew.",
            "symptoms": "Small, orange-to-brown powdery pustules (spots) on the undersides of leaves, leaf yellowing, and premature leaf drop.",
            "treatment": "Apply triazole or strobilurin fungicides (e.g., Propiconazole or Tebuconazole) as per instructions. Remove heavily infected leaves.",
            "prevention": "Grow rust-resistant crop varieties, avoid overhead sprinkler irrigation to keep foliage dry, and weed out wild grass hosts.",
            "farmer_advice": "Check the undersides of lower leaves early in the morning. Early detection prevents massive field spread."
        },
        "Blight": {
            "cause": "Fungal or bacterial pathogens (e.g., Phytophthora or Alternaria spp.) triggered by warm, highly humid, and wet weather.",
            "symptoms": "Rapidly expanding water-soaked dark brown spots on leaves and stems, white fungal growth under humid conditions, and eventual rot.",
            "treatment": "Spray systemic fungicides like Metalaxyl-M or copper-based compounds (e.g., Copper Oxychloride). Improve spacing for air flow.",
            "prevention": "Ensure good drainage, clear previous crop debris from the soil, practice 3-year crop rotation, and avoid planting too close.",
            "farmer_advice": "Do not enter the fields when the plants are wet, as this spreads blight spores rapidly on clothes and tools."
        },
        "Powdery Mildew": {
            "cause": "Ascomycete fungi (Erysiphaceae family) thriving in high humidity but dry leaf surfaces, with moderate warmth.",
            "symptoms": "White-to-grey powdery talcum-like patches on leaves, stems, and buds, leaf curling, yellowing, and stunted plant growth.",
            "treatment": "Apply sulfur-based dust/sprays or systemic fungicides (e.g., Dinocap or Hexaconazole). Neem oil sprays also help organic farms.",
            "prevention": "Plant crops in areas with full sun exposure, prune dense foliage to increase sunlight penetration, and maintain wide spacing.",
            "farmer_advice": "Fungicides work best as a preventive measure or at the very first sign of the white powder. Don't wait until the leaf is fully white."
        }
    }

    mock_comments_pos = [
        "The diagnosis was spot-on and treatment worked within 5 days!",
        "Very helpful recommendations. My crop is recovering.",
        "Quick and accurate detection. Thanks for saving my crop!",
        "Amazing AI. The advice was easy to understand.",
        "Very easy to use, and recommendations are practical.",
        "Detected Powdery Mildew immediately. Sprayed sulfur and it worked.",
        "Accurate prediction and excellent local KVK contact details.",
        "Very clear treatment steps. Thank you!",
    ]
    mock_comments_neg = [
        "Diagnosis seemed a bit off, my local expert thinks it is something else.",
        "Fungicide suggested is not available in my local market.",
        "The leaf had insect damage, but AI said it is blight.",
        "The picture was blurry, maybe that's why it failed.",
    ]

    base_date = datetime.now() - timedelta(days=90)

    for idx, row in sample_df.iterrows():
        temp = float(row['temperature'])
        hum = float(row['humidity'])
        rain = float(row['rainfall'])
        disease = str(row['disease'])

        # Randomize crop and owner
        crop = random.choice(crops)
        owner = random.choice(users)
        
        # Prediction date distributed over last 90 days
        pred_date = base_date + timedelta(
            days=random.randint(0, 90),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )
        
        # Confidence score
        conf = random.uniform(0.78, 0.98) if disease != "Healthy" else random.uniform(0.92, 0.99)

        # Create prediction
        pred = Prediction(
            owner_id=owner.id,
            crop_type=crop,
            disease_predicted=disease,
            confidence_score=conf,
            prediction_date=pred_date,
            temperature=temp,
            humidity=hum,
            rainfall=rain
        )
        db.add(pred)
        db.flush() # get pred.id

        # Get recommendations
        rec_details = mock_recs.get(disease, mock_recs["Healthy"])
        rec = Recommendation(
            prediction_id=pred.id,
            cause=rec_details["cause"],
            symptoms=rec_details["symptoms"],
            treatment=rec_details["treatment"],
            prevention=rec_details["prevention"],
            farmer_advice=rec_details["farmer_advice"],
            generated_at=pred_date + timedelta(seconds=random.randint(2, 5))
        )
        db.add(rec)

        # Decide whether to create feedback (for 60% of predictions)
        if random.random() < 0.6:
            # 88% chance correct, rating 4-5
            is_correct = random.random() < 0.88
            if is_correct:
                rating = random.choice([4, 5])
                comment = random.choice(mock_comments_pos)
            else:
                rating = random.choice([1, 2, 3])
                comment = random.choice(mock_comments_neg)
            
            fb = Feedback(
                owner_id=owner.id,
                prediction_id=pred.id,
                is_correct=is_correct,
                rating=rating,
                comment=comment,
                timestamp=pred_date + timedelta(hours=random.randint(1, 24))
            )
            db.add(fb)

    db.commit()
    print("Database seeding completed successfully!")

