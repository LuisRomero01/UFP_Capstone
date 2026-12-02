from sqlalchemy import String, Integer, func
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
    firstHalf =  db.query(
        Fighters.nickname,
        Fighters.record,
        Fighters.height,
        Fighters.weight,
        Fighters.reach,
        Fighters.stance,
        Fighters.dob,
        Fighters.pre_slpm,
        Fighters.pre_str_acc,
        Fighters.pre_td_acc,
        Fighters.pre_sub_avg
    ).filter(Fighters.name == fighter).all()

    pastFights = db.query(
        Events.date,
        Matches.bout,
        Matches.outcome,
        Matches.method,
    ).select_from(Fighters
    ).distinct(
    ).join(Rounds, Fighters.id == Rounds.fighter_id
    ).join(Matches, Matches.id == Rounds.match_id
    ).join(Events, Matches.event_id == Events.id
    ).filter((Fighters.name == fighter)
    ).order_by(Events.date.desc()).all()
    
    return firstHalf, pastFights

# Returns the names of all fighters
def get_fighter_names(db: Session) -> list[str]:
    
    qdb = db.query(Fighters.name).order_by(Fighters.name)
    return (db.scalars(qdb).all())

# Returns the names of all fighters along with their womens flag (1 = women's, 0/NULL = men's)
def get_fighter_names_gender(db: Session):
    return db.query(Fighters.name, Fighters.womens).order_by(Fighters.name).all()

# Returns the names of all divisions
def get_division_names(db: Session) -> list[str]:
    
    qdb = db.query(Rankings.division).distinct().order_by(Rankings.division)
    return db.scalars(qdb).all()

