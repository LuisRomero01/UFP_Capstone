import pickle
import numpy as np
import pandas as pd
from datetime import date
from sqlalchemy import String
from sqlalchemy.orm import Session
from functools import lru_cache
from pathlib import Path
from backend.models.predict_model import FighterDetails
import io
import matplotlib
matplotlib.use("Agg")  # Required: Use non-GUI backend for servers
import matplotlib.pyplot as plt
from fastapi import Response
from decimal import Decimal



PATH_TO_ROOT = Path(__file__).resolve().parents[3]
WINNER_MODEL_PATH = PATH_TO_ROOT / "ML_Process" / "rf_Winner_model.pkl"
METHOD_MODEL_PATH = PATH_TO_ROOT / "ML_Process" / "rf_Method_model.pkl"
SLPM_MODEL_PATH = PATH_TO_ROOT / "ML_Process" / "rf_SLPM_model.pkl"
SHARE_MODEL_PATH = PATH_TO_ROOT / "ML_Process" / "rf_Share_model.pkl"

#Load the model into mem
@lru_cache 
def get_winner_model():
    with open(WINNER_MODEL_PATH, "rb") as f:
        return pickle.load(f)


@lru_cache
def get_method_model():
    with open(METHOD_MODEL_PATH, "rb") as f:
        return pickle.load(f)

@lru_cache
def get_slpm_model():
     with open(SLPM_MODEL_PATH, "rb") as f:
          return pickle.load(f)

@lru_cache
def get_share_model():
     with open(SHARE_MODEL_PATH, "rb") as f:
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
    values = {col.name: getattr(row, col.name) for col in FighterDetails.__table__.columns} # Turns the cols and their vals into a dict

    cleaned_values = {}
    for k, v in values.items():
        if v is None:
            cleaned_values[k] = np.nan
        elif isinstance(v, Decimal):
            cleaned_values[k] = float(v)  # Coerce database Decimals into native floats
        else:
            cleaned_values[k] = v

    return cleaned_values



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

    if fighter_a['pre_wins'] == 0 and fighter_b['pre_wins'] == 0:
        feats['diff_pre_ko_win_pct'] = 0
        feats['diff_pre_sub_win_pct'] = 0
        feats['diff_pre_dec_win_pct'] = 0
    elif fighter_a['pre_wins'] == 0:
        feats['diff_pre_ko_win_pct'] =(fighter_b['pre_ko_wins'] / fighter_b['pre_wins'])
        feats['diff_pre_sub_win_pct'] = (fighter_b['pre_sub_wins'] / fighter_b['pre_wins'])
        feats['diff_pre_dec_win_pct'] =((fighter_b['pre_wins'] - (fighter_b['pre_sub_wins'] + fighter_b['pre_ko_wins'])) / fighter_b['pre_wins'])
    elif fighter_b['pre_wins'] == 0:
        feats['diff_pre_ko_win_pct'] = (fighter_a['pre_ko_wins'] / fighter_a['pre_wins'])
        feats['diff_pre_sub_win_pct'] = (fighter_a['pre_sub_wins'] / fighter_a['pre_wins'])
        feats['diff_pre_dec_win_pct'] =((fighter_a['pre_wins'] - (fighter_a['pre_sub_wins'] + fighter_a['pre_ko_wins'])) / fighter_a['pre_wins'])
    else:
        feats['diff_pre_ko_win_pct'] = (fighter_a['pre_ko_wins'] / fighter_a['pre_wins']) - (fighter_b['pre_ko_wins'] / fighter_b['pre_wins'])
        
        feats['diff_pre_sub_win_pct'] = (fighter_a['pre_sub_wins'] / fighter_a['pre_wins']) - (fighter_b['pre_sub_wins'] / fighter_b['pre_wins'])

        feats['diff_pre_dec_win_pct'] = ((fighter_a['pre_wins'] - (fighter_a['pre_sub_wins'] + fighter_a['pre_ko_wins'])) / fighter_a['pre_wins']) - ((fighter_b['pre_wins'] - (fighter_b['pre_sub_wins'] + fighter_b['pre_ko_wins'])) / fighter_b['pre_wins'])

    if fighter_a['pre_losses'] == 0 and fighter_b['pre_losses'] == 0:
        feats['diff_pre_ko_loss_pct'] = 0
        feats['diff_pre_sub_loss_pct'] = 0
        feats['diff_pre_dec_loss_pct'] = 0
    elif fighter_a['pre_losses'] == 0:
        feats['diff_pre_ko_loss_pct'] = (fighter_b['pre_ko_losses'] / fighter_b['pre_losses'])
        feats['diff_pre_sub_loss_pct'] =(fighter_b['pre_sub_losses'] / fighter_b['pre_losses'])
        feats['diff_pre_dec_loss_pct'] = ((fighter_b['pre_losses'] - (fighter_b['pre_sub_losses'] + fighter_b['pre_ko_losses'])) / fighter_b['pre_losses'])
    elif fighter_b['pre_losses'] == 0:
        feats['diff_pre_ko_loss_pct'] = (fighter_a['pre_ko_losses'] / fighter_a['pre_losses'])
        feats['diff_pre_sub_loss_pct'] =(fighter_a['pre_sub_losses'] / fighter_a['pre_losses'])
        feats['diff_pre_dec_loss_pct'] = ((fighter_a['pre_losses'] - (fighter_a['pre_sub_losses'] + fighter_a['pre_ko_losses'])) / fighter_a['pre_losses'])
    else:
        feats['diff_pre_ko_loss_pct'] = (fighter_a['pre_ko_losses'] / fighter_a['pre_losses']) - (fighter_b['pre_ko_losses'] / fighter_b['pre_losses'])
        
        feats['diff_pre_sub_loss_pct'] = (fighter_a['pre_sub_losses'] / fighter_a['pre_losses']) - (fighter_b['pre_sub_losses'] / fighter_b['pre_losses'])

        feats['diff_pre_dec_loss_pct'] = ((fighter_a['pre_losses'] - (fighter_a['pre_sub_losses'] + fighter_a['pre_ko_losses'])) / fighter_a['pre_losses']) - ((fighter_b['pre_losses'] - (fighter_b['pre_sub_losses'] + fighter_b['pre_ko_losses'])) / fighter_b['pre_losses'])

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

