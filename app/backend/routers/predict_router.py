from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.schemas.predict_schema import PredictResponse, PredictRequest
from backend.dependencies import get_db
from backend.services.predict_service import get_ids, get_fighter_stats, predict_fight, get_method, get_slpm, get_share
from backend.models.predict_model import FighterDetails


router = APIRouter()

@router.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest, db: Session = Depends(get_db)):
    fighter_a_id = get_ids(db, req.fighter_a)[0][0]
    fighter_b_id = get_ids(db, req.fighter_b)[0][0]

    fighterA = get_fighter_stats(db, fighter_a_id)
    fighterB = get_fighter_stats(db, fighter_b_id)


    prob_a = predict_fight(fighterA, fighterB)
    winner_id = fighter_a_id if prob_a >= 0.5 else fighter_b_id

    win = db.get(FighterDetails, winner_id)

    meth = get_method(fighterA, fighterB)
    # fighter_a_slpm = get_slpm(fighterA, fighterB)
    # fighter_b_slpm = get_slpm(fighterB, fighterA)
    a_slpm = get_slpm(fighterA, fighterB)
    b_slpm = get_slpm(fighterB, fighterA)
    
    if winner_id == fighter_a_id:
        win_slpm = a_slpm
        share = get_share(fighterA, fighterB, win_slpm, meth)
    else:
        win_slpm = b_slpm
        share = get_share(fighterB, fighterA, win_slpm, meth)
    

    return PredictResponse(winner=win.name, fighter_a_prob=prob_a, fighter_b_prob=(1-prob_a), method=meth, winner_slpm=win_slpm, fighter_a_slpm = a_slpm, fighter_b_slpm=b_slpm, share = share)





    