import pickle
import numpy as np
import pandas as pd
from sqlalchemy.orm import Session
from functools import lru_cache
from backend.models.predict_model import FighterDetails
import tensorflow as tf
from pathlib import Path
import joblib
import io
import matplotlib
matplotlib.use("Agg")  
import matplotlib.pyplot as plt
from fastapi import Response
from datetime import date, timedelta
from decimal import Decimal
from backend.services.predict_service import get_slpm_model, get_share_model, slpm_build_features, share_build_features





PATH_TO_ROOT = Path(__file__).resolve().parents[3]
MODELS_DIR = PATH_TO_ROOT / "ML_Process" / "LSTM" / "Models"
ENSEMBLE_PATH = MODELS_DIR / "lstm3_1_ensemble.keras"
PREPROCESSING_PATH = MODELS_DIR / "lstm3_1_preprocessing.pkl"
FF_PATH = PATH_TO_ROOT / "Data" / "train_ff_set.csv"
FIGHTS_PATH = PATH_TO_ROOT / "Data" / "train_fighter_set.csv"
MASTER_PATH = PATH_TO_ROOT / "Data" / "cleaned_master.csv"
LAST_FIGHT_COLS = ['end_time_sec', 'fight_duration_sec', 'end_round']

TOTTSTR_MODEL_PATH = PATH_TO_ROOT / "ML_Process" / "XGB_TottStr_model.pkl"
METHOD_MODEL_PATH = PATH_TO_ROOT / "ML_Process" / "rf_Method_model.pkl"


@lru_cache
def get_model():
    return tf.keras.models.load_model(ENSEMBLE_PATH, compile=False)

@lru_cache
def get_preprocessing() -> dict:
    return joblib.load(PREPROCESSING_PATH)

@lru_cache
def get_tott_str_model():
     with open(TOTTSTR_MODEL_PATH, "rb") as f:
          return pickle.load(f)


@lru_cache
def get_method_model():
    with open(METHOD_MODEL_PATH, "rb") as f:
        return pickle.load(f)

HISTORY_START = '2001-01-01'  

@lru_cache
def get_fight_history() -> pd.DataFrame:
    ff_df = pd.read_csv(FF_PATH)
    ff_df['date'] = pd.to_datetime(ff_df['date'])
    ff_df = ff_df[ff_df['date'] >= HISTORY_START]
    return ff_df.sort_values('date').drop_duplicates(subset=['name', 'date']).reset_index(drop=True)


# Dictionary of fighter name -> (fight dates, stats from each fight)
@lru_cache
def get_seq_lookup() -> dict:
    stat_cols = get_preprocessing()['STAT_COLS']
    history = get_fight_history().copy()
    history[stat_cols] = history[stat_cols].fillna(0)

    lookup = {}
    for name, fights in history.groupby('name'):
        dates = fights['date'].values
        stats = fights[stat_cols].values.astype('float32')
        lookup[name] = (dates, stats)
    return lookup


def get_streak(wins):
    streaks = []
    current = 0
    for w in wins:
        if w == 1:
            if current >= 0:
                current = current + 1
            else:
                current = 1   # losing streak ended
        else:
            if current <= 0:
                current = current - 1
            else:
                current = -1  # win streak ended
        streaks.append(current)
    return streaks


def streak_column(wins):
    return pd.Series(get_streak(wins.values), index=wins.index)


def last3_column(wins):
    return wins.rolling(3, min_periods=1).mean()



