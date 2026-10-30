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
WINNER_MODEL_PATH = PATH_TO_ROOT / "ML_Process" / "rf_Winner_model.pkl"
METHOD_MODEL_PATH = PATH_TO_ROOT / "ML_Process" / "rf_Method_model.pkl"

#Load the model into mem
@lru_cache 
def get_winner_model():
    with open(WINNER_MODEL_PATH, "rb") as f:
        return pickle.load(f)


@lru_cache
def get_method_model():
    with open(METHOD_MODEL_PATH, "rb") as f:
        return pickle.load(f)


def get_ids(db: Session, fighter_name: str):
    return (
            db.query(
               FighterDetails.id,
               FighterDetails.name
            )
            .filter(FighterDetails.name == fighter_name)
            .all()
        )



#Will return the fighters row, or None
def get_fighter_stats(db: Session, fighter_id: int):
    return db.get(FighterDetails, fighter_id)

#Turn fetched row into a dict
def fighter_vals(row) -> dict:
    values = {col.name: getattr(row, col.name) for col in FighterDetails.__table__.columns} #Turns the cols and their vals into a dict

    return {k: (np.nan if v is None else v) for k, v in values.items()} #Turns None vals into nans, Nones raise errors :(



#Build models inputs
#Need to build diff in age, hegiht, wieght, avg_sig str, avg_sig_str_pct
def winner_build_features(fighter_a: dict, fighter_b:dict) -> pd.DataFrame:
    model = get_winner_model()
    feats = {}

    feats['diff_height_in'] = fighter_a['height'] - fighter_b['height']
    feats['diff_reach_in'] = fighter_a['reach'] - fighter_b['reach']
    feats['diff_weight_lbs'] = fighter_a['weight'] - fighter_b['weight']

    today = date.today()
    feats['diff_age'] = ((today - fighter_a['dob'] ).days - (today - fighter_b['dob'] ).days) / 365
    
    feats['diff_pre_fights'] = fighter_a['pre_fights'] - fighter_b['pre_fights']
    feats['diff_pre_wins'] = fighter_a['pre_wins'] - fighter_b['pre_wins']
    feats['diff_pre_losses'] = fighter_a['pre_losses'] - fighter_b['pre_losses']
    feats['diff_pre_ko_wins'] = fighter_a['pre_ko_wins'] - fighter_b['pre_ko_wins']
    feats['diff_pre_sub_wins'] = fighter_a['pre_sub_wins'] - fighter_b['pre_sub_wins']
    feats['diff_pre_dec_wins'] = fighter_a['pre_dec_wins'] - fighter_b['pre_dec_wins']
    feats['diff_pre_ko_losses'] = fighter_a['pre_ko_losses'] - fighter_b['pre_ko_losses']
    feats['diff_pre_sub_losses'] = fighter_a['pre_sub_losses'] - fighter_b['pre_sub_losses']
    feats['diff_pre_title_fights'] = fighter_a['pre_title_fights'] - fighter_b['pre_title_fights']
    feats['diff_pre_win_pct'] = fighter_a['pre_win_pct'] - fighter_b['pre_win_pct']
    feats['diff_pre_streak'] = fighter_a['pre_streak'] - fighter_b['pre_streak']
    feats['diff_pre_slpm'] = fighter_a['pre_slpm'] - fighter_b['pre_slpm']
    feats['diff_pre_sapm'] = fighter_a['pre_sapm'] - fighter_b['pre_sapm']
    feats['diff_pre_str_acc'] = fighter_a['pre_str_acc'] - fighter_b['pre_str_acc']
    feats['diff_pre_str_def'] = fighter_a['pre_str_def'] - fighter_b['pre_str_def']
    feats['diff_pre_td_avg'] = fighter_a['pre_td_avg'] - fighter_b['pre_td_avg']
    feats['diff_pre_sub_avg'] = fighter_a['pre_sub_avg'] - fighter_b['pre_sub_avg']
    feats['diff_pre_kd_avg'] = fighter_a['pre_kd_avg'] - fighter_b['pre_kd_avg']
    feats['diff_pre_ctrl_pct'] = fighter_a['pre_ctrl_pct'] - fighter_b['pre_ctrl_pct']
    feats['diff_pre_head_share'] = fighter_a['pre_head_share'] - fighter_b['pre_head_share']
    feats['diff_pre_body_share'] = fighter_a['pre_body_share'] - fighter_b['pre_body_share']
    feats['diff_pre_leg_share']  = fighter_a['pre_leg_share'] - fighter_b['pre_leg_share']
    feats['diff_pre_distance_share']  = fighter_a['pre_distance_share'] - fighter_b['pre_distance_share']
    feats['diff_pre_clinch_share']  = fighter_a['pre_clinch_share'] - fighter_b['pre_clinch_share']
    feats['diff_pre_ground_share']  = fighter_a['pre_ground_share'] - fighter_b['pre_ground_share']
    feats['diff_pre_avg_fight_min'] = fighter_a['pre_avg_fight_min'] - fighter_b['pre_avg_fight_min']
    feats['diff_Ape_index'] = (fighter_a['reach'] / fighter_a['height']) - (fighter_b['reach'] / fighter_b['height'])


    X = pd.DataFrame([feats])[model.feature_names_in_].astype(float)

    # Missing stats are treated as no difference
    return X.fillna(0)


