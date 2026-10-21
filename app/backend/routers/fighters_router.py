from fastapi import APIRouter, Depends 
from sqlalchemy.orm import Session

from backend.dependencies import get_db
from backend.services.fighters_service import get_all_fighters, get_rankings, get_fighter_names, get_division_names
from backend.schemas.fighters_schema import FighterInfo, RankingInfo, ProfileInfo

router = APIRouter()
@router.get("/fighters", response_model=list[FighterInfo])
def fighters(db: Session = Depends(get_db)):
    return get_all_fighters(db)


@router.get("/fighters/rankings/{division}", response_model=list[RankingInfo])
def rankings(division: str, db: Session = Depends(get_db)):
    return get_rankings(db, division)

@router.get("/fighters/profiles/{fighters}", response_model=list[ProfileInfo])

@router.get("/fighters/names", response_model=list[str])
def fighters(db: Session = Depends(get_db)) -> list[str]:
    return  (get_fighter_names(db))

@router.get("/rankings/divisions", response_model=list[str])
def rankings(db: Session = Depends(get_db)) -> list[str]:
    return  get_division_names(db)
