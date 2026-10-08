import os
from dotenv import load_dotenv
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, MetaData, Table, insert, text, bindparam
import time
import re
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

dsPath = "./Data/DivisionRankings.csv"
rankings_df = pd.read_csv(dsPath)
RANKINGS_COLS = ["RANKING"]
rankings_table = Table("division_rankings_details", metadata, autoload_with=engine)



with engine.connect() as connection:
    
    result = connection.execute(text("Select id, name From ufc_fighter_details"))
    name_to_fighterId = {row[1]:row[0] for row in result.fetchall()}
    
    #Insert into fight_details
    rankingsInfo = []
    for row in rankings_df.itertuples(index=False):
        row_dict = dict(zip(rankings_df.columns, row))
        row_data = ({col.lower(): row_dict[col] for col in RANKINGS_COLS})
        row_data["fighter_id"] = name_to_fighterId[row_dict["NAME"]]
            
        rankingsInfo.append(row_data)
    connection.execute(rankings_table.insert(), rankingsInfo)