@lru_cache
def get_career_lookup() -> dict:
    career_cols = get_preprocessing()['CAREER_COLS']
    history = get_fight_history().copy()

    fill_cols = ['win', 'loss', 'ko_win', 'sub_win', 'dec_win', 'ko_loss', 'sub_loss', 'title', 'dur_min']
    for col in fill_cols:
        history[col] = history[col].fillna(0)

    by_fighter = history.groupby('name')

    history['n_fights'] = by_fighter.cumcount() + 1

    total_cols = ['win', 'loss', 'ko_win', 'sub_win', 'ko_loss', 'sub_loss', 'title', 'dur_min']
    for col in total_cols:
        history['career_' + col] = by_fighter[col].cumsum()

    history['streak'] = by_fighter['win'].transform(streak_column)
    history['last3_win'] = by_fighter['win'].transform(last3_column)

    lookup = {}
    for name, fights in history.groupby('name'):
        dates = fights['date'].values
        career_stats = fights[career_cols].values.astype('float64')
        lookup[name] = (dates, career_stats)
    return lookup


# Dictionary of fighter name 
@lru_cache
def get_womens_lookup() -> dict:
    fights = pd.read_csv(FIGHTS_PATH, usecols=['date', 'fighter_a', 'womens'])
    fights['date'] = pd.to_datetime(fights['date'])
    fights = fights[fights['date'] >= HISTORY_START]
    fights = fights.sort_values('date')

    last_womens = fights.groupby('fighter_a')['womens'].last()
    last_womens = last_womens.fillna(0).astype(int)
    return last_womens.to_dict()


#fight-level history 
@lru_cache
def get_master_history() -> pd.DataFrame:
    df = pd.read_csv(MASTER_PATH, usecols=['date', 'fighter_a', 'fighter_b', *LAST_FIGHT_COLS])
    df['date'] = pd.to_datetime(df['date'])
    return df.sort_values('date').reset_index(drop=True)


#returns the fighter's most recent fight row 
def get_last_fight(fighter_name: str):
    df = get_master_history()
    fights = df[(df['fighter_a'] == fighter_name) | (df['fighter_b'] == fighter_name)]
    if fights.empty:
        return None
    return fights.iloc[-1]


#averages end_time_sec, fight_duration_sec, end_round over the fighters that have a last fight

def last_fight_feats(a_name: str, b_name: str) -> dict:
    rows = [r for r in (get_last_fight(a_name), get_last_fight(b_name)) if r is not None]
    if not rows:
        return {col: 0.0 for col in LAST_FIGHT_COLS}
    return {col: float(np.mean([r[col] for r in rows])) for col in LAST_FIGHT_COLS}


def has_history(fighter_name: str) -> bool:
    return fighter_name in get_seq_lookup()



def get_sequence(fighter_name: str, fight_date: pd.Timestamp):
    prep = get_preprocessing()
    window = prep['WINDOW_SIZE']
    num_features = len(prep['STAT_COLS'])

    X = np.zeros((window, num_features), dtype='float32')
    mask = np.zeros(window, dtype='float32')

    lookup = get_seq_lookup()
    if fighter_name not in lookup:
        return X, mask   # no history, all padding

    dates, stats = lookup[fighter_name]

    # only use fights before this fight date
    num_before = np.sum(dates < np.datetime64(fight_date))
    start = max(0, num_before - window)
    past_fights = stats[start:num_before]
    num_past = len(past_fights)

    # put the real fights at the end of the window
    if num_past > 0:
        X[window - num_past:] = past_fights
        mask[window - num_past:] = 1

    return X, mask



def scale_sequence(X: np.ndarray, mask: np.ndarray) -> np.ndarray:
    scaler = get_preprocessing()['seq_scaler']
    X_scaled = scaler.transform(X)

    for i in range(len(mask)):
        if mask[i] == 0:
            X_scaled[i] = 0

    X_scaled = X_scaled.astype('float32')

    return X_scaled.reshape(1, X_scaled.shape[0], X_scaled.shape[1])



