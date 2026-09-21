from sqlalchemy import Column, Integer, String, MetaData, Table
from backend.db.database import Base, engine
metadata = MetaData()

class Fighters(Base):
    __table__ = Table("fighters", metadata, autoload_with=engine)