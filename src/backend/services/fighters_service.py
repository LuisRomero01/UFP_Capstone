from sqlalchemy.orm import Session 
from backend.models.fighters_model import Fighters

# Returns all fighters
def get_all_fighters(db: Session):
    return db.query(Fighters).all()