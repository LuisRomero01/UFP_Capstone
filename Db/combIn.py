import os
from dotenv import load_dotenv
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, MetaData, Table, insert, text, bindparam
import time
import re
import unicodedata
"""  combIn
Inserts data from 3 different sectinos
1. Profile Data we scraped from the ufc site
2. Rankings we scraped form the ufc site
3. Fight Data we obtained from a scraping project of UFCStats

"""
# start_time = time.perf_counter()

load_dotenv()
TESTDB = "TESTDB_URL"
DEFAULTDB = "DEFAULTDB_URL"

db_selection = os.environ.get("CURRDB_SELECTION", "TESTDB")

if db_selection == "DEFAULTDB":
    CURRDB = DEFAULTDB
elif db_selection == "TESTDB":
    CURRDB = TESTDB
else:
    CURRDB = DEFAULTDB




script_dir = os.path.dirname(os.path.abspath(__file__))
root_project_dir = os.path.abspath(os.path.join(script_dir, ".."))
COMBDB_DIR = os.path.join(root_project_dir, "Data", "TestGrab") + os.sep


db_url = os.getenv(CURRDB)
engine = create_engine(
            db_url,
            connect_args={"sslmode": "require"}
            )
metadata = MetaData()

def normalizeWords(name):
    if pd.isna(name):
        return name 
    
    name = name.replace('’', "'").replace('‘', "'")
    
    normalized = unicodedata.normalize('NFKD', name)
    
    return ''.join(
            char for char in normalized
            if not unicodedata.combining(char)
        )

def feetToInches(height):
    if pd.isna(height):
        return height 
    
    heightCalc = height.replace('"','').split("'")
    feet = int(heightCalc[0])
    inches = int(heightCalc[1].strip())
    return (feet * 12) + inches
    
    
