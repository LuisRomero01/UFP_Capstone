from sqlalchemy import String, Integer, func
from sqlalchemy.orm import Session
from backend.models.fighters_model import Fighters, Rankings
from backend.models.predict_model import FighterSnapshots


full_name = func.trim(Fighters.first + " " + Fighters.last)

# Returns all fighters
def get_all_fighters(db: Session):
    return (
        db.query(Fighters.id, full_name.label("name"))
        .join(FighterSnapshots, FighterSnapshots.fighter_details_id == Fighters.id)
        .order_by(full_name)
        .all()
    )

# Returns the division rankings info
def get_rankings(db: Session, division: str):
    other = FighterSnapshots.pre_fights - FighterSnapshots.pre_wins - FighterSnapshots.pre_losses
    record = (
        FighterSnapshots.pre_wins.cast(Integer).cast(String)
        + "-" + FighterSnapshots.pre_losses.cast(Integer).cast(String)
        + "-" + other.cast(Integer).cast(String)
    )
    return (
        db.query(full_name.label("name"), Rankings.rank, record.label("record"))
        .join(Rankings, Rankings.fighter_id == Fighters.id)
        .outerjoin(FighterSnapshots, FighterSnapshots.fighter_details_id == Fighters.id)
        .filter(Rankings.division == division)
        .order_by(Rankings.rank)
        .all()
    )

# Returns the names of all fighters
def get_fighter_names(db: Session) -> list[str]:
    qdb = (
        db.query(full_name)
        .join(FighterSnapshots, FighterSnapshots.fighter_details_id == Fighters.id)
        .order_by(full_name)
    )
    return db.scalars(qdb).all()


# Returns the names of all divisions
def get_division_names(db: Session) -> list[str]:
    
    qdb = db.query(Rankings.division).distinct()
    return db.scalars(qdb).all()