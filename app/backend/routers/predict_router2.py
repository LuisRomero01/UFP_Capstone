from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.schemas.predict_schema import PredictResponse, PredictRequest, PredictCustomRequest
from backend.dependencies import get_db
# from backend.services.predict_service import get_ids, get_fighter_stats, predict_fight
from backend.models.predict_model import FighterDetails
from backend.services.predict_service2 import predict_fight, get_ids, get_method, get_tottstr, get_fighter_stats
from backend.services.predict_service2 import fighter_vals, custom_fighter_vals, predict_custom_fight, get_slpm_dicts, get_share_dicts, CUSTOM_NAME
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


@router.post("/predict_custom", response_model=PredictResponse)
def predict_custom(req: PredictCustomRequest, db: Session = Depends(get_db)):
    # Custom fighter is always fighter A, the real opponent is fighter B
    custom = custom_fighter_vals(req)

    opponent_ids = get_ids(db, req.fighter_b)
    if len(opponent_ids) == 0:
        raise HTTPException(status_code=404, detail=f"Fighter not found: {req.fighter_b}")
    opponent = fighter_vals(get_fighter_stats(db, opponent_ids[0][0]))

    prob_a = predict_custom_fight(req)
    custom_wins = prob_a >= 0.5
    win = CUSTOM_NAME if custom_wins else req.fighter_b

    meth = get_method(custom, opponent)
    tottstr_preds = get_tottstr(custom, opponent, a_wins=int(custom_wins))
    a_tottstr, b_tottstr = (float(v) for v in tottstr_preds[0])

    if custom_wins:
        win_tottstr = a_tottstr
        win_slpm = get_slpm_dicts(custom, opponent)
        share = get_share_dicts(custom, opponent, win_slpm, meth)
    else:
        win_tottstr = b_tottstr
        win_slpm = get_slpm_dicts(opponent, custom)
        share = get_share_dicts(opponent, custom, win_slpm, meth)

    return PredictResponse(winner=win, fighter_a_prob=prob_a, fighter_b_prob=(1-prob_a), method=meth, winner_tottstr=win_tottstr, fighter_a_tottstr=a_tottstr, fighter_b_tottstr=b_tottstr, winner_slpm=win_slpm, share=share)