with engine.connect() as connection:
    
    #fighter_details Table----------------------------------------------------------------------------------
    """
    ProfileData.csv
    Name,Image,Record,Nickname
    Do not need Image 
    Will use this to create the actual fighter_details id
    fighter_details.name = Name
    fighter_details.nickname = Nickname
    fighter_details.record = Record
    """
    dsPath = COMBDB_DIR + 'ProfileData.csv'
    profile_df = pd.read_csv(dsPath)
    profile_df = profile_df.drop(columns='Image')
    profile_df.rename(columns={'Name': 'name', 'Record': 'record', 'Nickname': 'nickname'}, inplace=True)
    profile_df = profile_df.fillna('')
    profile_df = profile_df[~profile_df['name'].str.contains('No Name', na=False)]
    profile_df['name'] = profile_df['name'].apply(normalizeWords)
    """
    ufc_fighter_tott
            FIGHTER,HEIGHT,WEIGHT,REACH,STANCE,DOB,URL
            fighter_details.height = HEIGHT
            fighter_details.weight = WEIGHT
            fighter_details.reach = REACH
            fighter_details.stance = STANCE
            fighter_details.dob = DOB
    """
    dsPath = COMBDB_DIR + 'ufc_fighter_tott.csv'
    fighterTott_df = pd.read_csv(dsPath)
    fighterTott_df = fighterTott_df.drop(columns='URL')
    fighterTott_df = fighterTott_df.replace({np.nan: None})
    fighterTott_df = fighterTott_df.replace({"--": None})
    fighterTott_df.rename(columns={'FIGHTER':'name','HEIGHT':'height','WEIGHT':'weight','REACH':'reach','STANCE':'stance','DOB':'dob'},inplace=True)
    fighterTott_df['height'] = fighterTott_df['height'].apply(feetToInches)
    fighterTott_df['weight'] = [row if pd.isna(row) else int(row.split(' ')[0]) for row in fighterTott_df['weight']]
    fighterTott_df['reach'] = [row if pd.isna(row) else int(row.replace('"','')) for row in fighterTott_df['reach']]
    fighterComb_df = pd.merge(profile_df, fighterTott_df, on='name', how='inner')
    """
        ufc_fighter_snapshots (Curr stats of ufc fighters, to get, run )
    """
    dsPath = COMBDB_DIR + 'ufc_fighter_snapshots.csv'
    fighter_prof_df = pd.read_csv(dsPath)
    fighter_prof_df = fighter_prof_df.drop(columns=['fighter_url', 'height_in', 'weight_lbs', 'reach_in', 'dob', 
                                                    'pre_ko_win_pct','pre_ko_loss_pct', 'pre_sub_win_pct','pre_sub_loss_pct', 'pre_dec_win_pct','pre_dec_loss_pct',
                                                    ])
    fighter_prof_df = fighter_prof_df.replace({np.nan: None})
    fighterComb_df = pd.merge(fighterComb_df, fighter_prof_df, on='name', how='inner')
    
    
    fighterComb_df.to_sql(
            name='fighter_details',
            con=engine,
            if_exists="append",
            index=False
        )

    

    #rankings_details Table----------------------------------------------------------------------------------
    """
    Media_Rankings.csv
    ,division,rank,name
    Make rankings_details with this
    rankings_details.division = division
    rankings_details.rank = rank
    rankings_details.fighter_id = fighterName_to_fighterId[name]
    """
    result = connection.execute(text("Select id, name From fighter_details"))
    fighterName_to_fighterId = {row[1]:row[0] for row in result.fetchall()}
    dsPath = dsPath = COMBDB_DIR + 'Media_Rankings.csv'
    rankings_df = pd.read_csv(dsPath)
    rankings_df = rankings_df.iloc[:,1:]
    rankings_df.columns = rankings_df.columns.str.lower()    
    rankings_df['name'] = rankings_df['name'].map(fighterName_to_fighterId)
    rankings_df.rename(columns={'name': 'fighter_id'}, inplace=True)
    rankings_df.drop_duplicates()
    rankings_df.to_sql(
        name='rankings_details',
        con=engine,
        if_exists="append",
        index=False
    )
    
    #event_details Table----------------------------------------------------------------------------------
    """
        ufc_event_details
        EVENT,URL,DATE,LOCATION
    
        event_details.event = EVENT
        event_details.date = DATE
        event_details.location = LOCATION
    """
    dsPath = COMBDB_DIR + 'ufc_event_details.csv'
    event_df = pd.read_csv(dsPath)
    event_df = event_df.drop(columns='URL')
    event_df.rename(columns={'EVENT': 'event', 'DATE': 'date', 'LOCATION': 'location'}, inplace=True)
    extraValues = pd.DataFrame({"event":["UFC - Road to UFC 4.6"],"date":["August 22, 2025"],"location":["Shanghai, China"]})
    event_df = pd.concat([event_df,extraValues], ignore_index=True)
    event_df.to_sql(
        name='event_details',
        con=engine, 
        if_exists='append',
        index=False
    )
    
    #match_details Table----------------------------------------------------------------------------------
    """
        ufc_fight_details
        EVENT,BOUT,URL
        Covered by ufc_fight results
    """
    result = connection.execute(text("Select id, event from event_details"))
    eventName_to_EventId = {}
    for row in result.fetchall():
        if ":" in row[1]:
            eventName_to_EventId[row[1].strip()] = row[0]
        else:
            eventName_to_EventId[row[1].strip()] = row[0]
    """
        ufc_fight_results
        EVENT,BOUT,OUTCOME,WEIGHTCLASS,METHOD,ROUND,TIME,TIME FORMAT,REFEREE,DETAILS,URL
        match_details.outcome = OUTCOME
        match_details.weightclass = WEIGHTCLASS
        match_details.method = METHOD
        match_details.round = ROUND
        match_details.time = TIME
        match_details.time_format = TIME FORMAT
        match_details.referee = REFEREE
        match_details.details = DETAILS
    """
    dsPath = COMBDB_DIR + 'ufc_fight_results.csv'
    matchResults_df = pd.read_csv(dsPath)
    matchResults_df = matchResults_df.drop(columns='URL')
    matchResults_df.rename(columns={'EVENT': 'event_id', 'BOUT':'bout', 
                                'OUTCOME':'outcome', 'WEIGHTCLASS':'weightclass', 'METHOD':'method',
                                'ROUND':'round','TIME':'time','TIME FORMAT':'time_format',
                                'REFEREE':'referee','DETAILS':'details'}, inplace=True) 
    matchResults_df['outcome'] = [row.split("/")[0] for row in matchResults_df['outcome']]
    matchResults_df = matchResults_df.replace({"--": None})
    
    matchResults_df['event_id'] = matchResults_df['event_id'].str.strip().map(eventName_to_EventId)
    matchResults_df = matchResults_df.dropna(subset=['event_id'])
    
    matchResults_df.to_sql(
        name='match_details',
        con=engine,
        if_exists='append',
        index=False
    )
    
    #round_details Table----------------------------------------------------------------------------------
    """
        ufc_fight_stats
        EVENT,BOUT,ROUND,FIGHTER,KD,SIG.STR.,SIG.STR. %,TOTAL STR.,TD,TD %,SUB.ATT,REV.,CTRL,HEAD,BODY,LEG,DISTANCE,CLINCH,GROUND
        round_details.match_id = eventBout_to_id[EVENT, BOUT]
        round_details.fighter_id = fighterName_to_id[FIGHTER]
        round_details.round = ROUND 
        round_details.kd = KD 
        round_details.sig_str = SIG.STR.
        round_details.sig_str_pct = SIG.STR. %
        round_details.total_str = TOTAL STR.
        round_details.td = TD 
        round_details.td_pct = TD %
        round_details.sub_att = SUB.ATT
        round_details.rev = REV
        round_details.ctrl = CTRL
        round_details.head = HEAD 
        round_details.body = BODY
        round_details.leg = LEG
        round_detials.distance = DISTANCE
        round_details.clinch = CLINCH
        round_details.ground = GROUND
        """
    result = connection.execute(text("Select id, event_id, bout from match_details"))
    bout_to_id = {(row[1],row[2]):row[0] for row in result.fetchall()}
    dsPath = COMBDB_DIR + 'ufc_fight_stats.csv'
    round_df = pd.read_csv(dsPath)
    round_df.rename(columns={'EVENT':'match_id','BOUT':'bout','ROUND':'round',
                            'FIGHTER':'fighter_id','KD':'kd','SIG.STR.':'sig_str','SIG.STR. %':'sig_str_pct','TOTAL STR.':'total_str',
                            'TD':'td','TD %':'td_pct','SUB.ATT':'sub_att','REV.':'rev','CTRL':'ctrl',
                            'HEAD':'head','BODY':'body','LEG':'leg','DISTANCE':'distance','CLINCH':'clinch','GROUND':'ground'}, inplace=True) 
    round_df = round_df.drop_duplicates(subset=round_df.columns.difference(["event"]))

    cleanNames = round_df['match_id'].str.strip()
    event_ids = cleanNames.map(eventName_to_EventId)

    valid = event_ids.notna()

    round_df = round_df.loc[valid].copy()
    event_ids = event_ids.loc[valid].astype(int)

    keyList = zip(event_ids, round_df['bout'])
    round_df['match_id'] = [
        bout_to_id.get(key) for key in keyList
    ]


    round_df = round_df.drop(columns='bout')
    round_df['fighter_id'] = round_df['fighter_id'].map(fighterName_to_fighterId)
    
    # round_df["ctrl"] = "00:"+ round_df["ctrl"].astype(str)
    # round_df["ctrl"] = pd.to_timedelta(round_df["ctrl"])
    round_df = round_df.dropna(subset=['round','fighter_id'])
    round_df['round'] = [row if pd.isna(row) else row.split(" ")[1] for row in round_df['round']]
    round_df = round_df.replace({np.nan: None})
    round_df = round_df.replace({"---": None})
    round_df = round_df.replace({"--": None})
    round_df["sig_str_pct"] = (round_df["sig_str_pct"].str.rstrip("%").astype(float) / 100)
    round_df["td_pct"] = (round_df["td_pct"].str.rstrip("%").astype(float) / 100)
    
    
    round_df = round_df.drop_duplicates(subset=round_df.columns.difference(["match_id"]))
    round_df = round_df.drop_duplicates(subset=['match_id','fighter_id','round'])
    
    round_df.to_sql(
        name='round_details',
        con=engine,
        if_exists='append',
        index=False
    )
    

with engine.connect() as connection:

    
    connection.commit()

# end_time = time.perf_counter()
# elapsed = end_time - start_time
# print(f"Code executed in {elapsed:.4f} seconds")