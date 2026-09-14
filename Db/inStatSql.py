import os
from dotenv import load_dotenv
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, MetaData, Table, insert, text, bindparam
import time
"""  inStatSql
Used to insert values from UFC Stats

"""
start_time = time.perf_counter()

load_dotenv()
TESTDB = "TESTDB_URL"
DEFAULTDB = "DEFAULTDB_URL"


db_url = os.getenv(TESTDB)
engine = create_engine(
            db_url,
            connect_args={"sslmode": "require"}
            )
metadata = MetaData()


dsPath = "./Data/ufc_event_details.csv"
event_df = pd.read_csv(dsPath)
EVENT_COLS = ["EVENT", "DATE", "LOCATION"]
event_table = Table("ufc_event_details",metadata,autoload_with=engine)
eventInfo = []
for row in event_df.itertuples(index=False):
    row_dict = row._asdict()
    eventInfo.append({col.lower(): row_dict[col] for col in EVENT_COLS})
eventInfo.append({"event":"UFC - Road to UFC 4.6","date":"August 22, 2025","location":"Shanghai, China"})

dsPath = "./Data/ufc_fight_details.csv"
fight_detail_df = pd.read_csv(dsPath)
FIGHT_DETAIL_COLS = ["BOUT"]
fight_detail_table = Table("ufc_fight_details", metadata, autoload_with=engine)


dsPath = "./Data/ufc_fight_results.csv"
fight_results_df = pd.read_csv(dsPath)
FIGHT_RESULTS_COLS = ["OUTCOME","WEIGHTCLASS","METHOD","ROUND","TIME","TIME FORMAT","REFEREE","DETAILS"]
fight_results_table = Table("ufc_fight_results", metadata, autoload_with=engine)



with engine.connect() as connection:
    connection.execute(event_table.insert(), eventInfo)
    
    #Pull the id and names to know what refers to what
    result = connection.execute("Select id, event from ufc_event_details")
    event_to_id = {}
    for row in result.fetchall():
        if ":" in row[1]:
            event_to_id[row[1].split(":",1)[1].strip()] = row[0]
        else:
            event_to_id[row[1].strip()] = row[0]
    #event_to_id[EventName] = id
    
    #Insert into fight_details
    fightDetailInfo = []
    for row in fight_detail_df.itertuples(index=False):
        row_dict = dict(zip(fight_detail_df.columns, row))
        row_data = ({col.lower(): row_dict[col] for col in FIGHT_DETAIL_COLS})
        if(":" in row_dict["EVENT"]):
            row_data["event_id"] = event_to_id[row_dict["EVENT"].split(":",1)[1].strip()]
        else:
            row_data["event_id"] = event_to_id[row_dict["EVENT"].strip()]
            
        fightDetailInfo.append(row_data)
    connection.execute(fight_detail_table.insert(), fightDetailInfo)
    
    result = connection.execute("Select id, event_id, bout from ufc_fight_details")
    bout_to_id = {(row[1],row[2]):row[0] for row in result.fetchall()}

    #ev&bout_to_bout[(eventid,bout name)] = fight detail id
    fightResultInfo = []
    for row in fight_results_df.itertuples(index=False):
        row_dict = dict(zip(fight_results_df.columns,row))
        row_data = ({col.lower().replace(" ", "_"): row_dict[col] for col in FIGHT_RESULTS_COLS})
        if(":" in row_dict["EVENT"]):
            row_data["fight_details_id"] = bout_to_id[(event_to_id[(row_dict["EVENT"].split(":",1)[1].strip())],row_dict["BOUT"])]
        else:
            row_data["fight_details_id"] = bout_to_id[(event_to_id[(row_dict["EVENT"].strip())],row_dict["BOUT"])]
        fightResultInfo.append(row_data)
    connection.execute(fight_results_table.insert(), fightResultInfo)
    
    
    
    
        
    
    

end_time = time.perf_counter()
elapsed = end_time - start_time
print(f"Code executed in {elapsed:.4f} seconds")