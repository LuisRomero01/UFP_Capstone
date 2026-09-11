import os
from dotenv import load_dotenv
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, MetaData, Table, insert, text
import time
"""
TO DO:
Make it ok for most variables to be NULL
Make inserts work if theres already existing data
"""

start_time = time.perf_counter()


load_dotenv()


testdb_url = os.getenv("TESTDB_URL")
engine = create_engine(
            testdb_url,
            connect_args={"sslmode": "require"}
            )
metadata = MetaData()

# with engine.connect() as connection:
#     print("Connected")



dsPath = "./Data/ufc-master.csv"
IGNORE_SUFFIX = ["_odds","_ev","_streak","_total_title_bouts","t_rank", "_dif", "d_rank"]
IGNORE_COL = ["title_bout","total_fight_time_secs", "empty_arena", "better_rank"]



#df = pd.read_csv(dsPath, usecols=lambda x:x not in IGNORE_COL and not x.endswith(tuple(IGNORE_SUFFIX)))
df = pd.read_csv(dsPath)
#filtered_df = df[EVENT_COLS + ["R_" + col for col in FIGHTER_COLS] + ["B_" + col for col in FIGHTER_COLS] + EFIGHTS_COLS + ["R_" + col for col in MATCHINFO_COLS] + ["B_" + col for col in MATCHINFO_COLS]]
latestUpdate = pd.to_datetime('3/21/2000')
df = df[pd.to_datetime(df["date"]) > latestUpdate]
#Replaces all non DB complient Nans with Nones
df = df.replace({np.nan: None})

#Setting up for events
# Data names like the csv
EVENT_COLS = ["date", "location", "country"]
# Data names like the tables
EDB_COLS = ["date", "location", "country"]
#Maps the two together
EVENT_MAP = dict(zip(EVENT_COLS, EDB_COLS))

event_table = Table("event", metadata, autoload_with=engine)
event_df = df[EVENT_COLS].drop_duplicates()
#The UFC has had 2 events on the same day this fixes that without having to change anything else
fix_df = event_df.duplicated("date")
while fix_df.any():
    event_df.loc[fix_df, "date"] = event_df.loc[fix_df, "date"] + "-"
    fix_df = event_df.duplicated("date")


# eventInfo = list(event_df.itertuples(index=False))
eventInfo = []
for row in event_df.itertuples(index=False):
    row_dict = row._asdict()
    eventInfo.append({EVENT_MAP[col]: row_dict[col] for col in EVENT_COLS})


#Setting up for fighters
FIGHTER_COLS = ["fighter","Height_cms","longest_win_streak","losses","draw","win_by_Decision_Majority","win_by_Decision_Split","win_by_Decision_Unanimous","win_by_KO/TKO","win_by_Submission","win_by_TKO_Doctor_Stoppage","total_rounds_fought"]
rcols = ["R_" + col for col in FIGHTER_COLS]
bcols = ["B_" + col for col in FIGHTER_COLS]
FDB_COLS = ["name", "height_cms", "longest_win_streak", "losses", "draw", "win_by_Decision_Majority", "win_by_Decision_Split", "win_by_Decision_Unanimous", "win_by_KOTKO", "win_by_Submission", "win_by_TKO_Doctor_Stoppage", "total_rounds_fought"]
FIGHTER_MAP = dict(zip(FIGHTER_COLS,FDB_COLS))

fighter_table = Table("fighters", metadata, autoload_with=engine)
Rfighter_df = df[rcols]
Bfighter_df = df[bcols]
Rfighter_df.columns = FIGHTER_COLS
Bfighter_df.columns = FIGHTER_COLS
combF = pd.concat([Rfighter_df,Bfighter_df], ignore_index=True)
sortF = combF.sort_values(by='total_rounds_fought', ascending=False)
noDup = sortF.drop_duplicates(subset=["fighter"])
fighterInfo = []
for row in noDup.itertuples(index=False,name=None):
    row_dict = dict(zip(noDup.columns, row))
    fighterInfo.append({FIGHTER_MAP[col]: row_dict[col] for col in FIGHTER_COLS})


#Setting up for Efights
EFIGHTS_COLS = ["weight_class","gender","no_of_rounds","better_rank","finish","finish_details","finish_round","finish_round_time","Winner"]
EFDB_COLS = ["weightclass", "gender", "no_rounds", "better_rank", "finish", "finish_details", "finish_round", "finish_round_time", "winner"]
#"event_id", 
EFIGHT_MAP = dict(zip(EFIGHTS_COLS,EFDB_COLS))
efights_table = Table("event_fights", metadata, autoload_with=engine)
eFight_df = df[EFIGHTS_COLS + ["date"] +["R_fighter"] + ["B_fighter"]]
#Certain roundtimes are blank and need to be filled
# eFight_df["finish_round_time"] = eFight_df["finish_round_time"].fillna('00:00:00')
eFightInfo = []

