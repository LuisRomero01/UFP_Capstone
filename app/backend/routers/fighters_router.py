from fastapi import APIRouter, Depends 
from sqlalchemy.orm import Session

from backend.dependencies import get_db
from backend.services.fighters_service import get_all_fighters, get_rankings
from backend.schemas.fighters_schema import FighterInfo, RankingInfo

router = APIRouter()
@router.get("/fighters", response_model=list[FighterInfo])
def fighters(db: Session = Depends(get_db)):
    return get_all_fighters(db)


@router.get("/fighters/rankings/{division}", response_model=list[RankingInfo])
def rankings(division: str, db: Session = Depends(get_db)):
    return get_rankings(db, division)