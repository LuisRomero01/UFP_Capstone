from sqlalchemy import String
from sqlalchemy.orm import Session
from backend.models.fighters_model import Fighters, Rankings

# Returns all fighters
def get_all_fighters(db: Session):
    return db.query(Fighters).all()

# Returns the division rankings info
def get_rankings(db: Session, division: str):
    return (
        db.query(
            Fighters.name,
            Rankings.rank,
            Rankings.url,
            (
                (
                    Fighters.win_by_Decision_Majority
                    + Fighters.win_by_Decision_Split
                    + Fighters.win_by_Decision_Unanimous
                    + Fighters.win_by_KOTKO
                    + Fighters.win_by_Submission
                    + Fighters.win_by_TKO_Doctor_Stoppage
                ).cast(String)
                + "-"
                + Fighters.losses.cast(String)
                + "-"
                + Fighters.draw.cast(String)
            ).label("record")
        )
        .join(
            Rankings,
            Rankings.fighter_id == Fighters.id
        )
        .filter(Rankings.division == division)
        .order_by(Rankings.rank)
        .all()
    )

# Returns the names of all fighters
def get_fighter_names(db: Session) -> list[str]:
    
    qdb = db.query(Fighters.name)
    return (db.scalars(qdb).all())

# Returns the names of all divisions
def get_division_names(db: Session) -> list[str]:
    
    qdb = db.query(Rankings.division).distinct()
    return db.scalars(qdb).all()