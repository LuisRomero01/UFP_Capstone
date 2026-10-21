from sqlalchemy import Column, Integer, String, MetaData, Table
from backend.db.database import Base, engine
metadata = MetaData()

class Events(Base):
    __table__ = Table("event_details", metadata, autoload_with=engine)
class Matches(Base):
    __table__ = Table("match_details", metadata, autoload_with=engine)
class Rounds(Base):
    __table__ = Table("round_details", metadata, autoload_with=engine)
class Fighters(Base):
    __table__ = Table("fighter_details", metadata, autoload_with=engine)
class Rankings(Base):
    __table__ = Table("rankings_details", metadata, autoload_with=engine)