def side_features(fighter_name: str, fight_date: pd.Timestamp) -> np.ndarray:
    career_cols = get_preprocessing()['CAREER_COLS']
    num_career = len(career_cols)

    feats = np.full(num_career + 3, np.nan)
    feats[0] = 0   # n_fights = 0 for a debut

    lookup = get_career_lookup()
    if fighter_name not in lookup:
        return feats

    dates, career_stats = lookup[fighter_name]
    fight_date = np.datetime64(fight_date)

    num_before = np.sum(dates < fight_date)
    if num_before == 0:
        return feats   # no fights before this date

    # career totals after their most recent fight
    last_stats = career_stats[num_before - 1].copy()
    last_date = dates[num_before - 1]
    days_since_last = (fight_date - last_date).astype('timedelta64[D]').astype(float)

    n_fights = last_stats[career_cols.index('n_fights')]
    wins = last_stats[career_cols.index('career_win')]
    ko_wins = last_stats[career_cols.index('career_ko_win')]
    sub_wins = last_stats[career_cols.index('career_sub_win')]

    age_pos = career_cols.index('age')
    last_stats[age_pos] = last_stats[age_pos] + days_since_last / 365.25

    feats[:num_career] = last_stats
    feats[num_career] = days_since_last
    feats[num_career + 1] = wins / n_fights                    
    feats[num_career + 2] = (ko_wins + sub_wins) / max(wins, 1)  

    return feats


# Weight class of each fighter's most recent fight, averaged
# NaN if neither has fought
def default_class_lbs(fighter_a: str, fighter_b: str, fight_date: pd.Timestamp) -> float:
    history = get_fight_history()
    weights = []

    for name in [fighter_a, fighter_b]:
        past = history[(history['name'] == name) & (history['date'] < fight_date)]
        past_weights = past['class_lbs'].dropna()
        if len(past_weights) > 0:
            weights.append(past_weights.iloc[-1])

    if len(weights) == 0:
        return np.nan
    return float(np.mean(weights))


# Builds the static input 
# [A side , B side , A - B, fight context, A missing history flag]
def static_input(side_a: np.ndarray, side_b: np.ndarray, context: np.ndarray) -> np.ndarray:
    prep = get_preprocessing()

    if np.isnan(side_a).any():
        a_missing = 1.0
    else:
        a_missing = 0.0

    raw = np.concatenate([side_a, side_b, side_a - side_b, context, [a_missing]])

    medians = prep['static_median']
    for i in range(len(raw)):
        if np.isnan(raw[i]):
            raw[i] = medians[i]

    scaled = prep['static_scaler'].transform(raw.reshape(1, -1))
    return scaled.astype('float32')


# Returns the probability that fighter_a beats fighter_b
def predict_fight(fighter_a, fighter_b, fight_date=None, title_bout: int = 0,
                  scheduled_rounds=None, class_lbs=None, womens=None) -> float:
    model = get_model()

    # default to today
    if fight_date is None:
        fight_date = pd.Timestamp.today().normalize()
    else:
        fight_date = pd.Timestamp(fight_date)

    # fight context
    if scheduled_rounds is None:
        if title_bout:
            scheduled_rounds = 5
        else:
            scheduled_rounds = 3

    if class_lbs is None:
        class_lbs = default_class_lbs(fighter_a, fighter_b, fight_date)

    if womens is None:
        womens_lookup = get_womens_lookup()
        a_womens = womens_lookup.get(fighter_a, 0)
        b_womens = womens_lookup.get(fighter_b, 0)
        if a_womens == 1 or b_womens == 1:
            womens = 1
        else:
            womens = 0

    context = np.array([class_lbs, title_bout, womens, scheduled_rounds], dtype=float)

    X_a, mask_a = get_sequence(fighter_a, fight_date)
    X_b, mask_b = get_sequence(fighter_b, fight_date)
    seq_a = scale_sequence(X_a, mask_a)
    seq_b = scale_sequence(X_b, mask_b)

    side_a = side_features(fighter_a, fight_date)
    side_b = side_features(fighter_b, fight_date)
    static = static_input(side_a, side_b, context)
    static_swapped = static_input(side_b, side_a, context)

    prediction = model.predict([seq_a, seq_b, static, static_swapped], verbose=0)
    prob = prediction[0][0]
    return float(prob)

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
    feats['a_pre_title_fights'] = fighter_a['pre_title_fights']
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
    feats['b_pre_title_fights'] = fighter_b['pre_title_fights']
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
    # A custom fighter is already a dict, so just return it
    if isinstance(row, dict):
        return row

    values ={col.name: getattr(row, col.name) for col in FighterDetails.__table__.columns} #Turns the cols and their vals into a dict
    cleaned_values = {}
    for k, v in values.items():
        if v is None:
            cleaned_values[k] = np.nan
        elif isinstance(v, Decimal):
            cleaned_values[k] = float(v)  # Coerce database Decimals into native floats
        else:
            cleaned_values[k] = v

    # return {k: (np.nan if v is None else v) for k, v in values.items()} #Turns None vals into nans, Nones raise errors :(
    return cleaned_values

