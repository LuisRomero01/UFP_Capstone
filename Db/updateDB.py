import os
from dotenv import load_dotenv
import numpy as np
from sqlalchemy import create_engine, MetaData, Table, insert, text, bindparam
import time
import re
import unicodedata

import pandas as pd
import requests
import sys
import subprocess
from bs4 import BeautifulSoup



""" Update DB 

    Updates Data and pushes it to the DB
    
    Can chose to update A, B, C, or All 3
    
"""
start_time = time.perf_counter()
load_dotenv()
TESTDB = "TESTDB_URL"
DEFAULTDB = "DEFAULTDB_URL"

choice = input("Do you want to push to prod?(y/n)").strip().lower()
if choice == 'y':
    thing = 'Default'
    CURRDB = DEFAULTDB
elif choice == 'n':
    thing = 'Test'
    CURRDB = TESTDB
else:
    print("Noting Selected No Code")
    exit()

env = os.environ.copy()
env['CURRDB_SELECTION'] = CURRDB

print("Running Code to:" + thing)


runA = False 
runB = False
runC = False
choiceRun = input("Which Section do you want to run?(Run any selection of a,b,c for what you want)")
if 'a' in choiceRun:
    runA = True 
if 'b' in choiceRun:
    runB = True 
if 'c' in choiceRun:
    runC = True
    downloadImages = False
    choice = input("Would you like to download images?(y/n)").strip().lower()
    if choice == 'y':
        downloadImages = True
    
if not (runA or runB or runC):
    print("You didn't do anything nothing runs")
    exit()

workingDir = os.getcwd() 
COMBDB_DIR = (workingDir + ("\\Data\\TestGrab\\"))

# Part 1: Get the Data 

""" A. Pull From Github
Pull the csvs from Greco1899s Github
https://github.com/Greco1899/scrape_ufc_stats
Will Get:
    ufc_event_details
    ufc_fight_details
    ufc_fight_results
    ufc_fight_stats
    ufc_fighter_details
    ufc_fighter_tott
"""
if runA:
    # A Part 1: Get the Data 
    """ A. Pull From Github
    Pull the csvs from Greco1899s Github
    https://github.com/Greco1899/scrape_ufc_stats
    Will Get:
        ufc_event_details
        ufc_fight_details
        ufc_fight_results
        ufc_fight_stats
        ufc_fighter_details
        ufc_fighter_tott
    """
    GITHUB_LINK = "https://raw.githubusercontent.com/Greco1899/scrape_ufc_stats/refs/heads/main/"
    csv_files = [
        "ufc_event_details.csv",
        "ufc_fight_details.csv",
        "ufc_fight_results.csv",
        "ufc_fight_stats.csv",
        "ufc_fighter_details.csv",
        "ufc_fighter_tott.csv",
    ]

    print(COMBDB_DIR)

    dataframes = {} 
    for path in csv_files:
        
        url = f"{GITHUB_LINK}{path}"
        combDir = (COMBDB_DIR + path)
        try:
            response = requests.get(url)
            with open(combDir, "w", encoding="utf-8") as f:
                f.write(response.text)
        except Exception as e:
            print("Can't Process:" , e)
    
    # A Part 2: Create New Files
    """ A. Sets up Fighter Snapshots 
    Uses the Data from part 1 to create the files used for fighter snapshots
    Runs build_ufc_dataset.py from the Folder with DataSets
    Will Get:
        ufc_fighter_snapshots.csv
        ufc_fighter_profiles.csv
        ufc_master_2.csv
    """
    
    subprocess.run(
        [sys.executable, 'build_ufc_dataset.py', COMBDB_DIR],
        cwd=COMBDB_DIR,
        check=True
    )
    


if runB:
    # B Part 1: Get the Data 
    """ B. Scrape for Leaderboard Data
    Scrape the UFC website for the current rankings
    Will Get:
        Media_Rankings
        Meta_rankings
    """
    website = 'https://www.ufc.com/rankings'
    response = requests.get(website)
    soup = BeautifulSoup(response.content, "html.parser")
    allData = []
    singleDivs = soup.find_all("div", class_="view-grouping")

    for div in singleDivs:
        nameData = []
        division = div.find("div", class_="view-grouping-header")
        info = div.find("div", class_="info")
        champName = info.find("a")
        nameData.append(champName.get_text(strip=True))
        
        table = div.findAll("tr")
        for tr in table:
            name = tr.find("a")
            filteredName = name.get_text(strip=True)
            nameData.append(filteredName)
            
        
        for index, data in enumerate(nameData):
            
            new_data = {
                    'Division' : division.get_text(strip=True),
                    'Rank' : index,
                    'Name' : data
                    }
            allData.append(new_data)
    df = pd.DataFrame(allData)
    mediaDf = df.iloc[:208]
    metaDf = df.iloc[208:]

    mediaDf.to_csv(COMBDB_DIR + "Media_Rankings.csv")
    metaDf.to_csv(COMBDB_DIR + "Meta_Rankings.csv")
    
