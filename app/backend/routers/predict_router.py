from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.schemas.predict_schema import PredictResponse, PredictRequest
from backend.dependencies import get_db
from backend.services.predict_service import get_fighter_stats, predict_fight
from backend.models.predict_model import FighterDetails


router = APIRouter()

@router.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest, db: Session = Depends(get_db)):
    fighter_a_id = get_ids(db, req.fighter_a)
    fighter_b_id = get_ids(db, req.fighter_b)

    fighterA = get_fighter_stats(db, fighter_a_id)
    fighterB = get_fighter_stats(db, fighter_b_id)


    prob_a = predict_fight(fighterA, fighterB)
    winner_id = req.fighter_a_id if prob_a >= 0.5 else req.fighter_b_id

    win = db.get(FighterDetails, winner_id)


    return PredictResponse(winner=f"{win.first} {win.last}", fighter_a_prob=prob_a, fighter_b_prob=(1-prob_a))


    