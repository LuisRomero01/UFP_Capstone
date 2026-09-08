import os
from dotenv import load_dotenv
import pandas as pd
from sqlalchemy import create_engine

load_dotenv()


testdb_url = os.getenv("TESTDB_URL")
engine = create_engine(
            testdb_url,
            connect_args={"sslmode": "require"}
            )

with engine.connect() as connection:
    print("Connected")


dsPath = "./Data/SampleDS.csv"
IGNORE_SUFFIX = ["_odds","_ev","_streak","_total_title_bouts","t_rank", "_dif", "d_rank"]
IGNORE_COL = ["title_bout","total_fight_time_secs", "empty_arena", "better_rank"]



#df = pd.read_csv(dsPath, usecols=lambda x:x not in IGNORE_COL and not x.endswith(tuple(IGNORE_SUFFIX)))
df = pd.read_csv(dsPath)

FIGHTER_COLS = ["name","height_cms","longest_win_streak","losses","draw","win_by_Decision_Majority","win_by_Decision_Split","win_by_Decision_Unanimous","win_by_KO/TKO","win_by_Submission","win_by_TKO_Doctor_Stoppage","total_rounds_fought"]
EVENT_COLS = ["date", "location", "country"]
EFIGHTS_COLS = ["weight_class","gender","no_rounds","better_rank","finish","finish_details","finish_round","finish_round_time","winner"]
MATCHINFO_COLS = ["avg_sig_str_landed", "avg_SIG_STR_pct", "avg_SUB_ATT", "avg_TD_landed","stance", "weight_lbs", "age","match_weightclass_rank"]


eventFrame = df[EVENT_COLS]



print(ef)
print(RfighterFrame)
print(EFightFrame)
print(matchFrame)


"""
    See if Fighter Exists
    If not Create them
    IF they do then check if the inserted data is more recent if so then change the values
"""

"""

"""


