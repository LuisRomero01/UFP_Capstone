from fastapi import APIRouter, Depends 
from sqlalchemy.orm import Session

from backend.dependencies import get_db
from backend.services.fighters_service import get_all_fighters
from backend.schemas.fighters_schema import FighterInfo

router = APIRouter()
@router.get("/fighters", response_model=list[FighterInfo])
def fighters(db: Session = Depends(get_db)):
    return get_all_fighters(db)
