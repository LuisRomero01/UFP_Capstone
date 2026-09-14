from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Annotated 
from app.routers import fighters_router


app = FastAPI()

app.include_router(fighters_router.router)



""" 
Folder Layout info
core/       Global security config 
db/         [Starts DB] Sets up session and configures base engine
models/     [DB Tables] The Database Tables pulled from Postgre
services/   [CRUD Logic] Gets data from the db, processes data, formats it 
schemas/    [Validation?] Pydantic - Maps data to the Front End
routers/    [Front End Connection] Endpoints to expose data to UI
internal/   Needed for admin only endpoints (Probably only needed if we make accounts)
"""

""" 
Command to Run
fastapi dev
"""