def slpm_build_features(a: dict, b: dict) -> pd.DataFrame:
    feats = {}
    model = get_slpm_model()
    weight_rank = {'Strawweight' : 0,'Flyweight': 1, 'Bantamweight': 2,'Featherweight' : 3,
                   'Lightweight': 4, 'Welterweight': 5, 'Middleweight': 6,  'Light Heavyweight': 7, 'Heavyweight': 8} 

    #'womens', 'a_pre_str_acc', 'a_pre_str_def', 'b_pre_sapm',
    #    'b_pre_str_def', 'a_pre_last3_slpm', 'a_pre_ctrl_pct', 'b_pre_ctrl_pct',
    #    'diff_reach_in', 'diff_pre_distance_share', 'weight_rank',
    #    'a_sig_str_diff', 'b_sig_str_diff', 'a_stance_Orthodox',
    #    'a_stance_Southpaw', 'a_stance_Switch', 'b_stance_Orthodox',
    #    'b_stance_Southpaw', 'b_stance_Switch', 'b_stance_Sideways',
    #    'a_is_debut', 'b_is_debut', 'a_sum_slpm_sapm', 'b_sum_slpm_sapm',
    #    'a_str_ratio', 'b_str_ratio', 'a_str_eff', 'b_str_eff', 'a_td_press',
    #    'b_td_press', 'a_td_differential', 'b_td_differential', 'a_td_eff',
    #    'b_td_eff', 'a_str_td_ratio', 'b_str_td_ratio', 'a_finisher_index',
    #    'b_finisher_index', 'a_ctrl_efficeincy', 'b_ctrl_efficeincy',
    #    'a_offensive_leverage', 'b_offensive_leverage', 'a_str_out_rate',
    #    'b_str_out_rate', 'diff_sum_slpm_sapm', 'diff_str_ratio',
    #    'diff_str_eff', 'diff_td_press', 'diff_td_differential', 'diff_td_eff',
    #    'diff_str_td_ratio', 'diff_finisher_index', 'diff_offensive_leverage',
    #    'diff_str_out_rate', 'diff_ctrl_efficiency', 'diff_grappling_edge',
    #    'diff_submission_trap', 'diff_finishing_edge'],
    

    feats['diff_finishing_edge'] = (np.log(float(a['pre_kd_avg'] + a['pre_sub_avg'] + 1)) * (float(b['pre_slpm'] + b['pre_sapm']))) - (np.log(float(b['pre_sub_avg'] + 1) * (float(a['pre_slpm'] + a['pre_sapm']))))
    feats['diff_submission_trap'] = (a['pre_ctrl_pct'] * b['pre_sub_avg']) - (b['pre_ctrl_pct'] * a['pre_sub_avg'])
    feats['diff_grappling_edge'] = (a['pre_td_avg'] * a['pre_td_acc'] * (1 - b['pre_td_def'])) - (b['pre_td_avg'] * b['pre_td_acc'] * (1 - a['pre_td_def']))
    feats['diff_str_td_ratio'] = a['pre_td_avg'] / (a['pre_slpm'] + 0.01)
    feats['b_str_out_rate'] = b['pre_slpm'] * (1 - a['pre_str_def'])
    feats['a_str_out_rate'] = a['pre_slpm'] * (1 - b['pre_str_def'])
    feats['b_offensive_leverage'] = b['pre_ctrl_pct'] * (np.log(b['pre_kd_avg'] + 1))
    feats['a_offensive_leverage'] = a['pre_ctrl_pct'] * (np.log(a['pre_kd_avg'] + 1))
    feats['b_ctrl_efficeincy'] = (b['pre_kd_avg'] + b['pre_sub_avg']) / (b['pre_ctrl_pct'] + 0.01)
    feats["a_ctrl_efficeincy"] = (a['pre_kd_avg'] + a['pre_sub_avg']) / (a['pre_ctrl_pct'] + 0.01)
    feats['b_finisher_index'] = (b['pre_kd_avg'] + b['pre_sub_avg'])
    feats['a_finisher_index'] = (a['pre_kd_avg'] + a['pre_sub_avg'])
    feats['b_str_td_ratio'] = a['pre_td_avg'] / (a['pre_slpm'] + 0.01)
    feats['a_str_td_ratio'] = b['pre_td_avg'] / (b['pre_slpm'] + 0.01)
    feats['womens'] = a['womens'] & b['womens']
    feats['a_pre_str_acc'] = a['pre_str_acc']
    feats['a_pre_str_def'] = a['pre_str_def']
    feats['b_pre_sapm'] = b['pre_sapm']
    feats['b_pre_str_def'] = b['pre_str_def']
    feats['a_pre_last3_slpm'] = a['pre_last3_slpm']
    feats['a_pre_ctrl_pct'] = a['pre_ctrl_pct']
    feats['b_pre_ctrl_pct'] = b['pre_ctrl_pct']
    feats['diff_reach_in'] = a['reach'] - b['reach']
    feats['diff_pre_distance_share'] = a['pre_distance_share'] - b['pre_distance_share']

    # feats['weight_rank'] = 

    feats['a_sig_str_diff'] = a['pre_slpm'] - a['pre_sapm']
    feats['b_sig_str_diff'] = b['pre_slpm'] - b['pre_sapm']

    feats['a_stance_Orthodox'] = 1 if a['stance'] == 'Orthodox' else 0
    feats['a_stance_Southpaw'] = 1 if a['stance'] == 'Southpaw' else 0
    feats['a_stance_Switch'] = 1 if a['stance'] == 'Switch' else 0
    feats['b_stance_Orthodox'] = 1 if b['stance'] == 'Ortodox' else 0
    feats['b_stance_Southpaw'] = 1 if b['stance'] == 'Southpaw' else 0
    feats['b_stance_Switch'] = 1 if b['stance'] == 'Switch' else 0
    feats['b_stance_Sideways'] = 1 if b['stance'] == 'Sideways' else 0


    feats['a_is_debut'] = 1 if ((a['pre_wins'] == 0) & (a['pre_losses'] == 0)) else 0
    feats['b_is_debut'] = 1 if ((b['pre_wins'] == 0) & (b['pre_losses'] == 0)) else 0

    feats['a_sum_slpm_sapm'] = a['pre_slpm'] + a['pre_sapm']
    feats['b_sum_slpm_sapm'] = b['pre_slpm'] + b['pre_sapm']
    feats['a_str_ratio'] = a['pre_slpm'] / (a['pre_sapm'] + 0.01)
    feats['b_str_ratio'] = b['pre_slpm'] / (b['pre_sapm'] + 0.01)
    feats['a_str_eff'] = ( a['pre_slpm'] * a['pre_str_acc'] ) - (a['pre_sapm'] * (1 - a['pre_str_def']))
    feats['b_str_eff'] = ( b['pre_slpm'] * b['pre_str_acc'] ) - (b['pre_sapm'] * (1 - b['pre_str_def']))
    feats['a_td_press'] = a['pre_td_avg'] * a['pre_td_acc']
    feats['b_td_press'] = b['pre_td_avg'] * b['pre_td_acc']
    feats['a_td_differential'] = a['pre_td_avg'] - a['pre_td_acc']
    feats['b_td_differential'] = b['pre_td_avg'] - b['pre_td_acc']
    feats['a_td_eff'] = a['pre_td_acc'] / (1 - a['pre_td_def'] + 0.01)
    feats['b_td_eff'] = b['pre_td_acc'] / (1 - b['pre_td_def'] + 0.01)
    feats['a_str_td_ratio'] = a['pre_td_avg'] / (a['pre_slpm'] + 0.01)

    feats['diff_ctrl_efficiency'] = feats['a_ctrl_efficeincy'] - feats['b_ctrl_efficeincy']
    feats['diff_td_eff'] = feats['a_td_eff'] - feats['b_td_eff']
    feats['diff_td_differential'] = feats['a_td_differential'] - feats['b_td_differential']
    feats['diff_td_press'] = feats['a_td_press'] - feats['b_td_press']
    feats['diff_str_eff'] = feats['a_str_eff'] - feats['b_str_eff']
    feats['diff_str_ratio'] = feats['a_str_ratio'] - feats['b_str_ratio']
    feats['diff_sum_slpm_sapm'] = feats['a_sum_slpm_sapm'] - feats['b_sum_slpm_sapm']
    feats['diff_finisher_index'] = feats['a_finisher_index'] - feats['b_finisher_index']
    feats['diff_offensive_leverage'] = feats['a_offensive_leverage'] - feats['b_offensive_leverage']
    feats['diff_str_out_rate'] = feats['a_str_out_rate'] = feats['b_str_out_rate']



    X = pd.DataFrame([feats])[model.feature_names_in_].astype(float)
    return X.fillna(0)



