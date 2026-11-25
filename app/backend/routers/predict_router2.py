from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.schemas.predict_schema import PredictResponse, PredictRequest
from backend.dependencies import get_db
# from backend.services.predict_service import get_ids, get_fighter_stats, predict_fight
from backend.models.predict_model import FighterDetails
from backend.services.predict_service2 import predict_fight, get_ids, get_method, get_tottstr, get_fighter_stats
from backend.services.predict_service import get_share, get_slpm

router = APIRouter()

@router.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest, db: Session = Depends(get_db)):
    prob_a = predict_fight(req.fighter_a, req.fighter_b, )
    win = req.fighter_a if prob_a >= 0.5 else req.fighter_b



    fighter_a_id = get_ids(db, req.fighter_a)[0][0]
    fighter_b_id = get_ids(db, req.fighter_b)[0][0]
    
    fighterA = get_fighter_stats(db, fighter_a_id)
    fighterB = get_fighter_stats(db, fighter_b_id)
    
    
    
    
    meth = get_method(fighterA, fighterB)
    tottstr_preds = get_tottstr(fighterA, fighterB, a_wins=int(prob_a >= 0.5))
    a_tottstr, b_tottstr = (float(v) for v in tottstr_preds[0])

    win_tottstr = a_tottstr if win == req.fighter_a else b_tottstr
    a_slpm = get_slpm(fighterA, fighterB)
    b_slpm = get_slpm(fighterB, fighterA)


    if win == req.fighter_a:
        win_slpm = a_slpm
        share = get_share(fighterA, fighterB, get_slpm(fighterA, fighterB), meth)
    else:
        win_slpm = b_slpm
        share = get_share(fighterB, fighterA, get_slpm(fighterB, fighterA), meth)

    return PredictResponse(winner= win, fighter_a_prob=prob_a, fighter_b_prob=(1-prob_a), method=meth, winner_tottstr=win_tottstr, fighter_a_tottstr=a_tottstr, fighter_b_tottstr=b_tottstr,winner_slpm=win_slpm ,share=share)


    