def tottstr_build_features(a: dict, b: dict, a_wins: int) -> pd.DataFrame:
    feats = {}
    model = get_tott_str_model()

    feats['a_sig_str_diff'] = a['pre_slpm'] - a['pre_sapm']
    feats['a_pre_last3_slpm'] = a['pre_last3_slpm']
    feats['a_str_out_rate'] = (float(a['pre_slpm'])) * (float(1 - b['pre_str_def']))
    feats['a_pre_slpm'] = a['pre_slpm']
    feats['a_pre_kd_avg'] = a['pre_kd_avg']
    feats['b_str_ratio'] =float(b['pre_slpm']) / (float(b['pre_sapm']) + 0.01)
    feats['b_str_td_ratio'] = float(b['pre_td_avg']) / (float(b['pre_slpm']) + 0.01)
    feats['b_pre_slpm'] = b['pre_slpm']
    feats['b_sum_slpm_sapm'] = b['pre_slpm'] + b['pre_sapm']
    feats['b_pre_last3_slpm'] = b['pre_last3_slpm']
    feats['b_pre_sapm'] = b['pre_sapm']
    feats['a_str_ratio'] = (float(a['pre_slpm']) / (float(a['pre_sapm']) + 0.01))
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
    fig, ax = plt.subplots()
    ax.hist(winner_tottstr, bins=5, label='Winner SLPM', color='red')
    ax.hist(loser_tottstr, bins=5, label='Loser SLPM', color='blue')

    ax.set_title("TOTAL STRIKES LANDED")
    ax.set_xlabel("FighterA TSL vs FighterB TSL")
    ax.set_ylabel("Strikes Landed")
    ax.legend()

    plt.tight_layout()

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


CUSTOM_NAME = 'Custom Fighter'


# Median of every per-fight stat in the training data
@lru_cache
def get_stat_medians() -> dict:
    stat_cols = get_preprocessing()['STAT_COLS']
    history = get_fight_history()
    return history[stat_cols].median().to_dict()


# Days between fights for a typical fighter (days_gap is stored as log1p(days))
def typical_days_gap() -> float:
    return float(np.expm1(get_stat_medians()['days_gap']))


# Splits the record into wins/losses by method
# Decision wins/losses are whatever is left over, so the totals always add up
def custom_record(req) -> dict:
    ko_wins = min(req.a_KO_wins, req.a_total_wins)
    sub_wins = min(req.a_Sub_wins, req.a_total_wins - ko_wins)
    dec_wins = req.a_total_wins - ko_wins - sub_wins

    ko_losses = min(req.a_KO_losses, req.a_total_losses)
    sub_losses = min(req.a_Sub_losses, req.a_total_losses - ko_losses)
    dec_losses = req.a_total_losses - ko_losses - sub_losses

    return {
        'ko_win': ko_wins, 'sub_win': sub_wins, 'dec_win': dec_wins,
        'ko_loss': ko_losses, 'sub_loss': sub_losses, 'dec_loss': dec_losses,
        'draw_nc': req.a_draws,
    }


