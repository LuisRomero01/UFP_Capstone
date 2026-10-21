import os
from dotenv import load_dotenv
import pandas as pd
from sqlalchemy import create_engine, MetaData, Table, text, bindparam
import time
from sqlalchemy import Date



#----Same set up from leaderboardin.py----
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
#-------


#---Reads csv--
dsPath = "./Data/ufc_fighter_snapshots.csv"
snapshot_df = pd.read_csv(dsPath, parse_dates=["dob", "last_fight_date"]) #turns these cols into real dates instead of strings
#----


#---Turns each fighter_url into a database ID
with engine.connect() as connection:
    result = connection.execute(text("SELECT id, url FROM ufc_fighter_details"))
    url_to_fighterId = {row[1]: row[0] for row in result.fetchall()}

snapshot_df["fighter_details_id"] = snapshot_df["fighter_url"].map(url_to_fighterId)

missing = snapshot_df["fighter_details_id"].isna().sum()
if missing:
    print(f"{missing} snapshots have no matching fighter in ufc_fighter_details")
    exit()

snapshot_df["fighter_details_id"] = snapshot_df["fighter_details_id"].astype(int)
snapshot_df = snapshot_df.drop(columns=["fighter_url", "name"])

#---Writes the table
snapshot_df.to_sql(
    "fighter_snapshots",
    engine,
    if_exists="replace", #allows the script to be rerun after each data update
    index=False, #Gets rid of the extra index col 
    dtype={"dob": Date(), "last_fight_date": Date()}, 
)

with engine.begin() as connection:
    connection.execute(text("ALTER TABLE fighter_snapshots ADD PRIMARY KEY (fighter_details_id)"))
    connection.execute(text("""
        ALTER TABLE fighter_snapshots
        ADD FOREIGN KEY (fighter_details_id) REFERENCES ufc_fighter_details (id)
    """))

    count = connection.execute(text("SELECT COUNT(*) FROM fighter_snapshots")).scalar()

print(f"Inserted {count} snapshots in {time.perf_counter() - start_time:.2f}s")