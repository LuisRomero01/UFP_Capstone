from sqlalchemy import Column, Integer, String, MetaData, Table
from backend.db.database import Base, engine
metadata = MetaData()


# class FighterSnapshots(Base):
#     __table__ = Table("fighter_snapshots", metadata, autoload_with=engine)

class FighterDetails(Base):
    __table__ = Table("fighter_details", metadata, autoload_with=engine)