# The custom fighter as a dict with the same keys as a fighter_details row
# so get_method / get_tottstr / slpm / share can use it like a real fighter
def custom_fighter_vals(req) -> dict:
    record = custom_record(req)
    total_fights = req.a_total_wins + req.a_total_losses + req.a_draws

    if total_fights > 0:
        win_pct = req.a_total_wins / total_fights
        last3_win_pct = req.a_winsLast3 / min(3, total_fights)
    else:
        win_pct = 0
        last3_win_pct = 0

        cleaned_values = {}
        for k, v in record.items():
                if v is None:
                    cleaned_values[k] = np.nan
                elif isinstance(v, Decimal):
                    cleaned_values[k] = float(v)  # Coerce database Decimals into native floats
                else:
                    cleaned_values[k] = v
        
        return cleaned_values
        

    return {
        'name': CUSTOM_NAME,
        'height': req.a_height,
        'reach': req.a_reach,
        'weight': req.a_weight,
        'stance': req.a_stance,
        'dob': date.today() - timedelta(days=req.a_age * 365.25),
        'womens': int(req.a_gender),
        'pre_fights': total_fights,
        'pre_wins': req.a_total_wins,
        'pre_losses': req.a_total_losses,
        'pre_ko_wins': record['ko_win'],
        'pre_sub_wins': record['sub_win'],
        'pre_dec_wins': record['dec_win'],
        'pre_ko_losses': record['ko_loss'],
        'pre_sub_losses': record['sub_loss'],
        'pre_title_fights': req.a_title_fights,
        'pre_win_pct': win_pct,
        'pre_streak': req.a_streak,
        'pre_last3_win_pct': last3_win_pct,
        'pre_slpm': req.a_slpm,
        'pre_sapm': req.a_sapm,
        'pre_str_acc': req.a_str_acc,
        'pre_str_def': req.a_str_def,
        'pre_kd_avg': req.a_kd_avg,
        'pre_last3_slpm': req.a_slpm,
        'pre_td_avg': req.a_td_avg,
        'pre_td_acc': req.a_td_acc,
        'pre_td_def': req.a_td_def,
        'pre_sub_avg': req.a_sub_avg,
        'pre_ctrl_pct': req.a_cntrl_time_pct,
        'pre_head_share': req.a_head_share,
        'pre_body_share': req.a_body_share,
        'pre_leg_share': max(0, 1 - req.a_head_share - req.a_body_share),
        'pre_distance_share': req.a_distance_share,
        'pre_clinch_share': req.a_clinch_share,
        'pre_ground_share': max(0, 1 - req.a_distance_share - req.a_clinch_share),
        'pre_avg_fight_min': req.a_avgTime,
        'pre_avg_rounds': req.a_avgTime / 5,
    }


# Spreads results evenly through the career
def spread_results(groups):
    placed = []
    for group in groups:
        for i in range(len(group)):
            position = (i + 0.5) / len(group)
            placed.append((position, group[i]))
    placed.sort(key=lambda p: p[0])
    return [p[1] for p in placed]


# Makes up an order for the fighter's past results (oldest -> newest)
# The current streak goes at the end, and the fight before it breaks the streak
def custom_results(req) -> list:
    record = custom_record(req)

    # spread the methods out too, so it's not all KOs then all decisions
    wins = spread_results([['ko_win'] * record['ko_win'],
                           ['sub_win'] * record['sub_win'],
                           ['dec_win'] * record['dec_win']])
    losses = spread_results([['ko_loss'] * record['ko_loss'],
                             ['sub_loss'] * record['sub_loss'],
                             ['dec_loss'] * record['dec_loss']])
    draws = ['draw_nc'] * record['draw_nc']

    streak = req.a_streak
    if streak > 0:
        streak = min(streak, len(wins))
        recent = wins[len(wins) - streak:]
        wins = wins[:len(wins) - streak]
        others = losses + draws
    elif streak < 0:
        streak = min(-streak, len(losses))
        recent = losses[len(losses) - streak:]
        losses = losses[:len(losses) - streak]
        others = wins + draws
    else:
        recent = []
        others = []

    # The fight right before the streak has to be a different result
    breaker = []
    if len(recent) > 0 and len(others) > 0:
        breaker = [others[-1]]
        if others[-1] in losses:
            losses.remove(others[-1])
        elif others[-1] in wins:
            wins.remove(others[-1])
        else:
            draws.remove(others[-1])

    older = spread_results([wins, losses, draws])
    return older + breaker + recent


