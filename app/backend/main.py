import uvicorn
from fastapi.middleware.cors import CORSMiddleware


from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Annotated 
from app.backend.routers import predict_router2
from backend.routers import fighters_router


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


#Creating a very basic example backend/front end to work on later
#TO RUN TEST FOR BACKEND, MAKE SURE YOU ARE IN SRC FOLDER, THEN RUN 'python ./main.py'

#Defining data models: validates data coming in and formats data going out based on pydantic models
# class Person(BaseModel): #Allows a user to create a 'Person' with a name of type String
#     name : str


# class Fighters(BaseModel): #Allows a user to add said person to a list of Fighters
#     fighters: List[Person] 




app = FastAPI() #Creates the app itself
app.include_router(fighters_router.router) #mounts db to app, commented out for example testing
app.include_router(predict_router2.router)

#Defines endpoint(URL) for the frontend server
origins = [
    "http://localhost:5173" #Can change this later to actual server if we get that far(prod far)
]


#CORS prohibits unauth websites requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True, #Allows to send JWT tokens
    allow_methods=['*'], #Can specify waht methods we want to allow
    allow_headers=['*'], #Can specify headers to allow for requests
)



# memory_db = {"fighters": []} #Just a mem bank of fighters for simple testing/example. Not needed

# @app.get("/fighters", response_model=Fighters) #When a user goes to this endpoint, will return a list of fighters
# def get_fighters():
#     return Fighters(fighters=memory_db['fighters'])

# @app.post("/fighters", response_model=Person) #Creates a new person and adds to fighter list
# def add_person(person: Person):
#     memory_db['fighters'].append(person)
#     return person


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) #Actually runs the application for us