#Setting up for match_info
MATCHINFO_COLS = ["avg_SIG_STR_landed", "avg_SIG_STR_pct", "avg_SUB_ATT", "avg_TD_landed","avg_TD_pct","Stance", "Weight_lbs", "age","match_weightclass_rank"]
rcols = ["R_" + col for col in MATCHINFO_COLS]
bcols = ["B_" + col for col in MATCHINFO_COLS]
MIDB_COLS = ["avg_sig_str_landed", "avg_SIG_STR_pct", "avg_SUB_ATT", "avg_TD_landed", "avg_TD_pct", "stance", "weight_lbs", "age", "rank_during_match"]
# "eventFight_id", "fighter_id", "corner"
MI_MAP = dict(zip(MATCHINFO_COLS,MIDB_COLS))
matchInfo_table = Table("match_info", metadata, autoload_with=engine)
RmatchInfo_df = df[rcols + ["date"] + ["R_fighter"]]
BmatchInfo_df = df[bcols + ["date"] + ["B_fighter"]]
RmatchInfo_df.columns = MATCHINFO_COLS + ["date"] + ["fighter"]
BmatchInfo_df.columns = MATCHINFO_COLS + ["date"] + ["fighter"]
combF = pd.concat([RmatchInfo_df,BmatchInfo_df], ignore_index=True)
# noDup = combF.drop_duplicates(subset=["corner"])

matchInfo = []

with engine.connect() as connection:

    connection.execute(event_table.insert(), eventInfo)
    connection.execute(fighter_table.insert(), fighterInfo)
    #Creates tables that match data we will have to query later to something we have
    #Makes it so we only need to query the data base once for this instead of alot
    result = connection.execute("Select id, date From event")
    date_to_event = {row[1]:row[0] for row in result.fetchall()} #date_to_event[date] = id
    result = connection.execute("Select id, name From fighters")
    fighter_to_id = {row[1]:row[0] for row in result.fetchall()} #fighter_to_id[name] = id
    
    #event_fights insert
    for row in eFight_df.itertuples(index=False,name=None):
        row_dict = dict(zip(eFight_df.columns, row))
        row_data = {EFIGHT_MAP[col]: row_dict[col] for col in EFIGHTS_COLS}
        row_data["event_id"] = date_to_event[row_dict["date"]]
        row_data["Rfighter_id"] = fighter_to_id[row_dict["R_fighter"]]
        row_data["Bfighter_id"] = fighter_to_id[row_dict["B_fighter"]]
        eFightInfo.append(row_data)
    connection.execute(efights_table.insert(), eFightInfo)
    
    result = connection.execute("""Select id, event_id, "Rfighter_id", "Bfighter_id" From event_fights""")
    fighter_to_event = {}
    fighter_to_corner = {}
    for row in result.fetchall():
        fighter_to_event[(row[1],row[2])] = row[0]
        fighter_to_event[(row[1],row[3])] = row[0]
        fighter_to_corner[(row[1],row[2])] = "Red"
        fighter_to_corner[(row[1],row[3])] = "Blue"
    # fighter_to_event[(event_id, fighter_id)] = id
    
    #match_info insert
    for row in combF.itertuples(index=False, name=None):
        row_dict = dict(zip(combF.columns, row))
        row_data = {MI_MAP[col]: row_dict[col] for col in MATCHINFO_COLS}
        
        row_data["fighter_id"] = fighter_to_id[row_dict["fighter"]]
        
        
        
        row_data["eventFight_id"] = fighter_to_event[(date_to_event[row_dict["date"]]),row_data["fighter_id"]]
        
        row_data["corner"] = fighter_to_corner[(date_to_event[row_dict["date"]]),row_data["fighter_id"]]
        matchInfo.append(row_data)
    connection.execute(matchInfo_table.insert(), matchInfo)
        
    


#Makes an index of the df since the tuple will change KO/TKO to something else
# col_index = {col: i for i, col in enumerate(filtered_df.columns)}

# with engine.connect() as connection:
#     for row in filtered_df.itertuples(index=False, name=None):

        


end_time = time.perf_counter()
elapsed = end_time - start_time
print(f"Code executed in {elapsed:.4f} seconds")