# Builds the LSTM sequence for the custom fighter
# Every past fight uses the user's averages, only the result changes fight to fight
def custom_sequence(req):
    prep = get_preprocessing()
    window = prep['WINDOW_SIZE']
    stat_cols = prep['STAT_COLS']
    medians = get_stat_medians()

    X = np.zeros((window, len(stat_cols)), dtype='float32')
    mask = np.zeros(window, dtype='float32')

    results = custom_results(req)
    if len(results) == 0:
        return X, mask   # debut, all padding

    record = custom_record(req)
    num_decisions = record['dec_win'] + record['dec_loss'] + record['draw_nc']
    num_finishes = len(results) - num_decisions

    # Decisions go the full 15 min, finishes get whatever time makes the average match
    if num_finishes > 0:
        finish_min = (req.a_avgTime * len(results) - 15 * num_decisions) / num_finishes
        finish_min = float(np.clip(finish_min, 0.5, 15))
    else:
        finish_min = 15

    years_between_fights = typical_days_gap() / 365.25

    stance = req.a_stance
    leg_share = max(0, 1 - req.a_head_share - req.a_body_share)
    ground_share = max(0, 1 - req.a_distance_share - req.a_clinch_share)

    fights = []
    wins_so_far = 0
    for i in range(len(results)):
        result = results[i]
        fights_ago = len(results) - i

        row = dict(medians)   # start from typical values, then fill in what we know

        if result in ['dec_win', 'dec_loss', 'draw_nc']:
            row['dur_min'] = 15
            row['end_round_frac'] = 1.0
        else:
            row['dur_min'] = finish_min
            row['end_round_frac'] = np.ceil(finish_min / 5) / 3

        row['has_stats'] = 1
        row['slpm'] = req.a_slpm
        row['sapm'] = req.a_sapm
        row['str_acc'] = req.a_str_acc
        row['str_def'] = req.a_str_def
        row['td_per15'] = req.a_td_avg
        row['td_acc'] = req.a_td_acc
        row['td_def'] = req.a_td_def
        row['kd_per15'] = req.a_kd_avg
        row['sub_att_per15'] = req.a_sub_avg
        row['ctrl_pct'] = req.a_cntrl_time_pct
        row['head_share'] = req.a_head_share
        row['leg_share'] = leg_share
        row['distance_share'] = req.a_distance_share
        row['ground_share'] = ground_share

        # win % going into this fight
        if i > 0:
            row['pre_win_pct'] = wins_so_far / i
        else:
            row['pre_win_pct'] = 0

        row['age'] = req.a_age - fights_ago * years_between_fights
        row['height_in'] = req.a_height
        row['reach_in'] = req.a_reach
        row['weight_lbs'] = req.a_weight
        row['class_lbs'] = req.a_weight

        row['stance_orthodox'] = 1 if stance == 'Orthodox' else 0
        row['stance_southpaw'] = 1 if stance == 'Southpaw' else 0
        row['stance_switch'] = 1 if stance == 'Switch' else 0
        row['stance_other'] = 1 if stance not in ['Orthodox', 'Southpaw', 'Switch'] else 0

        for col in ['ko_win', 'sub_win', 'dec_win', 'ko_loss', 'sub_loss', 'dec_loss', 'draw_nc']:
            row[col] = 1 if result == col else 0
        row['win'] = 1 if result in ['ko_win', 'sub_win', 'dec_win'] else 0
        row['loss'] = 1 if result in ['ko_loss', 'sub_loss', 'dec_loss'] else 0

        # Title fights are the most recent ones
        if fights_ago <= req.a_title_fights:
            row['title'] = 1
            row['sched_rounds'] = 5
        else:
            row['title'] = 0
            row['sched_rounds'] = 3

        wins_so_far = wins_so_far + row['win']
        fights.append([row[col] for col in stat_cols])

    # only the last WINDOW_SIZE fights go into the model, padding at the front
    past_fights = np.array(fights[-window:], dtype='float32')
    num_past = len(past_fights)
    X[window - num_past:] = past_fights
    mask[window - num_past:] = 1

    return X, mask


