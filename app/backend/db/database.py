import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

load_dotenv()
DEFAULTDB = "DEFAULTDB_URL"
TESTDB = "TESTDB_URL"

db_url = os.getenv(DEFAULTDB)

engine = create_engine(db_url)

SessionLocal = sessionmaker(autocommit=False, autoflush=False,bind=engine)

Base = declarative_base()