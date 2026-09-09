import os
from dotenv import load_dotenv
import pandas as pd
from sqlalchemy import create_engine, MetaData, Table, insert, text

load_dotenv()


testdb_url = os.getenv("TESTDB_URL")
engine = create_engine(
            testdb_url,
            connect_args={"sslmode": "require"}
            )
metadata = MetaData()
event_table = Table("event", metadata, autoload_with=engine)

with engine.connect() as connection:
    print("Connected")


dsPath = "./Data/SampleDS.csv"
IGNORE_SUFFIX = ["_odds","_ev","_streak","_total_title_bouts","t_rank", "_dif", "d_rank"]
IGNORE_COL = ["title_bout","total_fight_time_secs", "empty_arena", "better_rank"]



#df = pd.read_csv(dsPath, usecols=lambda x:x not in IGNORE_COL and not x.endswith(tuple(IGNORE_SUFFIX)))
df = pd.read_csv(dsPath)

# Data names like the csv
FIGHTER_COLS = ["fighter","Height_cms","longest_win_streak","losses","draw","win_by_Decision_Majority","win_by_Decision_Split","win_by_Decision_Unanimous","win_by_KO/TKO","win_by_Submission","win_by_TKO_Doctor_Stoppage","total_rounds_fought"]
EVENT_COLS = ["date", "location", "country"]
EFIGHTS_COLS = ["weight_class","gender","no_of_rounds","better_rank","finish","finish_details","finish_round","finish_round_time","Winner"]
MATCHINFO_COLS = ["avg_SIG_STR_landed", "avg_SIG_STR_pct", "avg_SUB_ATT", "avg_TD_landed","Stance", "Weight_lbs", "age","match_weightclass_rank"]

filtered_df = df[EVENT_COLS + ["R_" + col for col in FIGHTER_COLS] + ["B_" + col for col in FIGHTER_COLS] + EFIGHTS_COLS + ["R_" + col for col in MATCHINFO_COLS] + ["B_" + col for col in MATCHINFO_COLS]]
# Data names like the tables
EDB_COLS = EVENT_COLS = ["date", "location", "country"]
FDB_COLS = ["name", "height_cms", "longest_win_streak", "losses", "draw", "win_by_Decision_Majority", "win_by_Decision_Split", "win_by_Decision_Unanimous", "win_by_KOTKO", "win_by_Submission", "win_by_TKO_Doctor_Stoppage", "total_rounds_fought"]


# Insert Queries 
event_query = f"""
            INSERT INTO event ({", ".join(EDB_COLS)}) 
            VALUES ({", ".join(["%s"] * len(EDB_COLS))})
            ON CONFLICT (date) 
            DO UPDATE SET date = EXCLUDED.date
            RETURNING id;
    """
    #MUST PUT "" AROUND THE NAMES OR THEY GO LOWERCASE FOR SOME REASON
fighter_query = f"""
            INSERT INTO fighters ({", ".join(f'"{col}"' for col in FDB_COLS)})  
            VALUES ({", ".join(["%s"] * len(FDB_COLS))})
            ON CONFLICT (name) 
            DO UPDATE SET name = EXCLUDED.name
            RETURNING id;
    """

# efights_query = make_query("eventFights", EFIGHTS_COLS)
# match_query = make_query("matchInfo", MATCHINFO_COLS)


#connection.execute(event_query, (cDate, cLoc, cCoun))
#Makes an index of the df since the tuple will change KO/TKO to something else
col_index = {col: i for i, col in enumerate(filtered_df.columns)}

with engine.connect() as connection:
    for row in filtered_df.itertuples(index=False, name=None):

        values = tuple(row[col_index[col]] for col in EVENT_COLS)
        event_id = connection.execute(event_query, values)
        
        values = tuple(row[col_index["R_"+col]] for col in FIGHTER_COLS)
        rFighter_id = connection.execute(fighter_query, values)
        values = tuple(row[col_index["B_"+col]] for col in FIGHTER_COLS)
        bFighter_id = connection.execute(fighter_query, values)
        
        #Make eFight with the event id
        
        
        #Make matchInfo with fighter id AND what corner they are
        
        
        
        
        connection.execute
        print("Event id: ", event_id.scalar(),"\nRFighter id: ", rFighter_id.scalar(), "\nBFighter id: ", bFighter_id.scalar())

        
        



"""
    See if Fighter Exists
    If not Create them
    IF they do then check if the inserted data is more recent if so then change the values
"""

"""

"""


