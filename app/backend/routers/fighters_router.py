from fastapi import APIRouter, Depends 
from sqlalchemy.orm import Session
import urllib.parse

from backend.dependencies import get_db
from backend.services.fighters_service import get_all_fighters, get_rankings, get_fighter_names, get_division_names,get_profile, get_fighter_names_gender
from backend.schemas.fighters_schema import FighterInfo, RankingInfo, ProfileInfo, PastFight, FighterGender

router = APIRouter()
@router.get("/fighters", response_model=list[FighterInfo])
def fighters(db: Session = Depends(get_db)):
    return get_all_fighters(db)


@router.get("/fighters/rankings/{division}", response_model=list[RankingInfo])
def rankings(division: str, db: Session = Depends(get_db)):
    return get_rankings(db, division)

@router.get("/fighters/profiles/{fighters}", response_model=ProfileInfo)
def profiles(fighters: str, db: Session = Depends(get_db)):
    simpleFighter = urllib.parse.unquote(fighters)
    firstHalf , pastFights = get_profile(db, simpleFighter)
    
    stats = firstHalf[0]
    
    stringedDates = [ 
        PastFight(
            date = str(row.date),
            bout = row.bout,
            # outcome = row.bout.split("vs.")[0].strip() if row.outcome == 'W' else row.bout.split("vs.")[1].strip()
            outcome = row.outcome if row.bout.split("vs.")[0].strip() == simpleFighter else 'L' if row.outcome == 'W' else 'W'
        ) for row in pastFights
    ]
    
    if(stats.height != None):
        feet, inches = divmod(stats.height, 12)
        
        filteredHeight = f"{feet}'{inches}\""
    else:
        filteredHeight = None
    if(stats.weight != None):
        filteredWeight = f"{stats.weight}lbs"
    else:
        filteredWeight = None
    
    
        
    
    return ProfileInfo(
        nickname=stats.nickname,
        record=stats.record,
        height=(filteredHeight),
        weight=(filteredWeight),
        reach=stats.reach,
        stance=stats.stance,
        dob=str(stats.dob),
        pastFightData=stringedDates
    )

@router.get("/fighters/names", response_model=list[str])
def fighters(db: Session = Depends(get_db)) -> list[str]:
    return  (get_fighter_names(db))

# Names + womens flag, used by the predictor to keep both selectors in the same gender
@router.get("/fighters/names_gender", response_model=list[FighterGender])
def fighter_names_gender(db: Session = Depends(get_db)) -> list[FighterGender]:
    return [FighterGender(name=row.name, womens=bool(row.womens)) for row in get_fighter_names_gender(db)]

@router.get("/rankings/divisions", response_model=list[str])
def rankings(db: Session = Depends(get_db)) -> list[str]:
    return  get_division_names(db)
