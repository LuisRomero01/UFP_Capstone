import pickle
import numpy as np
import pandas as pd
from datetime import date
from sqlalchemy import String
from sqlalchemy.orm import Session
from functools import lru_cache
from pathlib import Path
from backend.models.predict_model import FighterDetails


PATH_TO_ROOT = Path(__file__).resolve().parents[3]
MODEL_PATH = PATH_TO_ROOT / "ML_Process" / "rf_Winner_model.pkl"

#Load the model into mem
@lru_cache 
def get_model():
    with open(MODEL_PATH, "rb") as f:
        return pickle.load(f)

def get_ids(db: Session, fighter_name: str):
    return (
            db.query(
               FighterDetails.id,
               FighterDetails.name
            )
            .where(FighterDetails.name == fighter_name)
        )



#Will return the fighters row, or None
def get_fighter_stats(db: Session, fighter_id: int):
    return db.get(FighterSnapshots, fighter_id)

#Turn fetched row into a dict
def fighter_vals(row) -> dict:
    # values = {col.name: getattr(row, col.name) for col in FighterSnapshots.__table__.columns} #Turns the cols and their vals into a dict
    # today = date.today() #Used to calc curr age and number of days since last fight
    # values["age"] = (today - row.dob).days / 365.25 if row.dob else None
    # values["days_since_last"] = (today - row.last_fight_date).days if row.last_fight_date else None
    # values["Ape_index"] = row.reach_in / row.height_in if row.reach_in and row.height_in else None



    return {k: (np.nan if v is None else v) for k, v in values.items()} #Turns None vals into nans, Nones raise errors :(



#Build models inputs
#Need to build diff in age, hegiht, wieght, avg_sig str, avg_sig_str_pct
def build_features(fighter_a: dict, fighter_b:dict) -> pd.DataFrame:
    model = get_model()
    feats = {}

    for col in model.feature_names_in_:
        if col.startswith("diff_"):
            stat = col.removeprefix("diff_")
            feats[col] = fighter_a[stat] - fighter_b[stat]


    feats['title_bout'] = 0
    feats['scheduled_rounds'] = 3
    feats["womens"] = int(max(fighter_a["womens"], fighter_b["womens"]))

    X = pd.DataFrame([feats])[model.feature_names_in_].astype(float)

    # Missing stats are treated as no difference
    return X.fillna(0)



def predict_fight(fighter_a, fighter_b) -> float:
    model = get_model()
    a = fighter_vals(fighter_a)
    b = fighter_vals(fighter_b)

    prob_a = model.predict_proba(build_features(a,b))[0,1]
    prob_a_swapped = model.predict_proba(build_features(b,a))[0,1]

    return float((prob_a + (1 - prob_a_swapped)) / 2)

