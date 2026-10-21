from sqlalchemy import String
from sqlalchemy.orm import Session
from backend.models.fighters_model import Fighters, Rankings, Events, Matches, Rounds

# Returns all fighters
def get_all_fighters(db: Session):
    return db.query(Fighters).all()

# Returns the division rankings info
def get_rankings(db: Session, division: str):
    return (
        db.query(
            Fighters.name,
            Rankings.rank,
            Fighters.record
        )
        .join(
            Rankings,
            Rankings.fighter_id == Fighters.id
        )
        .filter(Rankings.division == division)
        .order_by(Rankings.rank)
        .all()
    )
    
# Returns All Needed Data for the Profile
def get_profile(db: Session, fighter: str):
    return (
        db.query(
            Fighters.nickname,
            Fighters.height,
            Fighters.reach,
            (
                (Events.date,
                Matches.bout,
                Fighters.name)
                .join(
                    Rounds,
                    Rounds.fighter_id == Fighters.id,
                    Rounds.match_id == Matches.id,
                    Matches,
                    Matches.event_id == Events.id
                    
                )
                .filter(Fighters.name == fighter)
                .all()
            )
        )
        .filter(Fighters.name == fighter)
        .all()
    )

# Returns the names of all fighters
def get_fighter_names(db: Session) -> list[str]:
    
    qdb = db.query(Fighters.name).order_by(Fighters.name)
    return (db.scalars(qdb).all())

# Returns the names of all divisions
def get_division_names(db: Session) -> list[str]:
    
    qdb = db.query(Rankings.division).distinct().order_by(Rankings.division)
    return db.scalars(qdb).all()

