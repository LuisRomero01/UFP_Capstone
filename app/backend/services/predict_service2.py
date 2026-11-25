import pickle
import numpy as np
import pandas as pd
from datetime import date
from sqlalchemy import String
from sqlalchemy.orm import Session
from functools import lru_cache
from backend.models.predict_model import FighterDetails
import tensorflow as tf
from datetime import datetime
from functools import lru_cache
from pathlib import Path
import joblib
import io
import matplotlib
matplotlib.use("Agg")  # Required: Use non-GUI backend for servers
import matplotlib.pyplot as plt
from fastapi import Response






PATH_TO_ROOT = Path(__file__).resolve().parents[3]
MODELS_DIR = PATH_TO_ROOT / "ML_Process" / "LSTM" / "Models"
MODEL_PATH = MODELS_DIR / "model2.keras"
SCALER_A_PATH = MODELS_DIR / "scalerA.pkl"
SCALER_B_PATH = MODELS_DIR / "scalerB.pkl"
FF_PATH = PATH_TO_ROOT / "Data" / "train_ff_set.csv"
MASTER_PATH = PATH_TO_ROOT / "Data" / "cleaned_master.csv"
LAST_FIGHT_COLS = ['end_time_sec', 'fight_duration_sec', 'end_round']

TOTTSTR_MODEL_PATH = PATH_TO_ROOT / "ML_Process" / "XGB_TottStr_model.pkl"
METHOD_MODEL_PATH = PATH_TO_ROOT / "ML_Process" / "rf_Method_model.pkl"



WINDOW_SIZE = 5
STAT_COLS = ['dur_min', 'has_stats', 'sapm', 'str_acc', 'str_def', 'td_per15', 'td_acc', 'td_def',
             'kd_per15', 'kd_against_per15', 'sub_att_per15', 'ctrl_pct', 'opp_ctrl_pct', 'head_share',
             'leg_share', 'distance_share', 'ground_share', 'pre_win_pct', 'days_gap', 'age', 'opp_fights',
             'opp_pre_win_pct', 'height_in', 'reach_in', 'weight_lbs', 'stance_orthodox', 'stance_southpaw',
             'stance_switch', 'stance_other']
NUM_FEATURES = len(STAT_COLS)


#load the model in 
@lru_cache
def get_model():
    return tf.keras.models.load_model(MODEL_PATH, compile=False)

#load the scalers in
@lru_cache
def get_scaler_a():
    return joblib.load(SCALER_A_PATH)

@lru_cache
def get_scaler_b():
    return joblib.load(SCALER_B_PATH)

#model for tott_str
@lru_cache
def get_tott_str_model():
     with open(TOTTSTR_MODEL_PATH, "rb") as f:
          return pickle.load(f)


@lru_cache
def get_method_model():
    with open(METHOD_MODEL_PATH, "rb") as f:
        return pickle.load(f)

#load the ff_df, can skip this if we include 
@lru_cache
def get_fight_history() -> pd.DataFrame:
    ff_df = pd.read_csv(FF_PATH)
    ff_df['date'] = pd.to_datetime(ff_df['date'])
    ff_df = ff_df[ff_df['date'] >= '2001-01-01']
    ff_df[STAT_COLS] = ff_df[STAT_COLS].fillna(0)
    return ff_df.sort_values('date').reset_index(drop=True)


#fight-level history (one row per fight) used for the tottstr last-fight features
@lru_cache
def get_master_history() -> pd.DataFrame:
    df = pd.read_csv(MASTER_PATH, usecols=['date', 'fighter_a', 'fighter_b', *LAST_FIGHT_COLS])
    df['date'] = pd.to_datetime(df['date'])
    return df.sort_values('date').reset_index(drop=True)


#returns the fighter's most recent fight row (as fighter_a or fighter_b), or None if no history
def get_last_fight(fighter_name: str):
    df = get_master_history()
    fights = df[(df['fighter_a'] == fighter_name) | (df['fighter_b'] == fighter_name)]
    if fights.empty:
        return None
    return fights.iloc[-1]


#averages end_time_sec, fight_duration_sec, end_round over the fighters that have a last fight
#only one has history -> use theirs, neither -> 0
def last_fight_feats(a_name: str, b_name: str) -> dict:
    rows = [r for r in (get_last_fight(a_name), get_last_fight(b_name)) if r is not None]
    if not rows:
        return {col: 0.0 for col in LAST_FIGHT_COLS}
    return {col: float(np.mean([r[col] for r in rows])) for col in LAST_FIGHT_COLS}


def has_history(fighter_name: str) -> bool:
    return bool((get_fight_history()['name'] == fighter_name).any())
   
