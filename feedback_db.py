from database import get_db, create_feedback, Feedback
from sqlalchemy.orm import Session

def save_feedback(db: Session, owner_id: int, prediction_id: int = None, is_correct: bool = None, rating: int = None, comment: str = None):
    return create_feedback(db, owner_id, prediction_id, is_correct, rating, comment)

def get_all_feedback(db: Session):
    return db.query(Feedback).all()

# Add more feedback-specific analytics functions here later if needed
