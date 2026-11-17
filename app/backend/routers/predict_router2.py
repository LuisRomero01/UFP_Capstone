from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.schemas.predict_schema import PredictResponse, PredictRequest
from backend.dependencies import get_db
# from backend.services.predict_service import get_ids, get_fighter_stats, predict_fight
from backend.models.predict_model import FighterDetails
from backend.services.predict_service2 import predict_fight


router = APIRouter()

@router.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest, db: Session = Depends(get_db)):
    prob_a = predict_fight(req.fighter_a, req.fighter_b, )
    win = req.fighter_a if prob_a >= 0.5 else req.fighter_b


    return PredictResponse(winner= win, fighter_a_prob=prob_a, fighter_b_prob=(1-prob_a))


    