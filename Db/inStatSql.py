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
CURRDB = TESTDB

choice = 'y'
if(CURRDB == DEFAULTDB):
    choice = input("This will make changes to Prod are you sure?(y/n)").strip().lower()
if choice != 'y':
    print("Insert Cancelled")
    exit()
print("Running Code")
db_url = os.getenv(CURRDB)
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


dsPath = "./Data/ufc_fighter_details.csv"
fighter_details_df = pd.read_csv(dsPath)
fighter_details_df = fighter_details_df.fillna("")
FIGHTER_DETAILS_COLS = ["FIRST","LAST","NICKNAME","URL"]
fighterDetailsInfo = []
fighter_details_table = Table("ufc_fighter_details",metadata,autoload_with=engine)
name_to_url = {}
for row in fighter_details_df.itertuples(index=False):
    row_dict = row._asdict()
    fighterDetailsInfo.append({col.lower(): row_dict[col] for col in FIGHTER_DETAILS_COLS})
fighterDetailsInfo.append({"first":"Kim","last":"Tran","nickname":"","url":"http://ufcstats.com/fighter-details/5f440fdb94f626c5"})


dsPath = "./Data/ufc_fighter_tott.csv"
fighter_tott_df = pd.read_csv(dsPath)
fighter_tott_df = fighter_tott_df.replace({np.nan: None})
fighter_tott_df = fighter_tott_df.replace({"--": None})
FIGHTER_TOTT_COLS = ["STANCE","DOB"]
fighter_tott_table = Table("ufc_fighter_tott",metadata,autoload_with=engine)


with engine.connect() as connection:
    connection.execute("Truncate table ufc_event_details RESTART IDENTITY cascade")
    connection.execute("Truncate table ufc_fight_details RESTART IDENTITY cascade")
    connection.execute("Truncate table ufc_fight_results RESTART IDENTITY cascade")
    connection.execute("Truncate table ufc_fight_stats RESTART IDENTITY cascade")
    connection.execute("Truncate table ufc_fighter_details RESTART IDENTITY cascade")
    connection.execute("Truncate table ufc_fighter_tott RESTART IDENTITY cascade")
    
    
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
    
    connection.execute(fighter_details_table.insert(), fighterDetailsInfo)
    
    result = connection.execute("Select id, url From ufc_fighter_details")
    url_to_fighterId = {row[1]:row[0] for row in result.fetchall()}

    fighterTottInfo = []
    for row in fighter_tott_df.itertuples(index=False):
        row_dict = dict(zip(fighter_tott_df.columns, row))
        row_data = ({col.lower():row_dict[col] for col in FIGHTER_TOTT_COLS})
        
        row_data["fighter_details_id"] = url_to_fighterId[row_dict["URL"]]
        
        if(row_dict["WEIGHT"]) != None:
            row_data["weight"] = int(row_dict["WEIGHT"].split(" ")[0].strip())
        else:
            row_data["weight"] = None
        if(row_dict["REACH"]) != None:
            row_data["reach"] = row_dict["REACH"].replace('"','')
        else:
            row_data["reach"] = None
        
        if row_dict["HEIGHT"] != None:
            heightCalc = row_dict["HEIGHT"].replace('"','').split("'")
            feet = int(heightCalc[0])
            inches = int(heightCalc[1].strip())
            row_data["height"] = (feet * 12) + inches
        else:
            row_data["height"] = None

        fighterTottInfo.append(row_data)
    connection.execute(fighter_tott_table.insert(), fighterTottInfo)
    
    
    

end_time = time.perf_counter()
elapsed = end_time - start_time
print(f"Code executed in {elapsed:.4f} seconds")