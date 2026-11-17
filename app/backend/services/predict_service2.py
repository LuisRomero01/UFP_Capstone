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




PATH_TO_ROOT = Path(__file__).resolve().parents[3]
MODELS_DIR = PATH_TO_ROOT / "ML_Process" / "LSTM" / "Models"
MODEL_PATH = MODELS_DIR / "model2.keras"
SCALER_A_PATH = MODELS_DIR / "scalerA.pkl"
SCALER_B_PATH = MODELS_DIR / "scalerB.pkl"
FF_PATH = PATH_TO_ROOT / "Data" / "train_ff_set.csv"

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

#load the ff_df, can skip this if we include 
@lru_cache
def get_fight_history() -> pd.DataFrame:
    ff_df = pd.read_csv(FF_PATH)
    ff_df['date'] = pd.to_datetime(ff_df['date'])
    ff_df = ff_df[ff_df['date'] >= '2001-01-01']
    ff_df[STAT_COLS] = ff_df[STAT_COLS].fillna(0)
    return ff_df.sort_values('date').reset_index(drop=True)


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