def get_last_num_fights(fighter_name: str, fight_date: pd.Timestamp) -> np.ndarray:
    ff_df = get_fight_history()
    history = ff_df[
        (ff_df['name'] == fighter_name) & 
        (ff_df['date'] < fight_date)
    ].sort_values(by='date', ascending=False).drop_duplicates(subset=['date'], keep='first')

    recent_fights = history[STAT_COLS].head(WINDOW_SIZE).values
    if len(recent_fights) < WINDOW_SIZE:
        padding = np.zeros((WINDOW_SIZE - len(recent_fights), NUM_FEATURES))
        recent_fights = np.vstack([recent_fights, padding]) if len(recent_fights) > 0 else padding

    return np.flip(recent_fights, axis=0).copy()

def scale_features(seq_a: np.ndarray, seq_b: np.ndarray) -> list[np.ndarray]:
    scaler_a = get_scaler_a()
    scaler_b = get_scaler_b()

    a = scaler_a.transform(seq_a).reshape(1, WINDOW_SIZE, NUM_FEATURES)
    b = scaler_b.transform(seq_b).reshape(1, WINDOW_SIZE, NUM_FEATURES)

    return [a,b]


def predict_fight(fighter_a, fighter_b) -> float:
    model = get_model()
    fight_date = pd.Timestamp.today()


    seq_a = get_last_num_fights(fighter_a, fight_date)
    seq_b = get_last_num_fights(fighter_b, fight_date)

    a_first = scale_features(seq_a, seq_b)
    b_first = scale_features(seq_b, seq_a)
    batch = [np.concatenate([a_first[0], b_first[0]]), np.concatenate([a_first[1], b_first[1]])]

    probs = model.predict(batch, verbose=0).flatten()  
    return float((probs[0] + (1 - probs[1])) / 2)

#metho pred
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



#slpm pred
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


def tottstr_build_features(a: dict, b: dict, a_wins: int) -> pd.DataFrame:
    feats = {}
    model = get_tott_str_model()
    weight_rank = {'Strawweight' : 0,'Flyweight': 1, 'Bantamweight': 2,'Featherweight' : 3,
                   'Lightweight': 4, 'Welterweight': 5, 'Middleweight': 6,  'Light Heavyweight': 7, 'Heavyweight': 8} 

    feats['a_sig_str_diff'] = a['pre_slpm'] - a['pre_sapm']
    feats['a_pre_last3_slpm'] = a['pre_last3_slpm']
    feats['a_str_out_rate'] = a['pre_slpm'] * (1 - b['pre_str_def'])
    feats['a_pre_slpm'] = a['pre_slpm']
    feats['a_pre_kd_avg'] = a['pre_kd_avg']
    feats['b_str_ratio'] = b['pre_slpm'] / (b['pre_sapm'] + 0.01)
    feats['b_str_td_ratio'] = a['pre_td_avg'] / (a['pre_slpm'] + 0.01)
    feats['b_pre_slpm'] = b['pre_slpm']
    feats['b_sum_slpm_sapm'] = b['pre_slpm'] + b['pre_sapm']
    feats['b_pre_last3_slpm'] = b['pre_last3_slpm']
    feats['b_pre_sapm'] = b['pre_sapm']
    feats['a_str_ratio'] = (a['pre_slpm'] / (a['pre_sapm'] + 0.01))
    feats['diff_str_ratio'] = feats['a_str_ratio'] - feats['b_str_ratio']

    feats['a_sum_slpm_sapm'] = a['pre_slpm'] + a['pre_sapm']
    last = last_fight_feats(a['name'], b['name'])
    feats['end_time_sec'] = last['end_time_sec']
    feats['fight_duration_sec'] = last['fight_duration_sec']
    feats['end_round'] = last['end_round']

    #nan (missing) counts as not womens
    a_womens = 0 if pd.isna(a['womens']) else int(a['womens'])
    b_womens = 0 if pd.isna(b['womens']) else int(b['womens'])
    feats['womens'] = a_womens & b_womens

    feats['a_wins'] = a_wins


    X = pd.DataFrame([feats])[model.feature_names_in_].astype(float)
    return X.fillna(0)



def get_tottstr(fighter_a, fighter_b, a_wins: int):

      model = get_tott_str_model()

      a = fighter_vals(fighter_a)
      b = fighter_vals(fighter_b)

      feats = tottstr_build_features(a, b, a_wins)

      tottstr = model.predict(feats)

      return tottstr



def get_tottstr_plot(winner_tottstr, loser_tottstr): 
    fig, ax = plt.subplot()
    ax.hist(winner_tottstr, bins=5, label='Winner SLPM', color='red')
    ax.hist(loser_tottstr, bins=5, label='Loser SLPM', color='blue')

    ax.set_title("TOTAL STRIKES LANDE")
    ax.set_xlabel("FighterA TSL vs FighterB TSL")
    ax.set_ylabel("Strikes Landed")
    ax.legend()

    plt.tight_layout

    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)  # Free memory immediately
    buf.seek(0)

    return Response(content=buf.getvalue(), media_type="image/png")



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