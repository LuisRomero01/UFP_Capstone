import os
from dotenv import load_dotenv
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, MetaData, Table, insert, text, bindparam
import time
import re
import unicodedata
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

dsPath = "./Data/Meta_Rankings.csv"
rankings_df = pd.read_csv(dsPath)
RANKINGS_COLS = ["division", "rank"]
rankings_table = Table("rankings", metadata, autoload_with=engine)



with engine.connect() as connection:
    connection.execute(text("Truncate table rankings CASCADE"))
    
    result = connection.execute(text("Select id, first, last From ufc_fighter_details"))
    name_to_fighterId = {(row[1]+' '+row[2]).strip():row[0] for row in result.fetchall()}

    #Insert into fight_details
    rankingsInfo = []
    for row in rankings_df.itertuples(index=False):
        row_dict = dict(zip(rankings_df.columns, row))
        row_data = ({col.lower(): row_dict[col] for col in RANKINGS_COLS})
        try:
            row_data["fighter_id"] = name_to_fighterId[row_dict["name"]]
        except:
            
            name = row_dict["name"]
            name = name.replace('’', "'").replace('‘', "'")
            
            normalized = unicodedata.normalize('NFKD', name)
            
            
            fullNorm = ''.join(
                    char for char in normalized
                    if not unicodedata.combining(char)
                )
            row_data["fighter_id"] = name_to_fighterId[fullNorm]
        rankingsInfo.append(row_data)
    
    connection.execute(rankings_table.insert(), rankingsInfo)
    connection.commit()