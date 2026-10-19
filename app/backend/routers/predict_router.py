from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.schemas.predict_schema import PredictResponse, PredictRequest
from backend.dependencies import get_db
from backend.services import get_fighter_stats


router = APIRouter()

@router.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest, db: Session = Depends(get_db)):

    fighter_a = get_fighter_stats(db, req.fighter_a)

    return PredictResponse(winner=req.fighter_a, fighter_a_prob=0.7, fighter_b_prob=0.3)
    