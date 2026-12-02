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
elif 'b' in choiceRun:
    runB = True 
elif 'c' in choiceRun:
    runC = True
    downloadImages = False
    choice = input("Would you like to download images?(y/n)").strip().lower()
    if choice == 'y':
        downloadImages = True
    
else:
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
                    'Position' : index,
                    'Name' : data
                    }
            allData.append(new_data)
    df = pd.DataFrame(allData)
    mediaDf = df.iloc[:208]
    metaDf = df.iloc[208:]

    mediaDf.to_csv(COMBDB_DIR + "Media_Rankings.csv")
    metaDf.to_csv(COMBDB_DIR + "Meta_Rankings.csv")
    

if runC:
    # C Part 1: Get the Data 
    """ C. Scrape the Profiles
    Scrape the UFC website for all current fighters
    Will Get:
        ProfileData.csv
    """
    website = 'https://www.ufc.com/athletes/all'
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.action_chains import ActionChains
    from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException, TimeoutException
    driver = webdriver.Chrome()
    driver.get(website)

    driver.implicitly_wait(1)

    rejectB = driver.find_element(By.XPATH, "//button[contains(text(), 'Reject All')]")
    rejectB.click()



    while  True:
        try:
            wait = WebDriverWait(driver, 10)
            
            button = wait.until(EC.visibility_of_element_located((By.XPATH, "//a[contains(text(), 'Load More')]")))

            ActionChains(driver)\
                .move_to_element(button)\
                .perform()
            button = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Load More')]")))
            driver.execute_script("arguments[0].click();", button)
            

        except TimeoutException:
            break
        
        except StaleElementReferenceException:
            continue
        

    pageSource = driver.page_source


    driver.quit()

    hDest = COMBDB_DIR + "ufcFighterProf.html"
    with open(hDest, "w", encoding="utf-8") as file:
        file.write(pageSource)
    
    # C Part 2: Translate html to Csv 
    with open(hDest, "r", encoding="utf-8") as file:
        html_content = file.read()
    soup = BeautifulSoup(html_content, "html.parser")
    
    allData = []
    singleDivs = soup.find_all("li", class_="l-flex__item")

    for div in singleDivs:
        
        img = div.find("img")
        imgUrl = img["src"] if img else "No Image"
        
        name = div.find("span", class_="c-listing-athlete__name")
        nameFixed = name.get_text(strip=True) if name else "No Name"
        
        record = div.find("span", class_="c-listing-athlete__record")
        recordFixed = record.get_text(strip=True) if record else "No Record"
        
        nn = div.find("span", class_="c-listing-athlete__nickname")
        nickname = nn.find("div", class_="field__item") if nn else None
        nicknameFixed = nickname.get_text(strip=True) if nickname else ""
        
        
        new_data = {
            'Name' : nameFixed,
            'Image' : imgUrl,
            'Record' : recordFixed,
            'Nickname' : nicknameFixed
        }
        allData.append(new_data)
        
        
    if downloadImages:
        outputFolder = "DownloadedImages"
        os.makedirs(outputFolder, exist_ok=True)

        for data in allData:
            name = data.get("Name")
            url = data.get("Image")
            extension = ".png"
            
            filename = os.path.join(outputFolder, f"{name}{extension}")
            
            try:
                response = requests.get(url, timeout=10)
                with open(filename, "wb") as file:
                    file.write(response.content)
            except:
                print("None")
                
    
    df = pd.DataFrame(allData)
    df.to_csv("ProfileData.csv", index=False)

    


""" Insert into DB
    Use the csvs (updated or not) to insert into the DB
    This does first wipe the database but due to the relatively low number of data it's easier to do this then make mass upsert work
    
    Runs combIn.py from this folder
    Runs leaderboardIn.py from this folder
"""
# Part 1: combIn.py
subprocess.run(
    [sys.executable, 'combIn.py'],
    cwd=workingDir,
    env=env,
    check=True
)

# Part 2: leaderboardIn.py
subprocess.run(
    [sys.executable, 'leaderboardIn.py'],
    cwd=workingDir,
    env=env,
    check=True
)




end_time = time.perf_counter()
elapsed = end_time - start_time
print(f"Code executed in {elapsed:.4f} seconds")