# Career totals for the custom fighter, same layout as side_features()
def custom_side_features(req) -> np.ndarray:
    career_cols = get_preprocessing()['CAREER_COLS']
    num_career = len(career_cols)

    feats = np.full(num_career + 3, np.nan)
    feats[0] = 0   # n_fights = 0 for a debut

    record = custom_record(req)
    n_fights = req.a_total_wins + req.a_total_losses + req.a_draws
    if n_fights == 0:
        return feats

    wins = req.a_total_wins
    career = {
        'n_fights': n_fights,
        'career_win': wins,
        'career_loss': req.a_total_losses,
        'career_ko_win': record['ko_win'],
        'career_sub_win': record['sub_win'],
        'career_ko_loss': record['ko_loss'],
        'career_sub_loss': record['sub_loss'],
        'career_title': req.a_title_fights,
        'career_dur_min': n_fights * req.a_avgTime,
        'streak': req.a_streak,
        'last3_win': req.a_winsLast3 / min(3, n_fights),
        'age': req.a_age,
        'height_in': req.a_height,
        'reach_in': req.a_reach,
    }

    for i in range(num_career):
        feats[i] = career[career_cols[i]]
    feats[num_career] = typical_days_gap()
    feats[num_career + 1] = wins / n_fights
    feats[num_career + 2] = (record['ko_win'] + record['sub_win']) / max(wins, 1)

    return feats


# Returns the probability that the custom fighter beats req.fighter_b
def predict_custom_fight(req) -> float:
    model = get_model()
    fight_date = pd.Timestamp.today().normalize()
    opponent = req.fighter_b

    title_bout = int(req.title_fight)
    if title_bout:
        scheduled_rounds = 5
    else:
        scheduled_rounds = 3

    # average of the custom fighter's weight and the opponent's last weight class
    opponent_class = default_class_lbs(CUSTOM_NAME, opponent, fight_date)
    if np.isnan(opponent_class):
        class_lbs = req.a_weight
    else:
        class_lbs = (req.a_weight + opponent_class) / 2

    womens = int(req.a_gender)
    context = np.array([class_lbs, title_bout, womens, scheduled_rounds], dtype=float)

    X_a, mask_a = custom_sequence(req)
    X_b, mask_b = get_sequence(opponent, fight_date)
    seq_a = scale_sequence(X_a, mask_a)
    seq_b = scale_sequence(X_b, mask_b)

    side_a = custom_side_features(req)
    side_b = side_features(opponent, fight_date)
    static = static_input(side_a, side_b, context)
    static_swapped = static_input(side_b, side_a, context)

    prediction = model.predict([seq_a, seq_b, static, static_swapped], verbose=0)
    return float(prediction[0][0])


# SLPM / share models from predict_service, but taking dicts so a custom fighter works
def get_slpm_dicts(a: dict, b: dict) -> float:
    feats = slpm_build_features(a, b)
    return float(get_slpm_model().predict(feats)[0])


def get_share_dicts(win: dict, loss: dict, slpm, meth) -> list[float]:
    feats = share_build_features(win, loss, slpm, meth)
    share = get_share_model().predict(feats)[0]
    return [float(v) for v in share]