def get_slpm(fighter_a, fighter_b) -> float:
     
      model = get_slpm_model()

      a = fighter_vals(fighter_a)
      b = fighter_vals(fighter_b)

      feats = slpm_build_features(a, b)

      slpm = model.predict(feats)

      return slpm[0]


def get_slpm_plot(winner_slpm, loser_slpm): 
    fig, ax = plt.subplot()
    ax.hist(winner_slpm, bins=5, label='Winner SLPM', color='red')
    ax.hist(loser_slpm, bins=5, label='Loser SLPM', color='blue')

    ax.set_title("SLPM")
    ax.set_xlabel("FighterA SLPM vs FighterB SLPM")
    ax.set_ylabel("Strikes Landed per Minute")
    ax.legend()

    plt.tight_layout

    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)  # Free memory immediately
    buf.seek(0)

    return Response(content=buf.getvalue(), media_type="image/png")


    


def share_build_features(win: dict, loss: dict, slpm, meth) -> pd.DataFrame:
    feats = {}
    model = get_share_model()
    weight_rank = {'Strawweight' : 0,'Flyweight': 1, 'Bantamweight': 2,'Featherweight' : 3,
                    'Lightweight': 4, 'Welterweight': 5, 'Middleweight': 6,  'Light Heavyweight': 7, 'Heavyweight': 8} 
    
    feats['slpm'] = slpm
    
    feats['womens'] = win['womens'] & loss['womens']
    feats['ko_win'] = 0
    feats['sub_win'] = 0
    feats['dec_win'] = 0
    if meth == 'Decision':
        feats['dec_win'] = 1
    elif meth == 'KO/TKO':
        feats['ko_win'] = 1
    else:
        feats['sub_win'] = 1
    feats['pre_slpm'] = win['pre_slpm']
    feats['pre_head_share'] = win['pre_head_share']
    feats['pre_leg_share'] = win['pre_leg_share']
    feats['pre_body_share'] = win['pre_body_share']
    feats['pre_kd_avg'] = win['pre_kd_avg']
    feats['pre_td_avg'] = win['pre_td_avg']
    feats['pre_str_acc'] = win['pre_str_acc']
    
    feats['stance_orthodox'] = 1 if win['stance'] == 'Ortodox' else 0
    feats['stance_southpaw'] = 1 if win['stance'] == 'Southpaw' else 0
    feats['stance_switch'] = 1 if win['stance'] == 'Switch' else 0
    feats['stance_other'] = 1 if win['stance'] == 'Switch' else 0
    
    feats['diff_height_in'] = win['height'] - loss['height']
    today = date.today()
    feats['diff_age'] = ((today - win['dob'] ).days - (today - win['dob'] ).days) / 365
    feats['diff_reach_in'] = win['reach'] - loss['reach']
    
    feats['diff_pre_slpm'] = win['pre_slpm'] - loss['pre_slpm']
    feats['diff_pre_ctrl_pct'] = win['pre_ctrl_pct'] - loss['pre_ctrl_pct']
    feats['diff_pre_str_def'] = win['pre_str_def'] - loss['pre_str_def']

    feature_names = [
    'womens', 'pre_slpm', 'pre_str_acc', 'pre_td_avg',
    'pre_kd_avg', 'pre_head_share', 'pre_body_share',
    'pre_leg_share', 'diff_height_in', 'diff_reach_in',
    'diff_age', 'diff_pre_slpm', 'diff_pre_str_def',
    'diff_pre_ctrl_pct', 
    # 'weight_rank', 
    'stance_orthodox',
    'stance_southpaw', 'stance_switch', 'stance_other',
    'ko_win', 'sub_win', 'dec_win', 'slpm'
]

    X = pd.DataFrame([feats])[feature_names].astype(float)

    return X.fillna(0)
        
    
    

    
    

def get_share(win_fighter, loss_fighter, slpm, meth) -> list[float]:
    
    model = get_share_model()

    winF = fighter_vals(win_fighter)
    lossF = fighter_vals(loss_fighter)

    feats = share_build_features(winF, lossF, slpm, meth)

    share = model.predict(feats)

    return share[0]