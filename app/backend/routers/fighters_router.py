from fastapi import APIRouter, Depends 
from sqlalchemy.orm import Session

from backend.dependencies import get_db
from backend.services.fighters_service import get_all_fighters, get_rankings, get_fighter_names
from backend.schemas.fighters_schema import FighterInfo, RankingInfo, FighterNames

router = APIRouter()
@router.get("/fighters", response_model=list[FighterInfo])
def fighters(db: Session = Depends(get_db)):
    return get_all_fighters(db)


@router.get("/fighters/rankings/{division}", response_model=list[RankingInfo])
def rankings(division: str, db: Session = Depends(get_db)):
    return get_rankings(db, division)

@router.get("/fighters/names", response_model=list[FighterNames])
def fighters(db: Session = Depends(get_db)):
    dbres = get_fighter_names(db)
    return dbres