import os
import requests
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import NoSuchElementException, TimeoutException, StaleElementReferenceException


if runC:
    # ==========================================
    # C Part 1: Get the Data with Headless Selenium
    # ==========================================
    website = 'https://www.ufc.com/athletes/all'
    
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')  # Improves speed and resource consumption
    driver = webdriver.Chrome(options=options)
    driver.get(website)

    # Handle cookie dialog privacy choices cleanly
    try:
        reject_btn = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Reject All') or contains(text(), 'Cookie Settings')]"))
        )
        reject_btn.click()
    except Exception:
        pass  # Dialog didn't block or wasn't present

    # Dynamic scroll and load loop
    while True:
        try:
            wait = WebDriverWait(driver, 8)
            # Find the load more button anchor precisely
            button = wait.until(EC.presence_of_element_located((By.XPATH, "//a[contains(@class, 'button') and contains(text(), 'Load More')]")))
            
            # Scroll element into direct view
            ActionChains(driver).move_to_element(button).perform()
            
            # Re-verify and securely execute click using JS engine
            button = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Load More')]")))
            driver.execute_script("arguments[0].click();", button)
            
        except (TimeoutException, NoSuchElementException):
            # Break safely when all pages have fully populated
            break
        except StaleElementReferenceException:
            continue

    pageSource = driver.page_source
    driver.quit()

    hDest = COMBDB_DIR + "ufcFighterProf.html"
    with open(hDest, "w", encoding="utf-8") as file:
        file.write(pageSource)
    
    # ==========================================
    # C Part 2: Translate HTML to CSV Structure
    # ==========================================
    with open(hDest, "r", encoding="utf-8") as file:
        html_content = file.read()
    
    soup = BeautifulSoup(html_content, "html.parser")
    allData = []
    
    # Matches the standard athletic view layout container list
    singleDivs = soup.find_all("li", class_="l-flex__item")

    for div in singleDivs:
        # Extract Image Source Link
        img = div.find("img")
        imgUrl = img["src"] if img and img.has_attr("src") else "No Image"
        
        # Extract Name Element Block
        name_span = div.find("span", class_="c-listing-athlete__name")
        nameFixed = name_span.get_text(strip=True) if name_span else "No Name"
        
        # Extract Weight Division Class details if available
        weight_span = div.find("span", class_="c-listing-athlete__title")
        weightFixed = weight_span.get_text(strip=True) if weight_span else ""
        
        # Extract Win-Loss Record block
        record_span = div.find("span", class_="c-listing-athlete__record")
        recordFixed = record_span.get_text(strip=True) if record_span else "0-0-0"
        
        # Parse Optional Fighter Nickname fields cleanly
        nn_span = div.find("span", class_="c-listing-athlete__nickname")
        nicknameFixed = nn_span.get_text(strip=True).replace('"', '') if nn_span else ""

        # Skip boilerplate components that do not represent fighters
        if nameFixed == "No Name" and recordFixed == "0-0-0":
            continue
        
        new_data = {
            'Name': nameFixed,
            'Nickname': nicknameFixed,
            'Division': weightFixed,
            'Record': recordFixed,
            'Image': imgUrl
        }
        allData.append(new_data)
        
    # ==========================================
    # C Part 3: Content Storage and Image Asset Retrieval
    # ==========================================
    if downloadImages:
        outputFolder = "DownloadedImages"
        os.makedirs(outputFolder, exist_ok=True)

        for data in allData:
            name = data.get("Name").replace(" ", "_").replace("/", "")
            url = data.get("Image")
            
            # Ignore placeholder templates to preserve bandwidth
            if "no-profile-image.png" in url or url == "No Image":
                continue
                
            filename = os.path.join(outputFolder, f"{name}.png")
            
            try:
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    with open(filename, "wb") as file:
                        file.write(response.content)
            except Exception as e:
                print(f"Skipping download image asset for {name}: {e}")
                
    # Build complete profile manifest database output
    df = pd.DataFrame(allData)
    df.to_csv("ProfileData.csv", index=False)
    print(f"Successfully tracked and parsed {len(df)} UFC Athlete profiles.")



""" Insert into DB
    Use the csvs (updated or not) to insert into the DB
    This does first wipe the database but due to the relatively low number of data it's easier to do this then make mass upsert work
    
    Runs combIn.py from this folder
"""
db_url = os.getenv(CURRDB)
engine = create_engine(
            db_url,
            connect_args={"sslmode": "require"}
            )
metadata = MetaData()

filePath = workingDir + '\\Db\\FinalDB.sql'
with open(filePath, "r", encoding="utf-8") as file:
    sql_script = file.read()
with engine.connect() as connection:
    connection.execute(text(sql_script))
    connection.commit()


# Part 1: combIn.py
subprocess.run(
    [sys.executable, 'combIn.py', workingDir],
    cwd=workingDir + ("\\Db\\"),
    env=env,
    check=True
)





end_time = time.perf_counter()
elapsed = end_time - start_time
print(f"Code executed in {elapsed:.4f} seconds")