def method_build_features(fighter_a: dict, fighter_b:dict) -> pd.DataFrame:
    model = get_method_model()
    feats = {}

    # Build feats for method model

    # feats['womens'] = fighter_a['womens'] & fighter_b['womens']
    feats['a_pre_fights'] = fighter_a['pre_fights']
    feats['a_pre_ko_wins'] = fighter_a['pre_ko_wins']
    feats['a_pre_sub_wins'] = fighter_a['pre_sub_wins']
    feats['a_pre_dec_wins'] = fighter_a['pre_dec_wins']
    feats['a_pre_ko_losses'] = fighter_a['pre_ko_losses']
    feats['a_pre_sub_losses'] = fighter_a['pre_sub_losses']
    feats['a_pre_title_fights'] = fighter_a['pre_sub_losses']
    feats['a_pre_win_pct'] = fighter_a['pre_win_pct']
    feats['a_pre_slpm'] = fighter_a['pre_slpm']
    feats['a_pre_sapm'] = fighter_a['pre_sapm']
    feats['a_pre_str_acc'] = fighter_a['pre_str_acc']
    feats['a_pre_str_def'] = fighter_a['pre_str_def']
    feats['a_pre_td_avg'] = fighter_a['pre_td_avg']
    feats['a_pre_td_acc'] = fighter_a['pre_td_acc']
    feats['a_pre_td_def'] = fighter_a['pre_td_def']
    feats['a_pre_sub_avg'] = fighter_a['pre_sub_avg']
    feats['a_pre_kd_avg'] = fighter_a['pre_kd_avg']
    feats['a_pre_ctrl_pct'] = fighter_a['pre_ctrl_pct']
    feats['a_pre_head_share'] = fighter_a['pre_head_share']
    feats['a_pre_body_share'] = fighter_a['pre_body_share']
    feats['a_pre_leg_share'] = fighter_a['pre_leg_share']
    feats['a_pre_distance_share'] = fighter_a['pre_distance_share']
    feats['a_pre_clinch_share'] = fighter_a['pre_clinch_share']
    feats['a_pre_ground_share'] = fighter_a['pre_ground_share']
    feats['a_pre_avg_fight_min'] = fighter_a['pre_avg_fight_min']
    feats['a_pre_avg_rounds'] = fighter_a['pre_avg_rounds']

    feats['b_pre_fights'] = fighter_b['pre_fights']
    feats['b_pre_ko_wins'] = fighter_b['pre_ko_wins']
    feats['b_pre_sub_wins'] = fighter_b['pre_sub_wins']
    feats['b_pre_dec_wins'] = fighter_b['pre_dec_wins']
    feats['b_pre_ko_losses'] = fighter_b['pre_ko_losses']
    feats['b_pre_sub_losses'] = fighter_b['pre_sub_losses']
    feats['b_pre_title_fights'] = fighter_b['pre_sub_losses']
    feats['b_pre_win_pct'] = fighter_b['pre_win_pct']
    feats['b_pre_slpm'] = fighter_b['pre_slpm']
    feats['b_pre_sapm'] = fighter_b['pre_sapm']
    feats['b_pre_str_acc'] = fighter_b['pre_str_acc']
    feats['b_pre_str_def'] = fighter_b['pre_str_def']
    feats['b_pre_td_avg'] = fighter_b['pre_td_avg']
    feats['b_pre_td_acc'] = fighter_b['pre_td_acc']
    feats['b_pre_td_def'] = fighter_b['pre_td_def']
    feats['b_pre_sub_avg'] = fighter_b['pre_sub_avg']
    feats['b_pre_kd_avg'] = fighter_b['pre_kd_avg']
    feats['b_pre_ctrl_pct'] = fighter_b['pre_ctrl_pct']
    feats['b_pre_head_share'] = fighter_b['pre_head_share']
    feats['b_pre_body_share'] = fighter_b['pre_body_share']
    feats['b_pre_leg_share'] = fighter_b['pre_leg_share']
    feats['b_pre_distance_share'] = fighter_b['pre_distance_share']
    feats['b_pre_clinch_share'] = fighter_b['pre_clinch_share']
    feats['b_pre_ground_share'] = fighter_b['pre_ground_share']
    feats['b_pre_avg_fight_min'] = fighter_b['pre_avg_fight_min']
    feats['b_pre_avg_rounds'] = fighter_b['pre_avg_rounds']

    if ((fighter_a['pre_wins'] == 0) & (fighter_a['pre_losses'] == 0)) & ((fighter_b['pre_wins'] == 0) & (fighter_b['pre_losses'] == 0)):
        feats['ab_debut_fight'] = 1
    else: 
        feats['ab_debut_fight'] = 0


    if fighter_a['stance'] == 'Orthodox':
        feats['a_stance_Orthodox'] = 1
        feats['a_stance_Switch'] = 0
        feats['a_stance_Southpaw'] = 0
        feats['a_stance_Open Stance'] = 0
    elif fighter_a['stance'] == 'Switch':
        feats['a_stance_Orthodox'] = 0
        feats['a_stance_Switch'] = 1
        feats['a_stance_Southpaw'] = 0
        feats['a_stance_Open Stance'] = 0
    elif fighter_a['stance'] == 'Southpaw':
        feats['a_stance_Orthodox'] = 0
        feats['a_stance_Switch'] = 0
        feats['a_stance_Southpaw'] = 1
        feats['a_stance_Open Stance'] = 0
    else:
        feats['a_stance_Orthodox'] = 0
        feats['a_stance_Switch'] = 0
        feats['a_stance_Southpaw'] = 0
        feats['a_stance_Open Stance'] = 1

    if fighter_b['stance'] == 'Orthodox':
            feats['b_stance_Orthodox'] = 1
            feats['b_stance_Switch'] = 0
            feats['b_stance_Southpaw'] = 0
            feats['b_stance_Open Stance'] = 0
    elif fighter_b['stance'] == 'Switch':
            feats['b_stance_Orthodox'] = 0
            feats['b_stance_Switch'] = 1
            feats['b_stance_Southpaw'] = 0
            feats['b_stance_Open Stance'] = 0
    elif fighter_b['stance'] == 'Southpaw':
            feats['b_stance_Orthodox'] = 0
            feats['b_stance_Switch'] = 0
            feats['b_stance_Southpaw'] = 1
            feats['b_stance_Open Stance'] = 0
    else:
            feats['b_stance_Orthodox'] = 0
            feats['b_stance_Switch'] = 0
            feats['b_stance_Southpaw'] = 0
            feats['b_stance_Open Stance'] = 1
    
    X = pd.DataFrame([feats])[model.feature_names_in_].astype(float)
    return X.fillna(0)



def predict_fight(fighter_a, fighter_b) -> float:
    model = get_winner_model()
    a = fighter_vals(fighter_a)
    b = fighter_vals(fighter_b)

    prob_a = model.predict_proba(winner_build_features(a,b))[0,1]
    prob_a_swapped = model.predict_proba(winner_build_features(b,a))[0,1]

    return float((prob_a + (1 - prob_a_swapped)) / 2)


def get_method(fighter_a, fighter_b) -> str:
    model = get_method_model()

    a = fighter_vals(fighter_a)
    b = fighter_vals(fighter_b)

    feats = method_build_features(a, b)

    predicted_meth = model.predict(feats)

    meth = 'None'

    if predicted_meth == 0:
         meth = 'Decision'
    elif predicted_meth == 1:
         meth = 'KO/TKO'
    else:
         meth = 'Submission'

    return meth

