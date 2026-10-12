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

def get_fighter_names(db: Session):
    return db.query(Fighters.name).all()